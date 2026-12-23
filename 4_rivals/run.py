"""Piece 4, rivals: main runs, every scenario with and without rivals. Writes 4_rivals/results.json;
4_rivals/figures.py draws the figures.

    python3 4_rivals/run.py          # about 1.5 hours with JOBS=3; each worker needs under 2 GB

Reads 3_calendar/results.json and 3_calendar/versions.json for piece 3's offers, which each school type
picked with no rivals. In each scenario the offers are first picked again against rivals
(rivals_model.offer_search, on 3,000 training and 3,000 test seasons of their own, as piece 3 picked its
offers on 3,000 tuning seasons); the school with no rivals keeps piece 3's offer.

Then, with those offers, every school type's waiting rule is learned against the field on training seasons
(rivals_model.Market.equilibrium), then the field and the reported school of each type are scored on test
seasons. The reported school is also scored with no rivals ("alone"), and alone without outside candidates
("alone, no outside candidates": piece 3's school, on these seasons). Training and test seasons are the same
in every scenario, so every difference in results.json is measured season by season, with a 95% margin.
"""
import json
import os
import resource
import sys
import time
from dataclasses import asdict
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Must come before numpy is imported; a value already set in
# the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402

C, M, R, base = V.C, V.M, V.R, V.base
N = int(os.environ.get("N_SEASONS", 10_000))     # training seasons and test seasons, each
N_OFFER = int(os.environ.get("N_OFFER", 3_000))  # the same, for picking offers

CUR, BAN, CAL, BCAL, ACT = V.CUR, V.BAN, V.CAL, V.BCAL, V.ACT
HOUSE_TODAY, SENATE, HOUSE_POST, MODES = V.HOUSE_TODAY, V.SENATE, V.HOUSE_POST, V.MODES


def one(args):
    sname, (cal, years, src) = args
    t0 = time.time()
    lines = []
    offers, orounds, osettled = V.offer_search(sname, cal, years, src, n=N_OFFER, log=lines.append)
    mkt, te, rules, trace = V.build(sname, cal, years, src, n=N, log=lines.append, offers=offers)
    field, summ, seas = V.score(mkt, te, rules)
    info = dict(offers={k: dict(mult=mkt.school[k].h.mult, dollars=mkt.school[k].offer) for k in mkt.names},
                piece3_offers={k: dict(mult=mkt.alone_school[k].h.mult, dollars=mkt.alone_school[k].offer)
                               for k in mkt.names},
                offer_search=dict(rounds=orounds, settled=osettled, stop=orounds[-1]["stop"]),
                order=mkt.slots, rounds=len(trace), converged=trace[-1]["converged"], last_move=trace[-1]["move"], trace=trace, log=lines, runtime_s=time.time() - t0,
                maxrss_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30)
    return sname, info, field, summ, seas


def contrasts(seas, names):
    pair = lambda a, b: C.paired(a, b)                                   # noqa: E731
    coach = lambda x: x["net"] + x["money"]                              # noqa: E731
    timing = lambda x: x["net"] - x["theta"] + x["money"]                # noqa: E731
    res = {}
    res["vs_current"] = {mode: {s: {h: dict(net=pair(seas[CUR][mode][h]["net"], seas[s][mode][h]["net"]),
                                            coach=pair(coach(seas[CUR][mode][h]), coach(seas[s][mode][h])),
                                            theta=pair(seas[CUR][mode][h]["theta"], seas[s][mode][h]["theta"]))
                                    for h in names} for s in seas if s != CUR} for mode in MODES}
    res["rival_effect"] = {s: {h: {k: pair(f(seas[s]["alone"][h]), f(seas[s]["rivals"][h]))
                                   for k, f in (("net", lambda x: x["net"]), ("coach", coach),
                                                ("theta", lambda x: x["theta"]), ("dec1", lambda x: x["dec1"]),
                                                ("playing", lambda x: x["playing"]), ("hc", lambda x: x["hc"]))}
                               for h in names} for s in seas}
    res["outside_effect"] = {s: {h: pair(seas[s]["alone, no outside candidates"][h]["net"], seas[s]["alone"][h]["net"])
                                 for h in names} for s in seas}
    # the ban's cost on each calendar, with and without rivals, and how much rivals change it
    res["ban_effect"] = {}
    for lab, (a, b) in (("Today's calendar", (CUR, BAN)), ("Calendar sections", (CAL, BCAL))):
        e = {}
        for h in names:
            d = {mode: {k: pair(f(seas[a][mode][h]), f(seas[b][mode][h])) for k, f in (("net", lambda x: x["net"]), ("coach", coach))}
                 for mode in MODES}
            d["rivals minus alone"] = pair(seas[b]["alone"][h]["net"] - seas[a]["alone"][h]["net"],
                                           seas[b]["rivals"][h]["net"] - seas[a]["rivals"][h]["net"])
            e[h] = d
        res["ban_effect"][lab] = e
    # what the calendar sections are worth, with and without rivals
    res["calendar_effect"] = {h: {mode: pair(seas[CUR][mode][h]["net"], seas[CAL][mode][h]["net"]) for mode in MODES}
                              for h in names}
    res["split"] = {mode: {s: {h: dict(talent=pair(seas[CUR][mode][h]["theta"], seas[s][mode][h]["theta"]),
                                       timing=pair(timing(seas[CUR][mode][h]), timing(seas[s][mode][h])),
                                       money=pair(-seas[CUR][mode][h]["money"], -seas[s][mode][h]["money"]),
                                       coach=pair(coach(seas[CUR][mode][h]), coach(seas[s][mode][h])))
                               for h in names} for s in seas if s != CUR} for mode in MODES}
    return res


def main():
    t0 = time.time()
    sc = V.scenarios()
    jobs = list(sc.items())
    mk = V.MarketParams()
    res = dict(scenarios={k: dict(asdict(cal), buyout_limit_years=years, offers_from=f"3_calendar/{src}.json")
                          for k, (cal, years, src) in sc.items()},
               names=dict(current=CUR, ban=BAN, calendar=CAL, ban_calendar=BCAL, act_today=ACT,
                          house_today=HOUSE_TODAY, senate=SENATE, house_post=HOUSE_POST),
               market=asdict(mk), cal_params=asdict(C.CalParams()), hirers=V.HIRERS, modes=MODES, n_seasons=N,
               info={}, field={}, out={})
    seas = {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for sname, info, field, summ, s in pool.imap_unordered(one, jobs):
            res["info"][sname], res["field"][sname], res["out"][sname] = info, field, summ
            seas[sname] = s
            print(f"{time.time()-t0:5.0f}s  {sname[:70]:70s} rounds {info['rounds']} "
                  f"({'settled' if info['converged'] else 'NOT SETTLED'}, last move {info['last_move']:.3f})  "
                  f"{info['maxrss_gb']:.1f} GB", flush=True)
            for line in info["log"]:
                print("   ", line, flush=True)
            for k in V.HIRERS:
                a, r = summ["alone"][k], summ["rivals"][k]
                print(f"      {k[:6]:6s} alone net {a['net']:.3f} day {a['mean_day']:4.1f} | rivals net {r['net']:.3f} "
                      f"day {r['mean_day']:4.1f} Dec 1 {r['share_bucket']['Dec 1']:.2f} hc {r['share_hc']:.2f} "
                      f"playing {r['still_playing']:.2f}", flush=True)
    order = list(sc)
    for key in ("info", "field", "out"):
        res[key] = {s: res[key][s] for s in order}
    res.update(contrasts({s: seas[s] for s in order}, list(V.HIRERS)))
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("done", f"{res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
