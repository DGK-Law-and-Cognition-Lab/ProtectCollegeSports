"""Piece 4, rivals: is a coach a school can hire as good as his record? Before the Act and under it. Writes
4_rivals/who.json.

    python3 4_rivals/who.py       # about 6 minutes with JOBS=3

The project's first question (../0_base/RESULTS.md) was what a school gets when it hires on a winning record,
given that a coach's own school knows him best and tries to keep the good ones. This asks it again in the full
model, for every sitting FBS head coach hired, with rivals.

Each hired coach is compared with the exact average talent of ALL coaches at his own record and his old
school's budget (base.adjusted_estimate):

    against_record   his talent minus that average. Below zero: worse than his record and budget say.
    face_value       his record minus his talent: how far the record, taken at its word, overstates him.

Three rule sets: current rules, the Sec. 110 ban, and the final Act from 2028 on today's calendar. Every rule
set sees the same seasons. Offers are the ones picked in run.py (results.json). Margins are 95%, from season
averages, since hires within a season are not independent.
"""
import json
import os
import sys
import time
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402

base = V.base
N = int(os.environ.get("N_SEASONS", 10_000))
RULES = (V.CUR, V.BAN, V.HOUSE_TODAY)


def ratio(x, m):
    """Average of x over the hires in m, with a 95% margin that treats each season as one draw."""
    if m.sum() < 50:
        return dict(mean=None, margin=None, n=int(m.sum()))
    top, n = np.where(m, x, 0.0).sum(axis=1), m.sum(axis=1).astype(float)
    r = top.sum() / n.sum()
    e = (top - r * n) / n.mean()
    return dict(mean=float(r), margin=float(1.96 * e.std() / np.sqrt(len(e))), n=int(m.sum()))


def one(name):
    cal, years, src = V.scenarios()[name]
    offers = {k: v["mult"] for k, v in json.load(open(os.path.join(HERE, "results.json")))["info"][name]["offers"].items()}
    mkt, te, rules, trace = V.build(name, cal, years, src, n=N, key="rivals|who", log=None, modes=("rivals",), offers=offers)
    fld = mkt.run(te, rules["field"])["field"]
    c = te.c
    S, P = c["record"].shape
    rows = np.arange(S)[:, None]
    pick, day = fld["pick"], fld["day"]
    m = fld["exists"] & (day >= 0) & (pick >= 0) & (pick < P)
    i = np.where(m, pick, 0)
    g = lambda k: c[k][rows, i]                                            # noqa: E731
    th, rec = g("theta"), g("record")
    gap = th - base.adjusted_estimate(mkt.p, rec, g("res"))
    groups = {"All": m, "Hired by Dec 1": m & (day == 0), "Hired later": m & (day > 0),
              "Playoff coach": m & (g("round") > 0), "Not a playoff coach": m & (g("round") == 0),
              "Free for reasons unrelated to talent": m & g("exo")}
    groups.update({k: m & (fld["q"] == q) for q, k in enumerate(mkt.names)})
    out = {k: dict(against_record=ratio(gap, x), face_value=ratio(rec - th, x), talent=ratio(th, x),
                   record=ratio(rec, x), per_season=float(x.sum() / S)) for k, x in groups.items()}
    everyone = c["theta"] - base.adjusted_estimate(mkt.p, c["record"], c["res"])
    top = c["record"] >= np.quantile(c["record"], 0.9)
    pool = {"Every coach": ratio(everyone, np.ones_like(top)), "Top 10% of records": ratio(everyone, top),
            "Top 10%, in the playoff": ratio(everyone, top & (c["round"] > 0)),
            "Top 10%, not in the playoff": ratio(everyone, top & (c["round"] == 0))}
    for k in mkt.names:
        sc = mkt.school[k]
        can = sc.prepare(c)["can"]                      # he would take the offer and the school can pay his buyout
        pool[f"Top 10%, {k} could get"] = ratio(everyone, top & can)
    return name, dict(hired=out, pool=pool, offers=offers, settled=trace[-1]["converged"])


def main():
    t0 = time.time()
    res = dict(n_seasons=N, rules={})
    with Pool(int(os.environ.get("JOBS", 1))) as pool:
        for name, r in pool.imap_unordered(one, RULES):
            res["rules"][name] = r
            print(f"{time.time()-t0:5.0f}s  {name}  settled {r['settled']}", flush=True)
            for lab in ("hired", "pool"):
                for k, v in r[lab].items():
                    a = v["against_record"] if lab == "hired" else v
                    if a["mean"] is None:
                        continue
                    print(f"    {lab:5s} {k:42s} vs record {a['mean']:+.3f} ± {a['margin']:.3f}"
                          + (f"   record overstates {v['face_value']['mean']:+.2f}   per season {v['per_season']:.2f}" if lab == "hired" else ""), flush=True)
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "who.json"), "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
