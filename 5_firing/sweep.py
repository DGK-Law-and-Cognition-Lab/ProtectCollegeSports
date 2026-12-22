"""Piece 5, firing: robustness sweep. Writes 5_firing/sweep.json; 5_firing/figures.py draws F5 and F6.

    python3 5_firing/sweep.py        # about 25 minutes with JOBS=3

Moves each made-up setting of the firing piece, one at a time, and reruns four rule sets (current rules, the
firing cap, the ban, both) on 1,500 training and 2,500 test seasons. At every setting `keep_extra` is fitted
again under current rules, so each type still fires at its real rate before the rules change; `lead` and
`sd_learn` stay at their fitted values unless they are the setting being moved. Offers stay at piece 4's.
Settings that change only the capped runs, or only what hirers can see, keep the main fit.

For each setting it records whether each finding in findings.py holds.
"""
import json
import os
import sys
import time
from dataclasses import asdict, replace
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calibrate as K  # noqa: E402
import findings as FD  # noqa: E402
import firing_model as F  # noqa: E402
import run as RUN  # noqa: E402

V, C = F.V, F.C
N, N_TEST = int(os.environ.get("N_SWEEP", 1_500)), int(os.environ.get("N_SWEEP_TEST", 2_500))
RULES = (F.CUR, F.CAP, F.BAN, F.BAN_CAP)
# name -> (FireParams changes, changes to base.Params or MoneyParams, whether keep_extra is fitted again)
# Not here, because nothing would change: what fired coaches cost, or whether they can be hired. No school hires one
SETTINGS = {
    "Defaults": ({}, {}, True),
    "Every buyout dollar comes from players": (dict(slack=False), {}, True),
    "Buyout paid over 1 year": (dict(fire_years=1.0), {}, True),
    "Buyout paid over 2 years": (dict(fire_years=2.0), {}, True),
    "Buyout paid over 5 years": (dict(fire_years=5.0), {}, True),
    "Smaller buyouts (fire_mult 3)": (dict(fire_mult=3.0), {}, True),
    "Half paid by his next job (fire_mult 2.25)": (dict(fire_mult=2.25), {}, True),
    "Larger buyouts (fire_mult 6)": (dict(fire_mult=6.0), {}, True),
    "Buyouts all alike (fire_sd 0)": (dict(fire_sd=0.0), {}, True),
    "Buyouts more spread out (fire_sd 0.8)": (dict(fire_sd=0.8), {}, True),
    "Buyout falls 15% at the season's end": (dict(fire_step=0.15), {}, True),
    "Buyout falls 40% at the season's end": (dict(fire_step=0.4), {}, True),
    "No gain from an early start (lead 0)": (dict(lead=(0.0,) * 4), {}, True),
    "Triple the gain from an early start": ("lead3", {}, True),
    "Schools know their coach early (sd_learn half)": ("learn/2", {}, True),
    "Schools learn late (sd_learn double)": ("learn*2", {}, True),
    "Search takes a week everywhere": (dict(search_days=(7, 7, 7, 7)), {}, True),
    "Search takes no time": (dict(search_days=(0, 0, 0, 0)), {}, True),
    "Fewer schools over $80M (limit_b 0.6)": ({}, dict(limit_b=0.6), False),
    "More schools over $80M (limit_b 0.4)": ({}, dict(limit_b=0.4), False),
    "Half as many coaches gettable for other reasons": ({}, dict(p_exogenous=0.05), True),
    "Hirers cannot tell who was fired": (dict(fired_seen=False), {}, True),
    "Cap reaches 30% of contracts": (dict(new_share=0.3), {}, False),
    "Cap reaches 60% of contracts": (dict(new_share=0.6), {}, False),
}


def settings(name):
    fp, cal = RUN.fitted()
    ch, mch, refit = SETTINGS[name]
    if ch == "lead3":
        ch = dict(lead=tuple(3 * x for x in fp.lead))
    elif ch == "learn/2":
        ch = dict(sd_learn=fp.sd_learn / 2)
    elif ch == "learn*2":
        ch = dict(sd_learn=fp.sd_learn * 2)
    return replace(fp, **ch), mch, refit, cal


def keep_only(mkt, sea, worth, ratio):
    """Refit keep_extra alone: each type back at its real firing rate."""
    keep, _, _ = K.fire_dates(mkt, sea, mkt.fp, worth, ratio, n=len(sea.types))
    return replace(mkt.fp, keep_extra=keep)


def one(name):
    t0 = time.time()
    fp, mch, refit, cal = settings(name)
    arrays, worth, out = {}, {}, {}
    start = None
    for sname in RULES:
        p4, limit = F.scenarios()[sname]
        mkt = K.market(p4, replace(fp, fire_limit=limit))
        if mch:
            in_p = {k: v for k, v in mch.items() if hasattr(mkt.p, k)}
            in_mp = {k: v for k, v in mch.items() if k not in in_p}
            mkt = F.Market(replace(mkt.p, **in_p), mkt.rp, replace(mkt.mp, **in_mp), mkt.cp, mkt.cal, mkt.mk, mkt.fp, K.offers(p4))
        sea = mkt.seasons(N, V._rng("fire|sweep"), V._rng("fire|sweep|out"), V._rng("fire|sweep|fire"))
        r0 = F.Rule(mkt.p, mkt.fp, cal["worth"], cal["hire_ratio"])
        first = sname == F.CUR
        rule, field, best, trace = mkt.settle(sea, start=(r0, start or {}), log=None, refit=keep_only if first and refit else None)
        if first:                                              # the other rule sets keep this fit
            fp, start = replace(mkt.fp, fire_limit=fp.fire_limit), field
        te = mkt.seasons(N_TEST, *(V._rng(f"fire|sweep|test{x}") for x in ("", "|out", "|fire")))
        mkt.fire(te, rule)
        run = mkt.run(te, field, who={k: v for k, v in mkt.probes().items() if k[1] == 0})
        pop = C.population_fit(mkt.p, mkt.rp, mkt.mp, mkt.cal, V._rng("fire|population"))
        s, arrays[sname] = F.report(mkt, te, run, pop)
        worth[sname] = F.score(mkt, te, run, best)
        out[sname] = dict(firing=s["firing"], openings=s["openings"], hires=s["hires"], pool=s["pool"],
                          rounds=len(trace), settled=trace[-1]["settled"])
    change = {lab: F.compare(arrays[a], arrays[b]) for lab, (a, b) in FD.PAIRS.items()}
    return name, dict(settings=asdict(fp), money=mch, out=out, change=change,
                      findings=FD.check(arrays, worth), runtime_s=time.time() - t0)


def main():
    t0 = time.time()
    got = {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for name, r in pool.imap_unordered(one, list(SETTINGS)):
            got[name] = r
            print(f"{time.time()-t0:5.0f}s  {name[:48]:48s} "
                  f"{' '.join(v['verdict'][0].upper() for v in r['findings'].values())}  settled "
                  f"{sum(o['settled'] for o in r['out'].values())}/4  fired at $80M+ "
                  f"{r['out'][F.CUR]['firing']['$80M+ schools']['per_year']:.2f} -> "
                  f"{r['out'][F.CAP]['firing']['$80M+ schools']['per_year']:.2f}", flush=True)
    res = dict(settings=list(SETTINGS), findings=FD.TEXT, n_train=N, n_test=N_TEST, out={k: got[k] for k in SETTINGS},
               counts={f: {v: sum(got[k]["findings"][f]["verdict"] == v for k in SETTINGS) for v in ("holds", "fails", "unclear")}
                       for f in FD.TEXT}, runtime_s=time.time() - t0)
    res = json.loads(json.dumps(res, default=lambda x: x.tolist() if isinstance(x, np.ndarray) else float(x)))
    with open(os.path.join(HERE, "sweep.json"), "w") as f:
        json.dump(res, f, indent=1)
    for f, c in res["counts"].items():
        print(f"{f}: {c}   {FD.TEXT[f]}")
    print("done", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
