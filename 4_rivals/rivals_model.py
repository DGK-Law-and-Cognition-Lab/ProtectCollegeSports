"""
Rivals extension of the coaching-search model (piece 4).

Builds on the calendar version (../3_calendar/calendar_model.py), which builds on the money, roster and
base versions. Earlier files are not changed.

What rivals add
---------------
* A field of rival openings. On Dec 1 the school whose results are reported (one of the four budgets of
  pieces 2 and 3) shares the market with 21 other openings: 1 top (97th percentile), 4 rich (80th),
  5 middle (50th) and 11 poor (20th). That is the yearly average of FBS head-coach openings from 2021-22
  to 2025-26 by conference tier (../real_hires/), less the openings a school's own head coach left by
  taking another FBS job. Those come from the model itself: a sitting head coach hired away leaves an
  opening at his old school, which joins the market the next decision day with that program's budget
  type. (With MarketParams.chains = False, all 29 openings are there on Dec 1 instead.) Every opening of a
  type posts the same offer. The offers are picked against the rivals (offer_search), starting from piece
  3's, which were picked with no rivals: a larger offer now also puts a school ahead of rivals posting less.
* One coach, one job. Each decision day the openings act in a fixed order: those open since Dec 1 first,
  by offer and then budget, highest first; then openings left behind, in the order they opened. A coach
  hired by one school is gone for the others. The reported school's place among the openings of its type
  is drawn at random each season. A coach takes the first offer that meets his price and does not hold
  out for a later one.
* Outside candidates. Every opening also has two candidates no rival competes for. They stand for the 72%
  of real hires who were not sitting FBS head coaches: a coordinator at an FBS program, whom Sec. 110 covers,
  and someone it does not cover (an FCS or NFL coach, a position coach, an internal promotion). The school
  sees an estimate of each one's talent. The coordinator's team is as likely to have a bowl or playoff game
  left as the real coordinators' teams were. Outside candidates cost the school's going salary, owe no
  buyout and bring no followers.
* Waiting rules that answer the rivals. Each school's waiting rule (rule 3 of the README) now also sees how
  many rivals are still looking: those who would win a coach from it and those who would lose him to it.
  The rules are found by turns: every school type learns its best rule against the field, and the field
  moves part of the way to those rules (it weighs the new rule's predicted gain from waiting by `damp` and
  its old rule's by the rest), and so on until the field's hiring stops changing (MarketParams.n_iter,
  tol). Without that damping the turns can settle into a two-round cycle, the poor schools hiring a little
  earlier one round and a little later the next.
  The reported school is one more opening on top of the field. It does not change what the field does, so
  it can learn from the field's moves as they are; at the end it uses its best rule against the final
  field, which at convergence is the field's own.

With no rivals and no outside candidates the model is piece 3 exactly; tests/test_model_rules.py checks this.

Units: talent SD for value. All settings are made up except dates and the counts above.
"""
import os
import sys
from dataclasses import dataclass, field, replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
# appended, not put first, so a script's own run.py / figures.py are never shadowed by another step's
sys.path.append(os.path.join(HERE, "..", "3_calendar"))
sys.path.append(os.path.join(HERE, "..", "2_money"))
sys.path.append(os.path.join(HERE, "..", "1_roster"))
sys.path.append(os.path.join(HERE, "..", "0_base"))
import calendar_model as C      # noqa: E402

M, R, base = C.M, C.R, C.base
HIRERS = M.HIRERS               # the four budgets: name -> budget percentile
BIG = np.iinfo(np.int64).max    # "never" for steps


# Openings a year by type, 2021-22 to 2025-26 (../real_hires/): SEC, Big Ten and Notre Dame 26 in five years,
# ACC, Big 12 and Pac-12 38, the rest 80. Of these, 3, 11 and 26 opened because the school's own head coach
# was hired away; with `chains` the model makes those itself, so the field open on Dec 1 is the rest.
FIELD_ALL = (("Top (97th, Michigan-like)", 1), ("Rich (80th)", 4), ("Middle (50th)", 8), ("Poor (20th pct)", 16))
FIELD_DEC1 = (("Top (97th, Michigan-like)", 1), ("Rich (80th)", 4), ("Middle (50th)", 5), ("Poor (20th pct)", 11))


@dataclass(frozen=True)
class MarketParams:
    field: tuple = FIELD_DEC1   # rival openings on Dec 1, by type
    chains: bool = True         # a sitting head coach hired away leaves an opening at his old school, which
                                #   joins the market the next decision day (False: use FIELD_ALL instead)
    max_chain: int = 40         # most openings left behind in one season (never reached in practice; counted)
    outside: bool = True        # outside candidates (False = sitting FBS head coaches only, as in piece 3)
    out_mu: float = 0.8         # average estimated talent of an outside candidate. Set so that 28% of the
                                #   field's hires are sitting FBS head coaches under current rules, as in
                                #   2021-22 to 2025-26 (calibrate.py)
    out_sd: float = 0.5         # spread of those estimates (made up)
    out_noise: float = 0.5      # true talent around the school's estimate (made up)
    # Of the 104 real hires who were not sitting FBS head coaches, 39 were coordinators at another FBS school.
    # Another 14 were the school's own coordinators, whom Sec. 110 does not touch. Under current rules the two
    # outside candidates are equally likely to be hired, so the first comes from another school 2 x 39 / 104 of
    # the time.
    coord_away: float = 0.75
    # his team on Dec 1: no postseason, a bowl, the playoff. Those 39 came 8, 23 and 8 from such teams
    # (../real_hires/hire_days.csv)
    coord_post: tuple = (8 / 39, 23 / 39, 8 / 39)
    n_iter: int = 12            # most rounds of learning rules against the field
    tol: float = 0.01           # stop when no type's hiring shares (and mean day / 30) move more than this
    damp: float = 0.5           # weight of the new rule when the field updates (1 = jump to it)


# ----------------------------------------------------------------------------
# Outside candidates
# ----------------------------------------------------------------------------
def draw_outside(mk, c, cols, rng):
    """Two outside candidates for each of `cols` schools in each season. Arrays are (seasons, cols, 2):
    candidate 0 is, with chance coord_away, a coordinator at another FBS program (covered by Sec. 110), and
    otherwise the school's own coordinator or someone else the ban does not touch; candidate 1 is never covered.
    The coordinator's team is a real program of that season, so its bowl date or playoff run is the one
    simulated for that season."""
    S, N = c["record"].shape
    est = mk.out_mu + mk.out_sd * rng.normal(size=(S, cols, 2))
    theta = est + mk.out_noise * rng.normal(size=(S, cols, 2))
    pa = rng.random((S, cols, 2))
    cat = rng.choice(3, size=(S, cols), p=np.array(mk.coord_post) / sum(mk.coord_post))
    kinds = [(c["round"] == 0) & ~c["bowl"], c["bowl"], c["round"] > 0]
    team = np.zeros((S, cols), int)
    for j in range(cols):
        keys = rng.random((S, N))
        for q, mask in enumerate(kinds):
            pick = np.where(mask, keys, -1.0).argmax(axis=1)
            team[:, j] = np.where(cat[:, j] == q, pick, team[:, j])
    rows = np.arange(S)[:, None]
    away = rng.random((S, cols)) < mk.coord_away
    covered = np.stack([away, np.zeros((S, cols), bool)], axis=-1)

    def get(k, other):
        none = np.full((S, cols), other, c[k].dtype)
        return np.stack([np.where(away, c[k][rows, team], none), none], axis=-1)
    return dict(est=est, theta=theta, pa=pa, team=team, covered=covered,
                last=get("last", -1), round=get("round", 0), free=get("free", 0), bowl=get("bowl", False),
                record=get("record", 0.0), res=get("res", 0.0), bye=get("bye", 0.0))


def outside_terms(p, rp, mp, cp, cal, oc, day, exits):
    """Roster, recruiting and timing terms (talent SD) of naming each outside candidate on `day`, as the
    school can judge them then: a coordinator whose team is still in the playoff is valued over how far it
    may go (calendar_model.exit_odds, fitted on all playoff teams), and his attention is split as a head coach's
    would be. Same for every school (outside candidates bring no followers), so money is added per school."""
    h = M.Hirer(0.5, 1.0)                     # unused: with no followers the budget gap does not enter
    shape = oc["est"].shape
    alive = (oc["round"] > 0) & (oc["free"] > day) & oc["covered"]
    last = np.where(oc["covered"], oc["last"], -1)
    tv = np.empty(shape)
    known = ~alive
    tv[known] = C.value_terms(p, rp, mp, cp, cal, h, day, C.start_day(cal, day, last[known]), 0.5, 0.0,
                              oc["round"][known], last[known], False)[0]
    if alive.any():
        done = cal.rounds_done(day)
        odds = C.exit_odds(exits, oc, alive, done)
        tv[alive] = 0.0
        for j, r in enumerate(range(done + 1, 5)):
            last_r = np.full(alive.sum(), cal.last_game()[r])
            tv[alive] += odds[:, j] * C.value_terms(p, rp, mp, cp, cal, h, day, C.start_day(cal, day, last_r), 0.5,
                                                    0.0, np.full(alive.sum(), r), last_r, True)[0]
    return tv


# ----------------------------------------------------------------------------
# One school type: its offer, its expectations and its value of each head coach on a given day
# ----------------------------------------------------------------------------
class School:
    """What a school of one type knows and can pay: the calendar model's pieces for hirer h."""

    def __init__(self, p, rp, mp, cp, cal, h, ex):
        self.p, self.rp, self.mp, self.cp, self.cal, self.h, self.ex = p, rp, mp, cp, cal, h, ex
        self.offer = h.offer(mp)
        self.salary_cost = float(M.money_cost(mp, h.b, M.salary(mp, h.b)))   # outside candidate's pay
        self.fee = C.early_fee(p, cp, cal)

    def prepare(self, c):
        """Per season set: who this school could pay, and what each would cost in players."""
        mc = M.money_cost(self.mp, self.h.b, M.coach_cost(self.mp, self.h, c))
        can = M.gettable(self.mp, self.h, c) & np.isfinite(mc)
        return dict(can=can, bill=np.where(can, mc, 0.0))

    def day_values(self, c, prep, day):
        """calendar_model.daily_best for one day: value of hiring each coach (before any is taken) and
        whether he is still playing."""
        p, rp, mp, cp, cal, h, ex = self.p, self.rp, self.mp, self.cp, self.cal, self.h, self.ex
        can = prep["can"]
        g, alive = C.info_group(cal, c, day)
        et = ex.predict(c, g, "theta")
        ep = np.clip(ex.predict(c, g, "pa"), 0, 1)
        known = ~alive
        tv = np.full(et.shape, -np.inf)
        tv[known] = C.value_terms(p, rp, mp, cp, cal, h, day, C.start_day(cal, day, c["last"][known]), ep[known],
                                  c["res_pct"][known], c["round"][known], c["last"][known], False)[0]
        k = alive & can
        if k.any():
            done = cal.rounds_done(day)
            odds = C.exit_odds(ex.exits, c, k, done)
            tv[k] = 0.0
            for j, r in enumerate(range(done + 1, 5)):
                last_r = np.full(k.sum(), cal.last_game()[r])
                tv[k] += odds[:, j] * C.value_terms(p, rp, mp, cp, cal, h, day, C.start_day(cal, day, last_r), ep[k],
                                                    c["res_pct"][k], np.full(k.sum(), r), last_r, True)[0]
        return et + tv - prep["bill"], alive

    def options(self, c, prep, day, val, alive, avail, oc_val=None):
        """The school's best hire today among coaches still available, who it is, and what else it can see
        (base.wait_state). oc_val: (seasons, 2) value of its outside candidates, or None."""
        S = val.shape[0]
        rows = np.arange(S)
        free = prep["can"] & (c["free"] <= day) & avail
        playing = prep["can"] & alive & avail
        state = base.wait_state(val + self.fee * alive, free, playing)
        score = np.where(free | (playing & c["willing_early"]), val, -np.inf)
        i = score.argmax(axis=1)
        best = score[rows, i]
        pick, mid = i.copy(), alive[rows, i]
        if oc_val is not None:
            o = oc_val.argmax(axis=1)
            ob = oc_val[rows, o]
            use = ob > best
            best = np.where(use, ob, best)
            pick = np.where(use, c["record"].shape[1] + o, pick)    # N + 0 = coordinator, N + 1 = other
            mid = mid & ~use
            state[0] = np.maximum(state[0], ob)
        return best, pick, mid, state


# ----------------------------------------------------------------------------
# Waiting rules that see the rivals (base.solve_waiting with two more terms)
# ----------------------------------------------------------------------------
def wait_features(x, state, extra, scale=None):
    """base._wait_features plus the rivals still looking: n_hi (would win a coach from this school) and n_lo
    (would lose him to it), alone and times the prize for waiting. extra=None: base's terms only."""
    X, scale = base._wait_features(x, state, scale)
    if extra is None:
        return X, scale
    n_hi, n_lo = extra
    prize, a0 = X[:, 4], X[:, 11]
    cols = [n_hi, n_lo, n_hi * prize, n_lo * prize, n_hi * a0, n_hi**2]
    return np.concatenate([X, np.stack(cols, axis=-1)], axis=-1), scale


def solve_waiting(now, states, extras, none_value):
    """base.solve_waiting, with the rivals' terms when extras is not None. Same method: backward from the
    last step, regress the gain from waiting on what the school can see, hire when it is <= 0."""
    if extras is None:
        return base.solve_waiting(now, states, none_value)
    T = len(now) - 1
    V = np.where(np.isfinite(now[T]), now[T], none_value)
    fits = [None] * (T + 1)
    for t in range(T - 1, -1, -1):
        ok = np.isfinite(now[t])
        if ok.sum() < 60:
            continue
        X, scale = wait_features(now[t][ok], states[t][:, ok], extras[t][:, ok])
        mu, sd = X.mean(axis=0), X.std(axis=0)
        sd = np.where(sd < 1e-9, 1.0, sd)
        mu[0], sd[0] = 0.0, 1.0
        beta, *_ = np.linalg.lstsq((X - mu) / sd, V[ok] - now[t][ok], rcond=1e-8)
        fits[t] = (beta, mu, sd, scale)
        hire = np.zeros(len(ok), bool)
        hire[ok] = ((X - mu) / sd) @ beta <= 0
        V = np.where(hire, now[t], V)
    return fits


def waiting_gain(fit, x, state, extra):
    beta, mu, sd, scale = fit
    X, _ = wait_features(x, state, extra, scale)
    return ((X - mu) / sd) @ beta


N_BASE = base._wait_features(np.zeros(3), np.zeros((3, 3)))[0].shape[1]    # base's regression terms


class Mix:
    """A waiting rule that weighs the predicted gains from waiting of several solved rules (weights sum to
    1): the field's rule once it has moved part of the way to a new one."""
    def __init__(self, parts):
        self.parts = parts                  # [(weight, fits), ...]


def mix(old, new, w, floor=0.02):
    """Weight w on the new rule, 1 - w on the old one; parts whose weight falls under `floor` are dropped."""
    parts = [(w, new)] + [((1 - w) * a, f) for a, f in (old.parts if isinstance(old, Mix) else [(1.0, old)])]
    parts = [(a, f) for a, f in parts if a >= floor]
    tot = sum(a for a, _ in parts)
    return Mix([(a / tot, f) for a, f in parts])


def _gain(fit, x, state, extra):
    if extra is None or len(fit[0]) == N_BASE:
        return base.waiting_gain(fit, x, state)
    return waiting_gain(fit, x, state, extra)


def decide(fits, t, T, now, state, extra):
    """Hire today? The rule's answer, for every season (a step with nobody to hire is never a hire).
    A rule learned with no rivals (base's terms only) ignores `extra`."""
    ok = np.isfinite(now)
    if t == T:
        return ok
    if isinstance(fits, Mix):
        if any(f[t] is None for _, f in fits.parts):
            return np.zeros_like(ok)
        go = ok.copy()
        x, st, ex = now[ok], state[:, ok], None if extra is None else extra[:, ok]
        go[ok] = sum(a * _gain(f[t], x, st, ex) for a, f in fits.parts) <= 0
        return go
    if fits is None or fits[t] is None:
        return np.zeros_like(ok)
    go = ok.copy()
    if extra is None or len(fits[t][0]) == N_BASE:
        go[ok] = base.waiting_gain(fits[t], now[ok], state[:, ok]) <= 0
    else:
        go[ok] = waiting_gain(fits[t], now[ok], state[:, ok], extra[:, ok]) <= 0
    return go


def when_to_hire(now, states, extras, fits):
    """base.when_to_hire for the solved rule, with the rivals' terms."""
    if extras is None:
        return base.when_to_hire(now, states, fits, "optimal")
    T, S = len(now) - 1, now.shape[1]
    step = np.full(S, -1)
    for t in range(T + 1):
        go = decide(fits, t, T, now[t], states[t], extras[t])
        step[go & (step < 0)] = t
    return np.where(step < 0, T, step), step >= 0


# ----------------------------------------------------------------------------
# The market
# ----------------------------------------------------------------------------
@dataclass
class Season:
    """One set of simulated seasons: the coaches, and the outside candidates of the field, of every program
    (for openings a hire leaves behind) and of the reported school of each type."""
    c: dict
    oc_field: dict
    oc_focal: dict
    oc_prog: dict = None
    pos: dict = field(default_factory=dict)    # reported school's place among its type's slots, per season


class Market:
    def __init__(self, p, rp, mp, cp, cal, mk, offers, ex_seed, n_fit=10_000, alone_offers=None, schools=None):
        """offers: type name -> offer multiple posted by the field's openings of that type, and by the
        reported school when it has rivals. alone_offers: the reported school's offer when it has none
        (default: offers). ex_seed(name) -> seed for that type's expectation fit, the same for every offer
        size, as in piece 3's offer search. schools: a dict to share built schools between markets with the
        same rules, seeds and n_fit."""
        self.p, self.rp, self.mp, self.cp, self.cal, self.mk = p, rp, mp, cp, cal, mk
        self.grid = cal.grid()
        self.names = list(HIRERS)
        self.ex_seed, self.n_fit = ex_seed, n_fit
        self._schools = {} if schools is None else schools
        self.school = {k: self.school_for(k, offers[k]) for k in self.names}
        self.alone_school = {k: self.school_for(k, (alone_offers or offers)[k]) for k in self.names}
        # the field's slots, in the order a coach would pick them: larger offer, then richer school
        rank = sorted(self.names, key=lambda k: (-self.school[k].offer, -HIRERS[k]))
        counts = dict(mk.field)
        self.slots = [k for k in rank for _ in range(counts.get(k, 0))]
        self.start = {k: next((j for j, s in enumerate(self.slots) if s == k),
                              sum(1 for s in self.slots if rank.index(s) < rank.index(k))) for k in self.names}
        self.count = {k: counts.get(k, 0) for k in self.names}
        self.cost = np.array([self.school[k].salary_cost for k in self.names])
        # an opening left behind takes the type nearest its program's budget, within its conference tier
        by_b = sorted(self.names, key=lambda k: HIRERS[k])
        self._cuts = np.array([CUT_C, CUT_B, (HIRERS[by_b[2]] + HIRERS[by_b[3]]) / 2])
        self._code = np.array([self.names.index(k) for k in by_b])

    def school_for(self, k, mult):
        """The school of type k posting `mult` times its going salary (built once, then kept)."""
        key = (k, float(mult))
        if key not in self._schools:
            h = M.Hirer(HIRERS[k], mult, k)
            ex = C.fit_expect(self.p, self.rp, self.mp, self.cal, h, np.random.default_rng(self.ex_seed(k)), self.n_fit)
            self._schools[key] = School(self.p, self.rp, self.mp, self.cp, self.cal, h, ex)
        return self._schools[key]

    def place(self, k, sc):
        """Where one more Dec-1 opening of type k posting school sc's offer acts in each day's order: the
        number of the field's Dec-1 openings ahead of it (a larger offer, or the same offer and a larger
        budget), and whether it ties its own type's openings (the same offer), in which case its place among
        them is drawn each season (Season.pos)."""
        d, b = sc.offer, HIRERS[k]
        ahead = sum(1 for s in self.slots if self.school[s].offer > d + 1e-9
                    or (abs(self.school[s].offer - d) <= 1e-9 and HIRERS[s] > b))
        return ahead, abs(self.school[k].offer - d) <= 1e-9

    def probes(self):
        """One more Dec-1 opening for every offer size each type could post (M.offer_sizes, which drops
        sizes the $13M salary ceiling makes identical): (type, multiple) -> (type, school)."""
        return {(k, m): (k, self.school_for(k, m)) for k in self.names for m in M.offer_sizes(self.mp, HIRERS[k])}

    def type_of(self, b):
        """Type index (into self.names) of a program with budget percentile b."""
        return self._code[np.searchsorted(self._cuts, b, side="right")]

    def seasons(self, n, rng, rng_out, rng_pos):
        c = C.simulate(self.p, self.rp, self.mp, self.cal, n, rng)
        J = len(self.slots)
        oc_field = draw_outside(self.mk, c, J, rng_out) if J else None
        oc_focal = draw_outside(self.mk, c, len(self.names), rng_out)
        oc_prog = draw_outside(self.mk, c, c["record"].shape[1], rng_out) if self.mk.chains else None
        pos = {k: rng_pos.integers(0, self.count[k] + 1, n) for k in self.names}
        return Season(c, oc_field, oc_focal, oc_prog, pos)

    def exits_all(self):
        """Exit odds of a playoff team from record, budget and bye, over all playoff teams (for the
        coordinators' teams). Fitted once, on seasons of their own, so no school learns from the season it is in."""
        if "exits" not in self._schools:
            c = C.simulate(self.p, self.rp, self.mp, self.cal, self.n_fit, np.random.default_rng(self.ex_seed("playoff exits")))
            self._schools["exits"] = C.fit_exits(c, np.ones(c["record"].shape, bool))
        return self._schools["exits"]

    def oc_values(self, oc, exits, day, q):
        """Value of outside candidates on `day`. oc: arrays (seasons, cols, 2); q: type index of each
        column, (cols,) or (seasons, cols). Returns (seasons, cols, 2)."""
        tv = outside_terms(self.p, self.rp, self.mp, self.cp, self.cal, oc, day, exits)
        cost = self.cost[q]
        cost = cost[None, :, None] if cost.ndim == 1 else cost[:, :, None]
        return oc["est"] + tv - cost

    @staticmethod
    def _take(oc, rows, prog):
        """Outside candidates of program prog[s] in each season s, shaped (seasons, 1, 2)."""
        out = {}
        for key, v in oc.items():
            if isinstance(v, np.ndarray) and v.ndim >= 2:
                x = v[rows, prog]
                out[key] = x[:, None, :] if x.ndim == 2 else x[:, None]
            else:
                out[key] = v
        return out

    def run(self, sea, rules, focal=True, alone=False, outside=None, who=None):
        """One pass through the hiring season.

        rules: type name -> waiting rule (from solve_waiting), used by the field's openings of that type.
        focal: also record, for the reported school of each type, what it can see each day (to learn its
               rule, or to score it).
        alone: the reported school has no rivals (no field, no openings left behind).
        outside: False to leave out outside candidates for this pass (default: the market's setting).
        who: the reported schools, key -> (type name, School); default one per type, posting the field's
               offer (alone: alone_offers). Each acts at its place in the order (Market.place) and sees
               its own type's outside candidates.
        The field's openings act each day in a fixed order: those open since Dec 1 by offer (then budget),
        then those a hire left behind, in the order they opened; an opening left behind starts looking
        the next day of the grid. A coach taken by an earlier opening is gone for the later ones.
        Returns the field's hires and, per reported school, its now / states / extras / pick / mid, with its
        type and School."""
        c, grid = sea.c, self.grid
        mk = self.mk if outside is None else replace(self.mk, outside=outside)
        S, N = c["record"].shape
        rows = np.arange(S)
        slots = [] if alone else self.slots
        J, T = len(slots), len(grid) - 1
        CJ = mk.max_chain if (mk.chains and not alone) else 0
        W = J + CJ
        fs = {k: id(self.school[k]) for k in self.names}
        need = {id(self.school[k]): self.school[k] for k in self.names} if W else {}   # schools to value each day
        if focal:
            if who is None:
                who = {k: (k, (self.alone_school if alone else self.school)[k]) for k in self.names}
            need.update({id(sc): sc for _, sc in who.values()})
        prep = {i: sc.prepare(c) for i, sc in need.items()}
        can4 = np.stack([prep[fs[k]]["can"] for k in self.names]) if W else None
        exits = self.exits_all() if mk.outside else None
        taken_step = np.full((S, N), BIG, np.int64)
        hire_step = np.full((S, W), BIG, np.int64)
        open_step = np.full((S, W), BIG, np.int64)
        open_step[:, :J] = -1
        qcol = np.full((S, W), -1)
        qcol[:, :J] = [self.names.index(k) for k in slots]
        prog = np.full((S, W), -1)
        f_pick, f_day, f_mid = np.full((S, W), -1), np.full((S, W), -1), np.zeros((S, W), bool)
        n_chain = np.zeros(S, int)
        dropped = 0
        rec = {key: dict(now=[], states=[], extras=[], pick=[], mid=[]) for key in who} if focal else None
        places = {key: self.place(k, sc) for key, (k, sc) in who.items()} if (focal and W) else None
        fq = np.arange(len(self.names))
        anyone = self.school[self.names[0]]          # options() uses only what all types share
        for t, day in enumerate(grid):
            dv = {i: sc.day_values(c, prep[i], day) for i, sc in need.items()}
            alive = next(iter(dv.values()))[1]
            if W:
                vals = {k: dv[fs[k]] for k in self.names}
                val4 = np.stack([vals[k][0] for k in self.names])
            ocv = self.oc_values(sea.oc_field, exits, day, qcol[0, :J])[:, :, :] if (J and mk.outside) else None
            for col in range(W):
                step = t * W + col
                if col < J:
                    act = hire_step[:, col] == BIG
                    qv = np.full(S, qcol[0, col])
                    val, pr = vals[slots[col]][0], prep[fs[slots[col]]]
                    oc = None if ocv is None else ocv[:, col]
                else:
                    if not (n_chain > col - J).any():
                        break
                    act = (open_step[:, col] < t * W) & (hire_step[:, col] == BIG)
                    if not act.any():
                        continue
                    qv = qcol[:, col].clip(0)
                    val, pr = val4[qv, rows], dict(can=can4[qv, rows])
                    oc = (self.oc_values(self._take(sea.oc_prog, rows, prog[:, col].clip(0)), exits, day,
                                         qv[:, None])[:, 0] if mk.outside else None)
                avail = taken_step == BIG
                best, pick, mid, state = anyone.options(c, pr, day, val, alive, avail, oc)
                open_now = (open_step < step) & (hire_step == BIG)
                extra = np.stack([open_now[:, :col].sum(axis=1), open_now[:, col + 1:].sum(axis=1)]).astype(float)
                go = np.zeros(S, bool)
                for q in np.unique(qv[act]):
                    m = act & (qv == q)
                    go[m] = decide(rules.get(self.names[q]), t, T, best[m], state[:, m], extra[:, m])
                hc = go & (pick < N)
                taken_step[rows[hc], pick[hc]] = step
                hire_step[go, col] = step
                f_pick[go, col], f_day[go, col], f_mid[go, col] = pick[go], day, mid[go]
                if CJ and hc.any():                      # the coach's old school now has an opening
                    s, i = rows[hc], pick[hc]
                    room = n_chain[s] < CJ
                    dropped += int((~room).sum())
                    s, i = s[room], i[room]
                    cc = J + n_chain[s]
                    open_step[s, cc] = step
                    prog[s, cc] = i
                    qcol[s, cc] = self.type_of(c["res_pct"][s, i])
                    n_chain[s] += 1
            if not focal:
                continue
            ocf = self.oc_values(sea.oc_focal, exits, day, fq) if mk.outside else None
            for key, (k, sc) in who.items():
                q = self.names.index(k)
                if W:
                    ahead, tie = places[key]
                    o = ahead + (sea.pos[k] if tie else np.zeros(S, int))  # its place in today's order
                    fstep = (t * W + o)[:, None]
                    avail = taken_step >= fstep
                    open_at = (open_step < fstep) & (hire_step >= fstep)      # those acting later today still look open
                    before = np.arange(W)[None, :] < o[:, None]
                    extra = np.stack([(before & open_at).sum(axis=1), (~before & open_at).sum(axis=1)]).astype(float)
                else:
                    avail, extra = np.ones((S, N), bool), None
                best, pick, mid, state = sc.options(c, prep[id(sc)], day, dv[id(sc)][0], alive, avail,
                                                    None if ocf is None else ocf[:, q])
                r = rec[key]
                r["now"].append(best); r["states"].append(state); r["pick"].append(pick); r["mid"].append(mid)
                r["extras"].append(extra)
        exists = open_step < BIG
        out = dict(field=dict(pick=f_pick, day=f_day, mid=f_mid, q=qcol, exists=exists, prog=prog,
                              chain=np.arange(W)[None, :] >= J, dropped=dropped, n_fixed=J))
        if focal:
            for k, r in rec.items():
                r["now"], r["states"], r["pick"], r["mid"] = (np.array(r[x]) for x in ("now", "states", "pick", "mid"))
                r["extras"] = None if r["extras"][0] is None else np.array(r["extras"])
                r["type"], r["school"] = who[k]
            out["focal"] = rec
        return out

    def none_value(self, k, sc=None):
        sc = sc or self.school[k]
        return C.no_hire_value(self.p, self.rp, self.mp, self.cp, self.cal, sc.h, self.grid[-1])

    def learn(self, rec):
        """Each reported school's best waiting rule against what it saw (one pass of run())."""
        return {key: solve_waiting(r["now"], r["states"], r["extras"], self.none_value(r["type"], r["school"]))
                for key, r in rec.items()}

    def equilibrium(self, sea, log=print):
        """Rules for every type: start from each type's rule with no rivals; each round, every type learns its
        best rule against the field, and the field moves part of the way to it (MarketParams.damp; all the
        way in the first round, from the no-rivals rules). Stops when the field's hiring settles.
        Returns (best rules against the final field, the field's rules, the no-rivals rules, trace)."""
        alone_rules = self.learn(self.run(sea, {}, alone=True)["focal"])
        field = alone_rules
        trace, prev = [], None
        for it in range(self.mk.n_iter):
            out = self.run(sea, field)
            stats = self.field_shares(sea, out["field"])
            move = None if prev is None else max(abs(stats[k][x] - prev[k][x]) / (30 if x == "mean_day" else 1)
                                                 for k in stats for x in stats[k])
            trace.append(dict(round=it, move=move, field=stats))
            if log:
                log(f"  round {it}: " + "  ".join(f"{k[:4]} day {s['mean_day']:.1f} hc {s['hc']:.2f} dec1 {s['dec1']:.2f}"
                                                for k, s in stats.items()) + ("" if move is None else f"  move {move:.3f}"))
            best = self.learn(out["focal"])
            if move is not None and move < self.mk.tol:
                break
            field = best if it == 0 else {k: mix(field[k], best[k], self.mk.damp) for k in best}
            prev = stats
        trace[-1]["converged"] = bool(move is not None and move < self.mk.tol)
        return best, field, alone_rules, trace

    def field_shares(self, sea, fld):
        """Hiring by type in the field (openings left behind included): mean day, share of sitting FBS head
        coaches, share hired Dec 1."""
        N = sea.c["record"].shape[1]
        out = {}
        for q, k in enumerate(self.names):
            m = fld["exists"] & (fld["q"] == q) & (fld["day"] >= 0)
            if m.any():
                day, pick = fld["day"][m], fld["pick"][m]
                out[k] = dict(mean_day=float(day.mean()), hc=float((pick < N).mean()), dec1=float((day == 0).mean()))
        return out

    # ------------------------------------------------------------------
    # What a hire really delivers
    # ------------------------------------------------------------------
    def realised(self, k, sea, q, step, found, pick, mid, pop_fit=None, sc=None):
        """calendar_model.realised for the reported school of type k (column q of its outside candidates),
        with outside hires scored on their own terms. sc: its School (default the field's of type k)."""
        p, rp, mp, cp, cal = self.p, self.rp, self.mp, self.cp, self.cal
        sc = sc or self.school[k]
        c = sea.c
        S, N = c["record"].shape
        rows = np.arange(S)
        who = pick[step, rows]
        is_oc = found & (who >= N)
        hc_pick = np.where(pick >= N, 0, pick)
        out = C.realised(p, rp, mp, cp, cal, sc.h, c, step, found & ~is_oc, hc_pick, mid & (pick < N), pop_fit)
        day = out["day"]
        last = np.where(found & ~is_oc, c["last"][rows, hc_pick[step, rows]], -1)
        kind = np.where(~found, -1, np.where(is_oc, 2, 0))
        if is_oc.any() and sea.oc_focal is not None:
            o = (who - N).clip(0, 1)
            g = lambda key: sea.oc_focal[key][rows, q, o]                                    # noqa: E731
            cov = g("covered")
            split = cov & (g("round") > 0) & (g("free") > day)          # his team is still in the playoff
            oc_last = np.where(cov, g("last"), -1)
            st = np.where(cov, C.start_day(cal, day, oc_last), day)
            tv, parts = C.value_terms(p, rp, mp, cp, cal, sc.h, day, st, g("pa"), 0.0, np.zeros(S, int), oc_last, split)
            kind = np.where(is_oc & cov, 1, kind)
            th = g("theta")
            net = th + tv - sc.salary_cost
            for key in ("theta", "net", "start"):
                out[key] = np.where(is_oc, {"theta": th, "net": net, "start": st}[key], out[key])
            out["money"] = np.where(is_oc, sc.salary_cost, out["money"])
            out["parts"] = {kk: np.where(is_oc, parts[kk], v) for kk, v in out["parts"].items()}
            for key in ("b_old", "record", "res"):          # no old school's budget or record to speak of
                out[key] = np.where(is_oc, np.nan, out[key])
            out["exo"] = out["exo"] & ~is_oc
            last = np.where(is_oc, oc_last, last)
        out["found"] = found
        out["kind"] = kind                      # 0 sitting FBS head coach, 1 another school's coordinator, 2 other, -1 nobody
        out["last"] = last                      # last game of his old team (-1: none left, or not coaching)
        out["still_playing"] = found & (last >= day)
        return out


# ----------------------------------------------------------------------------
# Summaries
# ----------------------------------------------------------------------------
CUT_C, CUT_B = 66 / 136, 101 / 136      # budget percentiles of the real tiers (../real_hires/compare.py)


def summarise(cal, r):
    """calendar_model.summarise for one realised result, plus who was hired."""
    s = C.summarise(cal, {"optimal": r, "now": r})["optimal"]
    f = r["found"]
    m = lambda x: float(np.where(f, x, False).mean())     # noqa: E731
    hc = r["kind"] == 0
    barred = r["still_playing"] & (r["kind"] >= 0) & (r["kind"] <= 1)     # covered, old team still playing
    s.update(share_hc=m(hc), share_coordinator=m(r["kind"] == 1), share_other=m(r["kind"] == 2),
             still_playing=m(r["still_playing"]), barred=m(barred),
             misses_signing=m(barred & C.misses_signing(r["day"], np.maximum(r["day"], r["last"] + 1))),
             hc_playoff=float((r["round"][hc] > 0).mean()) if hc.any() else None,
             hc_old_tier_c=float((r["b_old"][hc] < CUT_C).mean()) if hc.any() else None,
             coach=float((r["net"] + r["money"]).mean()))
    return s


TIER = {"Poor (20th pct)": "C", "Middle (50th)": "B", "Rich (80th)": "A", "Top (97th, Michigan-like)": "A"}
TIMING = [("By Dec 1", -999, 0)] + list(C.BUCKETS[1:])          # as ../real_hires/compare.py


def field_summary(mkt, sea, fld):
    """Who the field's openings hire (openings left behind included), by type and by conference tier: the
    measures the real-hire check reports (../real_hires/compare.py, real_summary). A hire is "barred" if
    Sec. 110 covers him (a sitting head coach or a coordinator) and his old team still has a game on the
    day he is hired; under current rules that is what the ban would have done."""
    c = sea.c
    S, N = c["record"].shape
    W, J = fld["pick"].shape[1], fld["n_fixed"]
    rows = np.arange(S)[:, None]
    pick, day = fld["pick"], fld["day"]
    hc = (pick >= 0) & (pick < N)
    i = np.where(hc, pick, 0)
    # each opening's first outside candidate: his team's last game, and whether he comes from another school
    lastc, away = np.full((S, W), -1), np.zeros((S, W), bool)
    for key, x in (("last", lastc), ("covered", away)):
        if J and sea.oc_field is not None:
            x[:, :J] = sea.oc_field[key][:, :, 0]
        if W > J and sea.oc_prog is not None:
            x[:, J:] = sea.oc_prog[key][rows, fld["prog"][:, J:].clip(0), 0]
    coord = (pick == N) & away
    other = (pick >= N) & ~coord
    last = np.where(hc, c["last"][rows, i], np.where(coord, lastc, -1))
    playing = (day >= 0) & (last >= day)
    barred = playing & (hc | coord)
    delay = last + 1 - day
    b_old, rnd = c["res_pct"][rows, i], c["round"][rows, i]
    share = lambda x, m: float(x[m].mean()) if m.any() else None          # noqa: E731

    def measures(e):
        m = e & (day >= 0)
        h = hc & m
        d = day[m]
        return dict(
            openings=float(e.sum() / S), left_behind=float((e & fld["chain"]).sum() / S),
            unfilled=float((e & (day < 0)).sum() / S),
            sitting_fbs_hc=share(hc, m), coordinator=share(coord, m), other=share(other, m),
            timing={b: float(((d >= lo) & (d <= hi)).mean()) for b, lo, hi in TIMING},
            mean_day=float(d.mean()), before_signing=float((d < C.ESP[0]).mean()),
            hc_still_playing=share(playing, h), barred=share(barred, m),
            misses_signing=share(barred & C.misses_signing(day, np.maximum(day, last + 1)), m),
            delay_median=float(np.median(delay[barred & m])) if (barred & m).any() else None,
            hc_playoff=share(rnd > 0, h),
            hc_old_tier={"C": share(b_old < CUT_C, h), "B": share((b_old >= CUT_C) & (b_old < CUT_B), h),
                         "A": share(b_old >= CUT_B, h)},
        )

    e = fld["exists"]
    by_type = {k: measures(e & (fld["q"] == q)) for q, k in enumerate(mkt.names) if (e & (fld["q"] == q)).any()}
    tiers = {}
    for t in ("A", "B", "C"):
        qs = [q for q, k in enumerate(mkt.names) if TIER[k] == t]
        tiers[t] = measures(e & np.isin(fld["q"], qs))
    tiers["All"] = measures(e)
    return dict(by_type=by_type, by_tier=tiers, dropped=fld["dropped"])


# ----------------------------------------------------------------------------
# Scenarios
# ----------------------------------------------------------------------------
CUR, BAN = "Current rules", "Sec. 110 ban"
CAL, BCAL = "Jan 8 end + portal after final", "Sec. 110 + Jan 8 end + portal after final"
ACT = "Act as written (Sec. 110 + money rules)"
HOUSE_TODAY = "House version from 2028, today's calendar (ban + money rules + buyout limit)"
SENATE = "Senate version (ban + Jan 8 end + portal after final + money rules)"
HOUSE_POST = "House version from 2028 (ban + Jan 8 end + portal after final + money rules + buyout limit)"
MODES = ("rivals", "alone", "alone, no outside candidates")


def scenarios():
    """name -> (calendar, limit on leaving buyouts in years of salary or None, piece 3 file holding the offers).
    The same rule sets as ../3_calendar/run.py and versions.py, under the same names. The "House version" is
    the final Act: the Senate accepted it on Dec 19-20, 2026."""
    sc = C.scenarios()
    full = replace(sc[BCAL], money_rules=True)
    S = {CUR: (sc[CUR], None, "results"), BAN: (sc[BAN], None, "results"), CAL: (sc[CAL], None, "results"),
         BCAL: (sc[BCAL], None, "results"), ACT: (sc[ACT], None, "results"),
         HOUSE_TODAY: (sc[ACT], 1.0, "versions"), SENATE: (full, None, "versions"), HOUSE_POST: (full, 1.0, "versions")}
    return {k: (replace(cal, name=k), years, src) for k, (cal, years, src) in S.items()}


def piece3_offers(src, sname):
    """Each type's offer multiple in piece 3 under the same rules (../3_calendar/<src>.json)."""
    import json
    out = json.load(open(os.path.join(HERE, "..", "3_calendar", f"{src}.json")))["out"][sname]
    return {k: out[k]["offer"]["mult"] for k in HIRERS}


def _rng(key):
    return np.random.default_rng(C._crc(key))


def money_params(cal, years, offer_cap=None):
    """The money rules of a scenario: the final Act's limit on leaving buyouts if `years` is given, the Act's money rules if
    the calendar says so. offer_cap: the salary ceiling in $M a year (np.inf for none); default the $13M
    of M.MoneyParams."""
    mp0 = M.MoneyParams() if offer_cap is None else replace(M.MoneyParams(), offer_cap=offer_cap)
    mp0 = M.house_buyouts(mp0, years) if years is not None else mp0
    return M.pcsa(mp0) if cal.money_rules else mp0


def offer_search(sname, cal, years, src, mk=None, n=3_000, key="rivals|offer", log=print, max_rounds=6, cp=None,
                 offer_cap=None, rp=None):
    """Each type's offer against rivals. Starts from piece 3's offers, which were picked with no rivals.
    Each round, the field posts the current offers and its waiting rules settle (Market.equilibrium). Then
    one more opening of each type tries every offer size against that field (Market.probes): a larger
    offer can reach coaches who cost more and puts the school ahead of rivals posting less. Each size uses
    its best waiting rule against the field, learned on training seasons and scored on separate test
    seasons, the same seasons for every size, as in piece 3's offer search. A type moves to the size worth
    the most only if it beats the type's current offer by more than the 95% margin of the difference, and
    the whole field of that type moves with it. Without that margin the poor and middle schools' offers go
    round in a cycle: when all of a type's openings offer a lot, one does better offering less (it gives up
    little place in the order and saves money); when all offer little, one does better offering more (it goes
    first among them). Those swings are worth under 0.02 SD to a poor school and 0.05 to a middle one.
    Stops when no type's offer changes ("settled"). If the offers come back to ones already tried, that is a
    cycle even with the margin: the search stops and uses the offers the cycle comes back to ("cycle"). If
    max_rounds pass with new offers every time, it uses the last ones ("ran out of rounds"), which says nothing
    about where the search would have ended. Seeds depend only on `key`. offer_cap: the salary ceiling
    (money_params).
    Returns (offers, rounds, settled): rounds holds, for each round, the offers the field posted and every
    size's value against it; the last round's "stop" says why the search ended."""
    p, rp, cp = base.Params(), rp or R.RosterParams(), cp or C.CalParams()
    mp = money_params(cal, years, offer_cap)
    mk = mk or MarketParams()
    alone = piece3_offers(src, sname)
    offers, tried, rounds, schools = dict(alone), [], [], {}
    tr = te = None
    for it in range(max_rounds):
        mkt = Market(p, rp, mp, cp, cal, mk, offers, ex_seed=lambda k: C._crc(f"{key}|ex|{k}"), n_fit=n,
                     alone_offers=alone, schools=schools)
        if tr is None:      # the seasons do not depend on the offers
            tr = mkt.seasons(n, _rng(f"{key}|train"), _rng(f"{key}|train|out"), _rng(f"{key}|train|pos"))
            te = mkt.seasons(n, _rng(f"{key}|test"), _rng(f"{key}|test|out"), _rng(f"{key}|test|pos"))
        _, field, _, trace = mkt.equilibrium(tr, log=None)
        who = mkt.probes()
        prules = mkt.learn(mkt.run(tr, field, who=who)["focal"])
        out = mkt.run(te, field, who=who)["focal"]
        nets = {}
        for (k, m), r in out.items():
            step, ok = when_to_hire(r["now"], r["states"], r["extras"], prules[(k, m)])
            nets[(k, m)] = mkt.realised(k, te, mkt.names.index(k), step, ok, r["pick"], r["mid"], sc=r["school"])["net"]
        table = {k: {} for k in mkt.names}
        for (k, m), x in nets.items():
            d = x - nets[(k, offers[k])]
            table[k][m] = dict(net=float(x.mean()), dollars=mkt.school_for(k, m).offer,
                               vs_posted=float(d.mean()), margin=float(1.96 * d.std() / np.sqrt(len(d))))
        new = {}
        for k in mkt.names:
            m = max(table[k], key=lambda m: table[k][m]["net"])
            new[k] = m if table[k][m]["vs_posted"] > table[k][m]["margin"] else offers[k]
        rounds.append(dict(offers=dict(offers), field_rounds=len(trace), field_settled=trace[-1]["converged"],
                           table={k: {str(m): v for m, v in t.items()} for k, t in table.items()}, best=dict(new)))
        if log:
            log(f"  offers round {it}: posted " + "  ".join(f"{k[:4]} {offers[k]}" for k in mkt.names)
                + "  best " + "  ".join(f"{k[:4]} {new[k]}" for k in mkt.names)
                + f"  (field settled in {len(trace)}{'' if trace[-1]['converged'] else ', NOT SETTLED'})")
        if new == offers:
            rounds[-1]["stop"] = "settled"
            return offers, rounds, True
        tried.append(dict(offers))
        if new in tried:
            rounds[-1].update(stop="cycle", cycle_from=tried.index(new))
            return new, rounds, False
        offers = new
    rounds[-1]["stop"] = "ran out of rounds"
    return offers, rounds, False


def build(sname, cal, years, src, mk=None, n=10_000, key="rivals", log=print, modes=MODES, cp=None, offers=None,
          offer_cap=None, rp=None):
    """The market for one scenario and its rules, learned on training seasons: with rivals (the
    equilibrium), alone, and alone with no outside candidates. Then its test seasons. Seeds depend only on
    `key`, so every scenario sees the same seasons. offers: the offers posted with rivals (offer_search);
    default piece 3's. With no rivals the school posts piece 3's offer, which was picked with none.
    offer_cap: the salary ceiling (money_params). rp: the roster settings, for runs that move them.
    Returns (market, test seasons, rules, trace): rules by mode, plus "field", the rules the field's
    openings use with rivals."""
    p, rp, cp = base.Params(), rp or R.RosterParams(), cp or C.CalParams()
    mp = money_params(cal, years, offer_cap)
    mk = mk or MarketParams()
    alone = piece3_offers(src, sname)
    mkt = Market(p, rp, mp, cp, cal, mk, offers or alone, ex_seed=lambda k: C._crc(f"{key}|ex|{k}"), n_fit=n,
                 alone_offers=alone)
    tr = mkt.seasons(n, _rng(f"{key}|train"), _rng(f"{key}|train|out"), _rng(f"{key}|train|pos"))
    best, field, alone_rules, trace = mkt.equilibrium(tr, log=log)
    rules = {"rivals": best, "field": field, "alone": alone_rules}
    if "alone, no outside candidates" in modes:
        rules["alone, no outside candidates"] = mkt.learn(mkt.run(tr, {}, alone=True, outside=False)["focal"])
    del tr
    te = mkt.seasons(n, _rng(f"{key}|test"), _rng(f"{key}|test|out"), _rng(f"{key}|test|pos"))
    return mkt, te, rules, trace


def score(mkt, te, rules, modes=MODES):
    """Test seasons: the field's hires (with rivals), and each reported school's result in each mode.
    Returns (field summary, {mode: {type: summary}}, {mode: {type: season-by-season arrays}})."""
    args = {"rivals": dict(), "alone": dict(alone=True), "alone, no outside candidates": dict(alone=True, outside=False)}
    summ, seas, fld = {}, {}, None
    for mode in modes:
        out = mkt.run(te, rules["field"] if mode == "rivals" else {}, **args[mode])
        if mode == "rivals":
            fld = field_summary(mkt, te, out["field"])
        summ[mode], seas[mode] = {}, {}
        for q, k in enumerate(mkt.names):
            r = out["focal"][k]
            step, ok = when_to_hire(r["now"], r["states"], r["extras"], rules[mode][k])
            res = mkt.realised(k, te, q, step, ok, r["pick"], r["mid"], sc=r["school"])
            summ[mode][k] = summarise(mkt.cal, res)
            seas[mode][k] = dict(net=res["net"], theta=res["theta"], money=res["money"],
                                 playing=res["still_playing"].astype(float),
                                 dec1=(res["day"] == 0).astype(float), hc=(res["kind"] == 0).astype(float))
    return fld, summ, seas
