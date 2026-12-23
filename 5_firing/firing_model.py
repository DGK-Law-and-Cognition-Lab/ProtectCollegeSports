"""
Firing extension of the coaching-search model (piece 5).

Builds on the rivals version (../4_rivals/rivals_model.py). Earlier files are not changed.

What firing adds
----------------
* A firing decision at every one of the 130 programs. Each Sunday from Sep 13 to Nov 29 a school compares
      keeping its coach:  what it thinks he is worth to it (talent + 2 x fit, base_model.incumbent_value),
                          plus `keep_extra`, what it would give up by changing coaches at all
      firing him:         what an opening like its own is worth on the hiring market that day (from the market
                          below), plus `lead` for each week the search starts early, less the buyout's cost
  and fires him when firing beats both keeping him and waiting another week to see more games. That is an
  optimal-stopping problem, solved exactly (thresholds).
* What the school knows firms up over the season. By the last game its view is the one the money piece
  already uses for counteroffers (`est`). Before that the view carries extra error, SD `sd_learn` before the
  first game, shrinking to zero with games played.
* A firing buyout, separate from the leaving buyout: `fire_mult` x budget percentile years of the coach's
  salary, with a spread, paid over `fire_years`. Money it takes from players is priced as everywhere else
  (money_model.money_cost), on top of what a new coach costs at the offers schools of its type post, averaged
  over the spread of those costs (HIRE_COSTS). A school that cannot pay at all cannot fire. The hire itself is
  then made as if the buyout were not owed; `over_budget` in results.json counts how often the two together
  would not fit. `fire_limit` caps it, in years of salary, at schools over the $80M line (Sec. 114(e)(3)(B)(ii));
  `new_share` is the share of those schools' coaches whose contracts were signed under the cap, since the
  Act bars "entering into" such contracts and so spares deals already signed.
* Openings that come from decisions. Every season's openings are the schools that fired, plus coaches who
  retire, resign or leave for another kind of job (drawn at their real yearly rate and dates), plus, as in
  piece 4, the openings left behind when a sitting head coach is hired away. A school is ready to hire
  `search_days` after its job opens, and never before Dec 1, the first day of the hiring grid.
* Fired coaches in the pool. They are out of a job, so there is no leaving buyout and no counteroffer, and
  they are free at once. Hirers see that a coach was fired and when, and judge fired coaches as a group of
  their own; they also know that every other coach was not fired. Under Sec. 110 a fired head coach is
  covered (he "served" that season), so he waits until his old team's last game.
  In every run so far no school hires one: the best fired coach is worth much less than the best coach still
  in a job or outside candidate. (3 of 144 real hires were coaches fired earlier the same season.)
* The two sides settle together. The number of openings changes what an opening is worth, and what an opening
  is worth changes who gets fired. Rounds alternate until neither moves.

What is fitted (calibrate.py): `keep_extra` for each school type, so that it fires as often as its real
tier did from 2021-22 to 2025-26; `lead` and `sd_learn`, so that firings fall across the season as the real
ones did. So the model does not explain why schools fire as often as they do. It asks what changes when
firing gets cheaper.

Units: talent SD for value, $M a year for money.
"""
import csv
import datetime
import os
import sys
from dataclasses import dataclass, replace

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(HERE, "..", "4_rivals"))
import rivals_model as V       # noqa: E402

C, M, R, base = V.C, V.M, V.R, V.base
HIRERS = V.HIRERS
NAMES = list(HIRERS)
NEVER = 9_999
FIRED_GROUP = 20                                   # hirers' information group for fired coaches
DATES = np.array([C.d("2026-09-13") + 7 * j for j in range(12)])     # Sundays, Sep 13 to Nov 29
PLAYED = (np.arange(12) + 2) / 13                  # share of the regular season (13 weeks) played by then


@dataclass(frozen=True)
class FireParams:
    # --- the firing buyout ---
    fire_mult: float = 4.5         # typical buyout in years of salary = fire_mult x budget percentile. Real ones
                                   #   (../real_hires/fire_buyouts.csv): about 5 at the top, 3.5 for fired SEC and
                                   #   Big Ten coaches, 2.75 in the ACC and Big 12, 0.8 in the one other known case
    fire_sd: float = 0.4           # spread (log scale), as for the leaving buyout
    fire_years: float = 3.0        # years over which it is paid (real ones: 60 days to six years, most 2 to 5)
    fire_limit: float = np.inf     # most it can be, in years of salary, at schools above limit_b
    new_share: float = 1.0         # share of those schools' coaches whose contracts the cap reaches
    fire_step: float = 0.0         # share the buyout falls by if the school waits until the season's end (what-if).
                                   #   Some real contracts step down on Dec 1 (UCLA's fell from 70% of remaining pay
                                   #   to 60%)
    fire_steps: tuple = ()         # instead of fire_step: a list of real drops (0 = none). Each contract at a school
                                   #   above limit_b draws one of them; other schools' buyouts do not drop (steps.py)
    slack: bool = True             # what pays the buyout. True: as for coach pay in piece 2, booster money and money
                                   #   the school has no room to spend on players go first. False: every buyout dollar
                                   #   comes out of player money, so a buyout holds a school back more
    # --- the decision (fitted: calibrate.py) ---
    keep_extra: tuple = (2.6, 2.6, 2.6, 2.6)   # by type, in the order of HIRERS
    lead: tuple = (0.02, 0.02, 0.02, 0.02)     # value of each week the search starts early, by type
    sd_learn: float = 1.0          # extra error in the school's view before the first game
    # --- openings ---
    search_days: tuple = (4, 2, 1, 1)  # by type: days from an opening to the first day a hire can be made. The
                                   #   quickest quarter of real searches that began at the season's end took this
                                   #   long: 1 day in the SEC and Big Ten, 2 in the ACC and Big 12, 4 elsewhere
    other: bool = True             # coaches who retire, resign or leave for another kind of job
    # --- fired coaches ---
    fired_floor: float = 0.7       # pay a fired coach accepts, as a share of his old pay (as exo_floor)
    fired_in_pool: bool = True     # False: nobody can hire them (what-if)
    fired_seen: bool = True        # False: hirers cannot tell a fired coach from one who is only gettable (what-if)


# ----------------------------------------------------------------------------
# Real departures (../real_hires/departures.csv)
# ----------------------------------------------------------------------------
# FBS schools by tier, 2021 to 2025, by the conference each played in that season (as departures.csv has it).
# A: SEC, Big Ten and Notre Dame. B: ACC, Big 12 and Pac-12. Texas, Oklahoma and four Pac-12 schools moved to A in
# 2024; the Big 12 had 14 schools in 2023.
SCHOOLS = {"A": (29, 29, 29, 35, 35), "B": (36, 36, 40, 35, 35), "C": (65, 66, 64, 64, 66)}
TIER = V.TIER


def tier(conf, school, cycle):
    if conf in ("SEC", "Big Ten") or school == "Notre Dame":
        return "A"
    # the 2026 Pac-12 is mostly former Mountain West schools
    return "B" if conf in ("ACC", "Big 12") or (conf == "Pac-12" and cycle < "2026") else "C"


def departures(first="2021-22", last="2025-26"):
    """Real head-coach departures: tier, kind and day (Dec 1 = 0) of each."""
    out = []
    for r in csv.DictReader(open(os.path.join(HERE, "..", "real_hires", "departures.csv"))):
        if first <= r["cycle"] <= last:
            day = (datetime.date.fromisoformat(r["left"]) - datetime.date(int(r["cycle"][:4]), 12, 1)).days
            out.append(dict(r, tier=tier(r["conference"], r["school"], r["cycle"]), day=day))
    return out


def real_rates():
    """Per school and year, by tier: in-season and season's-end firings, and other departures in the months
    the model covers (Sep 1 to Jan 31). Also the days of those other departures."""
    d = departures()
    n = {t: sum(v) for t, v in SCHOOLS.items()}
    inside = lambda r: -91 <= r["day"] <= 61                                     # noqa: E731
    fired = {t: sum(r["kind"] == "fired" and inside(r) and r["tier"] == t for r in d) / n[t] for t in n}
    oth = {t: sum(r["kind"] == "other" and inside(r) and r["tier"] == t for r in d) / n[t] for t in n}
    return fired, oth, np.array(sorted(r["day"] for r in d if r["kind"] == "other" and inside(r)))


FIRED_RATE, OTHER_RATE, OTHER_DAYS = real_rates()


# ----------------------------------------------------------------------------
# The firing decision
# ----------------------------------------------------------------------------
def var_est(p):
    """Variance of the current school's end-of-season view of its coach (money_model.add_money's est)."""
    v = p.sd_talent**2 + (p.fit_weight * p.sd_match) ** 2
    return v**2 / (v + p.sd_inc**2)


def shrink(p, fp):
    """On each date, how far the school's early view is pulled toward the average: the share of its spread
    that is real."""
    ve = var_est(p)
    return ve / (ve + fp.sd_learn**2 * (1 - PLAYED))


_X, _W = np.polynomial.hermite_e.hermegauss(61)
_W = _W / _W.sum()
_Z = np.arange(-9, 9.0001, 0.01)


def thresholds(p, fp, G):
    """The firing rule. G[j]: value of firing on date j before the buyout. The state is z = the school's view
    of its coach + keep_extra + the buyout's cost; firing pays when G[j] beats the value of going on, so
    fire when z < cut[j]. Solved backward from the last date, where going on means keeping him."""
    v = var_est(p) * shrink(p, fp)                 # variance of the view on each date (it is a martingale)
    n = len(G)
    cut = np.empty(n)
    cut[-1] = G[-1]
    W = np.maximum(G[-1], _Z)
    for j in range(n - 2, -1, -1):
        sd = np.sqrt(max(v[j + 1] - v[j], 0.0))
        cont = np.interp(_Z[:, None] + sd * _X[None, :], _Z, W) @ _W
        cont[-1] = max(cont[-1], _Z[-1])           # beyond the grid he is simply kept
        k = cont > G[j] - 1e-9                     # ties go to waiting, whatever the rounding
        i = int(k.argmax()) if k.any() else len(_Z) - 1
        if i == 0:
            cut[j] = -np.inf
        else:                                      # where going on is worth exactly G[j]
            c0, c1 = cont[i - 1], cont[i]
            cut[j] = _Z[i - 1] + (G[j] - c0) / (c1 - c0) * (_Z[i] - _Z[i - 1]) if c1 > c0 else _Z[i]
        W = np.maximum(G[j], cont)
    return cut


# savings from waiting that the rule is solved for: every 0.005 SD up to 0.1, then wider
DROPS = np.concatenate([np.arange(0, 0.1, 0.005), [0.1, 0.12, 0.15, 0.2, 0.3, 0.4, 0.6, 0.8]])
HIRE_COSTS = (np.arange(9) + 0.5) / 9     # points in the spread of new coaches' first-year costs that the buyout is priced at


class Rule:
    """A firing rule. worth[q, j]: value of firing on date j to a school of type q before the buyout and before
    any head start; hire_cost[q]: first-year costs of a new coach, $M, at the points HIRE_COSTS of their spread,
    which the buyout comes on top of. The thresholds that follow (thresholds()) depend on what the school would
    save by waiting for its buyout to step down at the season's end (nothing, unless has_steps)."""

    def __init__(self, p, fp, worth, hire_cost):
        self.worth, self.hire_cost = np.asarray(worth, float), np.asarray(hire_cost, float)
        end = np.arange(len(DATES)) == len(DATES) - 1
        self.drops = DROPS if has_steps(fp) else DROPS[:1]
        self.cuts = np.array([[thresholds(p, fp, self.worth[q] + fp.lead[q] * weeks_early(fp, q) + x * end)
                               for x in self.drops] for q in range(len(self.worth))])      # (type, saving, date)

    def cut(self, q, j, drop):
        """Thresholds on date j for programs of type q (array) that save `drop` by waiting."""
        if len(self.drops) == 1:
            return self.cuts[q, 0, j]
        x = np.clip(drop, 0, self.drops[-1])
        i = np.clip(np.searchsorted(self.drops, x, side="right") - 1, 0, len(self.drops) - 2)
        w = (x - self.drops[i]) / (self.drops[i + 1] - self.drops[i])
        lo, hi = self.cuts[q, i, j], self.cuts[q, i + 1, j]
        never = np.isneginf(lo) | np.isneginf(hi)      # waiting is always better at one end: do not fire yet
        return np.where(never, -np.inf, (1 - w) * np.where(never, 0, lo) + w * np.where(never, 0, hi))


def weeks_early(fp, q):
    """Weeks of head start from firing on each date: how long before Dec 1 the school is ready to hire."""
    return np.maximum(0.0, (-fp.search_days[q] - DATES) / 7)


def draw_firing(p, c, rng):
    """Random draws the firing side needs, the same whatever the rules: the error in each school's early view
    (a random walk that ends at zero with the season), buyout spread, contract dates, other departures."""
    S, N = c["record"].shape
    steps = np.diff(PLAYED)[::-1]
    walk = np.cumsum(np.sqrt(steps) * rng.normal(size=(S, N, len(steps))), axis=2)[:, :, ::-1]
    walk = np.concatenate([walk, np.zeros((S, N, 1))], axis=2).astype(np.float32)
    return dict(walk=walk, spread=rng.normal(size=(S, N)), u_new=rng.random((S, N)), u_other=rng.random((S, N)),
                other_day=OTHER_DAYS[rng.integers(0, len(OTHER_DAYS), (S, N))], tie=rng.random((S, N)),
                u_step=rng.random((S, N)))


def has_steps(fp):
    return fp.fire_step > 0 or any(x > 0 for x in fp.fire_steps)


def step_down(mp, fp, b, dr):
    """Share each school's buyout falls by at the season's end."""
    if not fp.fire_steps:
        return fp.fire_step
    x = np.asarray(fp.fire_steps, float)
    return np.where(b >= mp.limit_b, x[(dr["u_step"] * len(x)).astype(int)], 0.0)


def firing_buyout(mp, fp, b, S_o, dr):
    """What each school would owe its coach ($M in all): (if fired in season, if fired at the season's end)."""
    F = fp.fire_mult * b * np.exp(fp.fire_sd * dr["spread"] - 0.5 * fp.fire_sd**2) * S_o
    capped = (b >= mp.limit_b) & (dr["u_new"] < fp.new_share)
    hold = lambda x: np.where(capped, np.minimum(x, fp.fire_limit * S_o), x)          # noqa: E731
    return hold(F), hold(F * (1 - step_down(mp, fp, b, dr)))


def buyout_cost(mp, fp, b, F, K):
    """What owing F costs in players (talent SD a year), on top of the new coach. K: the new coach's first-year
    cost, $M, at several points of its spread (last axis); the answer averages over them. Where the two
    together are out of reach the school would have to hire a cheaper coach: priced as the dearest pair it can pay
    for. inf: it cannot pay at all."""
    b, F = (np.asarray(x, float)[..., None] for x in (b, F))
    K, pay = np.asarray(K, float), F / fp.fire_years
    c0 = M.money_cost(mp, b, K)
    if fp.slack:
        c1 = M.money_cost(mp, b, K + pay)
    else:
        x, ok = M.player_dollars(mp, b, K)
        c1 = np.where(ok & (x >= pay), c0 + M.V(mp, x) - M.V(mp, np.maximum(x - pay, 0)), np.inf)
    ok = np.isfinite(c0) & np.isfinite(c1)
    d = np.where(ok, np.where(ok, c1, 0) - np.where(ok, c0, 0), -np.inf)
    top = d.max(axis=-1, keepdims=True)
    return np.where(ok.any(axis=-1), np.where(ok, d, np.where(ok.any(axis=-1, keepdims=True), top, 0)).mean(axis=-1), np.inf)


def firing_costs(mp, fp, b, S_o, dr, K):
    """Each school's buyout and its cost, in season and at the season's end, and what waiting saves."""
    F, F_end = firing_buyout(mp, fp, b, S_o, dr)
    a = buyout_cost(mp, fp, b, F, K)
    if not has_steps(fp):
        return F, F_end, a, np.zeros(np.shape(a))
    a_end = buyout_cost(mp, fp, b, F_end, K)
    a = np.where(np.isinf(a) & np.isfinite(a_end), np.where(np.isfinite(a_end), a_end, 0) + DROPS[-1], a)
    ok = np.isfinite(a)
    return F, F_end, a, np.where(ok, np.where(ok, a, 0) - np.where(ok, a_end, 0), 0.0)


def apply_firing(p, mp, fp, c0, dr, types, rule):
    """Who is fired, and when; and the coaches as hirers then see them. Returns a copy of the seasons."""
    c = dict(c0)
    b, S_o = c["res_pct"], c["S_o"]
    F, F_end, a, drop = firing_costs(mp, fp, b, S_o, dr, rule.hire_cost[types])
    keep = np.asarray(fp.keep_extra)[types] + a
    rho = shrink(p, fp)
    day = np.full(b.shape, NEVER)
    seen = np.zeros(b.shape)
    for j in range(len(DATES) - 1, -1, -1):        # the first date the rule is met wins
        view = rho[j] * (c["est"] + fp.sd_learn * dr["walk"][:, :, j])
        go = view + keep < rule.cut(types, j, drop)
        day = np.where(go, DATES[j], day)
        seen = np.where(go, view, seen)
    oth = np.zeros(b.shape, bool)
    if fp.other:
        rate = np.array([OTHER_RATE[TIER[k]] for k in NAMES])[types]
        oth = (dr["u_other"] < rate) & (dr["other_day"] < day)
    fired = (day < NEVER) & ~oth
    left = np.where(oth, dr["other_day"], np.where(fired, day, NEVER))
    n = lambda key, new: np.where(fired, new, c0[key])                            # noqa: E731
    c.update(fired=fired, gone=oth, left_day=left, fire_owed=np.where(day == DATES[-1], F_end, F), fire_cost=a, fire_view=seen,
             need=n("need", fp.fired_floor * S_o), bo=n("bo", 0.0), exo=n("exo", False),
             lbo=n("lbo", (DATES[-1] - np.where(fired, day, 0)) / 77.0),          # what hirers see: how early he went
             round=n("round", 0), free=n("free", 0), bowl=n("bowl", False),
             willing_early=n("willing_early", False), seen_round=c0["round"])
    c["out"] = c["gone"] | (fired & (not fp.fired_in_pool))
    if not fp.fired_seen:
        c["lbo"] = n("lbo", c0["lbo"])
    return c


# ----------------------------------------------------------------------------
# What hirers expect, with fired coaches as a group of their own
# ----------------------------------------------------------------------------
def fit_expect(mp, fp, h, c):
    """calendar_model.fit_expect on seasons with firing: sitting coaches by how their season ended, among those
    not fired; fired coaches in their own group."""
    can = M.gettable(mp, h, c) & ~c["out"]
    rnd, pieces = c["round"], []

    def add(k, g):
        pieces.append(dict(record=c["record"][k], res=c["res"][k], lbo=c["lbo"][k], group=np.full(k.sum(), g),
                           theta=c["theta"][k], pa=c["pa"][k]))
    f = c["fired"] if fp.fired_seen else np.zeros(rnd.shape, bool)
    for r in range(5):
        add(can & ~f & (rnd == r), r)
    for done in range(4):
        add(can & ~f & (rnd > done), 10 + done)
    k = can & f
    add(k if k.sum() >= 400 else f, FIRED_GROUP)
    ex = M.Expect().fit(pieces)
    ex.exits = C.fit_exits(c, can)
    return ex


class School(V.School):
    """rivals_model.School that knows which coaches were fired."""

    def prepare(self, c):
        pr = super().prepare(c)
        return dict(can=pr["can"] & ~c["out"], bill=pr["bill"])

    def day_values(self, c, prep, day):
        p, rp, mp, cp, cal, h, ex = self.p, self.rp, self.mp, self.cp, self.cal, self.h, self.ex
        can = prep["can"]
        g, alive = C.info_group(cal, c, day)
        if self.fired_seen:
            g = np.where(c["fired"], FIRED_GROUP, g)
        k = can & ~alive
        val = np.full(can.shape, -np.inf)
        sub = {x: c[x][k] for x in ("record", "res", "lbo")}
        ep = np.clip(ex.predict(sub, g[k], "pa"), 0, 1)
        val[k] = ex.predict(sub, g[k], "theta") + C.value_terms(
            p, rp, mp, cp, cal, h, day, C.start_day(cal, day, c["last"][k]), ep, c["res_pct"][k], c["round"][k],
            c["last"][k], False)[0]
        k = can & alive
        if k.any():
            sub = {x: c[x][k] for x in ("record", "res", "lbo")}
            ep = np.clip(ex.predict(sub, g[k], "pa"), 0, 1)
            tv = ex.predict(sub, g[k], "theta")
            done = cal.rounds_done(day)
            odds = C.exit_odds(ex.exits, c, k, done)
            for j, r in enumerate(range(done + 1, 5)):
                last_r = np.full(k.sum(), cal.last_game()[r])
                tv = tv + odds[:, j] * C.value_terms(p, rp, mp, cp, cal, h, day, C.start_day(cal, day, last_r), ep,
                                                     c["res_pct"][k], np.full(k.sum(), r), last_r, True)[0]
            val[k] = tv
        return val - prep["bill"], alive


# ----------------------------------------------------------------------------
# The market
# ----------------------------------------------------------------------------
@dataclass
class Season:
    c0: dict            # the coaches before anyone is fired
    draws: dict         # the firing side's random draws
    oc_prog: dict       # outside candidates of every program
    oc_focal: dict      # ... and of the reported school of each type
    pos: dict           # reported school's place among openings it ties with (uniform)
    types: np.ndarray   # each program's type
    c: dict = None      # the coaches after this round's firings


class Market(V.Market):
    """Piece 4's market with openings that come from the firing rule."""

    def __init__(self, p, rp, mp, cp, cal, mk, fp, offers):
        self.p, self.rp, self.mp, self.cp, self.cal, self.mk, self.fp = p, rp, mp, cp, cal, mk, fp
        self.grid = cal.grid()
        self.names = NAMES
        self._schools, self.n_fit = {}, 10_000                         # for exits_all
        self.ex_seed = lambda k: C._crc(f"fire|ex|{k}")
        self.school = {}
        for k in self.names:
            s = School(p, rp, mp, cp, cal, M.Hirer(HIRERS[k], offers[k], k), None)
            s.fired_seen = fp.fired_seen
            self.school[k] = s
        self.rank = sorted(self.names, key=lambda k: (-self.school[k].offer, -HIRERS[k]))
        self.rank_of = np.array([self.rank.index(k) for k in self.names])
        self.cost = np.array([self.school[k].salary_cost for k in self.names])
        by_b = sorted(self.names, key=lambda k: HIRERS[k])
        self._cuts = np.array([V.CUT_C, V.CUT_B, (HIRERS[by_b[2]] + HIRERS[by_b[3]]) / 2])
        self._code = np.array([self.names.index(k) for k in by_b])

    def seasons(self, n, rng, rng_out, rng_fire):
        c0 = C.simulate(self.p, self.rp, self.mp, self.cal, n, rng)
        N = c0["record"].shape[1]
        oc_focal = V.draw_outside(self.mk, c0, len(self.names), rng_out)
        oc_prog = V.draw_outside(self.mk, c0, N, rng_out)
        pos = {k: rng_fire.random(n) for k in self.names}
        return Season(c0, draw_firing(self.p, c0, rng_fire), oc_prog, oc_focal, pos, self.type_of(c0["res_pct"]))

    def fire(self, sea, rule):
        sea.c = apply_firing(self.p, self.mp, self.fp, sea.c0, sea.draws, sea.types, rule)
        return sea.c

    def learn_values(self, c):
        """Refit what every type expects of each coach, given who was fired."""
        for s in self.school.values():
            s.ex = fit_expect(self.mp, self.fp, s.h, c)

    def ready(self, left, q):
        """First day a school of type q whose job opened on `left` can hire."""
        return np.maximum(0, left + np.asarray(self.fp.search_days)[q])

    def openings(self, sea):
        """This season's openings from firings and other departures, in the order they act each day: by the day
        they are ready, then larger offer, then richer school, ties at random. Arrays are (seasons, most
        openings in any season), padded with program -1."""
        c, left = sea.c, sea.c["left_day"]
        rd = np.where(left < NEVER, self.ready(np.where(left < NEVER, left, 0), sea.types), NEVER)
        key = np.where(rd < NEVER, rd * 10.0 + self.rank_of[sea.types] + sea.draws["tie"], np.inf)
        W = int((rd < NEVER).sum(axis=1).max())
        prog = np.argsort(key, axis=1)[:, :W]
        ok = np.isfinite(np.take_along_axis(key, prog, axis=1))
        take = lambda x: np.take_along_axis(x, prog, axis=1)                      # noqa: E731
        return dict(prog=np.where(ok, prog, -1), ready=np.where(ok, take(rd), NEVER),
                    q=np.where(ok, take(sea.types), -1), left=np.where(ok, take(left), NEVER),
                    kind=np.where(ok, np.where(take(c["fired"]), 0, 1), -1), key=np.where(ok, take(key), np.inf))

    def run(self, sea, rules, who=None):
        """One pass through the hiring season, as rivals_model.Market.run, with this season's openings.

        who: reported schools, key -> (type, day its job opened): one more opening of that type, ready that
        many days after. It sees its own outside candidates and does not change what the others do."""
        c, grid, mk = sea.c, self.grid, self.mk
        S, N = c["record"].shape
        rows = np.arange(S)
        op = self.openings(sea)
        J, CJ, T = op["prog"].shape[1], mk.max_chain if mk.chains else 0, len(grid) - 1
        W = J + CJ
        pad = lambda x, v: np.concatenate([x, np.full((S, CJ), v, x.dtype)], axis=1)          # noqa: E731
        prog, ready, qcol, left, kind = (pad(op[k], v) for k, v in
                                         (("prog", -1), ("ready", NEVER), ("q", -1), ("left", NEVER), ("kind", -1)))
        prep = {k: s.prepare(c) for k, s in self.school.items()}
        can4 = np.stack([prep[k]["can"] for k in self.names])
        exits = self.exits_all()
        oc = {}                                           # each opening's outside candidates
        for key, v in sea.oc_prog.items():
            oc[key] = v[rows[:, None], prog.clip(0)].copy() if isinstance(v, np.ndarray) and v.ndim >= 2 else v
        taken = np.full((S, N), V.BIG, np.int64)
        hire = np.full((S, W), V.BIG, np.int64)
        f_pick, f_day, f_mid = np.full((S, W), -1), np.full((S, W), -1), np.zeros((S, W), bool)
        n_chain = np.zeros(S, int)
        dropped = 0
        rec, place = {}, {}
        for key, (k, day_open) in (who or {}).items():
            rec[key] = dict(now=[], states=[], extras=[], pick=[], mid=[])
            r = int(self.ready(day_open, self.names.index(k)))
            place[key] = (r, (op["key"] < r * 10.0 + self.rank_of[self.names.index(k)] + sea.pos[k][:, None]).sum(axis=1))
        anyone = self.school[self.names[0]]
        fq = np.arange(len(self.names))
        for t, day in enumerate(grid):
            dv = {k: s.day_values(c, prep[k], day) for k, s in self.school.items()}
            alive = dv[self.names[0]][1]
            val4 = np.stack([dv[k][0] for k in self.names])
            looking = (ready <= day) & (hire == V.BIG)
            ocv = self.oc_values(oc, exits, day, qcol.clip(0)) if looking.any() else None
            for col in np.where(looking.any(axis=0))[0]:
                s = np.where(looking[:, col])[0]
                step, q = t * W + col, qcol[s, col]
                csub = dict(free=c["free"][s], willing_early=c["willing_early"][s], record=c["record"][s])
                best, pick, mid, state = anyone.options(csub, dict(can=can4[q, s]), day, val4[q, s], alive[s],
                                                        taken[s] == V.BIG, ocv[s, col])
                still = looking[s] & (hire[s] == V.BIG)
                extra = np.stack([still[:, :col].sum(axis=1), still[:, col + 1:].sum(axis=1)]).astype(float)
                go = np.zeros(len(s), bool)
                for kq in np.unique(q):
                    m = q == kq
                    go[m] = V.decide(rules.get(self.names[kq]), t, T, best[m], state[:, m], extra[:, m])
                s, pick, mid = s[go], pick[go], mid[go]
                hire[s, col], f_pick[s, col], f_day[s, col], f_mid[s, col] = step, pick, day, mid
                hc = pick < N
                s, i = s[hc], pick[hc]
                taken[s, i] = step
                sit = ~c["fired"][s, i]                   # a sitting head coach leaves an opening behind
                s, i = s[sit], i[sit]
                room = n_chain[s] < CJ
                dropped += int((~room).sum())
                s, i = s[room], i[room]
                cc = J + n_chain[s]
                qcol[s, cc] = sea.types[s, i]
                ready[s, cc] = np.maximum(day + 1, self.ready(day, sea.types[s, i]))
                left[s, cc], prog[s, cc], kind[s, cc] = day, i, 2
                for key, v in oc.items():
                    if isinstance(v, np.ndarray) and v.ndim >= 2:
                        v[s, cc] = sea.oc_prog[key][s, i]
                n_chain[s] += 1
            if not rec:
                continue
            ocf = self.oc_values(sea.oc_focal, exits, day, fq)
            for key, (k, _) in who.items():
                r, o = place[key]
                fstep = (t * W + o)[:, None]
                open_at = (ready <= day) & (hire >= fstep)      # those acting later today still look open
                before = np.arange(W)[None, :] < o[:, None]
                extra = np.stack([(before & open_at).sum(axis=1), (~before & open_at).sum(axis=1)]).astype(float)
                best, pick, mid, state = self.school[k].options(c, prep[k], day, dv[k][0], alive, taken >= fstep,
                                                                ocf[:, self.names.index(k)])
                x = rec[key]
                x["now"].append(best if day >= r else np.full(S, -np.inf))
                x["states"].append(state); x["pick"].append(pick); x["mid"].append(mid); x["extras"].append(extra)
        for key, x in rec.items():
            for a in x:
                x[a] = np.array(x[a])
            x["type"], x["school"] = who[key][0], self.school[who[key][0]]
        exists = ready < NEVER
        return dict(field=dict(pick=f_pick, day=f_day, mid=f_mid, q=qcol, exists=exists, prog=prog, kind=kind, left=left,
                               ready=ready, chain=np.arange(W)[None, :] >= J, dropped=dropped, n_fixed=J),
                    focal=rec)

    # ------------------------------------------------------------------
    # What an opening is worth, and the firing rule that follows
    # ------------------------------------------------------------------
    def probes(self):
        """One more opening of each type for each distinct day it could first hire. Firing dates that are all
        ready by Dec 1 share a probe. Keys: (type, day ready)."""
        out = {}
        for q, k in enumerate(self.names):
            for d in DATES[::-1]:
                out.setdefault((k, int(self.ready(d, q))), (k, int(d)))
            if (k, 0) not in out:                         # every type has one ready on Dec 1
                out[(k, 0)] = (k, -30)
        return out

    def held_out(self, x):
        """When each season's search ends, by a waiting rule learned on the other half of the seasons: the best rule
        looks better than it is on the seasons it was learned from (by about 0.03 SD at a rich school)."""
        S = x["now"].shape[1]
        step, ok = np.empty(S, int), np.empty(S, bool)
        half = np.arange(S) < S // 2
        for a, b in ((half, ~half), (~half, half)):
            fits = V.solve_waiting(x["now"][:, a], x["states"][:, :, a], x["extras"][:, :, a], self.none_value(x["type"]))
            step[b], ok[b] = V.when_to_hire(x["now"][:, b], x["states"][:, :, b], x["extras"][:, :, b], fits)
        return step, ok

    def opening_worth(self, sea, focal):
        """What an opening is worth to each type on each firing date (against keeping a coach at the going salary
        under the same rules), on seasons the waiting rule was not learned from (held_out), and the first-year cost
        of the new coach."""
        worth, cost = np.empty((len(self.names), len(DATES))), np.empty((len(self.names), len(HIRE_COSTS)))
        for q, k in enumerate(self.names):
            by_day = {}
            for key, x in focal.items():
                if key[0] != k:
                    continue
                step, ok = self.held_out(x)
                res = self.realised(k, sea, q, step, ok, x["pick"], x["mid"])
                by_day[key[1]] = float(res["net"].mean())
                if key[1] == 0:
                    cost[q] = self.first_year_cost(k, sea, res, x, step)
            worth[q] = [by_day[int(self.ready(d, q))] - M.zero_shift(self.mp, HIRERS[k]) for d in DATES]
        return worth, cost

    def first_year_cost(self, k, sea, res, x, step):
        """First-year cost of the new coach (pay and his leaving buyout's share), $M, at HIRE_COSTS."""
        sc, rows = self.school[k], np.arange(len(step))
        pay = float(M.salary(self.mp, HIRERS[k]))
        i = np.where(res["kind"] == 0, x["pick"][step, rows], 0)
        K = np.where(res["kind"] == 0, sc.offer + sea.c["bo"][rows, i] / self.mp.bo_years, pay)
        return np.quantile(K, HIRE_COSTS)

    def settle(self, sea, start=None, log=None, n_iter=30, min_iter=0, tol=0.01, tol_worth=0.01,
               refit=None):
        """Rounds until hiring and firing both stop moving. Each round: schools fire by the current rule;
        everyone relearns what coaches are worth; the field hires by its current waiting rules; each type
        learns its best waiting rule and what an opening is worth; both rules move part of the way there.
        start: (rule, field rules) to begin from. refit(market, seasons, worth, cost) -> FireParams, for
        calibration only: refits the firing settings each round.
        min_iter: rounds to run even if things look settled sooner. A round's own noise is about 0.004 SD; the
        rule, an average over rounds, is much steadier (firings move by about 0.03 a season after round 12).
        Returns (rule, field rules, best rules of the reported schools, trace)."""
        rule, field = start if start is not None else (self.first_rule(), {})
        who = self.probes()
        trace, prev, done = [], None, False
        for it in range(n_iter):
            c = self.fire(sea, rule)
            self.learn_values(c)
            out = self.run(sea, field, who=who)
            stats = self.field_shares(sea, out["field"])
            fired = np.array([c["fired"][sea.types == q].mean() for q in range(len(self.names))])
            best = {key: V.solve_waiting(x["now"], x["states"], x["extras"], self.none_value(x["type"]))
                    for key, x in out["focal"].items()}
            worth, cost = self.opening_worth(sea, out["focal"])
            gap = float(np.abs(worth - rule.worth).max())
            move = None if prev is None else max(
                max(abs(stats[k][x] - prev[0][k][x]) / (30 if x == "mean_day" else 1) for k in stats for x in stats[k]),
                float(np.abs(fired - prev[1]).max()))
            trace.append(dict(round=it, move=move, worth_gap=gap, fired=fired.tolist(), field=stats))
            if log:
                log(f"  round {it}: fired " + " ".join(f"{x:.3f}" for x in fired)
                    + f"  openings {out['field']['exists'].sum() / len(out['field']['pick']):.1f}  "
                    + " ".join(f"{k[:4]} day {s['mean_day']:.1f} hc {s['hc']:.2f}" for k, s in stats.items())
                    + f"  worth {np.round(worth[:, 0], 3).tolist()} last {np.round(worth[:, -1], 3).tolist()}"
                    + ("" if move is None else f"  move {move:.4f}") + f"  gap {gap:.4f}")
            done = move is not None and move < tol and gap < tol_worth
            if done and it + 1 >= min_iter:
                break
            b0 = {k: best[(k, 0)] for k in self.names}
            field = b0 if not field else {k: V.mix(field[k], b0[k], self.mk.damp) for k in self.names}
            w = 1.0 if it == 0 else 0.5 if it < 8 else 1 / (it - 5)     # later rounds average out simulation noise
            worth, cost = (1 - w) * rule.worth + w * worth, (1 - w) * rule.hire_cost + w * cost
            if refit is not None:
                self.fp = refit(self, sea, worth, cost)
            rule = Rule(self.p, self.fp, worth, cost)
            prev = (stats, fired)
        trace[-1]["settled"] = done
        return rule, field, best, trace

    def first_rule(self):
        return Rule(self.p, self.fp, np.tile(np.array([[1.1], [1.2], [1.45], [1.7]]), (1, len(DATES))),
                    np.tile([[2.0], [6.0], [13.0], [17.0]], (1, len(HIRE_COSTS))))


# ----------------------------------------------------------------------------
# Scenarios
# ----------------------------------------------------------------------------
CUR, CAP, NONE = "Current rules", "Firing cap", "No firing buyouts at $80M+ schools"
BAN, BAN_CAP, BAN_NONE = "Sec. 110 ban", "Sec. 110 ban + firing cap", "Sec. 110 ban + no firing buyouts at $80M+ schools"
ACT0, ACT = "Final Act without its firing cap, today's calendar", "Final Act, today's calendar"
FULL0, FULL = "Final Act without its firing cap, with Secs. 206 and 117", "Final Act, with Secs. 206 and 117"


def scenarios():
    """name -> (piece 4 rule set that gives the calendar, the money rules, the leaving cap and the offers;
    firing cap in years of salary). The final Act is the House version, which both chambers passed:
    the ban, the money rules (from 2028), the leaving cap and the firing cap. Secs. 206 and 117 (season over by
    Jan 8, portal after the final) are conditions, not orders: 206 on college football's protection from NFL games
    on fall Saturdays, 117 on antitrust protection. So the Act runs with and without them."""
    inf = float("inf")
    return {CUR: (V.CUR, inf), CAP: (V.CUR, 1.0), NONE: (V.CUR, 0.0),
            BAN: (V.BAN, inf), BAN_CAP: (V.BAN, 1.0), BAN_NONE: (V.BAN, 0.0),
            ACT0: (V.HOUSE_TODAY, inf), ACT: (V.HOUSE_TODAY, 1.0),
            FULL0: (V.HOUSE_POST, inf), FULL: (V.HOUSE_POST, 1.0)}


# ----------------------------------------------------------------------------
# Summaries
# ----------------------------------------------------------------------------
GROUPS = {"All": NAMES, "SEC and Big Ten types": [k for k in NAMES if TIER[k] == "A"],
          "ACC and Big 12 type": [k for k in NAMES if TIER[k] == "B"], "Other schools": [k for k in NAMES if TIER[k] == "C"]}
OCT31, NOV20 = -31, -11


def groups(mkt, sea):
    """Masks over programs: the tiers above, and the schools on each side of the $80M line."""
    ty = sea.types
    g = {n: np.isin(ty, [NAMES.index(k) for k in ks]) for n, ks in GROUPS.items()}
    over = sea.c["res_pct"] >= mkt.mp.limit_b
    return dict(g, **{"$80M+ schools": over, "Schools under $80M": ~over})


def report(mkt, sea, out, pop_fit):
    """What happened in the field: firings, openings, hires and who was in the pool. Also season-by-season
    arrays for paired comparisons."""
    c, fld = sea.c, out["field"]
    S, N = c["record"].shape
    rows = np.arange(S)[:, None]
    gr = groups(mkt, sea)
    fired, day = c["fired"], c["left_day"]
    s, x = dict(firing={}, openings={}, hires={}), {}
    per = lambda m: m.sum(axis=1).astype(float)                                              # noqa: E731
    for g, m in gr.items():
        f = fired & m
        d = day[f]
        s["firing"][g] = dict(
            per_year=f.sum() / S, rate=float(fired[m].mean()), schools=m.sum() / S, mean_day=float(d.mean()),
            by_oct31=float((d <= OCT31).mean()), by_nov20=float((d <= NOV20).mean()),
            per_date=[float((d == q).sum() / S) for q in DATES],
            owed_per_year=float(c["fire_owed"][f].sum() / S), owed_each=float(c["fire_owed"][f].mean()),
            owed_years=float(np.median(c["fire_owed"][f] / c["S_o"][f])),
            owed_years_all=float(np.median(c["fire_owed"][m] / c["S_o"][m])),
            cannot_pay=float(np.isinf(c["fire_cost"][m]).mean()), theta=float(c["theta"][f].mean()))
        x[f"fired|{g}"], x[f"fired day|{g}"] = per(f), (np.where(f, day, 0)).sum(axis=1).astype(float)
        x[f"fired by Oct 31|{g}"], x[f"fired by Nov 20|{g}"] = per(f & (day <= OCT31)), per(f & (day <= NOV20))
        x[f"owed|{g}"] = np.where(f, c["fire_owed"], 0).sum(axis=1)
    # openings and hires. The program behind each opening gives its group
    e, pk, hd = fld["exists"], fld["pick"], fld["day"]
    prog = fld["prog"].clip(0)
    hc = (pk >= 0) & (pk < N)
    i = np.where(hc, pk, 0)
    was_fired = hc & fired[rows, i]
    away = sea.oc_prog["covered"][rows, prog, 0]
    coord, other = (pk == N) & away, (pk == N + 1) | ((pk == N) & ~away)
    last = np.where(hc, c["last"][rows, i], np.where(coord, sea.oc_prog["last"][rows, prog, 0], -1))
    barred = (hd >= 0) & (hc | coord) & (last >= hd)
    # the coach hired after a firing, priced on top of the buyout owed: does the pair fit the school's budget?
    offer = np.array([mkt.school[k].offer for k in NAMES] + [0.0])[fld["q"]]
    going = np.array([float(M.salary(mkt.mp, HIRERS[k])) for k in NAMES] + [0.0])[fld["q"]]
    K = np.where(hc, offer + c["bo"][rows, i] / mkt.mp.bo_years, going)
    b = c["res_pct"][rows, prog]
    paid = buyout_cost(mkt.mp, mkt.fp, b, c["fire_owed"][rows, prog], K[..., None])
    alone = np.isfinite(M.money_cost(mkt.mp, b, K))
    for g, m in gr.items():
        k = e & m[rows, prog]
        h = k & (hd >= 0)
        d = hd[h]
        s["openings"][g] = dict(per_year=k.sum() / S, fired=(k & (fld["kind"] == 0)).sum() / S,
                                other=(k & (fld["kind"] == 1)).sum() / S, left_behind=(k & (fld["kind"] == 2)).sum() / S,
                                open_by_dec1=(k & (fld["left"] <= 0)).sum() / S,
                                ready_dec1=(k & (fld["ready"] <= 0)).sum() / S, unfilled=(k & (hd < 0)).sum() / S)
        share = lambda y: float(y[h].mean())                                                  # noqa: E731
        s["hires"][g] = dict(
            mean_day=float(d.mean()), timing={b: float(((d >= lo) & (d <= hi)).mean()) for b, lo, hi in V.TIMING},
            before_signing=float((d < C.ESP[0]).mean()), sitting_fbs_hc=share(hc & ~was_fired), fired_hc=share(was_fired),
            coordinator=share(coord), other=share(other), barred=share(barred), barred_per_year=(barred & h).sum() / S)
        f = h & (fld["kind"] == 0) & alone
        fits = f & np.isfinite(paid)
        s["hires"][g].update(over_budget=float((f & ~fits).sum() / max(f.sum(), 1)),
                             buyout_cost_paid=float(paid[fits].mean()), buyout_cost_expected=float(c["fire_cost"][rows, prog][fits].mean()))
        x[f"openings|{g}"], x[f"hired day|{g}"], x[f"hires|{g}"] = per(k), np.where(h, hd, 0).sum(axis=1).astype(float), per(h)
        x[f"hired by Dec 1|{g}"], x[f"barred|{g}"] = per(h & (hd <= 0)), per(h & barred)
    # adverse selection: talent against what the record and budget point to, over all coaches
    gap = c["theta"] - pop_fit.predict(c["record"], c["res"])
    top = c["record"] >= np.quantile(c["record"], 0.75)
    rich = mkt.school[NAMES[2]]
    free = rich.prepare(c)["can"] & ~fired
    for lab, m in (("fired", fired), ("not fired", ~fired), ("sitting, a rich school could get", free)):
        s.setdefault("pool", {})[lab] = dict(per_year=m.sum() / S, theta=float(c["theta"][m].mean()),
                                             against_record=float(gap[m].mean()),
                                             against_record_good=float(gap[m & top].mean()) if (m & top).any() else None,
                                             good_per_year=(m & top).sum() / S)
        x[f"gap|{lab}"], x[f"n|{lab}"] = np.where(m, gap, 0).sum(axis=1), per(m)
        x[f"gap good|{lab}"], x[f"n good|{lab}"] = np.where(m & top, gap, 0).sum(axis=1), per(m & top)
    s["dropped"] = fld["dropped"]
    x["fire_day"] = np.where(fired, day, NEVER).astype(np.int16)
    x["over"] = gr["$80M+ schools"]
    return s, x


def score(mkt, sea, out, best):
    """What one more opening ready on Dec 1 is worth to each type, season by season. `opening` is its value
    against keeping a coach at the going salary under the same rules, which is what the firing decision uses.
    `net` also counts what the money rules themselves add to player money (money_model.zero_shift)."""
    res = {}
    for q, k in enumerate(NAMES):
        x = out["focal"][(k, 0)]
        step, ok = V.when_to_hire(x["now"], x["states"], x["extras"], best[(k, 0)])
        r = mkt.realised(k, sea, q, step, ok, x["pick"], x["mid"])
        res[k] = {key: r[key].astype(float) for key in ("net", "theta", "money", "day")}
        res[k]["opening"] = res[k]["net"] - M.zero_shift(mkt.mp, HIRERS[k])
    return res


def ratio_change(n0, d0, n1, d1):
    """Change in a ratio of sums (say, the mean firing date) between two rule sets on the same seasons, with
    a 95% margin (linearized)."""
    r0, r1 = n0.sum() / d0.sum(), n1.sum() / d1.sum()
    z = (n1 - r1 * d1) / d1.mean() - (n0 - r0 * d0) / d0.mean()
    return dict(mean=float(r1 - r0), margin=float(1.96 * z.std() / np.sqrt(len(z))))


def compare(a, b):
    """From rule set a to rule set b, on the same seasons: a, b are report()'s arrays."""
    out = {}
    for g in list(GROUPS) + ["$80M+ schools", "Schools under $80M"]:
        o = {lab: C.paired(a[f"{key}|{g}"], b[f"{key}|{g}"]) for lab, key in (
            ("fired", "fired"), ("fired by Oct 31", "fired by Oct 31"), ("fired by Nov 20", "fired by Nov 20"),
            ("openings", "openings"), ("owed", "owed"), ("barred hires", "barred"), ("hired by Dec 1", "hired by Dec 1"))}
        o["mean firing day"] = ratio_change(a[f"fired day|{g}"], a[f"fired|{g}"], b[f"fired day|{g}"], b[f"fired|{g}"])
        o["mean hiring day"] = ratio_change(a[f"hired day|{g}"], a[f"hires|{g}"], b[f"hired day|{g}"], b[f"hires|{g}"])
        o["share barred"] = ratio_change(a[f"barred|{g}"], a[f"hires|{g}"], b[f"barred|{g}"], b[f"hires|{g}"])
        out[g] = o
    out["pool"] = {lab: {w: ratio_change(a[f"gap{w}|{lab}"], a[f"n{w}|{lab}"], b[f"gap{w}|{lab}"], b[f"n{w}|{lab}"])
                         for w in ("", " good")} for lab in ("fired", "sitting, a rich school could get")}
    # the same school in the same season
    S, m = len(a["fire_day"]), a["over"]
    fa, fb = a["fire_day"], b["fire_day"]
    both = (fa < NEVER) & (fb < NEVER) & m
    out["same school"] = dict(new=float(((fa == NEVER) & (fb < NEVER) & m).sum() / S),
                              no_longer=float(((fa < NEVER) & (fb == NEVER) & m).sum() / S), both=float(both.sum() / S),
                              earlier=float((fb[both] < fa[both]).mean()), later=float((fb[both] > fa[both]).mean()),
                              days_earlier=float((fa[both].astype(float) - fb[both]).mean()))
    return out
