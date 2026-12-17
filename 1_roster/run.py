"""Piece 1, roster: every simulation behind Figures R1-R4. Writes 1_roster/results.json; 1_roster/figures.py
draws the figures from it. Reads nothing.

    python3 1_roster/run.py        # under a minute on one core (a few minutes on a busy machine); runs from any folder

results.json also holds, under "plot_data", the exact (unrounded) values the figures draw.
"""
import json
import os
import sys
from dataclasses import replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import roster_model as rm  # noqa: E402

SEED = 2027
N = 20_000


def clean(x):
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [clean(v) for v in x]
    if isinstance(x, (np.floating, float)):
        return None if not np.isfinite(x) else round(float(x), 4)
    if isinstance(x, (np.integer,)):
        return int(x)
    return x


p = rm.base.Params()
rp = rm.RosterParams()
results = {"roster_params": clean(rp.__dict__)}
# exact values behind the figures, for anything stored below only rounded or not at all
plot = {"week_labels": list(rm.WEEK_LABELS), "portal_open": rm.PORTAL_OPEN, "portal_close": rm.PORTAL_CLOSE}

# ---------------------------------------------------------------------------
# R1: what hiring later costs in players, by date (average coach)
# ---------------------------------------------------------------------------
days = np.arange(0, 57)
pa = np.full(days.shape, 0.5)
res_pct = np.full(days.shape, 0.5)
_, parts_np = rm.roster_value(rp, days, pa, res_pct, np.zeros(days.shape, int))
_, parts_sf = rm.roster_value(rp, days, pa, res_pct, np.full(days.shape, 3))
total_np = sum(parts_np.values())
total_sf = sum(parts_sf.values())
old = p.cost_per_week * days / 7 + p.cost_jump / (1 + np.exp(-(days / 7 - 4.57) / p.deadline_width))
steady = rp.cost_per_week * days / 7
results["r1_value_by_date"] = clean(dict(
    day=days.tolist(), non_playoff=(total_np - steady).tolist(), semifinal=(total_sf - steady).tolist(),
    old_cost=(-old).tolist()))
plot["r1"] = dict(day=days.tolist(), non_playoff=(total_np - steady).tolist(),
                  semifinal=(total_sf - steady).tolist(), old_cost=(-old).tolist())

# ---------------------------------------------------------------------------
# R2: when to hire, roster-aware vs the old fixed-cost logic
# ---------------------------------------------------------------------------
rng = np.random.default_rng(SEED)
timing = rm.run_timing(p, rp, rng, N)
st = rm.summarise_timing(timing)
results["r2_timing"] = clean(st)
for pol in ("optimal", "blind"):
    r = timing[pol]
    results["r2_timing"][pol]["round_of_hire"] = clean(
        [float((r["round"] == k).mean()) for k in range(5)])
    jan5 = r["week"] == 5
    results["r2_timing"][pol]["jan5_round_mix"] = clean(
        [float((r["round"][jan5] == k).mean()) if jan5.any() else 0.0 for k in range(5)])
plot["r2"] = {k: dict(share_by_week=[float(v) for v in st[k]["share_by_week"]],
                      theta=float(st[k]["theta"]), net=float(st[k]["net"]))
              for k in ("optimal", "blind", "now", "wait")}

# ---------------------------------------------------------------------------
# R3: the availability discount, split into talent and roster
# ---------------------------------------------------------------------------
cases = [("Appeal tied\nto talent", replace(rp, app_talent=0.8, app_fit=0.0)),
         ("Mixed\n(default)", rp),
         ("Appeal tied\nto fit", replace(rp, app_talent=0.0, app_fit=0.8)),
         ("Appeal unrelated\nto either", replace(rp, app_talent=0.0, app_fit=0.0))]
r3 = {}
for lab, rpx in cases:
    d = rm.availability_discount(p, rpx, np.random.default_rng(SEED + 3), n=1_500_000)
    r3[lab.replace("\n", " ")] = d
results["r3_availability_discount"] = clean(r3)
plot["r3"] = {lab: {k: float(d[k]) for k in ("theta_all", "theta_get", "roster_all", "roster_get")}
              for lab, d in r3.items()}

# ---------------------------------------------------------------------------
# R4: who to hire, and the value of seeing how players feel about a coach
# ---------------------------------------------------------------------------
noises = [np.inf, 2.0, 1.0, 0.5, 0.25, 0.0]
r4 = []
for sd in noises:
    w = rm.who_to_hire(p, replace(rp, sd_app_signal=sd), np.random.default_rng(SEED + 4), N)
    r4.append(dict(signal_sd=sd, same_pick=w["same_pick"],
                   gain=float(w["roster-aware"]["net"].mean() - w["talent-only"]["net"].mean()),
                   talent_given_up=float(w["talent-only"]["theta"].mean() - w["roster-aware"]["theta"].mean()),
                   roster_gained=float(w["roster-aware"]["roster"].mean() - w["talent-only"]["roster"].mean()),
                   res_shift=float(w["roster-aware"]["res"].mean() - w["talent-only"]["res"].mean()),
                   follow_roster=float(w["roster-aware"]["follow"].mean()),
                   follow_talent=float(w["talent-only"]["follow"].mean()),
                   appeal_roster=float(w["roster-aware"]["appeal"].mean()),
                   appeal_talent=float(w["talent-only"]["appeal"].mean())))
results["r4_who_to_hire"] = clean(r4)
plot["r4"] = [{k: float(r[k]) for k in ("same_pick", "gain", "talent_given_up", "roster_gained")} for r in r4]

results["plot_data"] = plot

with open(os.path.join(HERE, "results.json"), "w") as f:
    json.dump(results, f, indent=1)
print(json.dumps({k: v for k, v in results.items() if k not in ("r1_value_by_date", "plot_data")}, indent=1))
