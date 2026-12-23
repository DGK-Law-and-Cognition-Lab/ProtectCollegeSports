"""Piece 5, firing: fit the firing decision to real firings. Writes 5_firing/calibration.json, which run.py and
sweep.py read.

Fitted, under current rules:
- keep_extra, one number per school type: each type fires as often as its real tier did from 2021-22 to
  2025-26 (../real_hires/departures.csv; firings from Sep 1 to Jan 31). Exact, by construction.
- lead (one number for the ACC, Big 12, Big Ten and SEC types, one for the rest) and sd_learn: the shares of
  firings in four stretches of the season, by maximum likelihood on a grid. Three numbers, six free shares.

The market and the fit settle together (firing_model.Market.settle): the fit is redone each round.
Firings in the 2026 season so far are not used; run.py reports them as a check.

    python3 5_firing/calibrate.py          # about 5 minutes, two workers
"""
import json
import os
import sys
import time
from dataclasses import asdict, replace
from multiprocessing import Pool

for _var in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_var, "1")

import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import firing_model as F  # noqa: E402

V, C, M, R, base = F.V, F.C, F.M, F.R, F.base
N = int(os.environ.get("N_CAL", 3_000))
N_FIT = 1_000                                     # seasons (x 130 schools) the date shares are fitted on
# stretches of the season: last real day in each (Dec 1 = 0), and the model's firing dates in it
STRETCH = (("Sep 1 - Sep 30", -62), ("Oct 1 - Oct 31", -31), ("Nov 1 - Nov 20", -11), ("Nov 21 on", 61))
POWER = [k for k in F.NAMES if F.TIER[k] != "C"]
GROUPS = {"power": ("A", "B"), "rest": ("C",)}


def stretch_of(day):
    return int(np.searchsorted([s[1] for s in STRETCH], day))


def real_counts(first="2021-22", last="2025-26"):
    n = {g: np.zeros(len(STRETCH)) for g in GROUPS}
    for r in F.departures(first, last):
        if r["kind"] == "fired" and -91 <= r["day"] <= 61:
            n["rest" if r["tier"] == "C" else "power"][stretch_of(r["day"])] += 1
    return n


REAL = real_counts()
DATE_STRETCH = np.array([stretch_of(d) for d in F.DATES])


def fire_dates(mkt, sea, fp, worth, hire_cost, n=N_FIT):
    """Firing dates of the first n seasons under these settings, with keep_extra set so that each type fires at
    its real rate. Returns (keep_extra, date index or -1, type of each program)."""
    p, mp = mkt.p, mkt.mp
    c, dr, ty = sea.c0, sea.draws, sea.types[:n]
    b, S_o = c["res_pct"][:n], c["S_o"][:n]
    _, _, cost, drop = F.firing_costs(mp, fp, b, S_o, {k: dr[k][:n] for k in ("spread", "u_new", "u_step")}, np.asarray(hire_cost)[ty])
    rho, rule = F.shrink(p, fp), F.Rule(p, fp, worth, hire_cost)
    views = np.stack([rho[j] * (c["est"][:n] + fp.sd_learn * dr["walk"][:n, :, j]) for j in range(len(F.DATES))], axis=-1)
    keep, when = [], np.full(b.shape, -1)
    for q, k in enumerate(F.NAMES):
        m = ty == q
        cut = np.stack([np.broadcast_to(rule.cut(np.full(m.sum(), q), j, drop[m]), m.sum()) for j in range(len(F.DATES))], axis=-1)
        room = cut - views[m] - cost[m][:, None]                    # fired on the first date room > keep_extra
        x = np.quantile(room.max(axis=1), 1 - F.FIRED_RATE[F.TIER[k]])
        hit = room > x
        when[m] = np.where(hit.any(axis=1), hit.argmax(axis=1), -1)
        keep.append(float(x))
    return tuple(keep), when, ty


def shares(when, ty):
    out = {}
    for g in GROUPS:
        m = (when >= 0) & np.isin(ty, [q for q, k in enumerate(F.NAMES) if (k in POWER) == (g == "power")])
        n = np.bincount(DATE_STRETCH[when[m]], minlength=len(STRETCH)).astype(float)
        out[g] = n / n.sum()
    return out


LEADS = np.array([0.0003, 0.001, 0.002, 0.004, 0.007, 0.011, 0.016, 0.022, 0.03, 0.045, 0.07])
LEARN = np.array([0.5, 0.65, 0.8, 0.95, 1.1, 1.3, 1.6, 2.0])
GRID_ROUNDS = 6                                   # later rounds hold lead and sd_learn, and refit keep_extra only


def misfit(n, s):
    """Likelihood-ratio distance between real counts n and model shares s (0 = perfect; twice the log-
    likelihood given up)."""
    n, s = np.asarray(n, float), np.asarray(s, float)
    return 2 * float((n * np.log((n / n.sum()).clip(1e-9) / s.clip(1e-4))).sum())


def settings(fp, hi, lo, sl):
    """hi, lo: lead for the power types and the rest."""
    return replace(fp, lead=tuple(float(hi if k in POWER else lo) for k in F.NAMES), sd_learn=float(sl))


def refit(mkt, sea, worth, cost):
    """Best lead and sd_learn on the grid, then keep_extra. Each lead moves only its own group's firing dates,
    so one pass with both leads equal scores both groups at once."""
    fp, ty = mkt.fp, sea.types[:N_FIT]
    mkt.fit_round = getattr(mkt, "fit_round", -1) + 1
    if mkt.fit_round < GRID_ROUNDS:
        best, table = None, []
        for sl in LEARN:
            got = [shares(fire_dates(mkt, sea, settings(fp, x, x, sl), worth, cost)[1], ty) for x in LEADS]
            loss = {g: np.array([misfit(REAL[g], s[g]) for s in got]) for g in GROUPS}
            total = sum(v.min() for v in loss.values())
            table.append([float(sl), float(total)] + [float(LEADS[loss[g].argmin()]) for g in GROUPS])
            if best is None or total < best[0]:
                best = (total, LEADS[loss["power"].argmin()], LEADS[loss["rest"].argmin()], sl)
        fp = settings(fp, *best[1:])
        mkt.profile = table
    keep, when, ty = fire_dates(mkt, sea, fp, worth, cost, n=len(sea.types))
    mkt.fit = dict(shares={g: s.tolist() for g, s in shares(when, ty).items()},
                   first_date={g: float((when[(when >= 0) & m] == 0).mean()) for g, m in
                               (("power", np.isin(ty, [F.NAMES.index(k) for k in POWER])),
                                ("rest", ~np.isin(ty, [F.NAMES.index(k) for k in POWER])))})
    return replace(fp, keep_extra=keep)


def offers(sname):
    """The offers piece 4 settled on under the same rules."""
    out = json.load(open(os.path.join(HERE, "..", "4_rivals", "results.json")))["info"][sname]["offers"]
    return {k: out[k]["mult"] for k in F.NAMES}


def market(sname, fp, mk=None):
    cal, years, _ = V.scenarios()[sname]
    return F.Market(base.Params(), R.RosterParams(), V.money_params(cal, years), C.CalParams(), cal,
                    mk or V.MarketParams(), fp, offers(sname))


def calibrate(fp, n=N, log=print, start=None):
    """fp's settings with keep_extra, lead and sd_learn fitted. start: an earlier fit to begin from."""
    if start is not None:
        fp = replace(fp, keep_extra=start.keep_extra, lead=start.lead, sd_learn=start.sd_learn)
    mkt = market(V.CUR, fp)
    sea = mkt.seasons(n, V._rng("fire|train"), V._rng("fire|train|out"), V._rng("fire|train|fire"))
    rule, field, best, trace = mkt.settle(sea, log=log, refit=refit, min_iter=16)
    return mkt, sea, rule, field, trace


def one(case):
    t0 = time.time()
    fp0 = F.FireParams(lead=(0.01, 0.03, 0.03, 0.03), sd_learn=0.9, slack=case == "spare money first")
    lines = []
    mkt, sea, rule, field, trace = calibrate(fp0, log=lines.append)
    fp = mkt.fp
    fit = {g: dict(real=(REAL[g] / REAL[g].sum()).tolist(), n=REAL[g].tolist(), model=mkt.fit["shares"][g],
                   first_date=mkt.fit["first_date"][g], misfit=misfit(REAL[g], mkt.fit["shares"][g])) for g in GROUPS}
    return case, dict(keep_extra=fp.keep_extra, lead=fp.lead, sd_learn=fp.sd_learn, settings=asdict(fp),
                      stretches=[s[0] for s in STRETCH], fit=fit, profile=mkt.profile, worth=rule.worth.tolist(),
                      hire_cost=rule.hire_cost.tolist(), n_seasons=N, rounds=len(trace), settled=trace[-1]["settled"],
                      runtime_s=time.time() - t0, log=lines)


def main():
    t0 = time.time()
    res = dict(types=F.NAMES, fired_rate=F.FIRED_RATE, other_rate=F.OTHER_RATE)
    with Pool(2) as pool:
        for case, r in pool.imap(one, ["spare money first", "all from players"]):     # run.py explains the two cases
            res[case] = r
            print(case, "keep_extra", np.round(r["keep_extra"], 3), "lead", np.round(r["lead"], 4), "sd_learn", round(r["sd_learn"], 3))
            for g in GROUPS:
                f = r["fit"][g]
                print("  ", g, "real", np.round(f["real"], 2), "model", np.round(f["model"], 2), f"misfit {f['misfit']:.1f}")
            print(f"   {r['rounds']} rounds, settled {r['settled']}, {r['runtime_s']:.0f}s", flush=True)
    json.dump(res, open(os.path.join(HERE, "calibration.json"), "w"), indent=1)
    print(f"done {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
