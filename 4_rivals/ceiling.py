"""Piece 4, rivals: the salary-ceiling check. Writes 4_rivals/ceiling.json.

The $13M salary ceiling (offer_cap: no school offers a head coach more than the top salary paid today, which
is Curt Cignetti's $13.025M a year in the USA Today database of Dec 1, 2026) is our assumption about the
coaching market. It is not in either version of the Act. With rivals, rich schools bid up to it under every
set of rules (RESULTS.md), so here it moves: $15M, $20M and none. At each ceiling, five rule sets re-pick
their offers against rivals (rivals_model.offer_search) and are rerun with rivals on run.py's seasons:
current rules, the ban, the ban with the calendar sections, the ban with the money rules on today's
calendar, and the whole Act (the Senate's first version).

The $13M rows rerun the same five rule sets with run.py's offers, so they repeat results.json exactly; that
is the check that this script measures the same thing. Every ceiling uses the same seasons, so differences
across ceilings are measured season by season, with a 95% margin.

At $20M the ban's rule sets settle, but under the money rules the rich and middle offers go round in a
cycle, so the money rules' effect is measured at the one point where the search stops. cycle() scores
every offer set of the cycle against the same rule set without the money rules, and adds them as "cycle".

Left out: the calendar sections without the ban, the final Act's own runs (its limit on leaving buyouts barely matters), and
the school with no rivals (it keeps piece 3's offers, picked at $13M). out_mu stays at 0.8, fitted at $13M.

    python3 4_rivals/ceiling.py         # about 2 hours 25 minutes with JOBS=3; each worker needs 2 GB
    python3 4_rivals/ceiling.py cycle   # only the cycle, from an existing ceiling.json: about 40 minutes
"""
import json
import os
import resource
import sys
import time
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Must come before numpy is imported; a value already set in
# the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402

C = V.C
N = int(os.environ.get("N_SEASONS", 10_000))     # as run.py
N_OFFER = int(os.environ.get("N_OFFER", 3_000))  # as run.py
CEILINGS = [13.0, 15.0, 20.0, np.inf]            # $M a year; inf = none. 13 = run.py's
MAX_ROUNDS = 12                                  # of the offer search: twice run.py's, to tell a cycle from a slow search
RULES = [V.CUR, V.BAN, V.BCAL, V.ACT, V.SENATE]
MODES = ("rivals",)


def label(c):
    return "none" if not np.isfinite(c) else f"{c:g}"


def one(args):
    cap, sname = args
    cal, years, src = V.scenarios()[sname]
    t0 = time.time()
    lines = []
    if cap == 13.0:     # run.py's offers; offer_search is deterministic, so this is run.py's market
        run = json.load(open(os.path.join(HERE, "results.json")))["info"][sname]
        offers = {k: run["offers"][k]["mult"] for k in V.HIRERS}
        search = dict(from_results_json=True, settled=run["offer_search"]["settled"])
        cap_arg = None
    else:
        offers, rounds, settled = V.offer_search(sname, cal, years, src, n=N_OFFER, log=lines.append, offer_cap=cap,
                                                 max_rounds=MAX_ROUNDS)
        search = dict(rounds=rounds, settled=settled, stop=rounds[-1]["stop"], cycle_from=rounds[-1].get("cycle_from"))
        cap_arg = cap
    mkt, te, rules, trace = V.build(sname, cal, years, src, n=N, log=lines.append, offers=offers, modes=MODES,
                                    offer_cap=cap_arg)
    field, summ, seas = V.score(mkt, te, rules, modes=MODES)
    info = dict(offers={k: dict(mult=mkt.school[k].h.mult, dollars=mkt.school[k].offer) for k in mkt.names},
                offer_search=search, rounds=len(trace), converged=trace[-1]["converged"],
                last_move=trace[-1]["move"], log=lines, runtime_s=time.time() - t0,
                maxrss_gb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**30)
    return label(cap), sname, info, field, summ["rivals"], seas["rivals"]


def both(a, b):
    """b minus a, season by season, for overall value, the coaching side (value before money) and talent."""
    coach = lambda x: x["net"] + x["money"]                                  # noqa: E731
    return dict(net=C.paired(a["net"], b["net"]), coach=C.paired(coach(a), coach(b)),
                theta=C.paired(a["theta"], b["theta"]))


def contrasts(seas, names):
    res = dict(vs_current={}, ban_effect={}, money_rules={}, vs_13={})
    for c, S in seas.items():
        res["vs_current"][c] = {s: {h: both(S[V.CUR][h], S[s][h]) for h in names} for s in S if s != V.CUR}
        res["ban_effect"][c] = {h: both(S[V.CUR][h], S[V.BAN][h]) for h in names}
        # what the money rules do on top of the ban: on today's calendar, and with the calendar sections
        res["money_rules"][c] = {h: {"Today's calendar": both(S[V.BAN][h], S[V.ACT][h]),
                                     "Calendar sections": both(S[V.BCAL][h], S[V.SENATE][h])} for h in names}
        res["vs_13"][c] = {s: {h: both(seas["13"][s][h], S[s][h]) for h in names} for s in S}
    return res


def main():
    t0 = time.time()
    jobs = [(c, s) for c in CEILINGS[::-1] for s in RULES]     # the longest searches first
    names = list(V.HIRERS)
    res = dict(ceilings=[label(c) for c in CEILINGS], rules=RULES, hirers=V.HIRERS, n_seasons=N,
               n_offer=N_OFFER, info={}, field={}, out={})
    seas = {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for c, s, info, field, summ, sea in pool.imap_unordered(one, jobs):
            for key, val in (("info", info), ("field", field), ("out", summ)):
                res[key].setdefault(c, {})[s] = val
            seas.setdefault(c, {})[s] = sea
            off = "  ".join(f"{k[:4]} {v['mult']:g} (${v['dollars']:.1f}M)" for k, v in info["offers"].items())
            print(f"{time.time()-t0:5.0f}s  ceiling {c:4s}  {s[:50]:50s} offers {off}  "
                  f"{info['offer_search'].get('stop') or ('settled' if info['offer_search']['settled'] else 'NOT SETTLED')}  "
                  f"{info['maxrss_gb']:.1f} GB",
                  flush=True)
            for line in info["log"]:
                if "offers round" in line:
                    print("   ", line, flush=True)
    order = [label(c) for c in CEILINGS]
    for key in ("info", "field", "out"):
        res[key] = {c: {s: res[key][c][s] for s in RULES} for c in order}
    seas = {c: {s: seas[c][s] for s in RULES} for c in order}
    res.update(contrasts(seas, names))
    # the check: the $13M rows repeat results.json
    run = json.load(open(os.path.join(HERE, "results.json")))
    res["check_13"] = max(abs(res["out"]["13"][s][h][k] - run["out"][s]["rivals"][h][k])
                          for s in RULES for h in names for k in ("net", "theta"))
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "ceiling.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("check: largest difference from results.json at $13M", f"{res['check_13']:.2e}")
    for c in order:
        print(f"ceiling {c}: money rules on top of the ban (rivals), coach / net, SD")
        for h in names:
            m = res["money_rules"][c][h]
            print(f"   {h[:6]:6s}", "  ".join(f"{lab}: {m[lab]['coach']['mean']:+.3f}±{m[lab]['coach']['margin']:.3f} / "
                                              f"{m[lab]['net']['mean']:+.3f}" for lab in m), flush=True)
    print("done", f"{res['runtime_s']:.0f}s")


# Searches that do not settle. If a rule set with the money rules does not settle at $20M, its effect above is
# measured at one set of offers among several. Here each set in the cycle is scored against the same rule set
# without the money rules. If the search ran out of rounds with no cycle, the sets it posted from FIRST_ROUND on
# are scored instead; those show how much the answer depends on the offers, not where the search would end.
CYCLE_CEILING = 20.0
MONEY = {V.ACT: V.BAN, V.SENATE: V.BCAL}     # each rule set with the money rules: the same without them
FIRST_ROUND = 2
KEEP = ("net", "theta", "money", "share_hc", "still_playing")


def one_point(args):
    """One set of offers at one ceiling: the market rebuilt with rivals on run.py's seasons, and scored."""
    cap, sname, offers = args
    cal, years, src = V.scenarios()[sname]
    mkt, te, rules, trace = V.build(sname, cal, years, src, n=N, log=lambda *a: None, offers=offers,
                                    modes=MODES, offer_cap=cap)
    field, summ, seas = V.score(mkt, te, rules, modes=MODES)
    dollars = {k: mkt.school[k].offer for k in mkt.names}
    return sname, offers, dollars, trace[-1]["converged"], summ["rivals"], seas["rivals"]


def cycle():
    """Scores the cycle's offer sets and adds them to ceiling.json as "cycle". Run after main()."""
    t0 = time.time()
    path = os.path.join(HERE, "ceiling.json")
    res = json.load(open(path))
    c, names = label(CYCLE_CEILING), list(V.HIRERS)
    jobs = [(CYCLE_CEILING, base, {k: res["info"][c][base]["offers"][k]["mult"] for k in names})
            for base in MONEY.values()]
    for s in MONEY:
        if not res["info"][c][s]["offer_search"]["settled"]:
            found = res["info"][c][s]["offer_search"]
            start = FIRST_ROUND if found["cycle_from"] is None else found["cycle_from"]
            jobs += [(CYCLE_CEILING, s, r["offers"]) for r in found["rounds"][start:]]
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        done = pool.map(one_point, jobs)
    base_seas, points = {}, {}
    check = 0.0
    for (_, s, _), (_, offers, dollars, converged, summ, sea) in zip(jobs, done):
        if s in MONEY.values():          # the baselines: rerun with the same offers, so they repeat main()
            base_seas[s] = sea
            check = max([check] + [abs(summ[h][k] - res["out"][c][s][h][k]) for h in names for k in ("net", "theta")])
            continue
        points.setdefault(s, []).append(dict(
            offers={k: dict(mult=offers[k], dollars=dollars[k]) for k in names}, converged=converged,
            out={h: {k: summ[h][k] for k in KEEP} for h in names}, sea=sea))
    for s, pts in points.items():
        for p in pts:
            sea = p.pop("sea")
            p["money_rules"] = {h: both(base_seas[MONEY[s]][h], sea[h]) for h in names}
    res["cycle"] = dict(ceiling=c, first_round=FIRST_ROUND, baselines=MONEY, points=points, check=check,
                        stop={s: res["info"][c][s]["offer_search"]["stop"] for s in MONEY},
                        runtime_s=time.time() - t0)
    with open(path, "w") as f:
        json.dump(res, f, indent=1)
    print(f"searches that did not settle at ${c}M: {res['cycle']['stop']}; the baselines repeat ceiling.json to within {check:.2e}")
    rich = names[2]
    for s, pts in points.items():
        lab = "Today's calendar" if s == V.ACT else "Calendar sections"
        print(f"{s[:50]}: money rules on top of {MONEY[s][:40]}, coach ± margin / net")
        final = res["money_rules"][c][rich][lab]
        for p in pts + [dict(offers=res["info"][c][s]["offers"], money_rules={rich: final}, final=True)]:
            m = p["money_rules"][rich]
            off = "  ".join(f"{k[:4]} ${p['offers'][k]['dollars']:.1f}M" for k in names)
            print(f"   {off}   rich {m['coach']['mean']:+.3f}±{m['coach']['margin']:.3f} / {m['net']['mean']:+.3f}"
                  + ("   (the search's last offers)" if p.get("final") else ""), flush=True)
    print("cycle done", f"{time.time() - t0:.0f}s")


if __name__ == "__main__":
    if sys.argv[1:] != ["cycle"]:
        main()
    cycle()
