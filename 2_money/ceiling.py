"""Piece 2, money: the salary-ceiling check. Writes 2_money/ceiling.json; 2_money/figures.py draws M9.

The $13M salary ceiling (offer_cap: no school offers a head coach more than the top salary paid today) is
our assumption about the coaching market. It is not in either version of the Act. This script moves it
across five values ($10M, $13M, $16M, $20M, none) and at each one repeats finding 6: the rich and top
hiring schools each re-pick their offer under current rules and under the Act's money rules (Sec. 114),
then run their search on the same seasons under both, so the Act's effect has a small, known error.

Poor and middle schools are left out: their chosen offers ($2.9M and $4.4M) sit far below every ceiling.

It uses the same seeds as run.py, so the $13M row repeats finding 6 exactly; that is the check that this
script measures the same thing. The share of top-record coaches gettable is drawn on its own seasons, so
it matches finding 6 only to about 1 point.

    python3 2_money/ceiling.py      # about 10-15 minutes with JOBS=6
"""
import json
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Must come before numpy is imported; a value already set in
# the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import money_model as M  # noqa: E402

base, R = M.base, M.R
SEED = 20261214                                   # run.py's seed
CEILINGS = [10.0, 13.0, 16.0, 20.0, np.inf]       # $M a year; inf = no ceiling
HIRERS = {h: b for h, b in M.HIRERS.items() if b >= 0.8}    # rich and top
RULES = ("Current rules", "Act as written (Sec. 114)")


def label(c):
    return "none" if not np.isfinite(c) else f"{c:g}"


def run_one(args):
    c, rule, hname = args
    b = HIRERS[hname]
    p, rp = base.Params(), R.RosterParams()
    mp = replace(M.MoneyParams(), offer_cap=c)
    if rule != RULES[0]:
        mp = M.pcsa(mp)
    # offer picked on the tuning seasons, then the search run on the main seasons: both as in run.py
    mult, table = M.best_offer(p, rp, mp, b, [SEED, 7, int(100 * b)], name=hname)
    h = M.Hirer(b, mult, hname)
    # blind=False skips the money-blind comparison; it draws no random numbers, so "optimal" is unchanged
    o = M.run_timing(p, rp, mp, h, np.random.default_rng([SEED, int(100 * b)]), 12_000, blind=False)["optimal"]
    g = M.availability_by_gap(p, rp, mp, h, np.random.default_rng([SEED, 9, int(100 * b)]))
    return (label(c), rule, hname), dict(
        mult=mult, offer=h.offer(mp), going_salary=float(M.salary(mp, b)),
        offers_tried={str(k): v["offer"] for k, v in table.items()},
        theta=o["theta"], net=o["net"], found=float(o["found"].mean()), share_get=g["share_get"])


def main():
    t0 = time.time()
    jobs = [(c, r, h) for c in CEILINGS for h in HIRERS for r in RULES]
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        raw = dict(pool.imap_unordered(run_one, jobs))
    out = dict(ceilings=[label(c) for c in CEILINGS], hirers=list(HIRERS), rules=list(RULES), results={})
    for c in CEILINGS:
        out["results"][label(c)] = {}
        for h in HIRERS:
            cur, act = raw[label(c), RULES[0], h], raw[label(c), RULES[1], h]
            row = {}
            for rule, r in zip(RULES, (cur, act)):
                row[rule] = dict(mult=r["mult"], offer=r["offer"], going_salary=r["going_salary"],
                                 offers_tried=r["offers_tried"], theta=float(np.mean(r["theta"])),
                                 net=float(np.mean(r["net"])), found=r["found"], share_get=r["share_get"])
            # the Act's effect, season by season on the same seasons: mean and 95% margin
            for k in ("theta", "net"):
                d = act[k] - cur[k]
                row[f"act_{k}"] = dict(mean=float(d.mean()), margin=float(1.96 * d.std() / np.sqrt(len(d))))
            out["results"][label(c)][h] = row
    out["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "ceiling.json"), "w") as f:
        json.dump(out, f, indent=1)
    print("done", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
