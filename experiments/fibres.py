"""Round 7: timing from fibres of several lengths.   python experiments/fibres.py   (about 2 minutes)
Predictions in docs/ROUND7.md, written before the first run. Writes results/fibres.json.
python experiments/fibres.py --fresh   (under a minute): replay after restarting every unit from new phases.

Every ordered pair of units gets K fibres with delays 1..30 ticks. During forced teaching, fibres whose
signal (slowed by s) arrives `offset` ticks before the listener's beat are strengthened; all fibres into
a listener then share a fixed total. At test the fibres drive the round-three trigger route at s = 1.
"""
import copy
import json
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "experiments"))
from colony import N, OFF  # noqa: E402
from gn.core import Colony  # noqa: E402
from gn.rules import BEAT  # noqa: E402

K, DMAX, ETA, SIG, THETA, SHORT, IOTA, TAU = 64, 30.0, 0.15, 0.6, 0.3, 10, 5, 1.5
SEEDS, TRIALS, BLOCKS, MEMORY = 8, 8, 12, 40


def pace(order, gap, period=57):
    def f(t):
        k = np.full(N, np.nan)
        ph = t % period
        for r, u in enumerate(order):
            if ph in (r*gap, r*gap + 1):
                k[u] = BEAT
        return k
    return f


class Net:
    """The colony plus fibres. onsets[j] = recent beat onsets of unit j."""

    def __init__(self, seed):
        R = np.random.default_rng(seed)
        self.col = Colony(N, w=np.full((N, N), 0.02)*OFF, rng=R)
        self.delay = R.uniform(1, DMAX, size=(N, N, K))           # [listener, speaker, fibre]
        self.c = np.full((N, N, K), 1.0)*OFF[:, :, None]
        self.c /= self.c.sum(axis=(1, 2), keepdims=True)
        self.onsets = [[] for _ in range(N)]
        self.prev = np.zeros(N, bool)
        self.last_own = np.full(N, -999)
        self.last_trig = np.full(N, -999)

    def step(self, force=None, trigger=False):
        col = self.col
        if trigger:
            t = col.t
            drive = np.zeros(N)
            for j in range(N):
                for tj in self.onsets[j]:
                    age = t - (tj + self.delay[:, j, :])               # ticks since each fibre arrived
                    psp = np.where(age > -0.5, np.exp(-np.maximum(age, 0)/TAU), 0.0)
                    drive += (self.c[:, j, :]*psp).sum(axis=1)
            fire = (drive > THETA) & (t - self.last_own >= SHORT) & (t - self.last_trig >= SHORT)
            self.last_trig[fire] = t
            trig = np.where(fire, BEAT, np.nan)
            for u in np.flatnonzero(fire):                         # a beat is two forced ticks
                self.pending = getattr(self, "pending", set()) | {(u, t + 1)}
            for u, tt in list(getattr(self, "pending", set())):
                if tt == t:
                    trig[u] = BEAT
                    self.pending.discard((u, tt))
            force = trig if force is None else np.where(np.isnan(force), trig, force)
        own = col.step(force=force)
        b = own > 3
        on = b & ~self.prev
        self.prev = b
        t = col.t
        self.caused = on & (t - self.last_trig >= 3) & (t - self.last_trig <= 6)   # beats the fibres made
        for u in np.flatnonzero(on):
            self.onsets[u].append(t)
            self.last_own[u] = t
        for u in range(N):
            self.onsets[u] = [x for x in self.onsets[u] if t - x <= DMAX + 2]
        return on

    def learn(self, on, s, offset):
        t = self.col.t
        for i in np.flatnonzero(on):
            g = np.ones((N, K))
            for j in range(N):
                if j == i:
                    continue
                for tj in self.onsets[j]:
                    if tj >= t or t - tj > MEMORY:
                        continue
                    a = tj + s*self.delay[i, j, :]
                    g[j] *= 1 + ETA*np.exp(-(a - (t - offset))**2/(2*SIG**2))
            self.c[i] *= g
            self.c[i] /= self.c[i].sum()


def teach(seed, gap, s, offset, both=False):
    net = Net(seed)
    for b in range(BLOCKS):
        f = pace([0, 1, 2, 3] if (b % 2 == 0 or not both) else [3, 2, 1, 0], gap)
        for _ in range(500):
            on = net.step(force=f(net.col.t))
            net.learn(on, s, offset)
    for _ in range(1500):
        net.step()
    return net


def probe(net, cue, window):
    net = copy.deepcopy(net)
    first = [None]*4
    for k in range(window):
        f = np.full(N, np.nan)
        if k < 2:
            f[cue] = BEAT
        on = net.step(force=f, trigger=True)
        for u in range(4):
            if first[u] is None and (net.caused[u] or (u == cue and on[u] and k <= 6)):
                first[u] = k
    return first


def score(first, cue):
    order = [0, 1, 2, 3] if cue == 0 else [3, 2, 1, 0]
    f = [first[u] for u in order]
    if any(x is None for x in f) or not all(a < b for a, b in zip(f, f[1:])):
        return False, []
    return True, [b - a for a, b in zip(f, f[1:])]


def job(a):
    seed, gap, s, offset, shuffle, both = a[:6]
    net = teach(seed, gap, s, offset, both)
    if len(a) > 6 and a[6]:                       # fresh start: new phases, keep only the fibres
        new = Net(seed + 500)
        new.c, new.delay = net.c.copy(), net.delay.copy()
        net = new
    if shuffle:
        R = np.random.default_rng(900 + seed)
        for i in range(N):
            for j in range(N):
                net.delay[i, j] = net.delay[i, j, R.permutation(K)]
    for _ in range(600):
        net.step(trigger=True)
    ok, hops, sham = {0: 0, 3: 0}, {0: [], 3: []}, 0
    window = 3*max(gap, 5) + 25    # rev: cue 3 asks for the untaught order 3-2-1-0 (a control, unless both)
    for _ in range(TRIALS):
        for _ in range(173):
            net.step(trigger=True)
        for cue in (0, 3):
            good, h = score(probe(net, cue, window), cue)
            ok[cue] += good
            hops[cue] += h
        # no cue: does the forward order appear anyway?
        z = copy.deepcopy(net)
        first = [None]*4
        for k in range(window):
            on = z.step(trigger=True)
            for u in range(4):
                if first[u] is None and (z.caused[u] or (u == 0 and on[u])):
                    first[u] = k
        sham += score(first, 0)[0]
    return dict(seed=seed, gap=gap, s=s, offset=offset, shuffle=shuffle, both=both,
                fwd=ok[0]/TRIALS, rev=ok[3]/TRIALS, sham=sham/TRIALS, hops=hops[0] + hops[3])


def conditions():
    c = [(g, 1.0, IOTA, False, False) for g in (2, 3, 4, 5, 6, 8, 10, 12, 14, 16)]
    c += [(g, 1.0, 0, False, False) for g in (6, 8, 12, 16)]
    c += [(g, s, IOTA, False, False) for g in (8, 12, 16) for s in (0.9, 1.1, 1.2, 1.3)]
    c += [(g, 1.0, IOTA, True, False) for g in (6, 8, 12, 16)]
    c += [(g, 1.0, IOTA, False, True) for g in (8, 12)]
    return c


FRESH = [(6, 1.0), (8, 1.0), (12, 1.0), (16, 1.0), (12, 1.2), (16, 1.2)]


def fresh():
    """Control: after teaching, restart every unit from new random phases; keep only the fibres."""
    with Pool(8) as p:
        rows = p.map(job, [(seed, g, s, IOTA, False, False, True) for g, s in FRESH for seed in range(SEEDS)])
    out = []
    for g, s in FRESH:
        r = [x for x in rows if (x["gap"], x["s"]) == (g, s)]
        h = [v for x in r for v in x["hops"]]
        out.append(dict(gap=g, s=s, fwd=float(np.mean([x["fwd"] for x in r])), rev=float(np.mean([x["rev"] for x in r])),
                        no_cue=float(np.mean([x["sham"] for x in r])), hop_median=float(np.median(h)) if h else None, hops=len(h)))
        print(json.dumps(out[-1]), flush=True)
    (ROOT / "results" / "fibres_fresh.json").write_text(json.dumps(out, indent=1))


def main():
    if "--fresh" in sys.argv:
        return fresh()
    jobs = [(seed, *c) for c in conditions() for seed in range(SEEDS)]
    with Pool(8) as p:
        rows = p.map(job, jobs, chunksize=2)
    out = []
    for g, s, off, sh, both in conditions():
        r = [x for x in rows if (x["gap"], x["s"], x["offset"], x["shuffle"], x["both"]) == (g, s, off, sh, both)]
        h = [v for x in r for v in x["hops"]]
        out.append(dict(gap=g, s=s, offset=off, shuffle=sh, both_orders=both, fwd=float(np.mean([x["fwd"] for x in r])),
                        rev=float(np.mean([x["rev"] for x in r])), no_cue=float(np.mean([x["sham"] for x in r])),
                        hop_median=float(np.median(h)) if h else None, hop_mean=float(np.mean(h)) if h else None,
                        hops=len(h)))
        print(json.dumps(out[-1]), flush=True)
    (ROOT / "results" / "fibres.json").write_text(json.dumps(
        dict(spec=dict(K=K, dmax=DMAX, eta=ETA, sigma=SIG, theta=THETA, refractory=SHORT, latency=IOTA, psp_decay=TAU,
                       seeds=SEEDS, trials=TRIALS, blocks=BLOCKS), conditions=out), indent=1))


if __name__ == "__main__":
    main()
