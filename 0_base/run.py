"""Piece 0, base: every simulation behind Figures 1-9. Writes 0_base/results.json; 0_base/figures.py draws
the figures from it. Reads nothing.

    python3 0_base/run.py          # about 4-5 minutes on one core (longer on a busy machine); runs from any folder

results.json also holds, under "plot_data", the exact (unrounded) values the figures draw, and under
"t04_same_record" the one number thread-figures/thread_figures.py needs for Figure t04.
"""
import json
import os
import sys
from dataclasses import replace, asdict

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from base_model import (Params, RaceParams, WEEK_LABELS, draw_coaches, availability_discount, adjusted_estimate,
                   hire_from_pool, roster_cost, fit_timing_hirer, simulate_seasons,
                   solve_stopping, evaluate_policy, quality_by_week, funding_race,
                   poach_hazard, race_summary)

SEED = 2026

results = {"params": asdict(Params()), "race_params": asdict(RaceParams())}
# exact values behind the figures, for anything stored below only rounded or not at all
plot = {"week_labels": list(WEEK_LABELS)}
p = Params()

# ---------------------------------------------------------------------------
# Figure 1: same record, different talent (all vs gettable), by resources
# ---------------------------------------------------------------------------
rng = np.random.default_rng(SEED)
c = draw_coaches(p, 2_000_000, rng)
bins = np.linspace(-2, 4.5, 14)
fig1 = {}
plot["fig1"] = {}
for label, mask in [("Low-resource programs (bottom third)", c["res"] < -0.43),
                    ("High-resource programs (top third)", c["res"] > 0.43)]:
    k = mask & c["avail"]
    rec, th, same = c["record"][k], c["theta"][k], adjusted_estimate(p, c["record"][k], c["res"][k])
    mids = 0.5 * (bins[1:] + bins[:-1])
    idx = np.digitize(rec, bins) - 1
    all_m = np.array([same[idx == i].mean() if (idx == i).sum() > 200 else np.nan for i in range(len(mids))])
    av_m = np.array([th[idx == i].mean() if (idx == i).sum() > 200 else np.nan for i in range(len(mids))])
    fig1[label] = {"record_bin_mid": mids.round(2).tolist(), "same_record_and_budget": np.round(all_m, 3).tolist(),
                   "gettable": np.round(av_m, 3).tolist()}
    plot["fig1"][label] = {"record_bin_mid": mids.tolist(), "same_record_and_budget": all_m.tolist(),
                           "gettable": av_m.tolist()}
results["fig1"] = fig1

# ---------------------------------------------------------------------------
# Figure 2: availability discount among top records, by resources and gamma
# ---------------------------------------------------------------------------
terciles = [("Low", lambda r: r < -0.43), ("Middle", lambda r: (r >= -0.43) & (r <= 0.43)),
            ("High", lambda r: r > 0.43)]
gammas = [0.0, 0.5, 1.0]
fig2 = {}
plot["fig2"] = {}
for j, g in enumerate(gammas):
    q = replace(p, gamma_res=g)
    cc = draw_coaches(q, 2_000_000, rng)
    cut = np.quantile(cc["record"], 0.9)
    disc = []
    for name, f in terciles:
        k = f(cc["res"]) & (cc["record"] >= cut)
        k &= cc["avail"]
        disc.append((adjusted_estimate(q, cc["record"][k], cc["res"][k]) - cc["theta"][k]).mean())
    fig2[f"gamma={g}"] = dict(zip([t[0] for t in terciles], np.round(disc, 3).tolist()))
    plot["fig2"][f"gamma={g}"] = dict(zip([t[0] for t in terciles], [float(d) for d in disc]))
results["fig2_discount_by_resources"] = fig2

# ---------------------------------------------------------------------------
# Figure 3: discount vs incumbent's information, for three levels of luck
# ---------------------------------------------------------------------------
sd_incs = np.array([0.05, 0.2, 0.4, 0.6, 0.8, 1.0, 1.4, 2.0, 3.0])
fig3 = {}
plot["fig3"] = {}
for j, luck in enumerate([0.4, 0.8, 1.2]):
    ds = [availability_discount(replace(p, sd_inc=s, sd_luck=luck), rng, n=600_000)[2] for s in sd_incs]
    fig3[f"sd_luck={luck}"] = np.round(ds, 3).tolist()
    plot["fig3"][f"sd_luck={luck}"] = [float(d) for d in ds]
fig3["sd_inc"] = sd_incs.tolist()
results["fig3_discount_vs_incumbent_info"] = fig3

# ---------------------------------------------------------------------------
# Figure 4: winner's curse - what each kind of AD expects vs gets
# ---------------------------------------------------------------------------
hp = hire_from_pool(p, rng, n_seasons=40_000)
results["fig4_winners_curse"] = {k: v for k, v in hp.items()}

# ---------------------------------------------------------------------------
# Timing layer (Figures 5 and 6)
# ---------------------------------------------------------------------------
hirer = fit_timing_hirer(p, rng, n_seasons=30_000)
results["timing_posterior_r2_by_group"] = {int(k): round(float(v), 3) for k, v in hirer.r2.items()}
best_free, best_get, best_get_early, best_overall = quality_by_week(p, rng, n_seasons=30_000)
weeks = np.arange(len(WEEK_LABELS))
deadlines = [2.5, 3.5, 4.5, 5.5, 6.5]

results["fig5"] = {"best_free_by_week": best_free.round(3).tolist(),
                   "best_gettable_by_week": best_get.round(3).tolist(),
                   "best_gettable_incl_mid_playoff_by_week": best_get_early.round(3).tolist(),
                   "best_overall": round(float(best_overall), 3)}
tt = np.linspace(0, 7, 200)
plot["fig5"] = {"best_free_by_week": best_free.tolist(),
                "best_gettable_by_week": best_get.tolist(),
                "best_gettable_incl_mid_playoff_by_week": best_get_early.tolist(),
                "best_overall": float(best_overall),
                # the assumed cost of waiting (no randomness), by week, for three deadlines
                "roster_cost_week": tt.tolist(),
                "roster_cost_by_deadline": {str(D): roster_cost(replace(p, deadline_week=D), tt).tolist()
                                            for D in [2.5, 4.5, 6.5]}}

seasons = simulate_seasons(p, 30_000, rng)


def run_policies(q):
    rule = solve_stopping(q, hirer, rng, n_seasons=30_000)
    res = {pol: evaluate_policy(q, hirer, seasons, pol, rule) for pol in ["optimal", "now", "wait"]}
    o = res["optimal"]
    return dict(
        hire_week_share=(np.bincount(o["week"], minlength=len(weeks)) / len(o["week"])).round(3).tolist(),
        playoff_hire_share=round(float((o["round"] > 0).mean()), 3),
        mid_playoff_hire_share=round(float(o["mid_playoff"].mean()), 3),
        hire_after_dec1_share=round(float((o["week"] > 0).mean()), 3),
        gain_from_waiting=round(float(o["net"].mean() - res["now"]["net"].mean()), 4),
        **{f"{pol}_talent": round(float(r["theta"].mean()), 3) for pol, r in res.items()},
        **{f"{pol}_net": round(float(r["net"].mean()), 3) for pol, r in res.items()},
    )


timing = {D: run_policies(replace(p, deadline_week=D)) for D in deadlines}
results["fig6_deadline_sweep"] = {str(k): v for k, v in timing.items()}

# ---------------------------------------------------------------------------
# Figure 7: roster-cost sweep and the break-even point
# ---------------------------------------------------------------------------
jumps = np.round(np.arange(0, 0.81, 0.05), 2)
sweep = {}
for cj in jumps:
    # scale the whole cost curve together (default: jump 0.4, 0.02 a week)
    sweep[float(cj)] = run_policies(replace(p, cost_jump=float(cj), cost_per_week=0.05 * float(cj)))
gain = np.array([sweep[float(cj)]["gain_from_waiting"] for cj in jumps])
below = np.where(gain < 0.01)[0]
break_even = float(jumps[below[0]]) if len(below) else None
results["fig7_roster_cost_sweep"] = {"cost_jump": jumps.tolist(), "by_cost": {str(k): v for k, v in sweep.items()},
                                     "break_even_cost_jump": break_even,
                                     "break_even_rule": "first cost at which the option to wait is worth < 0.01 SD"}

# ---------------------------------------------------------------------------
# Figure 8: the funding race (baseline)
# ---------------------------------------------------------------------------
rhos_line = [0.0, 0.1, 0.25, 0.5]
race = {}
plot["fig8"] = {}
K = 5
for j, rho in enumerate(rhos_line):
    rp = RaceParams(rho=rho)
    out = funding_race(p, rp, rng, n_coaches=300_000)
    haz, nrisk = poach_hazard(out, max_k=K, n_years=rp.n_years)
    b = out["breakout"]
    idx = np.where((b >= 0) & (b <= rp.n_years - 7))[0]
    path = np.stack([out["res_path"][idx, b[idx] + k] for k in range(7)], axis=1).mean(axis=0)
    race[rho] = {"hazard_by_offseason": haz.round(4).tolist(), "n_at_risk": nrisk.tolist(),
                 "budget_after_breakout": path.round(3).tolist()}
    plot["fig8"][str(rho)] = {"hazard_by_offseason": haz.tolist(), "budget_after_breakout": path.tolist()}
rhos = np.array([0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.4, 0.5, 0.7])
# same random draws at every rho; "fair" also gives every coach the same history up to the breakout
summ = [race_summary(funding_race(p, RaceParams(rho=r), np.random.default_rng(SEED + 8), n_coaches=200_000),
                     RaceParams(rho=r), K) for r in rhos]
fair = [race_summary(funding_race(p, RaceParams(rho=r), np.random.default_rng(SEED + 8), n_coaches=200_000,
                                  rho_before=0.25), RaceParams(rho=r), K) for r in rhos]
results["fig8_funding_race"] = {"by_rho_lines": {str(k): v for k, v in race.items()}, "rho_grid": rhos.tolist(),
                                "summary_by_rho": summ, "summary_same_history": fair}

# ---------------------------------------------------------------------------
# Figure 9: relax each funding-race simplification on its own
# ---------------------------------------------------------------------------
variants = {
    "memory": [("Looks back 1 season", dict(memory=1)), ("2 seasons (baseline)", {}),
               ("3 seasons", dict(memory=3)), ("4 seasons", dict(memory=4))],
    "knowledge": [("Knows him well from day one (baseline)", {}),
                  ("Starts vague, learns each season", dict(incumbent_learns=True))],
    "budget": [("Straight line (baseline)", {}), ("Big seasons add less", dict(budget_shape="diminishing")),
               ("Winning adds, losing cuts nothing", dict(budget_shape="wins_only"))],
}
relax = {}
summary_rows = []
plot["fig9"] = {"hazard": {}}
for key, vlist in variants.items():
    relax[key] = {}
    plot["fig9"]["hazard"][key] = {}
    for j, (lab, kw) in enumerate(vlist):
        rp = RaceParams(**kw)
        out = funding_race(p, rp, rng, n_coaches=300_000)
        haz, _ = poach_hazard(out, max_k=K, n_years=rp.n_years)
        s_ = race_summary(out, rp, K)
        relax[key][lab] = dict(hazard=haz.round(4).tolist(), **{k: round(v, 3) for k, v in s_.items()},
                               breakout_share=round(float((out["breakout"] >= 0).mean()), 3))
        plot["fig9"]["hazard"][key][lab] = haz.tolist()
        if kw:
            summary_rows.append((lab, s_))
        elif key == "memory":
            summary_rows.insert(0, ("Baseline", s_))
results["fig9_funding_race_relaxed"] = relax
# rows of the bottom-right panel, top to bottom: each change on its own, next to the baseline
plot["fig9"]["summary_rows"] = [[lab, s_] for lab, s_ in summary_rows]

results["plot_data"] = plot

# ---------------------------------------------------------------------------
# Thread figure t04 (thread-figures/thread_figures.py): one availability
# discount on a large sample. It has its own random numbers and runs last,
# so it cannot change any number above.
# ---------------------------------------------------------------------------
t04_all, t04_get, t04_gap = availability_discount(p, np.random.default_rng(20261209), n=3_000_000)
results["t04_same_record"] = {"all": float(t04_all), "gettable": float(t04_get), "gap": float(t04_gap)}


def to_py(o):
    if isinstance(o, dict):
        return {str(k): to_py(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [to_py(v) for v in o]
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    return o


with open(os.path.join(HERE, "results.json"), "w") as f:
    json.dump(to_py(results), f, indent=2)
print(json.dumps(to_py({k: v for k, v in results.items() if k not in ("params", "race_params", "plot_data")}),
                 indent=1)[:6000])
