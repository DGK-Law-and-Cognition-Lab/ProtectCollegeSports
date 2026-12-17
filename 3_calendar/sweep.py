"""Piece 3, calendar: robustness sweep. Each made-up setting is moved to a low and a high value, everything
else at default, for the key scenarios and three hiring schools; at every setting each school re-picks its
offer (calendar_model.best_offer). Each finding in findings.py is then judged season by season.
Writes 3_calendar/sweep.json; 3_calendar/figures.py draws the map (C6).

    python3 3_calendar/sweep.py     # about 45-75 minutes on 8 cores (JOBS=8)
"""
import json
import os
import sys
import time

from dataclasses import replace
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
from findings import FINDINGS, judge  # noqa: E402

M, R, base = C.M, C.R, C.base
N = 5_000         # main seasons per setting, scenario and school
N_TUNE = 2_000    # tuning seasons for picking the offer

KEY = ["Current rules", "Sec. 110 ban", "Jan 8 end", "Sec. 110 + Jan 8 end",
       "Portal after final", "Sec. 110 + portal after final"]
HIRERS = {k: v for k, v in M.HIRERS.items() if not k.startswith("Rich")}

# (object, field): (label, values tried, default). The default is run once and shared by every setting.
SWEEP = {
    ("cp", "named_helps"): ("Help from a named coach who can't work yet (default 0)", [0.0, 0.5, 1.0]),
    ("cp", "esp_loss"): ("Recruiting class value at stake Dec 2-4 (default 0.06)", [0.0, 0.06, 0.15]),
    ("p", "p_early"): ("Share of playoff coaches willing to commit mid-playoff (default 0.25)", [0.05, 0.25, 0.75]),
    ("p", "early_cost"): ("Cost of a coach leaving mid-playoff, current rules (default 0.15)", [0.0, 0.15, 0.35]),
    ("rp", "market_tau"): ("Days for the portal market to clear by 63% (default 7)", [2.0, 7.0, 20.0]),
    ("rp", "loss_blind"): ("Loss if no coach for the whole window (default 0.3)", [0.0, 0.3, 0.6]),
    ("rp", "roster_scale"): ("All roster effects, times (default 1)", [0.25, 1.0, 2.0]),
    ("cal", "hirer_last"): ("Hiring school's own last game (default: season over)", [C.d("2026-12-22"), -1, C.d("2027-01-02")]),
}


def run_one(args):
    (obj, field), val, sname, hname = args
    p, rp, cp = base.Params(), R.RosterParams(), C.CalParams()
    cal = C.scenarios()[sname]
    if obj == "p":
        p = replace(p, **{field: val})
    elif obj == "rp":
        rp = replace(rp, **{field: val})
    elif obj == "cp":
        cp = replace(cp, **{field: val})
    else:
        cal = replace(cal, **{field: val})
    s = C.run_case(cal, hname, M.HIRERS[hname], N, N_TUNE, cp=cp, rp=rp, p=p,
                   seed_key=f"sweep|{hname}")  # same random draws across scenarios and settings
    keep = {k: s["optimal"][k] for k in ("net", "theta", "below_record", "share_playoff_coach",
                                          "share_mid_playoff", "mean_day", "mean_start", "share_found")}
    keep["value_of_waiting"] = s["value_of_waiting"]
    keep["offer"] = s["offer"]["mult"]
    keep["_seasons"] = s["_seasons"]
    return f"{obj}.{field}", val, sname, hname, keep


def default_of(obj, field):
    return getattr({"p": base.Params(), "rp": R.RosterParams(), "cp": C.CalParams(), "cal": C.REAL}[obj], field)


def main():
    t0 = time.time()
    first = next(iter(SWEEP))
    jobs = []
    for key, (_, vals) in SWEEP.items():
        for v in vals:
            if v == default_of(*key) and key != first:
                continue   # the all-default run is done once (under the first setting) and shared below
            for sname in KEY:
                for hname in HIRERS:
                    jobs.append((key, v, sname, hname))
    out = {}
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        for i, (k, v, sname, hname, keep) in enumerate(pool.imap_unordered(run_one, jobs, chunksize=2)):
            out.setdefault(k, {}).setdefault(str(v), {}).setdefault(sname, {})[hname] = keep
            if i % 20 == 0:
                print(f"{time.time()-t0:5.0f}s {i}/{len(jobs)}", flush=True)
    d0 = out[f"{first[0]}.{first[1]}"][str(default_of(*first))]
    for key in SWEEP:
        if key != first:
            out[f"{key[0]}.{key[1]}"][str(default_of(*key))] = d0
    verdicts, done = {}, {}
    for k, by_val in out.items():
        verdicts[k] = {}
        for v, o in by_val.items():
            if id(o) not in done:
                get = lambda s, h, what: o[s][h]["_seasons"][what]
                done[id(o)] = {code: dict(zip(("verdict", "stats"), judge(fn(get)))) for code, _, fn in FINDINGS}
            verdicts[k][v] = done[id(o)]
    for o in {id(o): o for by in out.values() for o in by.values()}.values():
        for s in o.values():
            for h in s.values():
                h.pop("_seasons")
    res = dict(sweep={f"{o}.{f}": dict(label=lab, values=[str(x) for x in vals], default=str(default_of(o, f)))
                      for (o, f), (lab, vals) in SWEEP.items()},
               out=out, verdicts=verdicts, settings_tested=len(done), n=N, n_tune=N_TUNE, runtime_s=time.time() - t0)
    with open(os.path.join(HERE, "sweep.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
