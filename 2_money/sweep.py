"""Piece 2, money: robustness sweep. Each made-up money setting is moved across five values, everything
else at default; each hiring school re-picks its offer at every setting (money_model.best_offer).
Writes 2_money/sweep.json; 2_money/figures.py draws the map (M8).

    python3 2_money/sweep.py        # about 30-45 minutes on 4 cores (JOBS=4)
"""
import json
import os
import sys
import time
import zlib
from dataclasses import replace
from multiprocessing import Pool

# One math thread per worker, as run_all.sh sets. Run directly without it, each worker started about 12
# OpenBLAS threads and the money sweep ran about 3 times slower (Dec 15). Must come before numpy is imported;
# a value already set in the shell wins.
for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import money_model as M  # noqa: E402

base, R = M.base, M.R
N = 4_000

SWEEP = {
    "v_a": ("What player money buys (default 0.6)", [0.3, 0.45, 0.6, 0.9, 1.2]),
    "bo_mult": ("Buyout size, years of salary (default 2)", [0.0, 1.0, 2.0, 3.0, 4.0]),
    "keep_hi": ("Rich school's counteroffer per unit of value, $M (default 8)", [4.0, 6.0, 8.0, 11.0, 14.0]),
    "match_share": ("Share of player money a school will divert to match (default 0.5)", [0.25, 0.375, 0.5, 0.75, 1.0]),
    "donor_hi": ("Booster money for coaches at the richest school, $M (default 15)", [5.0, 10.0, 15.0, 20.0, 30.0]),
    "stay_sd": ("Coach's own wish to stay, spread (default 0.4)", [0.0, 0.2, 0.4, 0.6, 0.8]),
    "follow_gap_sd": ("How fast followers fall off down the ladder (default 0.15)", [0.05, 0.1, 0.15, 0.3, 0.6]),
    "pool_hi": ("School's own football pay money at the top, $M (default 38)", [20.0, 29.0, 38.0, 50.0, 65.0]),
}

FINDINGS = [
    ("F1", "Lemons sit in near-peer moves: gap 0-0.25 discount beats gap 0.25+ by 0.05+ (rich hirer)"),
    ("F2", "Waiting pays more the richer the hirer: value of waiting, top minus poor, 0.03+"),
    ("F3", "Rich hirers take playoff coaches far more: share, top minus poor, 0.3+"),
    ("F4", "Act's money rules (Sec. 114) lower the top hirer's offer and its hire's talent (0.03+)"),
    ("F5", "Money rarely changes who to hire: same pick 85%+ (middle hirer)"),
    ("F6", "Most hires come from poorer schools: 75%+ (middle hirer)"),
    ("F7", "What-if: also capping donations (not in the Act) would cut the top hire's talent further (0.01+)"),
    # Added Dec 15 with the $13M salary ceiling on offers: the top school then offers the cap under both rules, so F4 tests a
    # school whose offer cannot fall. F8 asks the same question of the rich school, where the main run finds it.
    ("F8", "Act's money rules (Sec. 114) lower the rich hirer's offer and its hire's talent (0.03+)"),
]


def run_one(args):
    key, val = args
    seed = zlib.crc32(f"{key}={val}".encode())
    rng = np.random.default_rng(seed)
    p, rp = base.Params(), R.RosterParams()
    mp = replace(M.MoneyParams(), **({key: val} if key else {}))
    pick = lambda m, b: M.best_offer(p, rp, m, b, [seed, 7, int(100 * b)], N)   # (multiple, table)
    out = {}
    m_rich, t_rich = pick(mp, 0.8)
    g = M.availability_by_gap(p, rp, mp, M.Hirer(0.8, m_rich), rng, n=300_000)
    near, far = g["bins"][2]["disc"], g["bins"][3]["disc"]
    far = 0.0 if far != far else far
    out["F1"] = (near - far) if near == near else np.nan
    m_poor, _ = pick(mp, 0.2)
    m_cur, t_cur = pick(mp, 0.97)
    tp = M.summarise(M.run_timing(p, rp, mp, M.Hirer(0.2, m_poor), rng, N))
    tt = M.summarise(M.run_timing(p, rp, mp, M.Hirer(0.97, m_cur), rng, N))
    out["F2"] = tt["value_of_waiting_option"] - tp["value_of_waiting_option"]
    out["F3"] = tt["optimal"]["share_playoff_coach"] - tp["optimal"]["share_playoff_coach"]
    m_lim, t_lim = pick(M.pcsa(mp, cap_donations=True), 0.97)   # what-if, not in the Act
    m_all, t_all = pick(M.pcsa(mp), 0.97)                        # the Act as written
    th = lambda t, m: t[m]["theta"]
    out["F4"] = th(t_cur, m_cur) - th(t_all, m_all) if m_all < m_cur else 0.0
    out["F4_mults"] = [m_cur, m_lim, m_all]
    out["F7"] = th(t_all, m_all) - th(t_lim, m_lim)
    m_mid, _ = pick(mp, 0.5)
    d = M.dec1_choice(p, rp, mp, M.Hirer(0.5, m_mid), rng, N)
    out["F5"] = d["same_pick"]
    a = d["aware"]
    out["F6"] = float((a["b_old"][a["ok"]] < 0.5).mean())
    m_rall, t_rall = pick(M.pcsa(mp), 0.8)                       # rich school, the Act as written
    out["F8"] = th(t_rich, m_rich) - th(t_rall, m_rall) if m_rall < m_rich else 0.0
    out["F8_mults"] = [m_rich, m_rall]
    out["mults"] = dict(poor=m_poor, middle=m_mid, rich=m_rich, top=m_cur)
    return key, val, out


def passes(f, v):
    if v is None or v != v:
        return None
    return {"F1": v >= 0.05, "F2": v >= 0.03, "F3": v >= 0.3, "F4": v >= 0.03,
            "F5": v >= 0.85, "F6": v >= 0.75, "F7": v >= 0.01, "F8": v >= 0.03}[f]


def main():
    t0 = time.time()
    jobs = [(None, None)] + [(k, v) for k, (_, vals) in SWEEP.items() for v in vals
                             if v != getattr(M.MoneyParams(), k)]
    with Pool(int(os.environ.get("JOBS", 3))) as pool:
        res = pool.map(run_one, jobs)
    default = [r for r in res if r[0] is None][0][2]
    table = {}
    for k, (label, vals) in SWEEP.items():
        table[k] = dict(label=label, values=vals, results=[])
        for v in vals:
            r = default if v == getattr(M.MoneyParams(), k) else [x for x in res if x[0] == k and x[1] == v][0][2]
            table[k]["results"].append(dict(r))
    out = dict(findings=FINDINGS, default=default, table=table, seasons=N, runtime_s=time.time() - t0)
    with open(os.path.join(HERE, "sweep.json"), "w") as f:
        json.dump(out, f, indent=1, default=float)
    print("done", time.time() - t0)


if __name__ == "__main__":
    main()
