"""Piece 5, firing: does the Act's firing cap open jobs earlier? Writes 5_firing/steps.json.

run.py leaves out contracts whose buyout falls on a set date. Such a drop pays a school to wait; the cap, which
holds the buyout at one year of pay before the date and after it, would end that. Here each contract at an
$80M+ school draws one of the real drops in ../real_hires/firing_terms.csv (0 for none). Two pools:

- "2026 season": one entry per contract with known terms, its drop at the end of the 2026 season.
- "Any season": one entry for each season's end each contract covers, except its last, when nothing is owed any
  more. This is a typical year, since few contracts drop in any one season.

The model's last firing date is Nov 29, so a drop counts as "at the season's end". The real ones come between
Dec 2 and Feb 1. Taking them all overstates the pull, since waiting until January also costs the hiring season.
Rises are left out: they give no reason to wait.

Each pool is fitted again (calibrate.py), so schools still fire at the real rate under current rules.

    python3 5_firing/steps.py          # 25 to 40 minutes with JOBS=3
"""
import csv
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
import run as RUN  # noqa: E402

TERMS = os.path.join(HERE, "..", "real_hires", "firing_terms.csv")
SCENARIOS = (F.CUR, F.CAP, F.BAN, F.BAN_CAP)
PAIRS = {"Firing cap, current rules": (F.CUR, F.CAP), "Firing cap, with the ban": (F.BAN, F.BAN_CAP),
         "Ban, current buyouts": (F.CUR, F.BAN), "Ban and firing cap together": (F.CUR, F.BAN_CAP)}
N, N_TEST = int(os.environ.get("N_SEASONS", 4_000)), int(os.environ.get("N_TEST", 10_000))


def terms():
    """The contracts counted, one per school (the coach of the 2026 season), with terms known."""
    with open(TERMS) as f:
        return [r for r in csv.DictReader(f) if r["counted"] == "yes" and r["step"] != "unknown"]


def by_season(r):
    """{season: share the buyout falls by at its end} for one contract. A date before June closes the season before."""
    out = {}
    for x in filter(None, r["drops"].split(";")):
        date, pct = x.split(":")
        out[int(date[:4]) - (int(date[5:7]) < 6)] = float(pct) / 100
    return out


def variants():
    now, every = [], []
    for r in terms():
        d, seasons = by_season(r), range(int(r["first_season"]), int(r["last_season"]))
        assert set(d) <= set(seasons), (r["school"], d, seasons)
        now.append(d.get(2026, 0.0))
        every += [d.get(y, 0.0) for y in seasons]
    return {"2026 season": tuple(sorted(now)), "Any season": tuple(sorted(every))}


def fit(args):
    name, x = args
    t0 = time.time()
    base, cal = RUN.fitted()
    mkt, sea, rule, field, trace = K.calibrate(replace(base, fire_steps=x), log=lambda s: None, start=base)
    fits = {g: dict(real=(K.REAL[g] / K.REAL[g].sum()).tolist(), model=mkt.fit["shares"][g],
                    misfit=K.misfit(K.REAL[g], mkt.fit["shares"][g])) for g in K.GROUPS}
    return name, mkt.fp, dict(worth=rule.worth.tolist(), hire_ratio=rule.hire_ratio.tolist()), dict(
        keep_extra=mkt.fp.keep_extra, lead=mkt.fp.lead, sd_learn=mkt.fp.sd_learn, fit=fits, settled=trace[-1]["settled"],
        rounds=len(trace), runtime_s=time.time() - t0)


def one(args):
    name, sname, fp, start = args
    res, info, arrays, _ = RUN.solve(sname, fp, start, N, N_TEST)
    return name, sname, res, {k: info[k] for k in ("rounds", "settled", "move", "worth_gap")}, arrays


def main():
    t0 = time.time()
    v = variants()
    out = {k: dict(drops=x, n=len(x), with_drop=sum(d > 0 for d in x), mean_drop=float(np.mean([d for d in x if d > 0])))
           for k, x in v.items()}
    arrays = {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        fits = {}
        for name, fp, start, info in pool.imap_unordered(fit, v.items()):
            fits[name] = (fp, start)
            out[name].update(calibration=info, out={}, info={})
            print(f"{time.time() - t0:5.0f}s fitted {name}: {out[name]['with_drop']} of {out[name]['n']} drop, settled {info['settled']}, "
                  f"misfit {info['fit']['power']['misfit']:.1f} / {info['fit']['rest']['misfit']:.1f}", flush=True)
        for name, sname, res, info, a in pool.imap_unordered(one, [(k, s, *fits[k]) for k in v for s in SCENARIOS]):
            out[name]["out"][sname], out[name]["info"][sname], arrays[name, sname] = res, info, a
            x = res["firing"]["$80M+ schools"]
            print(f"{time.time() - t0:5.0f}s {name:46s} {sname[:40]:40s} settled {info['settled']}  $80M+ fired {x['per_year']:.2f} "
                  f"mean day {x['mean_day']:.1f}", flush=True)
    for name in v:
        out[name]["change"] = {lab: F.compare(arrays[name, a], arrays[name, b]) for lab, (a, b) in PAIRS.items()}
        c = out[name]["change"]["Firing cap, current rules"]["$80M+ schools"]
        print(name, "| firing cap at $80M+ schools:", {k: [round(z, 2) for z in x] if isinstance(x, (list, tuple)) else x
                                                       for k, x in c.items()})
    with open(os.path.join(HERE, "steps.json"), "w") as f:
        json.dump(dict(variants=out, scenarios=SCENARIOS, n_train=N, n_test=N_TEST, runtime_s=time.time() - t0), f, indent=1)
    print("done", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
