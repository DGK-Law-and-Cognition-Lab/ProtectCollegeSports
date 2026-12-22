"""Real-hire check: what 68 head coaches' contracts say about firing. Reads firing_terms.csv and base_salary.csv;
writes contracts.json. No simulation.

Two questions, both about the final Act's limit on firing buyouts (Sec. 114(e)(3)):
1. How often does a firing buyout drop at a season's end, which would pay a school to wait?
2. The limit is one year's average "base salary". How much of a coach's pay do contracts call base?

    python3 real_hires/contracts.py     # instant
"""
import csv
import json
import os
from statistics import median

HERE = os.path.dirname(os.path.abspath(__file__))
SIZE = 5.0                    # percent: smaller drops are listed, not counted
PRIVATE = {"Vanderbilt", "Northwestern", "USC", "Boston College", "Duke", "Miami", "SMU", "Stanford", "Syracuse",
           "Wake Forest", "Notre Dame", "Baylor", "BYU", "TCU"}
GROUPS = {"SEC and Big Ten": ("SEC", "Big Ten"), "ACC and Big 12": ("ACC", "Big 12")}


def read(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


def season(date):
    """The season a date closes: before June it is the year before."""
    return int(date[:4]) - (int(date[5:7]) < 6)


def moves(r, col):
    return [(d, float(p)) for d, p in (x.split(":") for x in r[col].split(";") if x)]


def main():
    rows = [r for r in read("firing_terms.csv") if r["counted"] == "yes"]
    known = [r for r in rows if r["step"] != "unknown"]
    out = dict(schools=len(rows), known=len(known), by_conference={})
    for c in ("SEC", "Big Ten", "ACC", "Big 12", "Independent"):
        g = [r for r in rows if r["conference"] == c]
        k = [r for r in g if r in known]
        out["by_conference"][c] = dict(schools=len(g), known=len(k), drop_end_2026=sum(
            any(season(d) == 2026 and p >= SIZE for d, p in moves(r, "drops")) for r in k))
    unknown = [r["school"] for r in rows if r["step"] == "unknown"]
    out["unknown"] = dict(private=[s for s in unknown if s in PRIVATE], other=[s for s in unknown if s not in PRIVATE])

    drops = sorted((d, r["school"], r["coach"], p, r["confidence"]) for r in known for d, p in moves(r, "drops"))
    ends = sum(int(r["last_season"]) - int(r["first_season"]) for r in known)      # the last season's end is left out
    big = [x for x in drops if x[3] >= SIZE]
    out["drops"] = dict(all=drops, contracts=len({x[1] for x in big}), n=len(big), season_ends=ends, rate=len(big) / ends,
                        median_pct=median(x[3] for x in big), end_2026=[x for x in big if season(x[0]) == 2026],
                        rises=sorted((d, r["school"], p) for r in known for d, p in moves(r, "rises")))

    pct = sorted((float(r["owed_pct"]), r["school"]) for r in known if r["owed_pct"])
    out["owed_pct"] = dict(n=len(pct), full=sum(p == 100 for p, _ in pct), from_75_to_99=sum(75 <= p < 100 for p, _ in pct),
                           under_75=sum(p < 75 for p, _ in pct), median=median(p for p, _ in pct), lowest=pct[0], fixed_or_other=[
                               r["school"] for r in known if not r["owed_pct"]])
    out["years_of_pay"] = {}
    for g, cs in GROUPS.items():
        y = [float(r["owed_dec1_musd"]) / float(r["avg_pay_musd"]) for r in known if r["conference"] in cs and r["avg_pay_musd"]]
        out["years_of_pay"][g] = dict(n=len(y), median=median(y), over_one=sum(v > 1 for v in y))

    base = read("base_salary.csv")
    split = sorted((float(r["base_musd"]) / float(r["total_musd"]), r["school"]) for r in base if r["kind"] == "split")
    share = [s for s, _ in split]
    kinds = {}
    for r in base:
        kinds.setdefault(r["kind"], []).append(r["school"])
    owed = {r["school"]: float(r["owed_dec1_musd"]) for r in known}
    table = [dict(school=r["school"], coach=r["coach"], owed=owed[r["school"]], year_total=float(r["total_musd"]), year_base=float(r["base_musd"]),
                  share=float(r["base_musd"]) / float(r["total_musd"])) for r in base if r["kind"] == "split" and r["school"] in owed]
    table.sort(key=lambda x: x["share"])
    tot = {k: sum(x[k] for x in table) for k in ("owed", "year_total", "year_base")}
    capped = {k: sum(min(x["owed"], x[k]) for x in table) for k in ("year_total", "year_base")}
    out["base"] = dict(kinds=kinds, split=split, n=len(split), median=median(share), under_10=sum(s < .10 for s in share),
                       under_20=sum(s < .20 for s in share), over_50=sum(s > .50 for s in share), table=table, totals=tot,
                       owed_under_limit=capped)
    with open(os.path.join(HERE, "contracts.json"), "w") as f:
        json.dump(out, f, indent=1)

    print(f"{len(rows)} schools, terms known for {len(known)}; not public: {len(out['unknown']['private'])} private, {out['unknown']['other']}")
    print("known by conference:", {c: f"{v['known']}/{v['schools']}" for c, v in out["by_conference"].items()})
    d = out["drops"]
    print(f"drops of {SIZE:g}% or more: {d['n']} in {d['contracts']} contracts over {ends} season ends = {d['rate']:.1%} a year; median {d['median_pct']}%")
    for x in drops:
        print("   ", *x)
    print("end of 2026:", d["end_2026"], " rises:", d["rises"])
    print("share of remaining pay owed:", out["owed_pct"])
    print("owed Dec 1, 2026, in years of average pay:", out["years_of_pay"])
    b = out["base"]
    print(f"base salary stated apart from other pay: {b['n']}; median {b['median']:.1%}, under 10% {b['under_10']}, under 20% {b['under_20']}, over 50% {b['over_50']}")
    print("   ", [(s, f"{x:.1%}") for x, s in split])
    print("    kinds:", {k: len(v) for k, v in kinds.items()}, kinds["all base"])
    print(f"    {len(table)} contracts: owed {tot['owed']:.1f}; one year of all pay {capped['year_total']:.1f}; one year of base {capped['year_base']:.1f}")


if __name__ == "__main__":
    main()
