"""Piece 4, rivals: the ban's cost, and what limited work saves, at other prices of lost time. Writes
4_rivals/prices.json.

    python3 4_rivals/prices.py       # about 45 minutes with JOBS=3

Two made-up settings price the time the ban takes: what a week without a working coach costs (cost_per_week,
0.02 SD) and what missing the whole December signing period costs (esp_loss, 0.06 SD). No study measures
either one. Indirect evidence (../real_hires/RESULTS.md, "What lost time is worth") allows about 0 to 0.05 for
the week. For the signing period it allows about 0 to 0.05 on next season's result, and up to about 0.10 if
the class's later seasons count too. This runs current rules, the ban, and the ban with limited work (fix.py)
at every pair of prices across those ranges, on 3,000 training and 3,000 test seasons. Offers stay at the ones
fix.py picked at the default prices, so fix.py must run first.

`line` in the output is a straight-line fit for each school: the ban's cost at prices of zero, plus so many
times the weekly price and so many times the signing price. It lets a reader put in other prices.
"""
import json
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402
import fix as X  # noqa: E402

C = V.C
N = int(os.environ.get("N_SEASONS", 3_000))
WEEK = (0.0, 0.02, 0.05)
SIGNING = (0.0, 0.02, 0.06, 0.10)
LIMITED = "Limited work"
RULES = (V.CUR, V.BAN, LIMITED)


def one(args):
    week, signing, name, offers = args
    of, work = X.VERSIONS[name]
    cal, years, src = V.scenarios()[of]
    mkt, te, rules, trace = V.build(of, replace(cal, name=name, **work), years, src, n=N, key="rivals|prices", log=None,
                                    modes=("rivals",), offers=offers, cp=replace(C.CalParams(), esp_loss=signing),
                                    rp=replace(V.R.RosterParams(), cost_per_week=week))
    _, _, seas = V.score(mkt, te, rules, modes=("rivals",))
    return week, signing, name, seas["rivals"], trace[-1]["converged"]


def main():
    t0 = time.time()
    offers = {k: v["offers"] for k, v in json.load(open(os.path.join(HERE, "fix.json")))["info"].items()}
    jobs = [(w, s, k, offers[k]) for w in WEEK for s in SIGNING for k in RULES]
    got, settled = {}, {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for w, s, k, seas, ok in pool.imap_unordered(one, jobs):
            got[w, s, k], settled[w, s, k] = seas, ok
            print(f"{time.time()-t0:5.0f}s  week {w} signing {s} {k}{'' if ok else '  NOT SETTLED'}", flush=True)
    grid = []
    for w in WEEK:
        for s in SIGNING:
            cur, ban, lim = (got[w, s, k] for k in RULES)
            grid.append(dict(week=w, signing=s, settled=[settled[w, s, k] for k in RULES],
                             ban={h: X.contrast(cur, ban, h) for h in V.HIRERS},
                             limited={h: X.contrast(cur, lim, h) for h in V.HIRERS},
                             saved={h: X.contrast(ban, lim, h) for h in V.HIRERS}))
    line = {}
    for h in V.HIRERS:
        y = np.array([g["ban"][h]["coach"]["mean"] for g in grid])
        A = np.array([[1, g["week"], g["signing"]] for g in grid])
        b, *_ = np.linalg.lstsq(A, y, rcond=None)
        line[h] = dict(at_zero=float(b[0]), per_week_price=float(b[1]), per_signing_price=float(b[2]),
                       largest_miss=float(np.abs(y - A @ b).max()))
    res = dict(week_prices=WEEK, signing_prices=SIGNING, defaults=dict(week=V.R.RosterParams().cost_per_week,
               signing=C.CalParams().esp_loss), n_seasons=N, offers={k: offers[k] for k in RULES}, grid=grid, line=line,
               runtime_s=time.time() - t0)
    with open(os.path.join(HERE, "prices.json"), "w") as f:
        json.dump(res, f, indent=1)
    for g in grid:
        print(g["week"], g["signing"], *(f"{lab} " + " ".join(f"{g[lab][h]['coach']['mean']:+.3f}" for h in V.HIRERS)
                                         for lab in ("ban", "limited", "saved")))
    print(json.dumps(line), f"done {res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
