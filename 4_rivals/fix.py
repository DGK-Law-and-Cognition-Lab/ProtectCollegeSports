"""Piece 4, rivals: what a change to the Sec. 110 ban would save. Writes 4_rivals/fix.json.

    python3 4_rivals/fix.py          # about an hour with JOBS=3

The change: a coach whose old team is still playing may do some work for his new school while he waits. He
may recruit in the December signing period, talk to his new team's players, and hire staff. He still may not
run the team, call players at other schools, or coach games. Three settings of the calendar model
(3_calendar/calendar_model.py, Calendar) say how much of each kind of work gets done:

    wait_sign    the December signing period             saves the recruits a late start loses
    wait_talk    talking to his new team's players       saves players who leave with no coach in place
    wait_staff   hiring staff and planning               saves the steady cost of days without a coach

In the main version he does all of the first two and half of the third, since a coach who cannot run the team
cannot do all of its work. The half-strength version halves each, as for a coach still busy with his old team.
The whole split-attention cost of a mid-playoff hire comes back in every version (calendar_model.early_fee),
which counts against the change. The model puts no value on what the ban does for the old team, so it shows
what the change saves the new school and not whether the change is right.

Seeds, seasons and offers work as in run.py, so "Current rules" and the ban here repeat run.py's numbers.
"""
import json
import os
import sys
import time
from dataclasses import asdict, replace
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rivals_model as V  # noqa: E402

C = V.C
N = int(os.environ.get("N_SEASONS", 10_000))
N_OFFER = int(os.environ.get("N_OFFER", 3_000))
MODES = ("rivals",)
MAIN = dict(wait_sign=1.0, wait_talk=1.0, wait_staff=0.5)
# name -> (scenario it changes, what a waiting coach may do)
VERSIONS = {
    V.CUR: (V.CUR, {}),
    V.BAN: (V.BAN, {}),
    "Signing period only": (V.BAN, dict(wait_sign=1.0)),
    "New team only (players and staff)": (V.BAN, dict(wait_talk=1.0, wait_staff=0.5)),
    "Limited work": (V.BAN, MAIN),
    "Limited work, half strength": (V.BAN, dict(wait_sign=0.5, wait_talk=0.5, wait_staff=0.25)),
    "Limited work, all of it": (V.BAN, dict(wait_sign=1.0, wait_talk=1.0, wait_staff=1.0)),
    "Limited work + calendar sections": (V.BCAL, MAIN),
    "Final Act from 2028 with limited work, today's calendar": (V.HOUSE_TODAY, MAIN),
}


def one(name):
    t0 = time.time()
    of, work = VERSIONS[name]
    cal, years, src = V.scenarios()[of]
    cal = replace(cal, name=name, **work)
    offers, rounds, settled = V.offer_search(of, cal, years, src, n=N_OFFER, log=None)
    mkt, te, rules, trace = V.build(of, cal, years, src, n=N, log=None, modes=MODES, offers=offers)
    field, summ, seas = V.score(mkt, te, rules, modes=MODES)
    info = dict(changes=of, work=work, offers=offers, offers_settled=settled, rounds=len(trace),
                settled=trace[-1]["converged"], runtime_s=time.time() - t0)
    return name, info, field["by_type"], summ["rivals"], seas["rivals"]


def contrast(a, b, h):
    """b minus a for one school type, season by season: coaching value, its talent part, and overall value."""
    pick = dict(coach=lambda x: x["net"] + x["money"], talent=lambda x: x["theta"], net=lambda x: x["net"])
    return {k: C.paired(f(a[h]), f(b[h])) for k, f in pick.items()}


def main():
    t0 = time.time()
    info, field, out, seas = {}, {}, {}, {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for name, i, f, s, x in pool.imap_unordered(one, list(VERSIONS)):
            info[name], field[name], out[name], seas[name] = i, f, s, x
            print(f"{time.time()-t0:5.0f}s  {name[:56]:56s} rounds {i['rounds']} "
                  f"{'settled' if i['settled'] else 'NOT SETTLED'}  offers {list(i['offers'].values())}", flush=True)
    order = list(VERSIONS)
    res = dict(versions={k: dict(changes=VERSIONS[k][0], work=VERSIONS[k][1]) for k in order}, n_seasons=N,
               cal_params=asdict(C.CalParams()), info={k: info[k] for k in order}, field={k: field[k] for k in order},
               out={k: out[k] for k in order},
               vs_current={k: {h: contrast(seas[V.CUR], seas[k], h) for h in V.HIRERS} for k in order if k != V.CUR},
               vs_ban={k: {h: contrast(seas[V.BAN], seas[k], h) for h in V.HIRERS} for k in order if k not in (V.CUR, V.BAN)},
               runtime_s=time.time() - t0)
    with open(os.path.join(HERE, "fix.json"), "w") as f:
        json.dump(res, f, indent=1)
    for k in res["vs_current"]:
        print(f"{k[:56]:56s} coaching value vs today: " + "  ".join(
            f"{h[:4]} {v['coach']['mean']:+.3f} ({v['coach']['margin']:.3f})" for h, v in res["vs_current"][k].items()))
    print("done", f"{res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
