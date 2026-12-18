"""Piece 4, rivals: the one setting fitted to data. Writes 4_rivals/calibration.json.

    python3 4_rivals/calibrate.py      # about 20 minutes with JOBS=3

The setting is out_mu, the average estimated talent of a school's outside candidates. It decides how often
schools take an outside candidate over a sitting head coach. Of the 144 real FBS hires from 2021-22 to
2025-26, 40 (28%) were sitting FBS head coaches (real_hires/compare.json). This script runs the
current-rules market at several values of out_mu, on seasons of its own, and finds where the field's share
of sitting head coaches crosses 28% (straight-line interpolation between the two nearest values). That
value, rounded to 0.1, is written into MarketParams by hand; the script says whether the default still
matches. Finer rounding would mean nothing: the real 28% has a 95% interval of about 21% to 36%, and the
script also reports the values of out_mu that would match its two ends. Nothing else is fitted: the shares by
tier, the timing and how often Sec. 110 would have barred a hire are left free, for the comparison with the
real hires.

The offers come first: the script picks them against rivals under current rules at the default out_mu
(rivals_model.offer_search, as run.py does) and holds them at every value on the grid.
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
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402

GRID = (0.4, 0.6, 0.7, 0.8, 0.9, 1.0, 1.2)
N_CAL = 5_000
TARGET_FILE = os.path.join(ROOT, "real_hires", "compare.json")


def one(args):
    mu, offers = args
    cal, years, src = V.scenarios()[V.CUR]
    mk = replace(V.MarketParams(), out_mu=mu)
    mkt, te, rules, trace = V.build(V.CUR, cal, years, src, mk=mk, n=N_CAL, key="rivals|calibrate", log=None,
                                    modes=("rivals",), offers=offers)
    fld, _, _ = V.score(mkt, te, rules, modes=("rivals",))
    t = fld["by_tier"]
    return mu, dict(share_hc=t["All"]["sitting_fbs_hc"], by_tier={k: t[k]["sitting_fbs_hc"] for k in ("A", "B", "C")},
                    rounds=len(trace), converged=trace[-1]["converged"], last_move=trace[-1]["move"])


def main():
    t0 = time.time()
    real = json.load(open(TARGET_FILE))["real"]["All five cycles"]
    target = real["All"]["sitting_fbs_hc"]["share"]
    cal, years, src = V.scenarios()[V.CUR]
    offers, orounds, osettled = V.offer_search(V.CUR, cal, years, src, log=print)
    print(f"offers under current rules: {offers}{'' if osettled else ' (NOT SETTLED)'}", flush=True)
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        out = dict(pool.map(one, [(mu, offers) for mu in GRID]))
    for mu in GRID:
        o = out[mu]
        print(f"out_mu {mu:.2f}: sitting head coaches {o['share_hc']:.3f}  "
              + "  ".join(f"{k} {v:.2f}" for k, v in o["by_tier"].items()) + f"  rounds {o['rounds']}{'' if o['converged'] else ' NOT SETTLED'}", flush=True)
    xs, ys = np.array(GRID), np.array([out[mu]["share_hc"] for mu in GRID])

    def crossing(y):
        for i in range(len(xs) - 1):
            if (ys[i] - y) * (ys[i + 1] - y) <= 0 and ys[i] != ys[i + 1]:
                return float(xs[i] + (y - ys[i]) * (xs[i + 1] - xs[i]) / (ys[i + 1] - ys[i]))
        return None                                    # outside the grid

    s = real["All"]["sitting_fbs_hc"]
    fit = crossing(target)
    chosen = None if fit is None else round(fit, 1)
    default = V.MarketParams().out_mu
    res = dict(target=dict(share=target, lo=s["lo"], hi=s["hi"], k=s["k"], n=s["n"],
                           source="real_hires/compare.json, All five cycles, All, sitting_fbs_hc"),
               grid={str(mu): out[mu] for mu in GRID}, crossing=fit, rounded=chosen, default=default,
               crossing_at_interval={"lo (more outside hires)": crossing(s["hi"]), "hi (fewer)": crossing(s["lo"])},
               default_matches=(chosen is not None and abs(chosen - default) < 1e-9), n_seasons=N_CAL,
               offers=offers, offers_settled=osettled,
               runtime_s=time.time() - t0)
    with open(os.path.join(HERE, "calibration.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(f"target {target:.3f} (95% {s['lo']:.3f}-{s['hi']:.3f}); crossing at out_mu = {fit}; "
          f"interval ends at {res['crossing_at_interval']}; rounded {chosen}; default {default} "
          f"({'matches' if res['default_matches'] else 'DOES NOT MATCH: update MarketParams.out_mu'})")


if __name__ == "__main__":
    main()
