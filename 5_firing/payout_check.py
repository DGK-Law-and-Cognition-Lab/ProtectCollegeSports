"""Piece 5, firing: how much does a buyout hold a school back? Writes 5_firing/payout_check.json; figures.py
draws F5.

    python3 5_firing/payout_check.py        # about 2 minutes

The cap's effect turns on this, and the firing rate alone cannot settle it: schools fire few coaches either
because buyouts stop them or because they prefer to keep the coach they have, and keep_extra is fitted to
make up the difference. But the two stories differ on WHO is fired. If buyouts bite hard, schools fire
only coaches with small ones. So this script takes several answers to what a buyout costs, fits each to the
real firing rate, and compares the buyouts of the coaches the model fires, in years of pay, with those of
coaches really fired (../real_hires/fire_buyouts.csv, coaches whose buyout and pay were both reported).

`likelihood` is the chance that at least as many of the real fired coaches as were owed more than LINE years
would be, if the model's case were true (binomial). The market is held at its settled current-rules state
(calibration.json), which these cases barely move; the cap's full effect in each case is in results.json
and sweep.json.
"""
import csv
import json
import os
import sys
from dataclasses import replace

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402
from scipy.stats import binom  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calibrate as K  # noqa: E402
import firing_model as F  # noqa: E402
import run as RUN  # noqa: E402

V = F.V
N, LINE = 1_500, 4.0
CASES = {"Spare money first, over 5 years": dict(fire_years=5.0), "Spare money first, over 3 years (main case)": {},
         "Spare money first, over 2 years": dict(fire_years=2.0), "Spare money first, in 1 year": dict(fire_years=1.0),
         "All from players, over 3 years": dict(slack=False), "All from players, over 2 years": dict(slack=False, fire_years=2.0)}
GROUP = {"A": "SEC and Big Ten", "B": "ACC and Big 12"}


def real():
    out = {t: [] for t in GROUP}
    for r in csv.DictReader(open(os.path.join(HERE, "..", "real_hires", "fire_buyouts.csv"))):
        if r["tier"] in out and r["pay_musd"]:
            out[r["tier"]].append(dict(school=r["school"], season=r["season"], years=float(r["owed_musd"]) / float(r["pay_musd"])))
    return out


def main():
    fp0, cal = RUN.fitted()
    seen = real()
    res = dict(line=LINE, n_seasons=N, real=seen, groups=GROUP, cases={})
    for name, ch in CASES.items():
        fp = replace(fp0, **ch)
        mkt = K.market(V.CUR, fp)
        sea = mkt.seasons(N, V._rng("fire|train"), V._rng("fire|train|out"), V._rng("fire|train|fire"))
        keep, when, ty = K.fire_dates(mkt, sea, fp, cal["worth"], cal["hire_ratio"], n=N)
        mkt.fp = replace(fp, keep_extra=keep)
        c = mkt.fire(sea, F.Rule(mkt.p, mkt.fp, cal["worth"], cal["hire_ratio"]))
        years = c["fire_owed"] / c["S_o"]
        row = dict(keep_extra=[float(k) for k in keep])
        for t in GROUP:
            m = np.isin(ty, [q for q, k in enumerate(F.NAMES) if F.TIER[k] == t])
            y, r = years[m & c["fired"]], np.array([x["years"] for x in seen[t]])
            p = float((y > LINE).mean())
            row[t] = dict(rate=float(c["fired"][m].mean()), fired=np.quantile(y, [0.1, 0.25, 0.5, 0.75, 0.9]).tolist(),
                          everyone=np.quantile(years[m], [0.1, 0.5, 0.9]).tolist(), over_line=p,
                          over_3=float((y > 3).mean()), real_over_line=int((r > LINE).sum()), real_n=len(r),
                          likelihood=float(binom.sf((r > LINE).sum() - 1, len(r), p)),
                          cannot_pay=float(np.isinf(c["fire_cost"][m]).mean()))
        res["cases"][name] = row
        print(f"{name:46s}" + "".join(f"  {t}: median {row[t]['fired'][2]:.2f} (all {row[t]['everyone'][1]:.2f}), >{LINE:.0f} years "
              f"{row[t]['over_line']:.3f}, real {row[t]['real_over_line']}/{row[t]['real_n']}, chance {row[t]['likelihood']:.4f}" for t in GROUP), flush=True)
    json.dump(res, open(os.path.join(HERE, "payout_check.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
