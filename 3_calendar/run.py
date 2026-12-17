"""Piece 3, calendar: main runs, every scenario x every hiring school. Writes 3_calendar/results.json;
3_calendar/figures.py draws the figures.

    python3 3_calendar/run.py          # about 20-30 minutes on 8 cores (JOBS=8)

In each scenario each school first picks its offer size (calendar_model.best_offer, scored on separate
tuning seasons), then runs its search on the main seasons. The main seasons are the same in every
scenario, so the difference between two scenarios has a small, known error.
"""
import json
import os
import sys
import time
from dataclasses import asdict, replace
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Run directly without it, each worker started about 12
# OpenBLAS threads and the money sweep ran about 3 times slower (Dec 15). Must come before numpy is imported;
# a value already set in the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calendar_model as C  # noqa: E402

M, R, base = C.M, C.R, C.base
N = 10_000        # main seasons per scenario and school
N_TUNE = 3_000    # tuning seasons for picking the offer


def one(args):
    sname, cal, hname, b = args
    return sname, hname, C.run_case(cal, hname, b, N, N_TUNE)


paired = C.paired


# Sec. 110 on top of each calendar
BAN_PAIRS = {"Real calendar": ("Current rules", "Sec. 110 ban"),
             "Playoff ends Jan 8": ("Jan 8 end", "Sec. 110 + Jan 8 end"),
             "Portal after final": ("Portal after final", "Sec. 110 + portal after final"),
             "Both": ("Jan 8 end + portal after final", "Sec. 110 + Jan 8 end + portal after final")}


def main():
    t0 = time.time()
    sc = C.scenarios()
    jobs = [(sn, cal, hn, b) for sn, cal in sc.items() for hn, b in M.HIRERS.items()]
    res = dict(scenarios={k: asdict(v) for k, v in sc.items()},
               grid={k: v.grid().tolist() for k, v in sc.items()},
               cal_params=asdict(C.CalParams()), hirers=M.HIRERS, mults=M.MULTS, n_seasons=N, n_tune=N_TUNE, out={})
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        seasons = {}
        for sname, hname, s in pool.imap_unordered(one, jobs):
            seasons[sname, hname] = s.pop("_seasons")
            res["out"].setdefault(sname, {})[hname] = s
            print(f"{time.time()-t0:5.0f}s  {sname:45s} {hname:28s} offer x{s['offer']['mult']:<4} net {s['optimal']['net']:.3f} "
                  f"theta {s['optimal']['theta']:.3f} playoff {s['optimal']['share_playoff_coach']:.2f}", flush=True)
    res["vs_current"] = {s: {h: {k: paired(seasons["Current rules", h][k], seasons[s, h][k])
                                 for k in ("net", "theta", "playoff")} for h in M.HIRERS}
                         for s in sc if s != "Current rules"}
    res["ban_effect"] = {}
    for lab, (a, b) in BAN_PAIRS.items():
        res["ban_effect"][lab] = {}
        for h in M.HIRERS:
            e = {k: paired(seasons[a, h][k], seasons[b, h][k]) for k in ("net", "theta", "now_net", "playoff")}
            # how much less the ban costs than on the real calendar
            e["net_vs_real"] = paired(seasons["Sec. 110 ban", h]["net"] - seasons["Current rules", h]["net"],
                                      seasons[b, h]["net"] - seasons[a, h]["net"])
            res["ban_effect"][lab][h] = e
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("done", res["runtime_s"])


if __name__ == "__main__":
    main()
