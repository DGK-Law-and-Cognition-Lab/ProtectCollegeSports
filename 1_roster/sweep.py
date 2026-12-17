"""Piece 1, roster: robustness sweep. Move one made-up setting at a time across five values (everything
else at default) and check six headline results (R1-R6: tested in evaluate below, named in figures.py).
Writes 1_roster/sweep.json; 1_roster/figures.py draws the map (R5). Reads nothing.

    python3 1_roster/sweep.py      # about 20-30 minutes on one core; runs from any folder
"""
import json
import os
import sys
from dataclasses import replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import roster_model as rm  # noqa: E402

N = 6_000
SWEEP = {
    "app_talent":   [0.0, 0.2, 0.4, 0.6, 0.8],
    "app_fit":      [0.0, 0.2, 0.4, 0.6, 0.8],
    "roster_scale": [0.25, 0.5, 1.0, 1.5, 2.0],
    "loss_blind":   [0.0, 0.15, 0.30, 0.45, 0.60],
    "loss_coach":   [0.0, 0.125, 0.25, 0.375, 0.50],
    "gain_in":      [0.0, 0.15, 0.30, 0.45, 0.60],
    "follow":       [0.0, 0.125, 0.25, 0.375, 0.50],
    "market_tau":   [2.0, 4.0, 7.0, 14.0, 28.0],
    "follow_late":  [0.0, 0.15, 0.30, 0.60, 1.0],
}


def evaluate(rp, seed):
    p = rm.base.Params()
    rng = np.random.default_rng(seed)
    s = rm.summarise_timing(rm.run_timing(p, rp, rng, N))
    w = rm.who_to_hire(p, rp, rng, N)
    ws = rm.who_to_hire(p, replace(rp, sd_app_signal=0.5), rng, N)
    d = rm.availability_discount(p, rp, rng, n=300_000)
    opt = s["optimal"]
    m = dict(
        share_by_jan5=sum(opt["share_by_week"][:6]),
        share_jan5=opt["share_by_week"][5],
        cost_ignoring=s["cost_of_ignoring_roster"],
        roster_gap=d["roster_all"] - d["roster_get"],
        res_shift=float(w["roster-aware"]["res"].mean() - w["talent-only"]["res"].mean()),
        signal_gain=float(ws["roster-aware"]["net"].mean() - ws["talent-only"]["net"].mean()),
        signal_same=ws["same_pick"],
        value_wait=s["value_of_waiting_option"],
    )
    m["holds"] = dict(
        R1=m["share_by_jan5"] >= 0.90,
        R2=m["share_jan5"] >= 0.20,
        R3=m["cost_ignoring"] >= 0.01,
        R4=m["roster_gap"] >= 0.02,
        R5=m["res_shift"] >= 0.05,
        R6=m["signal_gain"] >= 0.02,
    )
    return m


def run():
    base_rp = rm.RosterParams()
    out = {"defaults": vars(base_rp) if hasattr(base_rp, "__dict__") else {}, "sweep": {}}
    out["defaults"] = {k: (None if isinstance(v, float) and not np.isfinite(v) else v)
                       for k, v in base_rp.__dict__.items()}
    seed = 100
    for name, vals in SWEEP.items():
        out["sweep"][name] = []
        for v in vals:
            seed += 1
            rp = replace(base_rp, **{name: v})
            if name in ("app_talent", "app_fit") and rp.app_talent**2 + rp.app_fit**2 > 1:
                continue
            m = evaluate(rp, seed)
            m = {k: (bool(x) if isinstance(x, (bool, np.bool_)) else x) for k, x in m.items()}
            m["holds"] = {k: bool(x) for k, x in m["holds"].items()}
            out["sweep"][name].append(dict(value=v, **m))
            print(name, v, {k: round(x, 3) for k, x in m.items() if isinstance(x, float)}, m["holds"], flush=True)
        with open(os.path.join(HERE, "sweep.json"), "w") as f:
            json.dump(out, f, indent=1)
    return out


if __name__ == "__main__":
    run()
    print("wrote", os.path.join(HERE, "sweep.json"))
