"""Piece 5, firing: main runs. Writes 5_firing/results.json; 5_firing/figures.py draws the figures.

    python3 5_firing/run.py          # about 25 minutes with JOBS=3

Each rule set runs twice, under two answers to one question the data do not settle: what a buyout costs the
school that pays it.
- "spare money first": as for coach pay in piece 2, boosters and money the school has no room to spend on
  players go first. The main case.
- "all from players": every buyout dollar comes out of player money. The harsher case: buyouts hold schools back
  more, so a cap frees them more.
Each case has its own calibration (calibration.json), so both fire at the real rate under current rules.

In each run the firing rule, the market and the waiting rules settle on training seasons
(firing_model.Market.settle), then are scored on test seasons. All runs share the same seasons and draws, so
every difference is measured season by season, with a 95% margin.

Reads calibration.json, ../4_rivals/results.json (offers) and ../real_hires/.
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
import calibrate as K  # noqa: E402
import firing_model as F  # noqa: E402

V, C, M, base = F.V, F.C, F.M, F.base
N, N_TEST = int(os.environ.get("N_SEASONS", 4_000)), int(os.environ.get("N_TEST", 10_000))
CHUNK = 2_500                                   # test seasons are run in chunks to save memory
ROUNDS = 16                                     # at least this many (Market.settle)
CASES = {"spare money first": True, "all from players": False}


def fitted(case="spare money first"):
    """FireParams and the starting rule from calibration.json."""
    cal = json.load(open(os.path.join(HERE, "calibration.json")))[case]
    s = {k: tuple(v) if isinstance(v, list) else v for k, v in cal["settings"].items()}
    return F.FireParams(**s), cal


def solve(sname, fp, cal, n=N, n_test=N_TEST, log=None):
    """One rule set: settle on training seasons, score on test seasons."""
    p4, limit = F.scenarios()[sname]
    mkt = K.market(p4, replace(fp, fire_limit=limit))
    sea = mkt.seasons(n, V._rng("fire|train"), V._rng("fire|train|out"), V._rng("fire|train|fire"))
    start = F.Rule(mkt.p, mkt.fp, cal["worth"], cal["hire_ratio"])
    rule, field, best, trace = mkt.settle(sea, start=(start, {}), log=log, min_iter=ROUNDS)
    del sea
    pop = C.population_fit(mkt.p, mkt.rp, mkt.mp, mkt.cal, V._rng("fire|population"))
    summ, arrays, focal = [], [], []
    for j in range(max(1, n_test // CHUNK)):
        te = mkt.seasons(min(CHUNK, n_test), *(V._rng(f"fire|test|{j}{x}") for x in ("", "|out", "|fire")))
        mkt.fire(te, rule)
        out = mkt.run(te, field, who={k: v for k, v in mkt.probes().items() if k[1] == 0})
        s, x = F.report(mkt, te, out, pop)
        summ.append(s); arrays.append(x); focal.append(F.score(mkt, te, out, best))
    avg = lambda v: ({k: avg([u[k] for u in v]) for k in v[0]} if isinstance(v[0], dict) else         # noqa: E731
                     [avg(list(u)) for u in zip(*v)] if isinstance(v[0], list) else
                     None if any(u is None for u in v) else float(np.mean(v)))
    cat = lambda v: {k: np.concatenate([u[k] for u in v]) for k in v[0]}                             # noqa: E731
    res = avg(summ)
    foc = {k: cat([f[k] for f in focal]) for k in F.NAMES}
    res["worth"] = {k: dict(net=float(f["net"].mean()), opening=float(f["opening"].mean()), theta=float(f["theta"].mean()), day=float(f["day"].mean()),
                            coach=float((f["net"] + f["money"]).mean())) for k, f in foc.items()}
    info = dict(rounds=len(trace), settled=trace[-1]["settled"], move=trace[-1]["move"], worth_gap=trace[-1]["worth_gap"],
                worth=rule.worth.tolist(), cuts=rule.cuts[:, 0].tolist(), hire_ratio=rule.hire_ratio.tolist(),
                offers={k: mkt.school[k].offer for k in F.NAMES}, trace=trace)
    return res, info, cat(arrays), foc


def one(args):
    case, sname = args
    t0 = time.time()
    lines = []
    fp, cal = fitted(case)
    res, info, arrays, foc = solve(sname, fp, cal, log=lines.append)
    info.update(runtime_s=time.time() - t0, log=lines)
    return case, sname, res, info, arrays, foc


# what each comparison holds fixed: from -> to
PAIRS = {"Firing cap, current rules": (F.CUR, F.CAP), "No firing buyouts, current rules": (F.CUR, F.NONE),
         "Firing cap, with the ban": (F.BAN, F.BAN_CAP), "No firing buyouts, with the ban": (F.BAN, F.BAN_NONE),
         "Ban, current buyouts": (F.CUR, F.BAN), "Ban, with the firing cap": (F.CAP, F.BAN_CAP),
         "Ban and firing cap together": (F.CUR, F.BAN_CAP),
         "Firing cap, in the final Act": (F.ACT0, F.ACT), "Firing cap, in the final Act with Secs. 206 and 117": (F.FULL0, F.FULL),
         "Final Act, today's calendar": (F.CUR, F.ACT), "Final Act, with Secs. 206 and 117": (F.CUR, F.FULL)}


def main():
    t0 = time.time()
    jobs = [(case, s) for case in CASES for s in F.scenarios()]
    res = dict(cases=list(CASES), scenarios={k: dict(rules=a, firing_cap_years=None if np.isinf(b) else b)
                                             for k, (a, b) in F.scenarios().items()},
               names=F.NAMES, dates=[C.label(d) for d in F.DATES], date_days=F.DATES.tolist(), n_train=N, n_test=N_TEST,
               out={c: {} for c in CASES}, info={c: {} for c in CASES}, change={}, worth_change={}, real={})
    arrays, foc = {}, {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for case, sname, r, info, a, f in pool.imap_unordered(one, jobs):
            res["out"][case][sname], res["info"][case][sname] = r, info
            arrays[case, sname], foc[case, sname] = a, f
            x = r["firing"]
            print(f"{time.time()-t0:5.0f}s  {case:18s} {sname[:58]:58s} rounds {info['rounds']:2d} "
                  f"{'settled' if info['settled'] else 'NOT SETTLED'}  fired {x['All']['per_year']:.2f} ($80M+ "
                  f"{x['$80M+ schools']['per_year']:.2f}) mean day {x['All']['mean_day']:.1f}  openings "
                  f"{r['openings']['All']['per_year']:.2f}  barred {r['hires']['All']['barred']:.3f}  owed ${x['All']['owed_per_year']:.0f}M",
                  flush=True)
    for case in CASES:
        for key in ("out", "info"):
            res[key][case] = {s: res[key][case][s] for s in F.scenarios()}
        res["change"][case] = {lab: F.compare(arrays[case, a], arrays[case, b]) for lab, (a, b) in PAIRS.items()}
        coach = lambda f: f["net"] + f["money"]                                               # noqa: E731
        w = {lab: {k: dict(net=C.paired(foc[case, a][k]["net"], foc[case, b][k]["net"]),
                           opening=C.paired(foc[case, a][k]["opening"], foc[case, b][k]["opening"]),
                           coach=C.paired(coach(foc[case, a][k]), coach(foc[case, b][k]))) for k in F.NAMES}
             for lab, (a, b) in PAIRS.items()}
        w["Ban's cost: change from the firing cap"] = {
            k: dict(net=C.paired(foc[case, F.BAN][k]["net"] - foc[case, F.CUR][k]["net"],
                                 foc[case, F.BAN_CAP][k]["net"] - foc[case, F.CAP][k]["net"])) for k in F.NAMES}
        res["worth_change"][case] = w
    # the real firings the fit used, and the 2026 season so far, which it did not
    for lab, (a, b) in (("2021-22 to 2025-26", ("2021-22", "2025-26")), ("2026 season so far", ("2026-27", "2026-27"))):
        res["real"][lab] = {g: v.tolist() for g, v in K.real_counts(a, b).items()}
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("done", f"{res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
