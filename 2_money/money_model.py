"""
Money extension of the coaching-search model (piece 2 of 4).

Builds on the roster version (../1_roster/roster_model.py), which builds on
../0_base/base_model.py. Earlier files are not changed.

What money adds
---------------
* Every school has a budget percentile b (0 = poorest FBS program, 1 = richest),
  b = Phi(resources). The hiring school is no longer "money no object": its
  budget is a setting, and the coach's current school has its own budget.
* Coach pay. Each school has a going salary S(b) for a head coach.
* The current school's counteroffer. It will raise the coach's pay to keep him
  by an amount that grows with how much it values him (talent + 2 x fit, seen
  with noise, as before) and with its budget, but it cannot match past the money
  it can find (booster money plus a share of its player money).
* The hiring school posts an offer O = (offer multiple) x S(b_hirer), capped at
  $13M, the most any coach is paid today. The coach
  is gettable if O beats the counteroffer and gives him a raise (10%, more or
  less depending on his own wish to stay, which is higher where he fits well). About 10%
  of coaches leave for reasons unrelated to talent (fired, family) and take a
  lateral or lower offer.
* Departure buyout. A gettable coach under contract owes his old school a buyout,
  which the hiring school pays. Buyouts are public, so the hirer sees them, and
  they are bigger when the old school rated him highly (it gave him an extension).
* One budget for coach and players. Coach pay and buyout come first from
  booster money set aside for coaches, then from the school's own pool, which
  also pays players (revenue sharing, up to the football share of the cap).
  Outside NIL money goes to players only. Each dollar taken from players costs
  roster quality, with diminishing returns: V(x) = v_a * log(1 + x / v_x0).
* Followers depend on the budget gap: players follow a coach up the ladder more
  readily than down it.

Units: talent SD for value, $ millions per year for money.
All settings are made up except where a comment names a source. See RESULTS.md.
"""
import os
import sys
from dataclasses import dataclass, replace, field

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
# appended, not put first, so a script's own run.py / figures.py are never shadowed by another step's
sys.path.append(os.path.join(HERE, "..", "1_roster"))
sys.path.append(os.path.join(HERE, "..", "0_base"))
import base_model as base          # noqa: E402
import roster_model as R      # noqa: E402

WEEK_LABELS, T_LAST, DAY = R.WEEK_LABELS, R.T_LAST, R.DAY


@dataclass(frozen=True)
class MoneyParams:
    # --- going head-coach salary at a school with budget percentile b ($M/yr) ---
    # 0.8 + 12.2 b^2.18 matches the USA Today 2026 database (Dec 1, 2026):
    # median about $3.5M, 16 of 127 coaches at $10M+, top about $13M.
    sal_lo: float = 0.8
    sal_hi: float = 12.2
    sal_pow: float = 2.18
    offer_cap: float = 13.0         # most any school will offer a head coach ($M/yr): the top of the same
                                    #   database. Without it the top school's best offer was about $24M
    # --- the school's own money for football pay: coach + buyouts + revenue sharing ---
    pool_lo: float = 4.0
    pool_hi: float = 38.0
    pool_pow: float = 2.0
    # --- booster money that can go to coach pay and buyouts (made up) ---
    donor_hi: float = 15.0
    donor_pow: float = 3.0
    # --- outside NIL money that goes to players only (made up; one AD put the
    #     real ceiling near $40M all in, SI Feb 12, 2026) ---
    nil_hi: float = 12.0
    nil_pow: float = 2.0
    # --- football share of the revenue-sharing cap: 0.75 x $21.3M (2026-27 cap per SI;
    #     70-75% to football per Front Office Sports) ---
    cap_f: float = 16.0
    retention_f: float = 0.0        # extra room to pay players above the cap (Sec. 114(a)(2))
    donor_limit: float = np.inf     # most booster money allowed for a coach. Stays at no limit under
                                    #   the Act: Sec. 114(e)(1) exempts "a donation or contribution to
                                    #   the athletic department". 0.5 is used only for the what-if
                                    #   "donations also capped", which is not in the bill
    limit_b: float = 0.5            # budget percentile above which a school counts as having over $80M in
                                    #   athletics revenue (made up). Used by the donation what-if and the
                                    #   final Act's buyout limit
    # --- the current school's counteroffer ---
    keep_lo: float = 2.0            # $M it adds per unit of its value estimate, poorest school
    keep_hi: float = 8.0            #   ... richest school
    keep_cut: float = 0.0           # it counters only if its estimate clears this
    match_share: float = 0.5        # share of its player money it would divert to keep him
    move_raise: float = 0.10        # raise a coach needs before he'll move
    stay_sd: float = 0.4            # coach's own wish to stay or go (log scale of the raise he
                                    #   needs; home, family, loyalty). 0.4: a coach one SD above
                                    #   average needs about 50% more to move
    stay_fit: float = 0.2           # coaches who fit well where they are like it there (log scale per SD of fit)
    exo_floor: float = 0.7          # a coach leaving for other reasons takes 70% of his pay
    # --- departure buyout the hiring school pays the old school ---
    bo_mult: float = 2.0            # typical buyout, in years of his salary
    bo_load: float = 0.3            # how much the buyout rises with the old school's rating of him
    bo_sd: float = 0.4              # spread of buyouts (log scale)
    bo_years: float = 2.0           # years over which the buyout hits the budget
    bo_limit: float = np.inf        # most a buyout can be, in years of the coach's salary, for a coach leaving a
                                    #   school above limit_b. No limit under current rules or the Senate's first
                                    #   version; house_buyouts() sets the final Act's limit
    # --- what player money buys ---
    v_a: float = 0.6
    v_x0: float = 4.0
    # --- followers and the budget gap ---
    follow_gap_sd: float = 0.15     # followers fall off as the hirer gets poorer than his old school
    money_matters: bool = True      # False = "money no object" for the hirer


# ----------------------------------------------------------------------------
# School money by budget percentile
# ----------------------------------------------------------------------------
def salary(mp, b):
    return mp.sal_lo + mp.sal_hi * np.asarray(b) ** mp.sal_pow


def pool(mp, b):
    return mp.pool_lo + mp.pool_hi * np.asarray(b) ** mp.pool_pow


def donor(mp, b):
    d = mp.donor_hi * np.asarray(b) ** mp.donor_pow
    return np.where(np.asarray(b) >= mp.limit_b, np.minimum(d, mp.donor_limit), d)


def nil(mp, b):
    return mp.nil_hi * np.asarray(b) ** mp.nil_pow


def keep_rate(mp, b):
    return mp.keep_lo + (mp.keep_hi - mp.keep_lo) * np.asarray(b)


def spare(mp, b):
    """Most the school can add to a coach's pay to keep him."""
    return donor(mp, b) + mp.match_share * np.maximum(0, pool(mp, b) - salary(mp, b))


def player_dollars(mp, b, K):
    """Player money left after spending K on the coach (salary + buyout share).
    Returns (dollars, feasible)."""
    K_in = np.maximum(0, K - donor(mp, b))
    left = pool(mp, b) - K_in
    x = np.clip(left, 0, mp.cap_f + mp.retention_f) + nil(mp, b)
    return x, left >= 0


def V(mp, x):
    return mp.v_a * np.log1p(x / mp.v_x0)


def current_rules(mp):
    """The same school under today's rules: no retention fund, no cap on donations."""
    return replace(mp, retention_f=0.0, donor_limit=np.inf)


def money_cost(mp, b_h, K):
    """Roster value lost (talent SD) when the coach costs K, measured from ONE starting point under every
    set of rules: the players this school could pay under CURRENT rules at its going coach salary. So
    values can be compared across rules, and extra room to pay players shows up as a gain (a negative
    cost). +inf if the school can't pay K at all."""
    if not mp.money_matters:
        return np.zeros(np.shape(K))
    x0, _ = player_dollars(current_rules(mp), b_h, salary(mp, b_h))
    x, ok = player_dollars(mp, b_h, K)
    return np.where(ok, V(mp, x0) - V(mp, x), np.inf)


# ----------------------------------------------------------------------------
# Seasons with money
# ----------------------------------------------------------------------------
def add_money(p, mp, c, rng):
    """Counteroffers, needs and buyouts for every coach (any array shape)."""
    b = c["res_pct"]
    est = base.incumbent_estimate(p, c["theta"], c["m"], rng)
    var_v = p.sd_talent**2 + (p.fit_weight * p.sd_match)**2
    sd_est = np.sqrt(var_v**2 / (var_v + p.sd_inc**2))
    exo = rng.random(b.shape) < p.p_exogenous
    S_o = salary(mp, b)
    counter = np.where(est > mp.keep_cut, keep_rate(mp, b) * (est - mp.keep_cut), 0.0)
    counter = np.minimum(counter, spare(mp, b))
    attach = np.exp(mp.stay_sd * rng.normal(size=b.shape) + mp.stay_fit * c["m"] / p.sd_match)
    need = np.where(exo, mp.exo_floor * S_o,
                    np.maximum(S_o + counter, S_o * (1 + mp.move_raise)) * attach)
    noise = rng.normal(0, mp.bo_sd, b.shape)
    load = np.where(exo, 0.0, mp.bo_load * est / sd_est)
    bo = mp.bo_mult * S_o * np.exp(load + noise - 0.5 * mp.bo_sd**2)
    # final Act only: buyouts at schools over the $80M line held to bo_limit years of salary (no effect at inf)
    bo = np.where(b >= mp.limit_b, np.minimum(bo, mp.bo_limit * S_o), bo)
    c.update(est=est, exo=exo, S_o=S_o, counter=counter, need=need, bo=bo, lbo=np.log1p(bo))
    return c


def zero_shift(mp, b_h):
    """What the rules alone add to the school's players at its going coach salary (talent SD), before any
    hiring choice. Value minus this = value against the school's own normal roster under those rules."""
    return float(-money_cost(mp, b_h, salary(mp, b_h)))


def simulate(p, rp, mp, n_seasons, rng):
    c = R.simulate_seasons(p, rp, n_seasons, rng)
    return add_money(p, mp, c, rng)


@dataclass(frozen=True)
class Hirer:
    """A hiring school: its budget percentile and its offer multiple."""
    b: float
    mult: float
    name: str = ""

    def offer(self, mp):
        """Offer in $M/yr: the multiple times the school's going salary, capped at mp.offer_cap."""
        return float(min(self.mult * salary(mp, self.b), mp.offer_cap))


def gettable(mp, h, c):
    return h.offer(mp) >= c["need"]


def coach_cost(mp, h, c):
    return h.offer(mp) + c["bo"] / mp.bo_years


# ----------------------------------------------------------------------------
# Roster value, with followers scaled by the budget gap
# ----------------------------------------------------------------------------
def gap_factor(mp, b_h, b_o):
    return norm.cdf((b_h - b_o) / mp.follow_gap_sd)


def roster_value(rp, mp, h, day, pa, res_pct, rnd):
    total, parts = R.roster_value(rp, day, pa, res_pct, rnd)
    gf = gap_factor(mp, h.b, res_pct)
    total = total - parts["follow"] + parts["follow"] * gf
    parts = dict(parts, follow=parts["follow"] * gf)
    return total, parts


# ----------------------------------------------------------------------------
# What the hirer expects: E[talent], E[appeal pct] given record, budget, buyout
# ----------------------------------------------------------------------------
def feats(rec, res, lbo, deg=3):
    X = base.poly_features(rec, res, deg)
    s = lbo[..., None]
    return np.concatenate([X, s, s**2, s * rec[..., None], s * res[..., None]], axis=-1)


class Expect:
    def __init__(self):
        self.coef = {}

    def fit(self, pieces):
        cat = {k: np.concatenate([d[k] for d in pieces]) for k in pieces[0]}
        for g in np.unique(cat["group"]):
            k = cat["group"] == g
            if k.sum() < 40:
                continue
            X = feats(cat["record"][k], cat["res"][k], cat["lbo"][k])
            for name in ("theta", "pa"):
                beta, *_ = np.linalg.lstsq(X, cat[name][k], rcond=None)
                self.coef[(int(g), name)] = beta
        return self

    def predict(self, c, group, name):
        out = np.zeros(c["record"].shape)
        for (g, n), beta in self.coef.items():
            if n != name:
                continue
            k = group == g
            out[k] = feats(c["record"][k], c["res"][k], c["lbo"][k]) @ beta
        return out


def fit_expect(p, rp, mp, h, rng, n_seasons=12_000):
    c = simulate(p, rp, mp, n_seasons, rng)
    av = gettable(mp, h, c)
    pieces = []
    for t in range(T_LAST + 1):
        g, alive = R.info_group(c, t)
        first_seen = ((c["round"] == 0) & (t == 0)) | ((c["round"] > 0) & (c["free_week"] == t))
        keep = av & (first_seen | alive)
        pieces.append(dict(record=c["record"][keep], res=c["res"][keep], lbo=c["lbo"][keep],
                           group=g[keep], theta=c["theta"][keep], pa=c["pa"][keep]))
    return Expect().fit(pieces)


# ----------------------------------------------------------------------------
# Week-by-week choice and stopping (reuses the roster model's solver)
# ----------------------------------------------------------------------------
def weekly_best(p, rp, mp, h, c, ex, money_aware=True):
    """Best hire each week (-inf if nobody can be hired), who it is, whether he is still playing, and
    what else the hirer can see (base.wait_state)."""
    S = c["record"].shape[0]
    rows = np.arange(S)
    mc_all = money_cost(mp, h.b, coach_cost(mp, h, c))
    can = gettable(mp, h, c) & np.isfinite(mc_all)
    bill = np.where(can, mc_all, 0.0) if money_aware else 0.0
    B, pick, alive_pick, states = [], [], [], []
    for t in range(T_LAST + 1):
        g, alive = R.info_group(c, t)
        et = ex.predict(c, g, "theta")
        ep = np.clip(ex.predict(c, g, "pa"), 0, 1)
        rv, _ = roster_value(rp, mp, h, DAY[t], ep, c["res_pct"], c["round"])
        val = et + rv - rp.cost_per_week * t - bill
        free = can & (c["free_week"] <= t)
        playing = can & alive
        states.append(base.wait_state(val, free, playing))
        score = np.where(free | (playing & c["willing_early"]), val - p.early_cost * alive, -np.inf)
        i = score.argmax(axis=1)
        B.append(score[rows, i]); pick.append(i); alive_pick.append(alive[rows, i])
    return np.array(B), np.array(pick), np.array(alive_pick), np.array(states)


def no_hire_value(p, rp, mp, h, t):
    """Payoff when week t comes and nobody can be hired: an average coach at the school's going salary,
    whom players like an average amount and who brings no followers, after t weeks of waiting."""
    return R.no_hire_value(p, rp, t) - float(money_cost(mp, h.b, salary(mp, h.b)))


def realised(p, rp, mp, h, c, week, found, pick, alive_pick):
    """What each season's search really delivers. `found` comes from base.when_to_hire; a failed search
    counts at no_hire_value instead of dropping out, so every plan is scored over the same seasons."""
    rows = np.arange(len(week))
    who = pick[week, rows]
    alive = alive_pick[week, rows] & found
    th = np.where(found, c["theta"][rows, who], p.no_hire_talent)
    rnd = np.where(found, c["round"][rows, who], 0)
    rv, parts = roster_value(rp, mp, h, DAY[week], np.where(found, c["pa"][rows, who], 0.5),
                             np.where(found, c["res_pct"][rows, who], 0.0), rnd)
    K = np.where(found, coach_cost(mp, h, {"bo": c["bo"][rows, who]}), salary(mp, h.b))
    mc = money_cost(mp, h.b, K)
    net = th + rv - mc - p.early_cost * alive - rp.cost_per_week * week
    return dict(week=week, theta=th, roster=rv, money=mc, net=net,
                found=found, parts=parts, mid_playoff=alive, round=rnd,
                b_old=c["res_pct"][rows, who], bo=c["bo"][rows, who], exo=c["exo"][rows, who],
                idx=who)


def run_timing(p, rp, mp, h, rng, n_seasons=12_000, ex=None, blind=True):
    """Money-aware optimal stopping for hirer h, plus hire-now, wait-for-all and (if blind) a
    money-blind AD (ranks and times by talent + roster only, then pays the bill)."""
    ex = ex or fit_expect(p, rp, mp, h, rng, n_seasons)
    train = simulate(p, rp, mp, n_seasons, rng)
    Bt, _, _, St = weekly_best(p, rp, mp, h, train, ex, True)
    fits = base.solve_waiting(Bt, St, no_hire_value(p, rp, mp, h, T_LAST))
    test = simulate(p, rp, mp, n_seasons, rng)
    B, pick, ap, S = weekly_best(p, rp, mp, h, test, ex, True)
    out = {}
    for pol in ("optimal", "now", "wait"):
        w, ok = base.when_to_hire(B, S, fits, pol)
        out[pol] = realised(p, rp, mp, h, test, w, ok, pick, ap)
    if not blind:
        return out
    # money-blind: chooses whom and when ignoring the bill (but can't hire someone it can't pay)
    Bb, _, _, Sb = weekly_best(p, rp, mp, h, train, ex, False)
    fits_b = base.solve_waiting(Bb, Sb, R.no_hire_value(p, rp, T_LAST))
    Bb, pick_b, ap_b, Sb = weekly_best(p, rp, mp, h, test, ex, False)
    w, ok = base.when_to_hire(Bb, Sb, fits_b, "optimal")
    out["blind"] = realised(p, rp, mp, h, test, w, ok, pick_b, ap_b)
    return out


def best_offer(p, rp, mp, b, seed, n_seasons=4_000, name=""):
    """The offer a school with budget percentile b posts under money rules mp.

    The school tries every offer size in MULTS (multiples of its own going salary) and keeps the one whose
    whole search, waiting rule included, is worth the most on average. Every offer size is tried on the
    same tuning seasons (drawn from `seed`), which are not the seasons used to report results, so a lucky
    draw cannot both pick the offer and flatter it. Returns (best multiple, {multiple: summary})."""
    table = {}
    for mult in offer_sizes(mp, b):
        out = run_timing(p, rp, mp, Hirer(b, mult, name), np.random.default_rng(seed), n_seasons, blind=False)
        o, f = out["optimal"], out["optimal"]["found"]
        table[mult] = dict(net=float(o["net"].mean()), offer=Hirer(b, mult).offer(mp), share_found=float(f.mean()),
                           theta=float(o["theta"][f].mean()) if f.any() else None,
                           value_of_waiting=float(o["net"].mean() - out["now"]["net"].mean()))
    return max(table, key=lambda m: table[m]["net"]), table


def summarise(out):
    s = {}
    for k, r in out.items():
        wk = r["week"]
        f = r["found"]
        s[k] = dict(
            share_by_week=[float((wk == t).mean()) for t in range(T_LAST + 1)],
            share_by_jan5=float((wk <= 5).mean()),
            share_playoff_coach=float((r["round"][f] > 0).mean()),
            share_mid_playoff=float(r["mid_playoff"][f].mean()),
            share_found=float(f.mean()),
            theta=float(np.nanmean(np.where(f, r["theta"], np.nan))),
            roster=float(np.nanmean(np.where(f, r["roster"], np.nan))),
            money=float(np.nanmean(np.where(f, r["money"], np.nan))),
            net=float(r["net"].mean()),
            gap=float(np.nanmean(np.where(f, r["b_old"], np.nan))),
            bo=float(np.nanmean(np.where(f, r["bo"], np.nan))),
        )
    s["value_of_waiting_option"] = s["optimal"]["net"] - s["now"]["net"]
    s["cost_of_ignoring_money"] = s["optimal"]["net"] - s["blind"]["net"]
    return s


# ----------------------------------------------------------------------------
# Static pieces at Dec 1
# ----------------------------------------------------------------------------
def dec1_choice(p, rp, mp, h, rng, n_seasons=12_000, ex=None):
    """Best Dec-1 hire for h: money-aware vs money-blind, same pool."""
    ex = ex or fit_expect(p, rp, mp, h, rng, n_seasons)
    c = simulate(p, rp, mp, n_seasons, rng)
    rows = np.arange(n_seasons)
    g, alive = R.info_group(c, 0)
    av = gettable(mp, h, c)
    K = coach_cost(mp, h, c)
    mc = money_cost(mp, h.b, K)
    reach = av & np.isfinite(mc) & ((c["free_week"] <= 0) | (alive & c["willing_early"]))
    et = ex.predict(c, g, "theta")
    ep = np.clip(ex.predict(c, g, "pa"), 0, 1)
    rv_exp, _ = roster_value(rp, mp, h, 0, ep, c["res_pct"], c["round"])
    none = no_hire_value(p, rp, mp, h, 0)      # nobody gettable on Dec 1: an average coach instead
    out = {}
    for name, score in (("blind", et + rv_exp), ("aware", et + rv_exp - mc)):
        s = np.where(reach, score - p.early_cost * alive, -np.inf)
        i = s.argmax(axis=1)
        ok = np.isfinite(s[rows, i])
        rv, _ = roster_value(rp, mp, h, 0, c["pa"][rows, i], c["res_pct"][rows, i], c["round"][rows, i])
        th = c["theta"][rows, i]
        m_ = mc[rows, i]
        out[name] = dict(idx=i, ok=ok, theta=th, roster=rv, money=m_, bo=c["bo"][rows, i],
                         b_old=c["res_pct"][rows, i], exo=c["exo"][rows, i],
                         net=np.where(ok, th + rv - np.where(ok, m_, 0.0) - p.early_cost * alive[rows, i], none),
                         expected=np.where(ok, s[rows, i], np.nan))
    out["same_pick"] = float((out["blind"]["idx"] == out["aware"]["idx"]).mean())
    out["n_gettable"] = float(reach.sum(axis=1).mean())
    return out


def _same_record_gap(expected, th, k, min_n=30):
    """Talent the record and budget point to, minus real talent, averaged over coaches in k."""
    return float((expected[k] - th[k]).mean()) if k.sum() >= min_n else np.nan


def availability_by_gap(p, rp, mp, h, rng, n=600_000, top_share=0.10):
    """Among the top records: how many are gettable to h, and how much less talent the gettable ones
    have than other coaches with the SAME record and the SAME school budget. Each gettable coach is
    compared with the exact average talent at that coach's own record and budget
    (base.adjusted_estimate). Overall and by budget gap (hirer percentile minus the coach's school
    percentile). "raw" is the simple difference in group averages, which also picks up gettable coaches
    having lower records and poorer schools."""
    c = simulate(p, rp, mp, max(1, n // p.n_programs), rng)
    rec = c["record"].ravel()
    top = rec >= np.quantile(rec, 1 - top_share)
    av = (gettable(mp, h, c) & np.isfinite(money_cost(mp, h.b, coach_cost(mp, h, c)))).ravel()
    th = c["theta"].ravel()
    expected = base.adjusted_estimate(p, rec, c["res"].ravel())
    gap = h.b - c["res_pct"].ravel()
    bins = [(-1, -0.25), (-0.25, 0.0), (0.0, 0.25), (0.25, 0.5), (0.5, 1.01)]
    rows = []
    for lo, hi in bins:
        k = top & (gap >= lo) & (gap < hi)
        rows.append(dict(lo=lo, hi=hi, share_get=float((k & av).sum() / max(k.sum(), 1)),
                         disc=_same_record_gap(expected, th, k & av), n=int(k.sum()),
                         n_get=int((k & av).sum())))
    return dict(share_get=float(av[top].mean()),
                disc=_same_record_gap(expected, th, top & av),
                raw=float(th[top].mean() - th[top & av].mean()) if (top & av).any() else np.nan,
                gap_of_gettable=float(gap[top & av].mean()) if (top & av).any() else np.nan,
                bins=rows)


def winners_curse(p, rp, mp, h, rng, n_seasons=12_000):
    """Dec 1: face-value, resource-adjusted and model-aware hirers, each picking
    the best-looking gettable, affordable coach (talent only, as in Figure 4)."""
    c = simulate(p, rp, mp, n_seasons * 4, rng)
    av = gettable(mp, h, c) & np.isfinite(money_cost(mp, h.b, coach_cost(mp, h, c)))
    k = av & (c["round"] == 0)
    bay = base.BayesHirer().fit(c["record"][k], c["res"][k], c["theta"][k])
    c = simulate(p, rp, mp, n_seasons, rng)
    av = gettable(mp, h, c) & np.isfinite(money_cost(mp, h.b, coach_cost(mp, h, c))) & (c["round"] == 0)
    rows = np.arange(n_seasons)
    out = {}
    for name, est in (("Face value", c["record"]),
                      ("Resource-adjusted", base.adjusted_estimate(p, c["record"], c["res"])),
                      ("Model-aware", bay.predict(c["record"], c["res"]))):
        e = np.where(av, est, -np.inf)
        i = e.argmax(axis=1)
        ok = np.isfinite(e[rows, i])
        out[name] = dict(expected=float(e[rows, i][ok].mean()), realised=float(c["theta"][rows, i][ok].mean()))
    return out


# ----------------------------------------------------------------------------
# The funding race with a money-limited poacher
# ----------------------------------------------------------------------------
def funding_race_money(p, race, mp, poacher, rng, n_coaches=150_000):
    """As ../0_base/base_model.py funding_race, but the poacher posts offer O (its offer
    multiple x its going salary) and the coach leaves only if O beats the
    current school's counteroffer, whose size depends on its (changing) budget."""
    N, Y = n_coaches, race.n_years
    theta = rng.normal(0, p.sd_talent, N)
    m = rng.normal(0, p.sd_match, N)
    inc_est = base.incumbent_estimate(p, theta, m, rng)
    attach = np.exp(mp.stay_sd * rng.normal(size=N) + mp.stay_fit * m / p.sd_match)
    O = poacher.offer(mp)
    res = np.full(N, race.start_res)
    wins = np.zeros((N, Y)); res_path = np.zeros((N, Y))
    breakout = np.full(N, -1); poached = np.full(N, -1)
    for y in range(Y):
        res_path[:, y] = res
        w = theta + p.beta_res * res + m + rng.normal(0, race.sd_season, N)
        wins[:, y] = w
        here = poached < 0
        newly = here & (breakout < 0) & (w >= race.breakout_cut)
        breakout[newly] = y
        k = min(race.memory, y + 1)
        recent = wins[:, y - k + 1:y + 1].mean(axis=1) - p.beta_res * res_path[:, y - k + 1:y + 1].mean(axis=1)
        shrink = p.sd_talent**2 / (p.sd_talent**2 + p.sd_match**2 + race.sd_season**2 / k)
        offer = here & (shrink * recent > race.offer_bar)
        b = norm.cdf(res)
        S_o = salary(mp, b)
        counter = np.minimum(np.where(inc_est > mp.keep_cut, keep_rate(mp, b) * (inc_est - mp.keep_cut), 0), spare(mp, b))
        need = np.maximum(S_o + counter, S_o * (1 + mp.move_raise)) * attach
        leaves = offer & (O >= need)
        poached[leaves] = y
        res = np.clip(res + base.budget_step(race, w) - race.kappa * (res - race.start_res), -3, race.res_cap)
    return dict(theta=theta, breakout=breakout, poached=poached, res_path=res_path, wins=wins)


# ----------------------------------------------------------------------------
# Scenarios
# ----------------------------------------------------------------------------
HIRERS = {
    "Poor (20th pct)": 0.20,
    "Middle (50th)": 0.50,
    "Rich (80th)": 0.80,
    "Top (97th, Michigan-like)": 0.97,
}
MULTS = (1.0, 1.25, 1.5, 2.0, 2.5, 3.0)


def offer_sizes(mp, b):
    """The multiples in MULTS a school with budget percentile b actually tries: once the cap binds, larger
    multiples give the same capped dollars, so only the first of them is kept."""
    out, last = [], -np.inf
    for mult in MULTS:
        dollars = Hirer(b, mult).offer(mp)
        if dollars > last + 1e-9:
            out.append(mult)
            last = dollars
    return out


def house_buyouts(mp, years=1.0):
    """The final Act's limit on leaving buyouts (new Sec. 114(e)(3)(B)(i), added by the House on Dec 15, 2026,
    and accepted by the Senate on Dec 19-20; not in the Senate's first version). At a school with over $80M in athletics revenue (here: budget percentile
    limit_b or more), a coach's contract may not carry a buyout unless it is less than his average annual
    base salary. The model has one salary per coach, so the limit is `years` times that salary: the
    generous reading, since base salary is often only part of a coach's pay. It applies to every contract,
    as if all had been rewritten; the rule reaches new contracts, so it would take years to get there. The
    rule also limits what a school owes a coach it fires: that is in piece 5 (../5_firing/), which adds firing."""
    return replace(mp, bo_limit=years)


def pcsa(mp, retention=True, cap_donations=False):
    """Protect College Sports Act money rules as a policy scenario.

    Retention fund, Sec. 114(a)(2): up to $22.5M a year above the cap to keep
    players who have spent a full season at the school; football share 75%
    (about $16.9M). It pays players only, never a coach.

    Coach-pay limit, Sec. 114(e): schools over $80M in athletics revenue may not
    pay a coach more than $0.5M from sources other than college sports revenue
    "or a donation or contribution to the athletic department". The model's only
    two sources of coach pay are sports revenue (pool) and donations (donor), so
    the limit never binds here and changes nothing.

    cap_donations=True is a what-if that is NOT in the bill: it also holds
    donations to $0.5M at b >= 0.5. The first version of this piece ran it by
    mistake as the Act itself."""
    return replace(mp, donor_limit=(0.5 if cap_donations else mp.donor_limit),
                   retention_f=(0.75 * 22.5 if retention else 0.0))
