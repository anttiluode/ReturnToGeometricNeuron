"""Round 7, gap-12 diagnosis: is a learned wrap-around link 3 -> 0 closing the chain into a ring?
python experiments/fibres_wrap.py   (about a minute). Writes results/fibres_wrap.json. Prediction in docs/ROUND7.md.
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fibres as F  # noqa: E402
import fibres_three as T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
GAPS = [6, 8, 10, 12, 14, 16]


def teach(seed, gap, period):
    net = F.Net(seed)
    f = F.pace([0, 1, 2, 3], gap, period)
    for _ in range(F.BLOCKS):
        for _ in range(500):
            on = net.step(force=f(net.col.t))
            net.learn(on, 1.0, F.IOTA)
    for _ in range(1500):
        net.step()
    return net


def job(a):
    seed, gap, arm = a
    taught = teach(seed, gap, 100 if arm == "period100" else 57)
    share = float(taught.c[0, 3].sum() / max(taught.c[0].sum(), 1e-12))
    net = F.Net(seed + 500)
    net.delay, net.c = taught.delay.copy(), taught.c.copy()
    if arm == "cut0":
        net.c[0] = 0
    r = T.evaluate(net, gap)
    return dict(seed=seed, gap=gap, arm=arm, share_3_to_0=share, cue_driven=r["cue_driven"], cue_all=r["cue_all"],
                hops=r["hops_cue_driven"])


def main():
    arms = ["learned", "cut0", "period100"]
    with Pool(8) as p:
        rows = p.map(job, [(s, g, a) for a in arms for g in GAPS for s in range(F.SEEDS)])
    out = []
    for a in arms:
        for g in GAPS:
            r = [x for x in rows if x["gap"] == g and x["arm"] == a]
            h = [v for x in r for v in x["hops"]]
            e = dict(gap=g, arm=a, share_3_to_0=float(np.mean([x["share_3_to_0"] for x in r])),
                     cue_driven=float(np.mean([x["cue_driven"] for x in r])), cue_all=float(np.mean([x["cue_all"] for x in r])),
                     hop_median=float(np.median(h)) if h else None)
            out.append(e)
            print(json.dumps(e), flush=True)
    (ROOT / "results" / "fibres_wrap.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
