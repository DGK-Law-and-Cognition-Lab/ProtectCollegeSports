"""
Roster extension of the coaching-search model (piece 1 of 4).

A hire is now worth the coach's talent PLUS what happens to the players:

  * players at the hiring school who leave before a coach is named
    ("blind" departures during the regular portal window),
  * players at the hiring school who leave because they don't take to the
    new coach (they can always do this: the head-coach-change window opens
    five days after the hire and runs 15 days),
  * transfers the new coach brings in from the open portal market (worth
    less the later he arrives, because the market clears),
  * players who follow the coach from his old school.

How much players like a coach is his "player appeal". It can be tied to his
talent, to his fit at his current school, or to neither (settings below).

Dates used (2026-27, verified Dec 14, 2026; see ../roster/RESULTS.md):
  regular FBS portal window   Jan 4-13, 2027 (10 days, first business day after Jan 1)
  coaching-change window      15 days, starting 5 days after a new head coach is hired
  postseason exception        5 days after a team's last game
  CFP                         R1 Dec 18-19, QF Dec 30 / Jan 1, SF Jan 14-15, final Jan 25

The core of the old model (talent, fit, records, the current school's
matching decision, the 12-team playoff) is reused unchanged from ../0_base/base_model.py.
All roster settings are made up. Units: SD of coaching talent.
"""
import os
import sys
from dataclasses import dataclass, replace

import numpy as np
from scipy.stats import norm

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "0_base"))
import base_model as base  # noqa: E402

# ----------------------------------------------------------------------------
# Calendar (weekly grid, moved to the real 2026-27 CFP dates)
# ----------------------------------------------------------------------------
WEEK_LABELS = ["Dec 1", "Dec 8", "Dec 15", "Dec 22", "Dec 29", "Jan 5", "Jan 12", "Jan 19", "Jan 26"]
T_LAST = len(WEEK_LABELS) - 1
DAY = 7 * np.arange(T_LAST + 1)          # days after Dec 1
# Week a coach becomes free, by how his season ended:
# 0 no playoff | 1 lost R1 (Dec 18-19) | 2 lost QF (Dec 30/Jan 1) | 3 lost SF (Jan 14-15) | 4 finalist (Jan 25)
FREE_WEEK = np.array([0, 3, 5, 7, 8])
ROUNDS_DONE = np.array([0, 0, 0, 1, 1, 2, 2, 3, 4])
PORTAL_OPEN = 34   # Jan 4 (days after Dec 1)
PORTAL_LEN = 10    # Jan 4-13
PORTAL_CLOSE = PORTAL_OPEN + PORTAL_LEN - 1  # Jan 13


@dataclass(frozen=True)
class RosterParams:
    # --- player appeal: how much players take to a coach (standardised, SD 1) ---
    app_talent: float = 0.4   # loading on his talent
    app_fit: float = 0.4      # loading on his fit at his current school (fit stays behind
                              #   when he moves, but the players who liked him can follow)
    # --- size of the roster effects, in SD of coaching talent ---
    roster_scale: float = 1.0  # multiplies every roster term (0 = the roster doesn't matter)
    loss_blind: float = 0.30   # loss if no coach is named for the whole regular window
    loss_coach: float = 0.25   # loss from players who don't take to the coach,
                               #   times (1 - appeal percentile)
    gain_in: float = 0.30      # value of portal transfers a coach in place on Jan 4 brings in,
                               #   times appeal percentile
    market_tau: float = 7.0    # days for the uncommitted portal market to fall by ~63% after Jan 4
    follow: float = 0.25       # value of followers from his old school, times appeal
                               #   percentile times his old school's resource percentile
    follow_late: float = 0.30  # share of followers lost when he is hired after Jan 13 and his
                               #   players have no postseason exception left (they must wait
                               #   for their old school to hire, then 5 more days)
    cost_per_week: float = 0.02  # steady cost of each week without a coach (staff, recruiting)
    sd_app_signal: float = np.inf  # noise in what the hirer can see of appeal (inf = nothing)


# ----------------------------------------------------------------------------
# Seasons
# ----------------------------------------------------------------------------
def simulate_seasons(p, rp, n_seasons, rng):
    c = base.draw_coaches(p, (n_seasons, p.n_programs), rng)
    order = np.argsort(-c["record"], axis=1)
    rows = np.arange(n_seasons)[:, None]
    seeded = order[:, :p.n_playoff]
    rnd = np.zeros_like(c["record"], dtype=int)
    rnd[rows, seeded] = base.run_playoff(p, c["strength"][rows, seeded], rng)
    c["round"] = rnd
    c["free_week"] = FREE_WEEK[rnd]
    c["willing_early"] = (rnd > 0) & (rng.random(rnd.shape) < p.p_early)
    rest = max(0.0, 1 - rp.app_talent**2 - rp.app_fit**2)
    a = (rp.app_talent * c["theta"] / p.sd_talent + rp.app_fit * c["m"] / p.sd_match
         + np.sqrt(rest) * rng.normal(size=rnd.shape))
    c["appeal"] = a
    c["pa"] = norm.cdf(a)                         # appeal percentile, 0-1
    c["res_pct"] = norm.cdf(c["res"])             # old school's resource percentile
    c["signal"] = (a + rng.normal(0, rp.sd_app_signal, rnd.shape)
                   if np.isfinite(rp.sd_app_signal) else np.zeros(rnd.shape))
    return c


def info_group(c, t):
    rnd, free = c["round"], c["free_week"]
    alive = (rnd > 0) & (free > t)
    return np.where(alive, 10 + ROUNDS_DONE[t], rnd), alive


# ----------------------------------------------------------------------------
# Roster value of hiring a coach on a given day
# ----------------------------------------------------------------------------
def timing_terms(day):
    """u = share of the regular portal window that passes with no coach named."""
    day = np.asarray(day, dtype=float)
    u = np.clip((day - PORTAL_OPEN) / PORTAL_LEN, 0, 1)
    return u


def market_left(rp, day):
    day = np.asarray(day, dtype=float)
    return np.where(day <= PORTAL_OPEN, 1.0, np.exp(-(day - PORTAL_OPEN) / rp.market_tau))


def follow_access(rp, day, rnd):
    late = (np.asarray(day) > PORTAL_CLOSE) & (rnd < 3)   # SF losers / finalists keep a 5-day exception
    return np.where(late, 1 - rp.follow_late, 1.0)


def roster_value(rp, day, pa, res_pct, rnd):
    """Roster value (in talent SD) of a hire on `day`, given appeal percentile pa.
    Linear in pa, so the hirer can plug in E[pa]."""
    u = timing_terms(day)
    M = market_left(rp, day)
    acc = follow_access(rp, day, rnd)
    parts = dict(
        blind=-rp.loss_blind * u * np.ones_like(pa),
        dislike=-rp.loss_coach * (1 - pa),
        inbound=rp.gain_in * pa * M,
        follow=rp.follow * pa * res_pct * acc,
    )
    total = rp.roster_scale * sum(parts.values())
    return total, {k: rp.roster_scale * v for k, v in parts.items()}


# ----------------------------------------------------------------------------
# The hirer: E[talent] and E[appeal percentile] given what it can see
# ----------------------------------------------------------------------------
def features(record, res, signal, use_signal, deg=3):
    X = base.poly_features(record, res, deg)
    if use_signal:
        s = signal[..., None]
        X = np.concatenate([X, s, s**2, s**3, s * record[..., None], s * res[..., None]], axis=-1)
    return X


class Hirer:
    def __init__(self, use_signal):
        self.use_signal = use_signal
        self.coef = {}

    def fit(self, c_list):
        rec = np.concatenate([d["record"] for d in c_list]); res = np.concatenate([d["res"] for d in c_list])
        sig = np.concatenate([d["signal"] for d in c_list]); grp = np.concatenate([d["group"] for d in c_list])
        targets = {k: np.concatenate([d[k] for d in c_list]) for k in ("theta", "pa")}
        for g in np.unique(grp):
            k = grp == g
            X = features(rec[k], res[k], sig[k], self.use_signal)
            for name, y in targets.items():
                beta, *_ = np.linalg.lstsq(X, y[k], rcond=None)
                self.coef[(int(g), name)] = beta
        return self

    def predict(self, record, res, signal, group, name):
        out = np.full(record.shape, np.nan)
        for (g, n), beta in self.coef.items():
            if n != name:
                continue
            k = group == g
            out[k] = features(record[k], res[k], signal[k], self.use_signal) @ beta
        return out


def fit_hirer(p, rp, rng, n_seasons=20_000):
    c = simulate_seasons(p, rp, n_seasons, rng)
    pieces = []
    for t in range(T_LAST + 1):
        g, alive = info_group(c, t)
        first_seen = ((c["round"] == 0) & (t == 0)) | ((c["round"] > 0) & (c["free_week"] == t))
        keep = c["avail"] & (first_seen | alive)
        pieces.append(dict(record=c["record"][keep], res=c["res"][keep], signal=c["signal"][keep],
                           group=g[keep], theta=c["theta"][keep], pa=c["pa"][keep]))
    return Hirer(np.isfinite(rp.sd_app_signal)).fit(pieces)


# ----------------------------------------------------------------------------
# Week-by-week choices and the stopping rule
# ----------------------------------------------------------------------------
def weekly_best(p, rp, c, hirer, mode="roster", old_cost=None):
    """For each week: best expected value on offer and who it is.

    mode "roster": the AD ranks by E[talent] + E[roster value] (roster-aware).
    mode "talent": the AD ranks by E[talent] only (roster-blind, as in the old
                   model); its timing is judged by the old fixed cost curve.
    Also returns what else the AD can see that week (base.wait_state).
    """
    S = c["record"].shape[0]
    rows = np.arange(S)
    B, pick, alive_pick, states = [], [], [], []
    for t in range(T_LAST + 1):
        g, alive = info_group(c, t)
        et = hirer.predict(c["record"], c["res"], c["signal"], g, "theta")
        if mode == "roster":
            ep = np.clip(hirer.predict(c["record"], c["res"], c["signal"], g, "pa"), 0, 1)
            rv, _ = roster_value(rp, DAY[t], ep, c["res_pct"], c["round"])
            val = et + rv - rp.cost_per_week * t
        else:
            val = et - old_cost[t]
        free = c["avail"] & (c["free_week"] <= t)
        playing = c["avail"] & alive
        states.append(base.wait_state(val, free, playing))
        val = np.where(free | (playing & c["willing_early"]), val - p.early_cost * alive, -np.inf)
        i = val.argmax(axis=1)
        B.append(val[rows, i]); pick.append(i); alive_pick.append(alive[rows, i])
    return np.array(B), np.array(pick), np.array(alive_pick), np.array(states)


def no_hire_value(p, rp, t):
    """Payoff when week t comes and nobody can be hired: an average coach (talent p.no_hire_talent) whom
    players like an average amount and who brings no followers, after t weeks of waiting."""
    rv, parts = roster_value(rp, DAY[t], np.float64(0.5), 0.0, 0)
    return p.no_hire_talent + float(rv) - rp.cost_per_week * t


def realised(p, rp, c, week, found, pick, alive_pick):
    rows = np.arange(len(week))
    who = pick[week, rows]
    alive = alive_pick[week, rows] & found
    th = np.where(found, c["theta"][rows, who], p.no_hire_talent)
    rv, parts = roster_value(rp, DAY[week], np.where(found, c["pa"][rows, who], 0.5),
                             np.where(found, c["res_pct"][rows, who], 0.0),
                             np.where(found, c["round"][rows, who], 0))
    net = th + rv - p.early_cost * alive - rp.cost_per_week * week
    return dict(week=week, theta=th, roster=rv, net=net, parts=parts, mid_playoff=alive, found=found,
                round=np.where(found, c["round"][rows, who], 0), res=c["res"][rows, who],
                appeal=c["appeal"][rows, who], fit=c["m"][rows, who])


def old_cost_curve(p):
    """The old model's fixed roster cost on the new grid (jump centred on Jan 2)."""
    week = DAY / 7.0
    return p.cost_per_week * week + p.cost_jump / (1 + np.exp(-(week - 4.57) / p.deadline_width))


def run_timing(p, rp, rng, n_seasons=20_000):
    """Fit, solve and evaluate. Returns realised outcomes for four ADs on the same seasons:
    roster-aware optimal, roster-aware hire-now (Dec 1), roster-aware wait-for-all (Jan 26),
    and roster-blind optimal (old model's logic)."""
    hirer = fit_hirer(p, rp, rng, n_seasons)
    none = no_hire_value(p, rp, T_LAST)
    train = simulate_seasons(p, rp, n_seasons, rng)
    Bt, _, _, St = weekly_best(p, rp, train, hirer, "roster")
    fits = base.solve_waiting(Bt, St, none)
    oc = old_cost_curve(p)
    Bo, _, _, So = weekly_best(p, rp, train, hirer, "talent", oc)
    fits_old = base.solve_waiting(Bo, So, p.no_hire_talent - oc[T_LAST])

    test = simulate_seasons(p, rp, n_seasons, rng)
    B, pick, ap, S = weekly_best(p, rp, test, hirer, "roster")
    out = {}
    for pol in ("optimal", "now", "wait"):
        w, ok = base.when_to_hire(B, S, fits, pol)
        out[pol] = realised(p, rp, test, w, ok, pick, ap)
        out[pol]["expected"] = np.where(ok, B[w, np.arange(len(w))], none)
    Bo2, pick_o, ap_o, So2 = weekly_best(p, rp, test, hirer, "talent", oc)
    w, ok = base.when_to_hire(Bo2, So2, fits_old, "optimal")
    out["blind"] = realised(p, rp, test, w, ok, pick_o, ap_o)
    return out


# ----------------------------------------------------------------------------
# Static pieces: who to hire on a given day, and the availability discount
# ----------------------------------------------------------------------------
def who_to_hire(p, rp, rng, n_seasons=20_000, t=0):
    """In week t, compare the talent-only pick with the roster-aware pick, same pool."""
    hirer = fit_hirer(p, rp, rng, n_seasons)
    c = simulate_seasons(p, rp, n_seasons, rng)
    rows = np.arange(n_seasons)
    g, alive = info_group(c, t)
    reachable = c["avail"] & ((c["free_week"] <= t) | (alive & c["willing_early"]))
    et = hirer.predict(c["record"], c["res"], c["signal"], g, "theta")
    ep = np.clip(hirer.predict(c["record"], c["res"], c["signal"], g, "pa"), 0, 1)
    rv_exp, _ = roster_value(rp, DAY[t], ep, c["res_pct"], c["round"])
    out = {}
    for name, score in (("talent-only", et), ("roster-aware", et + rv_exp)):
        s = np.where(reachable, score - p.early_cost * alive, -np.inf)
        i = s.argmax(axis=1)
        rv, parts = roster_value(rp, DAY[t], c["pa"][rows, i], c["res_pct"][rows, i], c["round"][rows, i])
        out[name] = dict(idx=i, theta=c["theta"][rows, i], roster=rv,
                         net=c["theta"][rows, i] + rv - p.early_cost * alive[rows, i],
                         res=c["res"][rows, i], appeal=c["appeal"][rows, i], fit=c["m"][rows, i],
                         follow=parts["follow"], record=c["record"][rows, i])
    out["same_pick"] = float((out["talent-only"]["idx"] == out["roster-aware"]["idx"]).mean())
    return out


def expected_appeal_pct(p, rp, record, res):
    """E[appeal percentile | record, budget] over all coaches, exact under the normal model."""
    x = record - p.beta_res * res                              # talent + fit + luck
    var_x = p.sd_talent**2 + p.sd_match**2 + p.sd_luck**2
    cov = rp.app_talent * p.sd_talent + rp.app_fit * p.sd_match
    return norm.cdf((cov / var_x * x) / np.sqrt(1 + 1 - cov**2 / var_x))


def availability_discount(p, rp, rng, n=400_000, top_share=0.10, day=0):
    """Among the top records: how much less talent and roster value gettable coaches bring than other
    coaches with the SAME record and budget, for a hire on `day` (no-playoff coach). "all" = what the
    gettable coaches' own records and budgets point to; "get" = what they really bring."""
    c = simulate_seasons(p, rp, max(1, n // p.n_programs), rng)
    rec = c["record"].ravel()
    k = (rec >= np.quantile(rec, 1 - top_share)) & c["avail"].ravel()
    rec, res, rp_old = rec[k], c["res"].ravel()[k], c["res_pct"].ravel()[k]
    none = np.zeros(rec.shape, dtype=int)
    x = rec - p.beta_res * res
    var_x = p.sd_talent**2 + p.sd_match**2 + p.sd_luck**2
    cov = rp.app_talent * p.sd_talent + rp.app_fit * p.sd_match
    rv_all, _ = roster_value(rp, day, expected_appeal_pct(p, rp, rec, res), rp_old, none)
    rv_get, _ = roster_value(rp, day, c["pa"].ravel()[k], rp_old, none)
    return dict(theta_all=float(base.adjusted_estimate(p, rec, res).mean()), theta_get=float(c["theta"].ravel()[k].mean()),
                roster_all=float(rv_all.mean()), roster_get=float(rv_get.mean()),
                appeal_all=float((cov / var_x * x).mean()), appeal_get=float(c["appeal"].ravel()[k].mean()))


def summarise_timing(out):
    s = {}
    for k, r in out.items():
        wk = r["week"]
        s[k] = dict(
            share_by_week=[float((wk == t).mean()) for t in range(T_LAST + 1)],
            share_after_portal_opens=float((DAY[wk] > PORTAL_OPEN).mean()),
            share_playoff_coach=float((r["round"] > 0).mean()),
            share_mid_playoff=float(r["mid_playoff"].mean()),
            theta=float(r["theta"].mean()), roster=float(r["roster"].mean()), net=float(r["net"].mean()),
            parts={kk: float(v.mean()) for kk, v in r["parts"].items()},
        )
    s["value_of_waiting_option"] = s["optimal"]["net"] - s["now"]["net"]
    s["cost_of_ignoring_roster"] = s["optimal"]["net"] - s["blind"]["net"]
    return s
