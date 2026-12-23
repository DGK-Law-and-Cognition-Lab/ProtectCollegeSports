"""Piece 2, money: is being available bad news about a coach? The test at other settings. Writes
2_money/available.json.

    python3 2_money/available.py       # under a minute

Finding 4 says that once schools have budgets, a coach a school could hire is about as good as others with
his record and budget. That was one run at the default settings. This moves the settings that could overturn it,
one at a time, for each of the four hiring schools, with offers held at the ones the main run picked.

    gap     talent of the gettable coaches among the top 10% of records, minus the average talent of ALL coaches
            at the same record and budget. Below zero: being available is bad news.
    margin  95%, from the spread across coaches
"""
import json
import os
import sys
import time
import zlib
from dataclasses import replace

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import money_model as M  # noqa: E402

base, R = M.base, M.R
N = int(os.environ.get("N_COACHES", 1_500_000))
CASES = [("Default", {}, {})]
for k, vals in {"sd_luck": (0.4, 0.6, 1.0, 1.2, 1.5), "sd_match": (0.25, 0.75, 1.0), "fit_weight": (1.0, 3.0),
                "sd_inc": (0.1, 0.8, 1.2), "beta_res": (0.35, 1.0), "p_exogenous": (0.0, 0.2)}.items():
    CASES += [(f"{k} = {v}", {k: v}, {}) for v in vals]
for k, vals in {"keep_hi": (4.0, 14.0, 28.0), "match_share": (0.25, 1.0), "stay_sd": (0.0, 0.2, 0.8),
                "donor_hi": (5.0, 30.0), "pool_hi": (20.0, 65.0), "offer_cap": (10.0, 20.0)}.items():
    CASES += [(f"{k} = {v}", {}, {k: v}) for v in vals]
# the current school can always pay, and says so: the counteroffer grows fast with its opinion of the coach
CASES.append(("schools can nearly always match (keep_lo = keep_hi = 40, spare money x4, stay_sd = 0)", {},
              dict(keep_lo=40.0, keep_hi=40.0, match_share=1.0, donor_hi=60.0, pool_lo=40.0, pool_hi=80.0, stay_sd=0.0)))


def main():
    t0 = time.time()
    best = json.load(open(os.path.join(HERE, "results.json")))["best_mult"]["Current rules"]
    rows = []
    for name, pk, mk in CASES:
        p, mp, rp = replace(base.Params(), **pk), replace(M.MoneyParams(), **mk), R.RosterParams()
        c = M.simulate(p, rp, mp, N // p.n_programs, np.random.default_rng(zlib.crc32(name.encode())))
        rec, th, res = c["record"].ravel(), c["theta"].ravel(), c["res"].ravel()
        top = rec >= np.quantile(rec, 0.9)
        d = th - base.adjusted_estimate(p, rec, res)
        row = dict(case=name, hirers={})
        for h, b in M.HIRERS.items():
            hirer = M.Hirer(b, best[h])
            pays = np.isfinite(M.money_cost(mp, b, M.coach_cost(mp, hirer, c)))      # his buyout too
            k = top & (M.gettable(mp, hirer, c) & pays).ravel()
            row["hirers"][h] = dict(gap=float(d[k].mean()), margin=float(1.96 * d[k].std() / np.sqrt(k.sum())), n=int(k.sum()),
                                    share=float(k[top].mean())) if k.sum() >= 100 else None
        rows.append(row)
        print(f"{name[:60]:60s} " + "  ".join("      --     " if v is None else f"{v['gap']:+.3f}±{v['margin']:.3f} ({v['share']:.0%})"
                                               for v in row["hirers"].values()), flush=True)
    with open(os.path.join(HERE, "available.json"), "w") as f:
        json.dump(dict(n_coaches=N, offers=best, rows=rows, runtime_s=time.time() - t0), f, indent=1)
    print(f"done {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
