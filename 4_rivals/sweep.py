"""Piece 4, rivals: robustness sweep. Writes 4_rivals/sweep.json; 4_rivals/figures.py draws V4.

    python3 4_rivals/sweep.py        # about an hour with JOBS=3

Moves each made-up setting of the rivals piece up and down, one at a time, and reruns four rule sets (current
rules, the ban, the calendar sections, both) with and without rivals on 3,000 training and 3,000 test
seasons. For each setting it records whether each finding in findings.py holds, and the field's hiring by
tier, so the comparison with the real hires can be read at every setting. Offers stay at the ones run.py
picked against rivals at the default settings (4_rivals/results.json), so run.py must run first; picking
them again at every setting would take about four times as long.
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
import findings as F  # noqa: E402

C = V.C
N = 3_000
MODES = ("rivals", "alone")
D = V.MarketParams()
HALF = (("Top (97th, Michigan-like)", 1), ("Rich (80th)", 2), ("Middle (50th)", 3), ("Poor (20th pct)", 6))
MORE = (("Top (97th, Michigan-like)", 2), ("Rich (80th)", 6), ("Middle (50th)", 8), ("Poor (20th pct)", 16))
# name -> (MarketParams changes, CalParams changes)
SETTINGS = {
    "Defaults": ({}, {}),
    # the two ends of the real share's 95% interval (calibration.json, crossing_at_interval), rounded
    "Weaker outside candidates (out_mu 0.5: 36% sitting head coaches)": (dict(out_mu=0.5), {}),
    "Stronger outside candidates (out_mu 1.0: 22% sitting head coaches)": (dict(out_mu=1.0), {}),
    "Outside candidates more alike (out_sd 0.3)": (dict(out_sd=0.3), {}),
    "Outside candidates less alike (out_sd 0.7)": (dict(out_sd=0.7), {}),
    "Outside candidates surer (out_noise 0.3)": (dict(out_noise=0.3), {}),
    "Outside candidates less sure (out_noise 0.8)": (dict(out_noise=0.8), {}),
    "Half the rivals on Dec 1": (dict(field=HALF), {}),
    "More rivals on Dec 1": (dict(field=MORE), {}),
    "No openings left behind (29 open on Dec 1)": (dict(chains=False, field=V.FIELD_ALL), {}),
    "Coordinators' teams all done by Dec 1": (dict(coord_post=(1.0, 0.0, 0.0)), {}),
    "More coordinators from playoff teams": (dict(coord_post=(0.2, 0.4, 0.4)), {}),
    "A named coach helps half (named_helps 0.5)": ({}, dict(named_helps=0.5)),
    "Less at stake Dec 2-4 (esp_loss 0.03)": ({}, dict(esp_loss=0.03)),
    "More at stake Dec 2-4 (esp_loss 0.09)": ({}, dict(esp_loss=0.09)),
}


def offers_from_run():
    """Each scenario's offers with rivals, as run.py picked them (type -> multiple)."""
    info = json.load(open(os.path.join(HERE, "results.json")))["info"]
    return {sc: {k: v["mult"] for k, v in info[sc]["offers"].items()} for sc in F.SCENARIOS}


def one(args):
    setting, sname, offers = args
    mk_ch, cp_ch = SETTINGS[setting]
    cal, years, src = V.scenarios()[sname]
    mk = replace(D, **mk_ch)
    cp = replace(C.CalParams(), **cp_ch)
    mkt, te, rules, trace = V.build(sname, cal, years, src, mk=mk, n=N, key="rivals|sweep", log=None, modes=MODES, cp=cp,
                                    offers=offers)
    fld, summ, seas = V.score(mkt, te, rules, modes=MODES)
    return setting, sname, fld["by_tier"], seas, (len(trace), trace[-1]["converged"])


def main():
    t0 = time.time()
    offers = offers_from_run()
    jobs = [(s, sc, offers[sc]) for s in SETTINGS for sc in F.SCENARIOS]
    got = {}
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        for setting, sname, tiers, seas, rounds in pool.imap_unordered(one, jobs):
            got[setting, sname] = (tiers, seas, rounds)
            print(f"{time.time()-t0:5.0f}s  {setting[:55]:55s} {sname[:42]:42s} rounds {rounds[0]}"
                  f"{'' if rounds[1] else ' NOT SETTLED'}", flush=True)
    res = dict(settings={k: dict(market=v[0], cal_params=v[1]) for k, v in SETTINGS.items()},
               findings=[dict(id=i, text=t) for i, t, _ in F.FINDINGS], n_seasons=N, offers=offers, out={})
    for setting in SETTINGS:
        v = lambda sc, h, what, mode, s=setting: got[s, sc][1][mode][h][what]       # noqa: E731
        verdicts = {}
        for i, text, f in F.FINDINGS:
            verdict, stats = F.judge(f(v))
            verdicts[i] = dict(verdict=verdict, stats=stats)
        tiers = got[setting, F.CUR][0]
        res["out"][setting] = dict(
            findings=verdicts,
            field_current={t: {k: tiers[t][k] for k in ("sitting_fbs_hc", "timing", "hc_still_playing", "barred",
                                                         "hc_playoff", "openings", "left_behind")}
                           for t in tiers},
            rounds={sc: got[setting, sc][2][0] for sc in F.SCENARIOS},
            settled={sc: got[setting, sc][2][1] for sc in F.SCENARIOS},
            ban_cost={h: {mode: float((v(F.BAN, h, "net", mode) - v(F.CUR, h, "net", mode)).mean()) for mode in MODES}
                      for h in F.ALL})
        print(setting, " ".join(f"F{i}:{d['verdict']}" for i, d in verdicts.items()), flush=True)
    res["count"] = {i: {x: sum(res["out"][s]["findings"][i]["verdict"] == x for s in SETTINGS)
                        for x in ("holds", "unclear", "fails")} for i, _, _ in F.FINDINGS}
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "sweep.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("done", f"{res['runtime_s']:.0f}s")


if __name__ == "__main__":
    main()
