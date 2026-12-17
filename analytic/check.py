"""Analytic check: how much of piece 3's simulated cost of Sec. 110 the delay formula explains.
Reads 3_calendar/results.json (the offers each school chose, and the numbers to match). Writes
analytic/check.json; analytic/figures.py draws it. The derivation is in analytic/ANALYTIC.md.

    python3 analytic/check.py          # about 10 minutes with JOBS=4; runs from any folder

For each calendar and hiring school it re-creates piece 3's two searches on the same main seasons (same
seeds as 3_calendar/run.py): the search without the ban and the search under it. It then scores three
answers to "what does the ban cost?", from no response to full response:

  formula    the school keeps its plan (same coach, same day); he just starts later. Closed form, D below.
  same day   on the day it would have hired, the school takes its best option under the ban instead.
  full       the school re-solves everything under the ban (offer, coach, day): piece 3's number.

Keeping the plan is always possible under the ban (same coaches, same days, same information), so with an
exactly optimal plan the full cost can be no larger than the formula's. The gap is what responding buys.
"""
import json
import os
import sys
from dataclasses import asdict
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Run directly without it, each worker started about 12
# OpenBLAS threads and the money sweep ran about 3 times slower (Dec 15). Must come before numpy is imported;
# a value already set in the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "3_calendar"))
import calendar_model as C  # noqa: E402

M, R, base = C.M, C.R, C.base
N = 10_000   # main seasons: must match 3_calendar/run.py

# each calendar without the ban, and with it (the same pairs as 3_calendar/run.py's ban_effect)
PAIRS = {"Real calendar": ("Current rules", "Sec. 110 ban"),
         "Playoff ends Jan 8": ("Jan 8 end", "Sec. 110 + Jan 8 end"),
         "Portal after final": ("Portal after final", "Sec. 110 + portal after final"),
         "Both": ("Jan 8 end + portal after final", "Sec. 110 + Jan 8 end + portal after final")}


def delay_cost(p, rp, cp, cal, day, start, pa, mid_playoff):
    """D: what a hire named on `day` loses if he starts work on `start` instead (closed form; ANALYTIC.md).
    Each part is a cost in talent SD (positive = worse). cal is the calendar with the ban."""
    nh = cp.named_helps
    o, close, L = cal.portal_open, cal.portal_close, cal.portal_len
    missed = lambda x: np.clip((x - C.ESP[0]) / (C.ESP[1] - C.ESP[0] + 1), 0, 1)   # share of Dec 2-4 missed
    market = lambda x: np.where(x <= o, 1.0, np.exp(-(x - o) / rp.market_tau))     # portal market still open
    return dict(
        signing=cp.esp_loss * (missed(start) - missed(day)),
        no_coach=(rp.cost_per_week / 7) * (1 - nh) * (start - day),
        portal=rp.roster_scale * (rp.loss_blind * (1 - nh) * C.overlap(day, start, o, close) / L
                                  + rp.gain_in * pa * (market(day) - market(start))),
        mid_playoff=-(p.early_cost - cp.early_cost_110) * mid_playoff)


def search(p, rp, mp, cp, cal, h, rng):
    """The steps of calendar_model.run, keeping what it throws away: the hire day, whom, and the seasons."""
    ex = C.fit_expect(p, rp, mp, cal, h, rng, N)
    train = C.simulate(p, rp, mp, cal, N, rng)
    Bt, _, _, St = C.daily_best(p, rp, mp, cp, cal, h, train, ex)
    fits = base.solve_waiting(Bt, St, C.no_hire_value(p, rp, mp, cp, cal, h, cal.grid()[-1]))
    test = C.simulate(p, rp, mp, cal, N, rng)
    B, pick, alive, S = C.daily_best(p, rp, mp, cp, cal, h, test, ex)
    step, found = base.when_to_hire(B, S, fits, "optimal")
    return dict(ex=ex, test=test, step=step, found=found, pick=pick, alive=alive)


def one(args):
    lab, hname, mults = args
    no_ban, ban = PAIRS[lab]
    sc = C.scenarios()
    cal, calb = sc[no_ban], sc[ban]
    p, rp, mp, cp = base.Params(), R.RosterParams(), M.MoneyParams(), C.CalParams()
    b = M.HIRERS[hname]
    real = lambda c, h, s, pick, alive: C.realised(p, rp, mp, cp, c, h, s["test"], s["step"], s["found"], pick, alive)

    # the search without the ban, on piece 3's main seasons (run_case: population fit first, then run)
    h = M.Hirer(b, mults[no_ban], hname)
    rng = np.random.default_rng(C._crc(f"main|{hname}"))
    C.population_fit(p, rp, mp, cal, rng)
    s = search(p, rp, mp, cp, cal, h, rng)
    cur = real(cal, h, s, s["pick"], s["alive"])
    # formula: same plan, ban start dates
    keep = real(calb, h, s, s["pick"], s["alive"])
    rows = np.arange(N)
    who = s["pick"][s["step"], rows]
    f = s["found"]
    day = cal.grid()[s["step"]]
    last = np.where(f, s["test"]["last"][rows, who], -1)
    pa = np.where(f, s["test"]["pa"][rows, who], 0.5)
    mid = s["alive"][s["step"], rows] & f
    D = delay_cost(p, rp, cp, calb, day, C.start_day(calb, day, last), pa, mid)
    D_total = sum(D.values())
    formula_error = float(np.abs((cur["net"] - keep["net"]) - D_total).max())
    # same day: best option under the ban on the day the school would have hired
    B2, pick2, alive2, _ = C.daily_best(p, rp, mp, cp, calb, h, s["test"], s["ex"])
    same_day = real(calb, h, s, pick2, alive2)

    # the full search under the ban (its own offer), on the same seasons
    hb = M.Hirer(b, mults[ban], hname)
    rng = np.random.default_rng(C._crc(f"main|{hname}"))
    C.population_fit(p, rp, mp, calb, rng)
    sb = search(p, rp, mp, cp, calb, hb, rng)
    full = real(calb, hb, sb, sb["pick"], sb["alive"])

    cost = lambda other: C.paired(other["net"], cur["net"])      # mean of (no ban - ban), 95% margin
    # who the ban touches: hires named before their old team's last game
    bowl_early = f & s["test"]["bowl"][rows, who] & (day <= last)
    playoff_early = mid
    kinds = {"Bowl coach named before his bowl": bowl_early,
             "Playoff coach named mid-playoff": playoff_early,
             "Named after his season ended": f & ~bowl_early & ~playoff_early,
             "No hire": ~f}
    return lab, hname, dict(
        offers=dict(no_ban=mults[no_ban], ban=mults[ban]),
        net_no_ban=float(cur["net"].mean()), net_ban=float(full["net"].mean()),
        cost=dict(formula=cost(keep), same_day=cost(same_day), full=cost(full)),
        formula_parts={k: float(v.mean()) for k, v in D.items()},
        formula_error=formula_error,
        by_kind={k: dict(share=float(m.mean()), D=float(D_total[m].mean()) if m.any() else 0.0,
                         parts={kk: float(v[m].mean()) if m.any() else 0.0 for kk, v in D.items()})
                 for k, m in kinds.items()},
        theta_change_full=C.paired(cur["theta"], full["theta"]),
        share_hired_dec1=dict(no_ban=float((s["step"] == 0).mean()), ban=float((sb["step"] == 0).mean())))


def main():
    with open(os.path.join(HERE, "..", "3_calendar", "results.json")) as fh:
        res = json.load(fh)
    jobs = []
    for lab, (a, b) in PAIRS.items():
        for hname in M.HIRERS:
            mults = {k: res["out"][k][hname]["offer"]["mult"] for k in (a, b)}
            jobs.append((lab, hname, mults))
    out = dict(n_seasons=N, pairs=PAIRS, cal_params=asdict(C.CalParams()), results={})
    with Pool(int(os.environ.get("JOBS", 4))) as pool:
        for lab, hname, r in pool.imap_unordered(one, jobs):
            a, b = PAIRS[lab]
            # replication check: the same numbers piece 3 reported
            r["matches_piece3"] = bool(np.isclose(r["net_no_ban"], res["out"][a][hname]["optimal"]["net"], atol=1e-9)
                                       and np.isclose(r["net_ban"], res["out"][b][hname]["optimal"]["net"], atol=1e-9))
            out["results"].setdefault(lab, {})[hname] = r
            c = r["cost"]
            print(f"{lab:20s} {hname:28s} formula {c['formula']['mean']:+.3f}  same day {c['same_day']['mean']:+.3f}  "
                  f"full {c['full']['mean']:+.3f} ± {c['full']['margin']:.3f}  matches piece 3: {r['matches_piece3']}  "
                  f"formula error {r['formula_error']:.1e}", flush=True)
    # workers finish in any order: store calendars and schools in their fixed order
    out["results"] = {lab: {h: out["results"][lab][h] for h in M.HIRERS} for lab in PAIRS}
    with open(os.path.join(HERE, "check.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    print("wrote", os.path.join(HERE, "check.json"))


if __name__ == "__main__":
    main()
