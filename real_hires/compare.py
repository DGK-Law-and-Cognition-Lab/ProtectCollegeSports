"""Check piece 3 (the calendar model) against five real hiring seasons, 2021-22 to 2025-26.

    python3 real_hires/compare.py      # a few minutes on 4 cores; writes real_hires/compare.json
                                       #   and real_hires/hire_days.csv

Inputs, all in this folder:
  hires.csv       144 FBS head-coach hires, one row each, with a source for each
  postseason.csv  every FBS bowl, playoff and conference championship game, 2021-2025 seasons
  calendar.csv    each cycle's early signing period, end of the regular season and Army-Navy date
and 3_calendar/results.json (the model's current-rules runs).

The model side reruns each school's current-rules search on the same 10,000 main seasons as
3_calendar/run.py, with the offer that run picked. It keeps one thing results.json does not: the day of
each hired coach's last game with his old team. The rerun must reproduce results.json; the script stops
if it does not.

Schools are grouped by the hiring school's conference in the season just played, a stand-in for budget:
  A = SEC, Big Ten, Notre Dame       ~ the model's Rich (80th) and Top (97th) schools
  B = ACC, Big 12, Pac-12            ~ Middle (50th)
  C = every other FBS school         ~ Poor (20th)
"""
import csv
import json
import os
import sys
from datetime import date
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.append(os.path.join(ROOT, "3_calendar"))
import calendar_model as C  # noqa: E402

N = 10_000                      # main seasons, as in 3_calendar/run.py
TIER_A, TIER_B = {"SEC", "Big Ten"}, {"ACC", "Big 12", "Pac-12"}
MODEL_FOR_TIER = {"A": ["Rich (80th)", "Top (97th, Michigan-like)"], "B": ["Middle (50th)"], "C": ["Poor (20th pct)"]}
# The tiers as budget percentiles, for the model's old schools: of the 136 FBS schools in 2025, 66 were
# outside the SEC, Big Ten, ACC, Big 12, Pac-12 and Notre Dame (tier C) and 35 in each of A and B.
CUT_C, CUT_B = 66 / 136, 101 / 136
PERIODS = {"All five cycles": ["2021-22", "2022-23", "2023-24", "2024-25", "2025-26"],
           "2024-25 and 2025-26": ["2024-25", "2025-26"]}   # 12-team playoff, early-December signing
# Sec. 110(f)(3): head coach or coordinator. Position coaches are left out. A fired head coach still
# "has served at any point during a competitive season" (Sec. 110(a)).
COVERED = {"fbs_hc", "fbs_hc_left", "fbs_interim_hc", "fbs_coordinator"}
# Games that moved past the regular season's last Saturday. USC-Cal 2021 was moved from Nov. 13 to
# Dec. 4 (usctrojans.com, Nov. 9, 2021).
MOVED = {("2021", "USC"): "2021-12-04"}


def read(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


HIRES, CAL = read("hires.csv"), {r["cycle"]: r for r in read("calendar.csv")}
POST = {}
for g in read("postseason.csv"):
    POST.setdefault((g["season"], g["team"]), []).append(g)


def dt(s):
    return date.fromisoformat(s)


def tier(conf, school):
    if school == "Notre Dame" or conf in TIER_A:
        return "A"
    if conf in TIER_B:
        return "B"
    return {"": "", "FCS": "FCS"}.get(conf, "C")


def last_game(cycle, team):
    """Day of the team's last game that season: postseason (conference title games included), else
    the regular season's last Saturday (Army-Navy for those two; MOVED for a rescheduled game)."""
    season = cycle[:4]
    end = dt(MOVED.get((season, team), CAL[cycle]["regular_season_end"]))
    if team in ("Army", "Navy"):
        end = max(end, dt(CAL[cycle]["army_navy"]))
    return max([end] + [dt(g["date"]) for g in POST.get((season, team), [])])


def bowl_or_playoff(cycle, team):
    """('playoff' | 'bowl' | 'none', day of the last bowl or playoff game or None)."""
    games = [g for g in POST.get((cycle[:4], team), []) if g["round"] != "conference championship"]
    if not games:
        return "none", None
    kind = "playoff" if any(g["round"].startswith("CFP") for g in games) else "bowl"
    return kind, max(dt(g["date"]) for g in games)


def hire_days():
    """One row per hire with its tier, timing and Sec. 110 exposure."""
    out = []
    for h in HIRES:
        cyc, hire = h["cycle"], dt(h["hire_date"])
        cal = CAL[cyc]
        fbs_old = h["prev_conference"] not in ("", "FCS")
        old_last = last_game(cyc, h["prev_team"]) if fbs_old else None
        old_post, old_post_last = bowl_or_playoff(cyc, h["prev_team"]) if fbs_old else ("", None)
        new_last = last_game(cyc, h["school"])
        covered = h["prev_kind"] in COVERED and h["internal"] == "N"
        # Sec. 110(a): no head-coach work for the new school until the old school's season ends. 110(c):
        # he cannot coach its games until the later of the two seasons ends. Main figures use (a). The
        # broad reading lets the later date stop all work, even if only the hiring school is still playing.
        narrow = covered and old_last >= hire
        broad = covered and max(old_last, new_last) >= hire
        delay = (old_last - hire).days + 1 if narrow else 0
        delay_broad = (max(old_last, new_last) - hire).days + 1 if broad else 0
        past_signing = lambda d: (hire.toordinal() + d) > dt(cal["signing_end"]).toordinal()   # noqa: E731
        out.append(dict(
            cycle=cyc, school=h["school"], tier=tier(h["conference"], h["school"]), new_coach=h["new_coach"],
            hire_date=h["hire_date"], day=(hire - date(int(cyc[:4]), 12, 1)).days,
            before_signing=hire < dt(cal["signing_start"]), prev_kind=h["prev_kind"], internal=h["internal"],
            prev_team=h["prev_team"], prev_tier=tier(h["prev_conference"], h["prev_team"]),
            old_post=old_post, old_post_last=old_post_last.isoformat() if old_post_last else "",
            old_last=old_last.isoformat() if old_last else "", new_last=new_last.isoformat(),
            covered=covered, same_day=bool(covered and old_last == hire), barred_narrow=narrow,
            barred_broad=broad, delay_days=delay, delay_days_broad=delay_broad,
            # the model's own test: a sitting FBS head coach whose team still had a bowl or playoff game
            model_test=h["prev_kind"] == "fbs_hc",
            model_test_playing=h["prev_kind"] == "fbs_hc" and old_post_last is not None and old_post_last >= hire,
            # signing days still to come when he was hired, all of them lost to the ban
            misses_signing=bool(narrow and not past_signing(0) and past_signing(delay)),
            misses_signing_broad=bool(broad and not past_signing(0) and past_signing(delay_broad)),
        ))
    return out


def share(k, n):
    """Share k/n with a 95% Wilson interval."""
    if n == 0:
        return dict(k=0, n=0, share=None, lo=None, hi=None)
    z, ph = 1.96, k / n
    den = 1 + z * z / n
    mid = (ph + z * z / (2 * n)) / den
    half = z * np.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
    return dict(k=int(k), n=int(n), share=ph, lo=float(mid - half), hi=float(mid + half))


def real_summary(rows):
    n = len(rows)
    cnt = lambda pred, among=rows: sum(1 for r in among if pred(r))   # noqa: E731
    hc = [r for r in rows if r["model_test"]]
    cov = [r for r in rows if r["covered"]]
    barred = [r for r in rows if r["barred_narrow"]]
    wide = [r for r in rows if r["barred_broad"]]
    buckets = [("By Dec 1", -999, 0)] + [b for b in C.BUCKETS[1:]]
    return dict(
        n=n,
        pool={k: share(cnt(lambda r, k=k: r["prev_kind"] == k), n) for k in
              ("fbs_hc", "fbs_hc_left", "fbs_interim_hc", "fbs_coordinator", "fbs_assistant", "fcs_hc", "nfl",
               "not_coaching", "high_school")},
        internal=share(cnt(lambda r: r["internal"] == "Y"), n),
        sitting_fbs_hc=share(len(hc), n),
        old_post={k: share(cnt(lambda r, k=k: r["old_post"] == k, hc), len(hc)) for k in ("playoff", "bowl", "none")},
        old_tier={k: share(cnt(lambda r, k=k: r["prev_tier"] == k, hc), len(hc)) for k in ("A", "B", "C")},
        timing={b: share(cnt(lambda r, lo=lo, hi=hi: lo <= r["day"] <= hi), n) for b, lo, hi in buckets},
        before_signing=share(cnt(lambda r: r["before_signing"]), n),
        hc_still_playing=share(cnt(lambda r: r["model_test_playing"], hc), len(hc)),
        covered=share(len(cov), n),
        barred_narrow=share(len(barred), n),
        barred_broad=share(cnt(lambda r: r["barred_broad"]), n),
        same_day=cnt(lambda r: r["same_day"]),
        misses_signing=share(cnt(lambda r: r["misses_signing"]), n),
        misses_signing_broad=share(cnt(lambda r: r["misses_signing_broad"]), n),
        delay_days=dict(mean=float(np.mean([r["delay_days"] for r in barred])) if barred else None,
                        median=float(np.median([r["delay_days"] for r in barred])) if barred else None,
                        max=int(max(r["delay_days"] for r in barred)) if barred else None,
                        median_broad=float(np.median([r["delay_days_broad"] for r in wide])) if wide else None,
                        max_broad=int(max(r["delay_days_broad"] for r in wide)) if wide else None),
    )


# ----------------------------------------------------------------------------
# Model side
# ----------------------------------------------------------------------------
def model_case(args):
    """C.run_case for current rules with the offer already picked, keeping the hired coach's last game."""
    hname, b, mult = args
    p, rp, mp, cp, cal = C.base.Params(), C.R.RosterParams(), C.M.MoneyParams(), C.CalParams(), C.REAL
    h = C.M.Hirer(b, mult, hname)
    rng = np.random.default_rng(C._crc(f"main|{hname}"))
    pf = C.population_fit(p, rp, mp, cal, rng)
    # C.run, written out: realised() does not return the coach's last game
    ex = C.fit_expect(p, rp, mp, cal, h, rng, N)
    train = C.simulate(p, rp, mp, cal, N, rng)
    Bt, _, _, St = C.daily_best(p, rp, mp, cp, cal, h, train, ex)
    fits = C.base.solve_waiting(Bt, St, C.no_hire_value(p, rp, mp, cp, cal, h, cal.grid()[-1]))
    test = C.simulate(p, rp, mp, cal, N, rng)
    B, pick, ap, S = C.daily_best(p, rp, mp, cp, cal, h, test, ex)
    step, ok = C.base.when_to_hire(B, S, fits, "optimal")
    r = C.realised(p, rp, mp, cp, cal, h, test, step, ok, pick, ap, pf)
    rows = np.arange(len(step))
    last = np.where(ok, test["last"][rows, pick[step, rows]], -1)
    check = C.summarise(cal, {"optimal": r, "now": r, "wait": r})["optimal"]
    day, rnd, f = r["day"], r["round"], ok
    playing = f & (last >= day)
    delay = np.where(playing, last + 1 - day, 0)
    m = lambda x: float(np.where(f, x, False).mean())                      # noqa: E731
    gap = b - r["b_old"]
    return hname, dict(
        check={k: check[k] for k in ("theta", "net", "mean_day", "share_playoff_coach", "share_bowl_coach")}
        | {"share_bucket": check["share_bucket"]},
        mult=mult,
        before_signing=m(day < C.ESP[0]),
        timing=check["share_bucket"],
        old_post=dict(playoff=check["share_playoff_coach"], bowl=check["share_bowl_coach"],
                      none=check["share_other_coach"]),
        still_playing=m(playing), still_playing_playoff=m(playing & (rnd > 0)),
        still_playing_bowl=m(playing & r["bowl"]),
        misses_signing=m(playing & C.misses_signing(day, np.maximum(day, last + 1))),
        delay_days=dict(mean=float(delay[playing].mean()), median=float(np.median(delay[playing])),
                        max=int(delay[playing].max())),
        gap={"over 0.5": m(gap >= 0.5), "0.25-0.5": m((gap >= 0.25) & (gap < 0.5)),
             "0-0.25": m((gap >= 0) & (gap < 0.25)), "below 0": m(gap < 0)},
        old_tier={"C": m(r["b_old"] < CUT_C), "B": m((r["b_old"] >= CUT_C) & (r["b_old"] < CUT_B)),
                  "A": m(r["b_old"] >= CUT_B)},
    )


def run_model(res):
    cr = res["out"]["Current rules"]
    jobs = [(hn, b, cr[hn]["offer"]["mult"]) for hn, b in res["hirers"].items()]
    with Pool(min(4, len(jobs))) as pool:
        out = dict(pool.map(model_case, jobs))
    for hn, o in out.items():   # the rerun must be the run in results.json
        saved = cr[hn]["optimal"]
        for k, v in o["check"].items():
            pairs = v.items() if isinstance(v, dict) else [(None, v)]
            for kk, vv in pairs:
                want = saved[k][kk] if kk else saved[k]
                if abs(vv - want) > 1e-9:
                    sys.exit(f"rerun differs from results.json: {hn} {k} {kk}: {vv} vs {want}")
        del o["check"]
    return out


def pct(s):
    return "  -  " if s["share"] is None else f"{100 * s['share']:4.0f}%"


def main():
    rows = hire_days()
    with open(os.path.join(HERE, "hire_days.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    real = {pn: {t: real_summary([r for r in rows if r["cycle"] in cyc and (t == "All" or r["tier"] == t)])
                 for t in ("All", "A", "B", "C")} for pn, cyc in PERIODS.items()}
    with open(os.path.join(ROOT, "3_calendar", "results.json")) as f:
        res = json.load(f)
    model = run_model(res)
    out = dict(real=real, model=model, model_for_tier=MODEL_FOR_TIER, n_seasons=N,
               notes=["Real shares carry 95% Wilson intervals (lo, hi).",
                      "barred_narrow: covered by Sec. 110 and hired on or before the old school's last game; "
                      "barred_broad: or before the hiring school's last game. delay_days and misses_signing run "
                      "to the old school's last game (Sec. 110(a)); the _broad versions to the later of the two.",
                      "Model hires come from sitting FBS head coaches only; its 'still playing' counts bowl and "
                      "playoff games (it has no conference title games)."])
    with open(os.path.join(HERE, "compare.json"), "w") as f:
        json.dump(out, f, indent=1)

    for pn in PERIODS:
        print(f"\n== {pn} ==")
        print(f"{'':34s}" + "".join(f"{t:>8s}" for t in ("All", "A", "B", "C")))
        R = real[pn]
        lines = [("hires", lambda s: f"{s['n']:5d}  "),
                 ("sitting FBS head coach", lambda s: pct(s["sitting_fbs_hc"])),
                 ("  of those: old team in playoff", lambda s: pct(s["old_post"]["playoff"])),
                 ("  of those: old team in a bowl", lambda s: pct(s["old_post"]["bowl"])),
                 ("  of those: old team still playing", lambda s: pct(s["hc_still_playing"])),
                 ("  of those: old school tier C", lambda s: pct(s["old_tier"]["C"])),
                 ("coordinator (any)", lambda s: pct(s["pool"]["fbs_coordinator"])),
                 ("internal", lambda s: pct(s["internal"])),
                 ("by Dec 1", lambda s: pct(s["timing"]["By Dec 1"])),
                 ("Dec 2-17", lambda s: pct(s["timing"]["Dec 2-17"])),
                 ("Dec 18-Jan 3", lambda s: pct(s["timing"]["Dec 18-Jan 3"])),
                 ("Jan 4 on", lambda s: f"{100 * (s['timing']['Jan 4-13']['share'] + s['timing']['Jan 14 on']['share']):4.0f}%"),
                 ("before the signing period", lambda s: pct(s["before_signing"])),
                 ("Sec. 110 covers him", lambda s: pct(s["covered"])),
                 ("Sec. 110 would bar him (narrow)", lambda s: pct(s["barred_narrow"])),
                 ("  ...and he misses signing", lambda s: pct(s["misses_signing"])),
                 ("Sec. 110 would bar him (broad)", lambda s: pct(s["barred_broad"])),
                 ("  ...and he misses signing", lambda s: pct(s["misses_signing_broad"]))]
        for name, fn in lines:
            print(f"{name:34s}" + "".join(f"{fn(R[t]):>8s}" for t in ("All", "A", "B", "C")))
    print("\n== Model, current rules ==")
    for hn, o in model.items():
        print(f"{hn:28s} playoff {100 * o['old_post']['playoff']:3.0f}%  still playing {100 * o['still_playing']:3.0f}%  "
              f"before signing {100 * o['before_signing']:3.0f}%  misses signing {100 * o['misses_signing']:3.0f}%  "
              f"delay mean {o['delay_days']['mean']:.1f} d")


if __name__ == "__main__":
    main()
