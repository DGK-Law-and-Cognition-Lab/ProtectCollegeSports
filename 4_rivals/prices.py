"""Piece 4, rivals: the ban's cost, and what limited work saves, at other prices of lost time. Writes
4_rivals/prices.json.

    python3 4_rivals/prices.py       # about 40 minutes with JOBS=3

Two made-up settings price the time the ban takes: what a week without a working coach costs (cost_per_week,
0.02 SD) and what missing the whole December signing period costs (esp_loss, 0.06 SD). No study measures
either one. Indirect evidence (../real_hires/RESULTS.md, "What lost time is worth") allows about 0 to 0.05 for
the week. For the signing period it allows about 0 to 0.05 on next season's result, and up to about 0.10 if
the class's later seasons count too. This runs current rules, the ban, and the ban with limited work (fix.py)
at every pair of prices across those ranges, on 3,000 training and 3,000 test seasons. Offers stay at the ones
fix.py picked at the default prices, so fix.py must run first. At the lowest and highest pairs the offers are
also picked again (`offers_again`), to see whether holding them fixed matters.
"""
import json
import os
import sys
import time
from dataclasses import replace
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402
import fix as X  # noqa: E402

C = V.C
N = int(os.environ.get("N_SEASONS", 3_000))
WEEK = (0.0, 0.02, 0.05)
SIGNING = (0.0, 0.02, 0.06, 0.10)
LIMITED = "Limited work"
RULES = (V.CUR, V.BAN, LIMITED)
AGAIN = ((WEEK[0], SIGNING[0]), (WEEK[-1], SIGNING[-1]))     # pairs where the offers are picked again


def one(args):
    week, signing, name, offers = args                       # offers None: pick them at these prices
    of, work = X.VERSIONS[name]
    cal, years, src = V.scenarios()[of]
    cal, stop = replace(cal, name=name, **work), None
    cp, rp = replace(C.CalParams(), esp_loss=signing), replace(V.R.RosterParams(), cost_per_week=week)
    again = offers is None
    if again:
        offers, rounds, _ = V.offer_search(of, cal, years, src, n=N, log=None, cp=cp, rp=rp)
        stop = rounds[-1]["stop"]
    mkt, te, rules, trace = V.build(of, cal, years, src, n=N, key="rivals|prices", log=None, modes=("rivals",),
                                    offers=offers, cp=cp, rp=rp)
    _, _, seas = V.score(mkt, te, rules, modes=("rivals",))
    return (week, signing, name, again), seas["rivals"], trace[-1]["converged"], offers, stop


def cell(got, w, s, again):
    cur, ban, lim = (got[w, s, k, again] for k in RULES)
    pairs = dict(ban=(cur[0], ban[0]), limited=(cur[0], lim[0]), saved=(ban[0], lim[0]))
    return dict(week=w, signing=s, settled=[x[1] for x in (cur, ban, lim)], offers=[x[2] for x in (cur, ban, lim)],
                offers_stop=[x[3] for x in (cur, ban, lim)],
                **{lab: {h: X.contrast(a, b, h) for h in V.HIRERS} for lab, (a, b) in pairs.items()})


def main():
    t0 = time.time()
    offers = {k: v["offers"] for k, v in json.load(open(os.path.join(HERE, "fix.json")))["info"].items()}
    jobs = [(w, s, k, None) for w, s in AGAIN for k in RULES] + [(w, s, k, offers[k]) for w in WEEK for s in SIGNING for k in RULES]
    got = {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for key, seas, ok, off, stop in pool.imap_unordered(one, jobs):
            got[key] = (seas, ok, off, stop)
            print(f"{time.time()-t0:5.0f}s  week {key[0]} signing {key[1]} {key[2]}{'' if ok else '  NOT SETTLED'}"
                  + (f"  offers picked again ({stop}) {list(off.values())}" if key[3] else ""), flush=True)
    res = dict(week_prices=WEEK, signing_prices=SIGNING, defaults=dict(week=V.R.RosterParams().cost_per_week,
               signing=C.CalParams().esp_loss), n_seasons=N, rules=RULES,
               grid=[cell(got, w, s, False) for w in WEEK for s in SIGNING],
               offers_again=[cell(got, w, s, True) for w, s in AGAIN], runtime_s=time.time() - t0)
    with open(os.path.join(HERE, "prices.json"), "w") as f:
        json.dump(res, f, indent=1)
    for g in res["grid"] + res["offers_again"]:
        print(g["week"], g["signing"], *(f"{lab} " + " ".join(f"{g[lab][h]['coach']['mean']:+.3f}" for h in V.HIRERS)
                                         for lab in ("ban", "limited", "saved")))
    print(f"done {res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
