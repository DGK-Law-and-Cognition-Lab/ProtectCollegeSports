"""
Piece 0, base. Hiring proven winners: a simulation of adverse selection in coaching searches.

Three layers, each building on the last:

  1. Static core   - coaches have hidden talent; a record mixes talent, program
                     resources, a non-portable "fit" component and luck. The
                     current school sees the coach better than outsiders and
                     matches outside offers only for coaches it values
                     (Greenwald-style adverse selection), so being available is
                     itself a signal. The current school values fit as well as
                     talent (fit_weight), and a bigger budget helps it match.
  2. Timing        - week-by-week hiring from early December to mid-January.
                     A playoff coach is normally reachable once eliminated; a
                     share are willing to leave mid-playoff, at an extra cost to
                     the hirer. The hirer pays a roster cost that climbs near the
                     transfer-portal deadline. The stopping rule is solved by
                     regression-based backward induction (Longstaff-Schwartz).
  3. Funding race  - a low-resource school's budget grows with its wins at a
                     school-specific rate. A rich school poaches when the coach's
                     record looks great but the current school cannot (yet)
                     match. Three simplifications can be relaxed one at a time:
                     the rich school's memory, the current school's knowledge,
                     and the shape of budget growth.

All quantities are in standard-deviation units of coaching talent (theta).
Nothing here is calibrated to real data; the parameters are illustrative.
"""
from dataclasses import dataclass, replace
import numpy as np
from scipy.stats import norm


# ----------------------------------------------------------------------------
# Parameters
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class Params:
    # --- coaches and records ---
    sd_talent: float = 1.0     # SD of portable talent theta (the thing a hirer buys)
    sd_match: float = 0.5      # SD of match-specific fit m (stays behind if he moves)
    beta_res: float = 0.7      # how much program resources add to the record
    sd_luck: float = 0.8       # SD of luck in a multi-season record
    # --- the incumbent (current school) ---
    fit_weight: float = 2.0    # how much the current school values fit relative to talent
                               #   (its value of the coach = theta + fit_weight * m).
                               #   David: "fit counts a lot" -> 2 (was 1 in the first pass)
    sd_inc: float = 0.4        # noise in the incumbent's view of the coach (lower = better informed)
    retain_cut: float = 0.5    # incumbent matches if its estimate of the coach's value
                               #   exceeds retain_cut - gamma_res * resources
    gamma_res: float = 0.5     # how much a budget helps the incumbent match (David: it helps)
    p_exogenous: float = 0.10  # chance a coach is gettable for reasons unrelated to talent
    # --- playoff ---
    n_programs: int = 130      # programs per season (FBS-sized)
    n_playoff: int = 12        # playoff field (top 4 get byes)
    sd_game: float = 1.0       # noise in a single playoff game
    p_early: float = 0.25      # share of playoff coaches willing to leave mid-playoff
    early_cost: float = 0.15   # extra cost to the hirer of taking a coach mid-playoff
                               #   (buyout, split attention, a messier transition)
    # --- roster cost of waiting (timing layer) ---
    cost_per_week: float = 0.02    # steady cost of each week without a coach
    cost_jump: float = 0.40        # extra cost once the portal window has closed
    deadline_week: float = 4.5     # week index where the jump is centred (4.5 ~ Jan 2)
    deadline_width: float = 0.35   # how sharp the jump is (weeks)
    # --- when nobody can be hired ---
    no_hire_talent: float = 0.0    # the school then ends up with an average coach (talent 0), so every
                                   #   plan is scored over the same seasons


WEEK_LABELS = ["Dec 1", "Dec 8", "Dec 15", "Dec 22", "Dec 29", "Jan 5", "Jan 12", "Jan 19"]
T_LAST = len(WEEK_LABELS) - 1
# How a coach's season ended: 0 = no playoff, 1 = lost first round (Dec ~20),
# 2 = lost quarterfinal (Jan ~1), 3 = lost semifinal (Jan ~9), 4 = played in the final (Jan ~19).
FREE_WEEK = np.array([0, 3, 5, 6, 7])
# Playoff rounds completed by each week (what the hirer knows about a team still alive).
ROUNDS_DONE = np.array([0, 0, 0, 1, 1, 2, 3, 4])
ROUND_LABELS = ["No playoff", "Lost 1st round", "Lost quarterfinal", "Lost semifinal", "Finalist"]


# ----------------------------------------------------------------------------
# Layer 1: the static adverse-selection core
# ----------------------------------------------------------------------------
def incumbent_value(p, theta, m):
    return theta + p.fit_weight * m


def incumbent_estimate(p, theta, m, rng, sd_noise=None):
    """Incumbent's posterior mean of the coach's value to it."""
    sd_noise = p.sd_inc if sd_noise is None else sd_noise
    var_v = p.sd_talent**2 + (p.fit_weight * p.sd_match)**2
    signal = incumbent_value(p, theta, m) + rng.normal(0, sd_noise, np.shape(theta))
    return signal * var_v / (var_v + sd_noise**2)


def matches(p, est, resources):
    """Does the incumbent match a rich school's offer?"""
    return est > p.retain_cut - p.gamma_res * resources


def is_available(p, theta, m, resources, rng):
    """Would the coach leave if a rich school made a big offer?"""
    est = incumbent_estimate(p, theta, m, rng)
    exogenous = rng.random(np.shape(theta)) < p.p_exogenous
    return (~matches(p, est, resources)) | exogenous


def draw_coaches(p, size, rng):
    """Draw a population of coach-program pairs (any array shape)."""
    theta = rng.normal(0, p.sd_talent, size)
    m = rng.normal(0, p.sd_match, size)
    res = rng.normal(0, 1, size)
    luck = rng.normal(0, p.sd_luck, size)
    record = theta + p.beta_res * res + m + luck
    avail = is_available(p, theta, m, res, rng)
    return dict(theta=theta, m=m, res=res, record=record, avail=avail,
                strength=theta + p.beta_res * res + m)


# --- three ways a hiring AD can read a record --------------------------------
def naive_estimate(p, record, res):
    """Face value: the record as it stands."""
    return record


def adjusted_estimate(p, record, res):
    """Corrects for resources and shrinks for luck, but ignores availability."""
    noise = p.sd_match**2 + p.sd_luck**2
    shrink = p.sd_talent**2 / (p.sd_talent**2 + noise)
    return shrink * (record - p.beta_res * res)


def poly_features(x, z, deg=3):
    cols = [x**i * z**j for i in range(deg + 1) for j in range(deg + 1 - i)]
    return np.stack(cols, axis=-1)


class BayesHirer:
    """A hirer who knows the model: E[theta | record, resources, gettable, info group].

    Learned from a large simulated population with a cubic polynomial in
    (record, resources), one fit per information group (e.g. playoff round).
    """

    def __init__(self, deg=3):
        self.deg = deg
        self.coef, self.r2 = {}, {}

    def fit(self, record, res, theta, group=None):
        group = np.zeros_like(record, dtype=int) if group is None else group
        for g in np.unique(group):
            k = group == g
            X = poly_features(record[k], res[k], self.deg)
            beta, *_ = np.linalg.lstsq(X, theta[k], rcond=None)
            self.coef[int(g)] = beta
            self.r2[int(g)] = 1 - (theta[k] - X @ beta).var() / theta[k].var()
        return self

    def predict(self, record, res, group=None):
        group = np.zeros_like(record, dtype=int) if group is None else group
        out = np.full(record.shape, np.nan)
        for g, beta in self.coef.items():
            k = group == g
            out[k] = poly_features(record[k], res[k], self.deg) @ beta
        return out


def discount_condition(p):
    """Sign of the same-record discount, in closed form.

    At a given record and budget,
        Cov(talent, talent + w*fit | record, budget)
          = sd_talent^2 * (sd_luck^2 - (w - 1)*sd_match^2) / (sd_talent^2 + sd_match^2 + sd_luck^2)
    with w = fit_weight. The current school keeps the coaches it rates highly, so the ones it lets go
    are worse than their record says exactly when this is positive: luck variance must exceed
    (w - 1) times fit variance. Random departures and a noisy view shrink the gap but never flip it.
    """
    num = p.sd_luck**2 - (p.fit_weight - 1) * p.sd_match**2
    return p.sd_talent**2 * num / (p.sd_talent**2 + p.sd_match**2 + p.sd_luck**2)


def availability_discount(p, rng, n=400_000, top_share=0.10, res_mask=None):
    """How much less talent gettable coaches have than other coaches with the SAME record and budget,
    among the top records.

    Each gettable coach is compared with the exact average talent of all coaches at that coach's own
    record and budget (normal model: adjusted_estimate). Comparing group averages instead would also
    pick up gettable coaches having lower records.

    res_mask: optional function of resources to restrict to a group of programs
    (the record cutoff is always set on the whole population).
    Returns (talent the record and budget point to, talent they really have, discount).
    """
    c = draw_coaches(p, n, rng)
    cut = np.quantile(c["record"], 1 - top_share)
    k = (c["record"] >= cut) & c["avail"]
    if res_mask is not None:
        k &= res_mask(c["res"])
    if not k.any():
        return np.nan, np.nan, np.nan
    expected = adjusted_estimate(p, c["record"][k], c["res"][k]).mean()
    actual = c["theta"][k].mean()
    return expected, actual, expected - actual


def hire_from_pool(p, rng, n_seasons=20_000):
    """Each season, three ADs pick the best-looking gettable coach."""
    train = draw_coaches(p, 1_000_000, rng)
    av = train["avail"]
    bayes = BayesHirer().fit(train["record"][av], train["res"][av], train["theta"][av])
    c = draw_coaches(p, (n_seasons, p.n_programs), rng)
    rec, res, th, av = c["record"], c["res"], c["theta"], c["avail"]
    rows = np.arange(n_seasons)
    results = {}
    for name, est in [("Face value", naive_estimate(p, rec, res)),
                      ("Resource-adjusted", adjusted_estimate(p, rec, res)),
                      ("Model-aware (Bayesian)", bayes.predict(rec, res))]:
        est = np.where(av, est, -np.inf)
        pick = est.argmax(axis=1)
        results[name] = dict(predicted=float(est[rows, pick].mean()), realized=float(th[rows, pick].mean()))
    results["_best_overall"] = float(th.max(axis=1).mean())
    return results


# ----------------------------------------------------------------------------
# Layer 2: timing, the playoff and the stopping problem
# ----------------------------------------------------------------------------
def roster_cost(p, week):
    week = np.asarray(week, dtype=float)
    jump = p.cost_jump / (1 + np.exp(-(week - p.deadline_week) / p.deadline_width))
    return p.cost_per_week * week + jump


def _game(strength, a, b, rng, sd_game):
    rows = np.arange(strength.shape[0])
    pa = norm.cdf((strength[rows, a] - strength[rows, b]) / sd_game)
    a_wins = rng.random(len(rows)) < pa
    return np.where(a_wins, a, b), np.where(a_wins, b, a)


def run_playoff(p, strength_seeded, rng):
    """12-team bracket with byes for seeds 1-4. Columns are seeds 1..12.
    Returns the round each seed went out in (1-4, with 4 = finalist)."""
    S = strength_seeded.shape[0]
    rows = np.arange(S)
    out = np.zeros((S, 12), dtype=int)
    full = lambda v: np.full(S, v)
    r1 = {}
    for hi, lo in [(4, 11), (5, 10), (6, 9), (7, 8)]:
        w, l = _game(strength_seeded, full(hi), full(lo), rng, p.sd_game)
        out[rows, l] = 1
        r1[hi] = w
    qf = []
    for top, feeder in [(0, 7), (1, 6), (2, 5), (3, 4)]:
        w, l = _game(strength_seeded, full(top), r1[feeder], rng, p.sd_game)
        out[rows, l] = 2
        qf.append(w)
    sf = []
    for i, j in [(0, 3), (1, 2)]:
        w, l = _game(strength_seeded, qf[i], qf[j], rng, p.sd_game)
        out[rows, l] = 3
        sf.append(w)
    out[rows, sf[0]] = 4
    out[rows, sf[1]] = 4
    return out


def simulate_seasons(p, n_seasons, rng):
    """One hiring season per row: every program's coach, record and playoff fate."""
    c = draw_coaches(p, (n_seasons, p.n_programs), rng)
    order = np.argsort(-c["record"], axis=1)
    rows = np.arange(n_seasons)[:, None]
    seeded = order[:, :p.n_playoff]
    rnd = np.zeros_like(c["record"], dtype=int)
    rnd[rows, seeded] = run_playoff(p, c["strength"][rows, seeded], rng)
    c["round"] = rnd
    c["free_week"] = FREE_WEEK[rnd]
    c["willing_early"] = (rnd > 0) & (rng.random(rnd.shape) < p.p_early)
    return c


def info_group(c, t):
    """What the hirer knows about each coach's season in week t.

    0 = no playoff; 1-4 = eliminated in that round; 10+k = still alive after
    k completed rounds (k = 0..3).
    """
    rnd, free = c["round"], c["free_week"]
    alive = (rnd > 0) & (free > t)
    return np.where(alive, 10 + ROUNDS_DONE[t], rnd), alive


def fit_timing_hirer(p, rng, n_seasons=20_000):
    """Fit the Bayesian hirer on every (coach, week) information state."""
    c = simulate_seasons(p, n_seasons, rng)
    recs, ress, ths, grps = [], [], [], []
    for t in range(T_LAST + 1):
        g, alive = info_group(c, t)
        first_seen = ((c["round"] == 0) & (t == 0)) | ((c["round"] > 0) & (c["free_week"] == t))
        keep = c["avail"] & (first_seen | alive)
        recs.append(c["record"][keep]); ress.append(c["res"][keep])
        ths.append(c["theta"][keep]); grps.append(g[keep])
    return BayesHirer().fit(np.concatenate(recs), np.concatenate(ress),
                            np.concatenate(ths), np.concatenate(grps))


def top_two(val):
    """Best and second-best value in each row (-inf where there is none)."""
    part = np.partition(val, -2, axis=1)
    return part[:, -1], part[:, -2]


def best_by_week(p, c, hirer):
    """Value of the best hire each week (before roster costs), who it is, whether he is still playing,
    and what else the hirer can see: see wait_state."""
    rows = np.arange(c["record"].shape[0])
    B, pick, alive_pick, states = [], [], [], []
    for t in range(T_LAST + 1):
        g, alive = info_group(c, t)
        post = hirer.predict(c["record"], c["res"], g)
        free = c["avail"] & (c["free_week"] <= t)
        val = np.where(free | (c["avail"] & alive & c["willing_early"]), post - p.early_cost * alive, -np.inf)
        i = val.argmax(axis=1)
        B.append(val[rows, i]); pick.append(i); alive_pick.append(alive[rows, i])
        states.append(wait_state(post, free, c["avail"] & alive))
    return np.array(B), np.array(pick), np.array(alive_pick), np.array(states)


# --- when to stop waiting (shared by the roster, money and calendar versions) -------------------
def wait_state(value, free, playing):
    """What the hirer can see today besides the best hire on offer: the best gettable coach whose season
    is over, and the best two gettable coaches still playing, valued without the mid-playoff cost."""
    over = np.where(free, value, -np.inf).max(axis=1)
    p1, p2 = top_two(np.where(playing, value, -np.inf))
    return np.stack([over, p1, p2])


def _wait_features(x, state, scale=None):
    """Regression terms for the gain from waiting. x = best hire today; state as in wait_state.

    The key term is the best hire if every coach still playing came free today, max(over, p1): that is
    the prize for waiting. `scale` holds the training ranges."""
    over, p1, p2 = state
    raw = [x, over, p1, p2]
    if scale is None:
        scale = []
        for v in raw:
            ok = np.isfinite(v)
            lo, hi = np.quantile(v[ok], [0.005, 0.995]) if ok.sum() > 20 else (0.0, 1.0)
            scale.append((lo, max(hi, lo + 1e-9)))
    none1, none2 = ~np.isfinite(p1), ~np.isfinite(p2)
    x_, o_, a_, b_ = [np.clip(np.where(np.isfinite(v), v, lo), lo, hi) for v, (lo, hi) in zip(raw, scale)]
    prize = np.where(none1, o_, np.maximum(o_, a_)) - x_
    lead = np.where(none1 | none2, 0.0, a_ - b_)
    a0 = np.where(none1, 0.0, a_ - x_)
    cols = [np.ones_like(x_), x_, x_**2, x_**3, prize, prize**2, prize**3, np.maximum(prize, 0),
            x_ * prize, x_**2 * prize, x_ * prize**2, a0, a0**2, a0**3, x_ * a0,
            o_ - x_, (o_ - x_)**2, lead, lead**2, none1 * 1.0, none2 * 1.0]
    return np.stack(cols, axis=-1), scale


def solve_waiting(now, states, none_value):
    """Best time to hire, by regression-based backward induction (Longstaff-Schwartz).

    now[t]: value of the best hire in step t with all costs taken off (-inf if nobody can be hired).
    states[t]: wait_state for step t, with step t's costs taken off.
    none_value: payoff if the last step comes and nobody can be hired.
    Waiting pays whatever the rule already solved for later steps delivers on each simulated path. The
    gain from waiting is regressed on everything the hirer can see; it hires when that gain is <= 0.
    """
    T = len(now) - 1
    V = np.where(np.isfinite(now[T]), now[T], none_value)
    fits = [None] * (T + 1)
    for t in range(T - 1, -1, -1):
        ok = np.isfinite(now[t])
        if ok.sum() < 60:
            continue                      # too few chances to hire to learn from: keep waiting
        X, scale = _wait_features(now[t][ok], states[t][:, ok])
        mu, sd = X.mean(axis=0), X.std(axis=0)
        sd = np.where(sd < 1e-9, 1.0, sd)
        mu[0], sd[0] = 0.0, 1.0
        beta, *_ = np.linalg.lstsq((X - mu) / sd, V[ok] - now[t][ok], rcond=1e-8)
        fits[t] = (beta, mu, sd, scale)
        hire = np.zeros(len(ok), bool)
        hire[ok] = ((X - mu) / sd) @ beta <= 0
        V = np.where(hire, now[t], V)
    return fits


def waiting_gain(fit, x, state):
    beta, mu, sd, scale = fit
    X, _ = _wait_features(x, state, scale)
    return ((X - mu) / sd) @ beta


def when_to_hire(now, states, fits, policy):
    """Step each season's search ends, and whether it ended with a hire.

    policy: "optimal" (the solved rule), "now" (first step with anyone to hire) or "wait" (last step).
    A step with nobody to hire is never a hire: the search goes on, and if the last step is empty too
    the search fails."""
    T, S = len(now) - 1, now.shape[1]
    step = np.full(S, -1)
    for t in range(T + 1):
        ok = np.isfinite(now[t])
        go = ok.copy()
        if t < T:
            if policy == "wait":
                go[:] = False
            elif policy == "optimal":
                if fits[t] is None:
                    go[:] = False
                else:
                    go[ok] = waiting_gain(fits[t], now[t][ok], states[t][:, ok]) <= 0
        step[go & (step < 0)] = t
    return np.where(step < 0, T, step), step >= 0


def _net_of_roster_cost(p, B, states):
    cost = roster_cost(p, np.arange(T_LAST + 1))
    return B - cost[:, None], states - cost[:, None, None]


def solve_stopping(p, hirer, rng, n_seasons=20_000):
    """The stopping rule for this one-hirer model (see solve_waiting)."""
    c = simulate_seasons(p, n_seasons, rng)
    B, _, _, states = best_by_week(p, c, hirer)
    now, st = _net_of_roster_cost(p, B, states)
    return solve_waiting(now, st, p.no_hire_talent - roster_cost(p, T_LAST))


def evaluate_policy(p, hirer, seasons, policy, rule=None):
    """Run a stopping policy on simulated seasons (pass the same seasons to
    compare policies on identical draws). policy: "optimal", "now", "wait"."""
    c = seasons
    rows = np.arange(c["record"].shape[0])
    B, pick, alive_pick, states = best_by_week(p, c, hirer)
    now, st = _net_of_roster_cost(p, B, states)
    week, found = when_to_hire(now, st, rule, policy)
    who = pick[week, rows]
    alive = alive_pick[week, rows] & found
    theta = np.where(found, c["theta"][rows, who], p.no_hire_talent)
    cost = roster_cost(p, week) + p.early_cost * alive
    return dict(week=week, theta=theta, found=found, post=np.where(found, B[week, rows], p.no_hire_talent),
                round=np.where(found, c["round"][rows, who], 0), mid_playoff=alive, cost=cost, net=theta - cost)


def quality_by_week(p, rng, n_seasons=20_000):
    """True talent of the best coach by week: free to talk, gettable, and
    gettable including mid-playoff leavers; next to the best in the country."""
    c = simulate_seasons(p, n_seasons, rng)
    best_overall = c["theta"].max(axis=1).mean()
    free, get, get_early = [], [], []
    for t in range(T_LAST + 1):
        f = c["free_week"] <= t
        alive = (c["round"] > 0) & ~f
        free.append(np.where(f, c["theta"], -np.inf).max(axis=1).mean())
        get.append(np.where(f & c["avail"], c["theta"], -np.inf).max(axis=1).mean())
        get_early.append(np.where(c["avail"] & (f | (alive & c["willing_early"])), c["theta"], -np.inf).max(axis=1).mean())
    return np.array(free), np.array(get), np.array(get_early), best_overall


# ----------------------------------------------------------------------------
# Layer 3: the funding race
# ----------------------------------------------------------------------------
@dataclass(frozen=True)
class RaceParams:
    start_res: float = -1.0    # the school starts underfunded (1 SD below average)
    rho: float = 0.25          # budget response: gain per unit of above-average wins
    kappa: float = 0.15        # pull back toward the old budget if winning stops
    sd_season: float = 1.0     # luck in a single season
    breakout_cut: float = 1.5  # a season this good counts as a breakout
    offer_bar: float = 0.6     # rich school offers if its talent estimate clears this bar
    n_years: int = 14          # seasons simulated per coach
    res_cap: float = 2.5       # budgets can't grow without limit
    # --- the three simplifications, each relaxable on its own ---
    memory: int = 2                  # seasons the rich school looks back over
    incumbent_learns: bool = False   # False: current school's view is fixed (sd_inc);
                                     # True: it starts vague and sharpens every season
    sd_inc_season: float = 1.2       # noise of each season's look when it learns
    budget_shape: str = "linear"     # "linear", "diminishing" (big seasons add less),
                                     # or "wins_only" (winning adds money, losing cuts none)


def budget_step(rp, w):
    if rp.budget_shape == "linear":
        return rp.rho * w
    if rp.budget_shape == "diminishing":
        return rp.rho * np.tanh(w)
    if rp.budget_shape == "wins_only":
        return rp.rho * np.maximum(w, 0)
    raise ValueError(rp.budget_shape)


def funding_race(p, rp, rng, n_coaches=200_000, rho_before=None):
    """Simulate coach careers at an underfunded school.

    rho_before: budget response up to the breakout season. Leave it out to use rp.rho throughout. Set it
    to one fixed value (with the same random seed) to compare response rates after the SAME breakout: every
    coach then has the same history up to it, and only the money that follows differs.

    Each offseason a rich school looks at the last `memory` seasons
    (resource-adjusted, shrunk for luck). If it likes what it sees it makes an
    offer; the coach goes unless the incumbent matches, and the incumbent's
    ability to match rises with its budget.
    """
    N, Y = n_coaches, rp.n_years
    theta = rng.normal(0, p.sd_talent, N)
    m = rng.normal(0, p.sd_match, N)
    value = incumbent_value(p, theta, m)
    var_v = p.sd_talent**2 + (p.fit_weight * p.sd_match)**2
    inc_est = None if rp.incumbent_learns else incumbent_estimate(p, theta, m, rng)
    sig_sum = np.zeros(N)
    res = np.full(N, rp.start_res)
    wins = np.zeros((N, Y))
    res_path = np.zeros((N, Y))
    breakout = np.full(N, -1)
    poached = np.full(N, -1)
    for y in range(Y):
        res_path[:, y] = res
        w = theta + p.beta_res * res + m + rng.normal(0, rp.sd_season, N)
        wins[:, y] = w
        here = poached < 0
        newly = here & (breakout < 0) & (w >= rp.breakout_cut)
        breakout[newly] = y
        if rp.incumbent_learns:
            sig_sum += value + rng.normal(0, rp.sd_inc_season, N)
            inc_est = sig_sum / ((y + 1) + rp.sd_inc_season**2 / var_v)
        k = min(rp.memory, y + 1)
        recent = wins[:, y - k + 1:y + 1].mean(axis=1) - p.beta_res * res_path[:, y - k + 1:y + 1].mean(axis=1)
        shrink = p.sd_talent**2 / (p.sd_talent**2 + p.sd_match**2 + rp.sd_season**2 / k)
        offer = here & (shrink * recent > rp.offer_bar)
        leaves = offer & ~matches(p, inc_est, res)
        poached[leaves] = y
        step = budget_step(rp, w)
        if rho_before is not None:
            step = np.where(breakout >= 0, step, budget_step(replace(rp, rho=rho_before), w))
        res = np.clip(res + step - rp.kappa * (res - rp.start_res), -3, rp.res_cap)
    return dict(theta=theta, breakout=breakout, poached=poached, res_path=res_path, wins=wins)


def poach_hazard(out, max_k=6, n_years=14):
    """Hazard of being poached in the k-th offseason after the breakout season
    (k = 0 is the offseason right after it), among breakout coaches still there."""
    b, q = out["breakout"], out["poached"]
    haz, n_risk = [], []
    for k in range(max_k + 1):
        yr = b + k
        at_risk = (b >= 0) & (yr < n_years) & ((q < 0) | (q >= yr))
        event = at_risk & (q == yr)
        n_risk.append(int(at_risk.sum()))
        haz.append(event.sum() / max(at_risk.sum(), 1))
    return np.array(haz), np.array(n_risk)


def race_summary(out, rp, K=5):
    """Share of breakout coaches poached within K offseasons (counting the one
    right after the breakout), and talent of those poached vs those who stayed.

    share_poached_all counts every coach the school started with, over all seasons. Use it to compare
    settings that change wins: they also change who breaks out, so share_poached alone then compares
    different coaches."""
    b, q = out["breakout"], out["poached"]
    eligible = (b >= 0) & (b <= rp.n_years - K - 1)
    gone = eligible & (q >= 0) & (q - b <= K - 1)
    return dict(share_poached_all=float((q >= 0).mean()),
                share_poached=float(gone.sum() / max(eligible.sum(), 1)),
                talent_poached=float(out["theta"][gone].mean()) if gone.any() else float("nan"),
                talent_stayed=float(out["theta"][eligible & ~gone].mean()))
