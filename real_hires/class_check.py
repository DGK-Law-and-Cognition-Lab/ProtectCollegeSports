"""Do coaches hired later sign weaker recruiting classes? Writes real_hires/class_check.json.

    python3 real_hires/class_check.py

Compares each new head coach's first high school class with the same school's previous two, for the 2021-22 to
2025-26 hires (hires.csv, hire_days.csv, calendar.csv). A class is scored in SDs across FBS that year
(`z`) and by national rank (higher is worse). Models, each with year effects and errors clustered by school:

  change          every FBS team: a new coach against teams that kept theirs
  before_after    every FBS team: hired before the December period opened, and on or after its first day, each
                  against teams that kept their coach
  within_hires    hires only: on or after against before, with the school's tier
  per_week        hires only: per week later, counted from the day signing opened, 3 weeks at most either way
  next_season     hires only: next season's team rating (SRS, points), on or after against before
  checks          the before/after gap with the cutoff moved 1 to 3 days later, and hires only by the share of the
                  signing period missed: all of them, and those whose job was open before signing began (one that
                  opened later could not be filled before then, ban or no ban)

These are comparisons, not proof of cause: schools that hire late differ in other ways. The data are not in the
repository, because their owners state no license to republish. Build real_hires/local_data/ from:
  recruiting_classes.csv   ESPN's recruiting feed (sports.core.api.espn.com), high school signees only
  team_strength.csv        SRS from game results in sportsdataverse/cfbfastR-data (CC BY 4.0)
"""
import csv
import json
import os
from datetime import date

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
YEARS = range(2022, 2027)                         # class years: a 2021-22 hire's first class is 2022


def read(*parts):
    with open(os.path.join(HERE, *parts), newline="") as f:
        return list(csv.DictReader(f))


def day(s):
    return date(*map(int, s.split("-")))


def ols(rows, y, x, names):
    """Least squares, standard errors clustered by school. Returns the named coefficients."""
    X = np.array([x(r) for r in rows], float)
    Y = np.array([y(r) for r in rows], float)
    b, *_ = np.linalg.lstsq(X, Y, rcond=None)
    e, bread = Y - X @ b, np.linalg.inv(X.T @ X)
    g = np.array([r["school"] for r in rows])
    meat = np.zeros((X.shape[1],) * 2)
    for k in np.unique(g):
        s = X[g == k].T @ e[g == k]
        meat += np.outer(s, s)
    (n, K), G = X.shape, len(np.unique(g))
    se = np.sqrt(np.diag(G / (G - 1) * (n - 1) / (n - K) * bread @ meat @ bread))
    V = G / (G - 1) * (n - 1) / (n - K) * bread @ meat @ bread
    out = dict(n=n, schools=G, **{k: dict(est=float(b[i]), se=float(se[i])) for i, k in enumerate(names, 1)})
    if names == ["before", "after"]:                                   # after minus before, with its own error
        out["gap"] = dict(est=float(b[2] - b[1]), se=float(np.sqrt(V[1, 1] + V[2, 2] - 2 * V[1, 2])))
    return out


def main():
    cls = {(r["school"], int(r["class_year"])): dict(z=float(r["espn_hs_z"]), rank=float(r["espn_hs_rank"]))
           for r in read("local_data", "recruiting_classes.csv") if r["espn_hs_z"]}
    srs = {(r["school"], int(r["season"])): float(r["srs"]) for r in read("local_data", "team_strength.csv")
           if r["season_complete"] == "True"}
    opens = {r["cycle"]: day(r["signing_start"]) for r in read("calendar.csv")}
    length = {r["cycle"]: (day(r["signing_end"]) - day(r["signing_start"])).days + 1 for r in read("calendar.csv")}
    left = {}
    for r in read("departures.csv"):
        left.setdefault((r["school"], r["cycle"]), []).append(day(r["left"]))
    hires = {(r["school"], int(r["cycle"][:4]) + 1): r for r in read("hire_days.csv")}
    rows = []
    for (s, y), v in cls.items():
        if y not in YEARS or (s, y - 1) not in cls or (s, y - 2) not in cls:
            continue
        h = hires.get((s, y))
        r = dict(school=s, year=y, new=h is not None, **v,
                 **{f"past_{k}": (cls[s, y - 1][k] + cls[s, y - 2][k]) / 2 for k in v})
        if h:
            gap = (day(h["hire_date"]) - opens[h["cycle"]]).days
            job = [x for x in left.get((s, h["cycle"]), []) if x <= day(h["hire_date"])]      # when the job opened
            r.update(gap=gap, tier=h["tier"], missed=min(1, max(0, gap / length[h["cycle"]])),
                     open_first=bool(job) and max(job) < opens[h["cycle"]])
        rows.append(r)
    got = [r for r in rows if r["new"]]
    yr = lambda r, last=YEARS[-1]: [r["year"] == k for k in YEARS[1:] if k <= last]     # noqa: E731
    tier = lambda r: [r["tier"] == "A", r["tier"] == "B"]                              # noqa: E731
    late = lambda r, d=0: r["new"] and r["gap"] >= d                                   # noqa: E731
    res = dict(team_years=len(rows), hires=len(got), hired_before=sum(not late(r) for r in got),
               hired_on_or_after=sum(late(r) for r in got))
    for k in ("z", "rank"):
        y, past = (lambda r: r[k]), (lambda r: r[f"past_{k}"])
        res[k] = dict(
            change=ols(rows, y, lambda r: [1, r["new"], past(r)] + yr(r), ["new_coach"]),
            before_after=ols(rows, y, lambda r: [1, r["new"] and not late(r), late(r), past(r)] + yr(r), ["before", "after"]),
            within_hires=ols(got, y, lambda r: [1, late(r), past(r)] + yr(r) + tier(r), ["after_vs_before"]),
            per_week=ols(got, y, lambda r: [1, max(-21, min(21, r["gap"])) / 7, past(r)] + yr(r) + tier(r), ["week_later"]))
        def cutoff(d):
            return ols(rows, y, lambda r: [1, r["new"] and not late(r, d), late(r, d), past(r)] + yr(r), ["before", "after"])["gap"]

        def missed(some):
            return ols(some, y, lambda r: [1, r["missed"], past(r)] + yr(r) + tier(r), ["whole_period_missed"])
        res[k]["checks"] = dict(cutoff_days_later={d: cutoff(d) for d in (1, 2, 3)}, share_missed=missed(got),
                                share_missed_open_first=missed([r for r in got if r["open_first"]]))
    played = [r for r in got if (r["school"], r["year"] - 1) in srs and (r["school"], r["year"]) in srs]
    last = max(r["year"] for r in played)
    res["next_season"] = ols(played, lambda r: srs[r["school"], r["year"]],
                             lambda r: [1, late(r), srs[r["school"], r["year"] - 1]] + yr(r, last) + tier(r), ["after_vs_before"])
    with open(os.path.join(HERE, "class_check.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
