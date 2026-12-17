"""Piece 0, base: robustness sweep. Which headline results hold as each made-up setting changes?

Each setting is moved one at a time across a range, with everything else at its default. For each value
we check eight headline results (H1-H8: tested in check below, named in figures.py) and record whether
each one holds.
Writes 0_base/sweep.json; 0_base/figures.py draws the map (Figure 10). Reads nothing.

    python3 0_base/sweep.py        # about 10 minutes on one core; runs from any folder
"""
import json
import os
import sys
from dataclasses import replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from base_model import (Params, RaceParams, availability_discount, fit_timing_hirer, simulate_seasons,
                   solve_stopping, evaluate_policy, funding_race, poach_hazard, race_summary)

rng = np.random.default_rng(7)
base = Params()

SETTINGS = [
    ("sd_luck", "Luck in records", [0.4, 0.6, 0.8, 1.0, 1.2]),
    ("sd_inc", "Current school's blind spot", [0.1, 0.2, 0.4, 0.8, 1.6]),
    ("sd_match", "Size of fit", [0.2, 0.35, 0.5, 0.75, 1.0]),
    ("fit_weight", "How much the school values fit", [0.0, 0.5, 1.0, 2.0, 3.0]),
    ("beta_res", "How much money buys wins", [0.3, 0.5, 0.7, 1.0, 1.4]),
    ("gamma_res", "How much money helps matching", [0.0, 0.25, 0.5, 0.75, 1.0]),
    ("retain_cut", "How picky the school is about matching", [-0.5, 0.0, 0.5, 1.0, 1.5]),
    ("p_exogenous", "Departures unrelated to talent", [0.0, 0.05, 0.1, 0.2, 0.3]),
    ("p_early", "Share willing to leave mid-playoff", [0.0, 0.1, 0.25, 0.5, 0.75]),
    ("early_cost", "Cost of a mid-playoff hire", [0.0, 0.08, 0.15, 0.3, 0.6]),
]
# settings that only touch the timing layer: skip the other checks for them
TIMING_ONLY = {"p_early", "early_cost"}

LOW = lambda r: r < -0.43
HIGH = lambda r: r > 0.43


def check(p, name):
    out = {}
    if name not in TIMING_ONLY:
        d_all = availability_discount(p, rng, n=400_000)[2]
        d_low = availability_discount(p, rng, n=600_000, res_mask=LOW)[2]
        d_high = availability_discount(p, rng, n=600_000, res_mask=HIGH)[2]
        out["H1"] = dict(value=round(float(d_all), 3), holds=bool(d_all > 0.02))
        out["H2"] = dict(value=round(float(d_low - d_high), 3), holds=bool(d_low > d_high + 0.02))
        if name != "sd_inc":
            d_sharp = availability_discount(replace(p, sd_inc=0.2), rng, n=400_000)[2]
            d_vague = availability_discount(replace(p, sd_inc=1.0), rng, n=400_000)[2]
            out["H3"] = dict(value=round(float(d_sharp - d_vague), 3), holds=bool(d_sharp > d_vague + 0.02))
        rp = RaceParams()
        o = funding_race(p, rp, rng, n_coaches=80_000)
        haz, _ = poach_hazard(o, max_k=5, n_years=rp.n_years)
        out["H5"] = dict(value=[round(float(h), 3) for h in haz[:3]],
                         holds=bool(haz[0] > 2 * haz[1:].max()))
        # same draws in all four runs; H6 also gives every coach the same history up to the breakout
        race = lambda rho, **kw: race_summary(funding_race(p, RaceParams(rho=rho), np.random.default_rng(77),
                                                           n_coaches=150_000, **kw), rp)
        s0, s5 = race(0.0, rho_before=0.25), race(0.5, rho_before=0.25)
        out["H6"] = dict(value=round(s0["share_poached"] - s5["share_poached"], 3),
                         holds=bool(s5["share_poached"] < s0["share_poached"] - 0.01))
        a0, a5 = race(0.0), race(0.5)
        out["H8"] = dict(value=round(a0["share_poached_all"] - a5["share_poached_all"], 3),
                         holds=bool(a5["share_poached_all"] < a0["share_poached_all"] - 0.01))
        sb = race_summary(o, rp)
        gap = sb["talent_stayed"] - sb["talent_poached"]
        out["H7"] = dict(value=round(float(gap), 3) if np.isfinite(gap) else None,
                         holds=bool(np.isfinite(gap) and gap > 0.05))
    if name in TIMING_ONLY or name in {"sd_luck", "sd_inc", "fit_weight", "gamma_res"}:
        hirer = fit_timing_hirer(p, rng, n_seasons=8_000)
        seasons = simulate_seasons(p, 8_000, rng)
        talent = {}
        for D in (2.5, 6.5):
            q = replace(p, deadline_week=D)
            rule = solve_stopping(q, hirer, rng, n_seasons=10_000)
            talent[D] = evaluate_policy(q, hirer, seasons, "optimal", rule)["theta"].mean()
        out["H4"] = dict(value=round(float(talent[6.5] - talent[2.5]), 3),
                         holds=bool(talent[6.5] > talent[2.5] + 0.02))
    return out


def compute():
    results = {}
    for key, label, values in SETTINGS:
        results[key] = {"label": label, "default": getattr(base, key), "values": values, "checks": []}
        for v in values:
            r = check(replace(base, **{key: v}), key)
            results[key]["checks"].append(r)
            print(key, v, {h: x["holds"] for h, x in r.items()}, flush=True)

    with open(os.path.join(HERE, "sweep.json"), "w") as f:
        json.dump(results, f, indent=1)
    return results


if __name__ == "__main__":
    compute()
    print("wrote", os.path.join(HERE, "sweep.json"))
