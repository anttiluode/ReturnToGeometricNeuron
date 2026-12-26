"""Round 7, three-way control: residual rhythm, stored memory and the fibres' part, counting every beat.
python experiments/fibres_three.py   (about a minute on 8 processes). Writes results/fibres_three.json.
Predictions in docs/ROUND7.md ("Three-way control"), written before the first run.

One teaching per seed and gap; six probe sets from it: {continuous, restarted} x {learned, none, shuffled}.
Each probe is scored on all onsets (first beat of each unit, any cause) and on driven beats only.
"""
import copy
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fibres as F  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
CASES = [(6, 1.0), (8, 1.0), (12, 1.0), (16, 1.0), (12, 1.2), (16, 1.2)]


def observe(net, cue, window):
    """First onset per unit two ways: all = any beat; driven = beats the fibres caused (cue unit: its own beat)."""
    first_all, first_drv = [None]*4, [None]*4
    for k in range(window):
        f = np.full(F.N, np.nan)
        if cue is not None and k < 2:
            f[cue] = F.BEAT
        on = net.step(force=f, trigger=True)
        for u in range(4):
            if on[u] and first_all[u] is None:
                first_all[u] = k
            head = (u == 0) and on[u] and (cue is None or k <= 6)
            if first_drv[u] is None and (net.caused[u] or head):
                first_drv[u] = k
    return first_all, first_drv


def evaluate(net, gap):
    window = 3*max(gap, 5) + 25
    for _ in range(600):
        net.step(trigger=True)
    out = {k: 0 for k in ("cue_all", "cue_driven", "nocue_all", "nocue_driven")}
    hops = {"cue_all": [], "cue_driven": []}
    for _ in range(F.TRIALS):
        for _ in range(173):
            net.step(trigger=True)
        for cue, tag in ((0, "cue"), (None, "nocue")):
            a, d = observe(copy.deepcopy(net), cue, window)
            for name, first in (("all", a), ("driven", d)):
                ok, h = F.score(first, 0)
                out[f"{tag}_{name}"] += ok
                if tag == "cue":
                    hops[f"cue_{name}"] += h
    res = {k: v/F.TRIALS for k, v in out.items()}
    res.update({f"hops_{k}": v for k, v in hops.items()})
    return res


def job(a):
    seed, gap, s = a
    taught = F.teach(seed, gap, s, F.IOTA)
    rows = []
    for state in ("continuous", "restarted"):
        for readout in ("learned", "none", "shuffled"):
            net = copy.deepcopy(taught) if state == "continuous" else F.Net(seed + 500)
            net.delay = taught.delay.copy()
            net.c = taught.c.copy()
            if readout == "none":
                net.c = np.zeros_like(net.c)
            if readout == "shuffled":
                R = np.random.default_rng(900 + seed)
                for i in range(F.N):
                    for j in range(F.N):
                        net.delay[i, j] = net.delay[i, j, R.permutation(F.K)]
            r = evaluate(net, gap)
            r.update(seed=seed, gap=gap, s=s, state=state, readout=readout)
            rows.append(r)
    return rows


def main():
    with Pool(8) as p:
        rows = [r for rs in p.map(job, [(seed, g, s) for g, s in CASES for seed in range(F.SEEDS)]) for r in rs]
    table = []
    for g, s in CASES:
        for state in ("continuous", "restarted"):
            for readout in ("learned", "none", "shuffled"):
                r = [x for x in rows if (x["gap"], x["s"], x["state"], x["readout"]) == (g, s, state, readout)]
                e = dict(gap=g, s=s, state=state, readout=readout)
                for k in ("cue_all", "cue_driven", "nocue_all", "nocue_driven"):
                    e[k] = float(np.mean([x[k] for x in r]))
                for k in ("cue_all", "cue_driven"):
                    h = [v for x in r for v in x["hops_" + k]]
                    e["hop_median_" + k] = float(np.median(h)) if h else None
                table.append(e)
                print(json.dumps(e), flush=True)
    (ROOT / "results" / "fibres_three.json").write_text(json.dumps(table, indent=1))


if __name__ == "__main__":
    main()
