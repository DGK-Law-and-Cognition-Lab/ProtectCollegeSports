"""Piece 3, calendar: the Act's two versions. Writes 3_calendar/versions.json; 3_calendar/figures.py draws C7.

The House passed S. 4668 with changes on Dec 15, 2026, and the Senate accepted them on Dec 19-20: the House version
is the final Act. This script runs the whole Act in each version (the names below are keys in the results files):

- Senate version: the coaching ban (Sec. 110), the season ending by Jan 8 (Sec. 206), the portal opening
  after the final (Sec. 117) and the money rules (Sec. 114). run.py's "Act as written" leaves out Secs. 206
  and 117; this is the full set.
- House version from 2028: the same, plus the limit on what a coach owes when he leaves (new Sec. 114(e)(3)(B)(i);
  money_model.house_buyouts): at schools over $80M in athletics revenue, it must be under one year's salary.
  The limit on what a school owes a coach it fires is in piece 5 (../5_firing/).
- House version before 2028: the ban, the calendar sections and the buyout limit, without the money rules.
  The House delays the Act's ban on paying players above the cap (Sec. 114(a)(1)(A)) to Jan 1, 2028 and
  keeps the settlement's own limit in force (new Sec. 123(d)). The retention fund is an exception to that
  ban, so it cannot be used before 2028 (checked in the House-passed text, Dec 17).
- House version from 2028 on today's calendar: the ban, the money rules and the buyout limit, for the case
  where the conferences do not take up Secs. 206 and 117. Both are conditions, not orders: Sec. 206 on the
  limit that keeps NFL games off fall Saturdays (15 U.S.C. 1293), Sec. 117 on antitrust protection.

It also runs the buyout limit on its own and with the ban alone, to show what the limit does to the ban's
cost, and reruns four of run.py's scenarios so every comparison uses the same seasons. Those four must
match results.json exactly; check_against_run() tests that.

Each scenario's change in value is also split three ways ("split"): the talent of the coach hired, timing
(players and recruits gained or lost by when he starts), and money (his pay, net of the retention fund's
room to pay players). Talent + timing is the coaching side of the hire; the fund's gain is all in money.

The bill limits a buyout to less than one year of BASE salary, and base salary is often only part of a
coach's pay. The model has one salary per coach, so its House runs use one year of that salary (the
generous reading). Each buyout-limit run is repeated with no buyout at all at schools over $80M (the
"bound"): the most any reading of the limit could do.

Same seeds, seasons and offer picking as run.py (calendar_model.run_case).

    python3 3_calendar/versions.py      # about 12 minutes with JOBS=5
"""
import json
import os
import sys
import time
from dataclasses import asdict, replace
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Must come before numpy is imported; a value already set in
# the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calendar_model as C  # noqa: E402

M = C.M
N, N_TUNE = 10_000, 3_000          # as run.py

CUR, BAN, BCAL = "Current rules", "Sec. 110 ban", "Sec. 110 + Jan 8 end + portal after final"
ACT = "Act as written (Sec. 110 + money rules)"          # run.py's: the Senate version on today's calendar
SENATE = "Senate version (ban + Jan 8 end + portal after final + money rules)"
HOUSE_PRE = "House version before 2028 (ban + Jan 8 end + portal after final + buyout limit)"
HOUSE_POST = "House version from 2028 (ban + Jan 8 end + portal after final + money rules + buyout limit)"
HOUSE_TODAY = "House version from 2028, today's calendar (ban + money rules + buyout limit)"
BO = "Buyout limit alone"
BAN_BO = "Sec. 110 ban + buyout limit"
BOUND = ", bound (no buyouts at $80M+ schools)"
LIMITED = (HOUSE_PRE, HOUSE_POST, HOUSE_TODAY, BO, BAN_BO)          # each also run with the bound


def scenarios():
    """name -> (calendar, buyout limit in years of salary at $80M+ schools, or None for no limit)"""
    sc = C.scenarios()
    full = replace(sc[BCAL], money_rules=True)
    S = {CUR: (sc[CUR], None), BAN: (sc[BAN], None), BCAL: (sc[BCAL], None), ACT: (sc[ACT], None),
         SENATE: (full, None), HOUSE_PRE: (sc[BCAL], 1.0), HOUSE_POST: (full, 1.0),
         HOUSE_TODAY: (sc[ACT], 1.0), BO: (sc[CUR], 1.0), BAN_BO: (sc[BAN], 1.0)}
    for k in LIMITED:
        S[k + BOUND] = (S[k][0], 0.0)
    return {k: (replace(cal, name=k), years) for k, (cal, years) in S.items()}


def one(args):
    sname, cal, years, hname, b = args
    mp0 = M.house_buyouts(M.MoneyParams(), years) if years is not None else None
    return sname, hname, C.run_case(cal, hname, b, N, N_TUNE, mp0=mp0)


def check_against_run(out):
    """The four scenarios run.py also runs must give exactly its numbers."""
    path = os.path.join(HERE, "results.json")
    if not os.path.exists(path):
        return "results.json not found; not checked"
    ref = json.load(open(path))["out"]
    worst = max(abs(out[s][h]["optimal"][k] - ref[s][h]["optimal"][k])
                for s in (CUR, BAN, BCAL, ACT) for h in M.HIRERS for k in ("net", "theta"))
    return f"largest difference from results.json: {worst:.2e}"


def main():
    t0 = time.time()
    sc = scenarios()
    jobs = [(sn, cal, years, hn, b) for sn, (cal, years) in sc.items() for hn, b in M.HIRERS.items()]
    res = dict(scenarios={k: dict(asdict(cal), buyout_limit_years=years) for k, (cal, years) in sc.items()},
               names=dict(current=CUR, ban=BAN, ban_calendar=BCAL, act_today=ACT, senate=SENATE,
                          house_pre=HOUSE_PRE, house_post=HOUSE_POST, house_today=HOUSE_TODAY, buyout_alone=BO,
                          ban_buyout=BAN_BO, bound_suffix=BOUND),
               hirers=M.HIRERS, n_seasons=N, n_tune=N_TUNE, out={})
    seasons = {}
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        for sname, hname, s in pool.imap_unordered(one, jobs):
            seasons[sname, hname] = s.pop("_seasons")
            res["out"].setdefault(sname, {})[hname] = s
            print(f"{time.time()-t0:5.0f}s  {sname[:60]:60s} {hname[:6]:6s} offer ${s['offer']['dollars']:.2f}M "
                  f"net {s['optimal']['net']:.3f} theta {s['optimal']['theta']:.3f}", flush=True)
    res["out"] = {s: {h: res["out"][s][h] for h in M.HIRERS} for s in sc}      # fixed order
    pair = lambda a, b, h, k="net": C.paired(seasons[a, h][k], seasons[b, h][k])
    res["vs_current"] = {s: {h: {k: pair(CUR, s, h, k) for k in ("net", "theta", "playoff")} for h in M.HIRERS}
                         for s in sc if s != CUR}
    # what the buyout limit changes, holding the rest fixed: one year of salary, and the bound
    contexts = {"Current rules": (CUR, BO), "Sec. 110 ban": (BAN, BAN_BO),
                "Ban + calendar sections": (BCAL, HOUSE_PRE), "Whole Act": (SENATE, HOUSE_POST),
                "Ban + money rules, today's calendar": (ACT, HOUSE_TODAY)}
    for key, suffix in (("buyout_effect", ""), ("buyout_effect_bound", BOUND)):
        res[key] = {lab: {h: {k: pair(a, b + suffix, h, k) for k in ("net", "theta")} for h in M.HIRERS}
                    for lab, (a, b) in contexts.items()}
    # the ban's cost with and without the buyout limit
    res["ban_cost"] = {h: dict(current_buyouts=pair(CUR, BAN, h), buyout_limit=pair(BO, BAN_BO, h),
                               change=C.paired(seasons[BAN, h]["net"] - seasons[CUR, h]["net"],
                                               seasons[BAN_BO, h]["net"] - seasons[BO, h]["net"]),
                               change_bound=C.paired(seasons[BAN, h]["net"] - seasons[CUR, h]["net"],
                                                     seasons[BAN_BO + BOUND, h]["net"] - seasons[BO + BOUND, h]["net"]))
                       for h in M.HIRERS}
    # what the money rules add on top of the ban and the calendar sections
    res["money_effect"] = {h: {k: pair(BCAL, SENATE, h, k) for k in ("net", "theta")} for h in M.HIRERS}
    # The change in value against current rules, split three ways. Season by season, value = the coach's
    # talent + timing - money, so the three parts add up exactly to the change in value:
    #   talent: the talent of the coach hired;
    #   timing: players and recruits gained or lost because of when the coach starts work;
    #   money:  the coach's pay, counted as the players it could have paid, net of the retention fund's
    #           extra room to pay players. The fund's whole gain is here.
    # "coach" = talent + timing: the value of the hire before money.
    def split(s, h):
        a, b = seasons[CUR, h], seasons[s, h]
        timing = lambda x: x["net"] - x["theta"] + x["money"]
        return dict(talent=C.paired(a["theta"], b["theta"]), timing=C.paired(timing(a), timing(b)),
                    money=C.paired(-a["money"], -b["money"]),
                    coach=C.paired(a["net"] + a["money"], b["net"] + b["money"]))
    res["split"] = {s: {h: split(s, h) for h in M.HIRERS} for s in sc if s != CUR}
    res["check"] = check_against_run(res["out"])
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "versions.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(res["check"])
    print("done", f"{res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
