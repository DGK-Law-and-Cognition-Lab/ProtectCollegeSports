"""
Calendar extension of the coaching-search model (piece 3 of 4).

Builds on the money version (../2_money/money_model.py), which builds on the
roster version (../1_roster/roster_model.py) and ../0_base/base_model.py. Earlier files are
not changed.

What the calendar adds
----------------------
* Days, not weeks. Day 0 is Dec 1, 2026. The hiring school may hire on any
  day of a decision grid that contains every dated event (about 30 days from
  Dec 1 to early February), instead of the old weekly grid.
* Dated events, 2026-27 (sources in RESULTS.md):
    early signing period        Dec 2-4
    bowls (non-playoff)         Dec 12 - Jan 2 (36 FBS bowls, dates below)
    playoff                     R1 Dec 18-19, QF Dec 30 / Jan 1, SF Jan 14-15, final Jan 25
    regular portal window       Jan 4-13 (10 days from the first business day after Jan 1)
    playoff-team players        5 days after their last game
* When a new coach can start work. Under current rules he works for the new
  school the day he is hired (a playoff coach who leaves mid-playoff does so at
  an extra cost, as before). Under the Protect College Sports Act, Sec. 110, a
  coach who coached this season cannot do head-coach work for the new school
  until his old school's season is over, bowl or playoff included (110(a),
  110(f)(2)). 110(c) also keeps him from coaching the new school's games until
  the later of the two seasons ends; `hirer_last` makes him wait for that date.
* A recruiting term: the share of the early signing period (Dec 2-4) the new
  coach misses costs part of the recruiting class.
* Policy scenarios: Sec. 110 on or off; the playoff schedule (real, or ending
  Jan 8 as Sec. 206 hopes); the portal window (real, earlier, later, or after
  the final as Sec. 117 would allow); and the Act's money rules.

Units: talent SD for value. All settings are made up except dates.
"""
import os
import sys
import zlib
from dataclasses import dataclass, replace, field

import numpy as np
from scipy.stats import norm

HERE = os.path.dirname(os.path.abspath(__file__))
# appended, not put first, so a script's own run.py / figures.py are never shadowed by another step's
sys.path.append(os.path.join(HERE, "..", "2_money"))
sys.path.append(os.path.join(HERE, "..", "1_roster"))
sys.path.append(os.path.join(HERE, "..", "0_base"))
import base_model as base           # noqa: E402
import roster_model as R       # noqa: E402
import money_model as M        # noqa: E402

DEC1 = np.datetime64("2026-12-01")


def _crc(text):
    return zlib.crc32(text.encode())


def d(s):
    """Day number (Dec 1, 2026 = 0) of a date like '2027-01-04'."""
    return int((np.datetime64(s) - DEC1).astype(int))


def label(day):
    return str((DEC1 + np.timedelta64(int(day), "D")).astype("datetime64[D]").item().strftime("%b %-d"))


# Non-playoff FBS bowls, 2026-27 (NCAA.com, Dec 13, 2026), Celebration Bowl (FCS) left out.
BOWL_DATES = {"2026-12-15": 2, "2026-12-16": 1, "2026-12-18": 2, "2026-12-21": 2, "2026-12-22": 3,
              "2026-12-23": 4, "2026-12-24": 2, "2026-12-26": 5, "2026-12-28": 2, "2026-12-29": 3,
              "2026-12-30": 2, "2026-12-31": 4, "2027-01-02": 4}
BOWL_DAYS = np.array([d(k) for k in BOWL_DATES])
BOWL_P = np.array(list(BOWL_DATES.values()), float); BOWL_P /= BOWL_P.sum()
N_BOWL_TEAMS = 2 * sum(BOWL_DATES.values())    # 72 teams; in the model, record ranks 13-84
ESP = (d("2026-12-02"), d("2026-12-04"))      # early signing period, class of 2027


@dataclass(frozen=True)
class Calendar:
    name: str = "Current rules"
    # last day of each playoff round (a coach who loses is free the next day)
    r1: int = d("2026-12-19")
    qf: int = d("2027-01-01")
    sf: int = d("2027-01-15")
    final: int = d("2027-01-25")
    portal_open: int = d("2027-01-04")
    portal_len: int = 10
    sec110: bool = False          # the Act's same-season coaching ban
    hirer_last: int = -1          # last game of the hiring school's own season (-1 = already over)
    money_rules: bool = False     # the Act's money rules (Sec. 114: retention fund; the coach-pay
                                  #   limit exempts donations, so it does not bind here)
    # A change to Sec. 110 that lets a barred coach do some work for his new school while he waits. Each is
    # the share of that work he gets done, from 0 (barred, as the Act has it) to 1 (as if he had started).
    wait_sign: float = 0.0        # recruit high school players in the December signing period
    wait_talk: float = 0.0        # talk to his new team's players, so fewer leave in the transfer window
    wait_staff: float = 0.0       # hire staff and plan: the steady cost of days without a coach

    @property
    def limited_work(self):
        return self.sec110 and max(self.wait_sign, self.wait_talk, self.wait_staff) > 0

    @property
    def portal_close(self):
        return self.portal_open + self.portal_len - 1

    def last_game(self):
        """Last game day by playoff exit round 0..4 (0 = not in the playoff)."""
        return np.array([-1, self.r1, self.qf, self.sf, self.final])

    def free_day(self):
        return self.last_game() + 1

    def rounds_done(self, day):
        return int(sum(day > x for x in (self.r1, self.qf, self.sf, self.final)))

    def grid(self):
        end = max(self.final + 2, self.portal_close + 2)
        g = set(range(0, end + 1, 7)) | {1, 2, 3, 4, 6}
        g |= {int(x) for x in self.free_day()[1:]}
        g |= {self.portal_open - 1, self.portal_open, self.portal_open + 2, self.portal_open + 5,
              self.portal_close + 1, d("2027-01-03"), end}
        if self.hirer_last >= 0:
            g |= {self.hirer_last + 1}
        return np.array(sorted(x for x in g if 0 <= x <= end))


@dataclass(frozen=True)
class CalParams:
    named_helps: float = 0.0   # share of the blind-departure and steady costs avoided once a coach is
                               #   named but (under Sec. 110) not yet allowed to work. 0 because Sec.
                               #   110(a) bars him from "recruiting or contacting prospective or current
                               #   student athletes", directing staff and roster decisions; the sweep
                               #   tries 0.5 and 1 (players at least know who is coming)
    esp_loss: float = 0.06     # recruiting value lost if the new coach misses all of Dec 2-4 (made up)
    early_cost_110: float = 0.0  # extra cost of a mid-playoff hire under Sec. 110 (he keeps coaching
                                 #   his old team, so no split attention; made up)
    postseason_window: int = 5  # days playoff-team players get after their last game


# ----------------------------------------------------------------------------
# Seasons: money version + bowl dates + the calendar's free days
# ----------------------------------------------------------------------------
def simulate(p, rp, mp, cal, n_seasons, rng):
    c = M.simulate(p, rp, mp, n_seasons, rng)
    rnd = c["round"]
    rank = np.argsort(np.argsort(-c["record"], axis=1), axis=1)       # 0 = best record
    bowl = (rnd == 0) & (rank >= p.n_playoff) & (rank < p.n_playoff + N_BOWL_TEAMS)
    bowl_day = rng.choice(BOWL_DAYS, size=rnd.shape, p=BOWL_P)
    last = cal.last_game()[rnd]
    last = np.where(bowl, bowl_day, last)
    c.update(bowl=bowl, last=last, free=cal.free_day()[rnd].clip(0), bye=(rank < 4).astype(float))
    return c


def info_group(cal, c, day):
    rnd = c["round"]
    alive = (rnd > 0) & (c["free"] > day)
    return np.where(alive, 10 + cal.rounds_done(day), rnd), alive


def fit_expect(p, rp, mp, cal, h, rng, n_seasons=10_000):
    """E[talent], E[appeal pct] given record, budget, buyout and what the hirer
    knows of the playoff, among coaches gettable to hirer h."""
    c = simulate(p, rp, mp, cal, n_seasons, rng)
    av = M.gettable(mp, h, c)
    rnd = c["round"]
    pieces = []
    def add(mask, g):
        k = av & mask
        pieces.append(dict(record=c["record"][k], res=c["res"][k], lbo=c["lbo"][k],
                           group=np.full(k.sum(), g), theta=c["theta"][k], pa=c["pa"][k]))
    for r in range(5):
        add(rnd == r, r)                       # season over, final round known
    for k_done in range(4):
        add(rnd > k_done, 10 + k_done)         # still alive after k_done rounds
    ex = M.Expect().fit(pieces)
    ex.exits = fit_exits(c, av)
    return ex


def _exit_features(c, k):
    return np.stack([np.ones(k.sum()), c["record"][k], c["res"][k], c["bye"][k]], axis=-1)


def fit_exits(c, av):
    """How far a team still playing is likely to go, from what the hirer can see today: record, budget
    and first-round bye. For each number of rounds done, P(season ends in round r). Learned from
    gettable playoff coaches (all playoff coaches if those are few)."""
    fits = {}
    for done in range(4):
        k = av & (c["round"] > done)
        if k.sum() < 400:
            k = c["round"] > done
        X = _exit_features(c, k)
        for r in range(done + 1, 5):
            fits[done, r] = np.linalg.lstsq(X, (c["round"][k] == r).astype(float), rcond=None)[0]
    return fits


def exit_odds(fits, c, k, done):
    """Rows: coaches in mask k, all still playing after `done` rounds. Columns: P(out in round r), r = done+1..4."""
    X = _exit_features(c, k)
    P = np.stack([X @ fits[done, r] for r in range(done + 1, 5)], axis=-1).clip(0.001)
    if done == 0:
        P[c["bye"][k] > 0, 0] = 0.0            # a team with a bye can't lose in round 1
    return P / P.sum(axis=1, keepdims=True)


# ----------------------------------------------------------------------------
# Value of hiring a coach on `day`
# ----------------------------------------------------------------------------
def start_day(cal, day, last):
    """Day the new coach can start work for the hiring school."""
    day = np.asarray(day)
    if not cal.sec110:
        return day + 0 * last
    return np.maximum(day, np.maximum(last, cal.hirer_last) + 1)


def misses_signing(day, start):
    """Hired with signing days still to come, but barred through the last of them. A coach hired after the
    December period closed is not counted: he would have missed it anyway."""
    return (np.asarray(day) <= ESP[1]) & (np.asarray(start) > ESP[1])


def early_fee(p, cp, cal):
    """Extra cost of naming a coach whose team is still in the playoff. Sec. 110 removes it, since he does
    nothing for his new school yet. If he may do some of the work, his attention is split again and the whole
    cost comes back, however little he does."""
    return cp.early_cost_110 if cal.sec110 and not cal.limited_work else p.early_cost


def overlap(a0, a1, b0, b1):
    """Days in [a0, a1) that fall in [b0, b1]."""
    return np.clip(np.minimum(a1, b1 + 1) - np.maximum(a0, b0), 0, None)


def value_terms(p, rp, mp, cp, cal, h, day, start, pa, res_pct, rnd, last, alive):
    """Roster, recruiting and timing terms (talent SD) for a hire named on `day`
    who starts work on `start`. Linear in pa, so the hirer can plug in E[pa]."""
    o, L = cal.portal_open, cal.portal_len
    nh_talk, nh_staff = max(cp.named_helps, cal.wait_talk), max(cp.named_helps, cal.wait_staff)
    # players who leave in the regular window without a working coach
    u = (overlap(0, day, o, cal.portal_close) + (1 - nh_talk) * overlap(day, start, o, cal.portal_close)) / L
    blind = -rp.loss_blind * u
    dislike = -rp.loss_coach * (1 - pa)
    M_left = np.where(start <= o, 1.0, np.exp(-(start - o) / rp.market_tau))
    inbound = rp.gain_in * pa * M_left
    # followers: in the regular window if he is named by its end; else playoff-team
    # players use their own 5-day window; otherwise they wait for their old school
    late = (day > cal.portal_close) & ~((rnd > 0) & (day <= last + cp.postseason_window))
    follow = rp.follow * pa * res_pct * np.where(late, 1 - rp.follow_late, 1.0) * M.gap_factor(mp, h.b, res_pct)
    roster = rp.roster_scale * (blind + dislike + inbound + follow)
    # recruiting: share of the early signing period missed
    miss = lambda x: np.clip((x - ESP[0]) / (ESP[1] - ESP[0] + 1), 0, 1)        # noqa: E731
    esp = -cp.esp_loss * ((1 - cal.wait_sign) * miss(start) + cal.wait_sign * miss(day))
    # steady cost of days with no coach (staff, recruiting), less once he is named
    steady = -(rp.cost_per_week / 7) * (day + (1 - nh_staff) * (start - day))
    early = -np.where(alive, early_fee(p, cp, cal), 0.0)
    parts = dict(blind=rp.roster_scale * blind, dislike=rp.roster_scale * dislike,
                 inbound=rp.roster_scale * inbound, follow=rp.roster_scale * follow,
                 esp=esp, steady=steady, early=early)
    return roster + esp + steady + early, parts


# ----------------------------------------------------------------------------
# Day-by-day choice and stopping
# ----------------------------------------------------------------------------
def daily_best(p, rp, mp, cp, cal, h, c, ex):
    """Best hire each day (-inf if nobody can be hired), who it is, whether he is still playing, and
    what else the hirer can see (base.wait_state).

    A coach still in the playoff has an unknown last game, and under Sec. 110 that sets his start day.
    The hirer scores him by averaging over how far his team could still go (exit_odds); the real
    last game is used only in realised()."""
    S = c["record"].shape[0]
    rows = np.arange(S)
    mc = M.money_cost(mp, h.b, M.coach_cost(mp, h, c))
    can = M.gettable(mp, h, c) & np.isfinite(mc)
    bill = np.where(can, mc, 0.0)
    B, pick, alive_pick, states = [], [], [], []
    for day in cal.grid():
        g, alive = info_group(cal, c, day)
        et = ex.predict(c, g, "theta")
        ep = np.clip(ex.predict(c, g, "pa"), 0, 1)
        known = ~alive
        tv = np.full(et.shape, -np.inf)
        tv[known] = value_terms(p, rp, mp, cp, cal, h, day, start_day(cal, day, c["last"][known]), ep[known],
                                c["res_pct"][known], c["round"][known], c["last"][known], False)[0]
        k = alive & can
        if k.any():
            done = cal.rounds_done(day)
            odds = exit_odds(ex.exits, c, k, done)
            tv[k] = 0.0
            for j, r in enumerate(range(done + 1, 5)):
                last_r = np.full(k.sum(), cal.last_game()[r])
                tv[k] += odds[:, j] * value_terms(p, rp, mp, cp, cal, h, day, start_day(cal, day, last_r), ep[k],
                                                  c["res_pct"][k], np.full(k.sum(), r), last_r, True)[0]
        val = et + tv - bill                        # any mid-playoff cost is already taken off
        free = can & (c["free"] <= day)
        playing = can & alive
        fee = early_fee(p, cp, cal)
        states.append(base.wait_state(val + fee * alive, free, playing))
        score = np.where(free | (playing & c["willing_early"]), val, -np.inf)
        i = score.argmax(axis=1)
        B.append(score[rows, i]); pick.append(i); alive_pick.append(alive[rows, i])
    return np.array(B), np.array(pick), np.array(alive_pick), np.array(states)


def no_hire_value(p, rp, mp, cp, cal, h, day):
    """Payoff when the last day comes and nobody can be hired: an average coach (talent p.no_hire_talent)
    at the school's going salary, whom players like an average amount, with no followers, who starts that day."""
    tv, _ = value_terms(p, rp, mp, cp, cal, h, np.int64(day), np.int64(day), 0.5, 0.0, np.int64(0), np.int64(-1), False)
    return p.no_hire_talent + float(tv) - float(M.money_cost(mp, h.b, M.salary(mp, h.b)))


def realised(p, rp, mp, cp, cal, h, c, step, found, pick, alive_pick, pop_fit=None):
    """What each season's search really delivers, using real talent, appeal and last game. `found` comes
    from base.when_to_hire; a failed search counts at no_hire_value instead of dropping out."""
    rows = np.arange(len(step))
    grid = cal.grid()
    day = grid[step]
    who = pick[step, rows]
    alive = alive_pick[step, rows] & found
    g = lambda k: c[k][rows, who]
    or_none = lambda k, none: np.where(found, g(k), none)
    last, rnd = or_none("last", -1), or_none("round", 0)
    st = np.where(found, start_day(cal, day, last), day)
    tv, parts = value_terms(p, rp, mp, cp, cal, h, day, st, or_none("pa", 0.5), or_none("res_pct", 0.0), rnd, last, alive)
    mc = M.money_cost(mp, h.b, np.where(found, M.coach_cost(mp, h, {"bo": g("bo")}), M.salary(mp, h.b)))
    th = or_none("theta", p.no_hire_talent)
    out = dict(day=day, start=st, theta=th, net=th + tv - mc, found=found, money=mc,
               parts=parts, mid_playoff=alive, round=rnd, bowl=g("bowl") & found, b_old=g("res_pct"),
               exo=g("exo"), record=g("record"), res=g("res"))
    if pop_fit is not None:
        out["below_record"] = np.where(found, th - pop_fit.predict(g("record"), g("res")), 0.0)
    return out


def population_fit(p, rp, mp, cal, rng, n_seasons=4_000):
    """E[talent | record, budget] over ALL coaches: the yardstick for 'talent
    below what the record suggests' (the lemons gap of a hire)."""
    c = simulate(p, rp, mp, cal, n_seasons, rng)
    return base.BayesHirer().fit(c["record"].ravel(), c["res"].ravel(), c["theta"].ravel())


def best_offer(p, rp, mp, cp, cal, b, seed, n_seasons=3_000, name=""):
    """The offer a school with budget percentile b posts under calendar cal: the size (from M.MULTS, capped at $13M) whose
    whole search, waiting rule included, is worth the most on average. Same rule as M.best_offer: every
    size is tried on the same tuning seasons (from `seed`), kept apart from the seasons used to report
    results. Returns (best multiple, {multiple: summary})."""
    table = {}
    for mult in M.offer_sizes(mp, b):     # M.MULTS, less sizes the $13M cap makes identical
        out = run(p, rp, mp, cp, cal, M.Hirer(b, mult, name), np.random.default_rng(seed), n_seasons)
        o, f = out["optimal"], out["optimal"]["found"]
        table[mult] = dict(net=float(o["net"].mean()), offer=M.Hirer(b, mult).offer(mp), share_found=float(f.mean()),
                           theta=float(o["theta"][f].mean()) if f.any() else None)
    return max(table, key=lambda m: table[m]["net"]), table


def run(p, rp, mp, cp, cal, h, rng, n_seasons=10_000, pop_fit=None):
    """Optimal stopping for hirer h under calendar cal, plus hire-now and wait-for-all."""
    ex = fit_expect(p, rp, mp, cal, h, rng, n_seasons)
    train = simulate(p, rp, mp, cal, n_seasons, rng)
    Bt, _, _, St = daily_best(p, rp, mp, cp, cal, h, train, ex)
    fits = base.solve_waiting(Bt, St, no_hire_value(p, rp, mp, cp, cal, h, cal.grid()[-1]))
    test = simulate(p, rp, mp, cal, n_seasons, rng)
    B, pick, ap, S = daily_best(p, rp, mp, cp, cal, h, test, ex)
    out = {}
    for pol in ("optimal", "now", "wait"):
        s, ok = base.when_to_hire(B, S, fits, pol)
        out[pol] = realised(p, rp, mp, cp, cal, h, test, s, ok, pick, ap, pop_fit)
    return out


def run_case(cal, hname, b, n=10_000, n_tune=3_000, cp=None, rp=None, mp0=None, p=None, seed_key=None):
    """One scenario, one hiring school: pick the offer on tuning seasons, run the search on the main
    seasons, and summarise. Main seasons come from seed_key (default "main|<school>"), so every scenario
    sees the same seasons; tuning seasons come from "offer|<seed_key>". The summary's "_seasons" holds
    season-by-season results for paired comparisons (dropped before saving)."""
    p = p or base.Params()
    rp = rp or R.RosterParams()
    mp0 = mp0 or M.MoneyParams()
    cp = cp or CalParams()
    key = seed_key or f"main|{hname}"
    mp = M.pcsa(mp0) if cal.money_rules else mp0
    # 1. pick the offer on tuning seasons (the same for every offer size and scenario)
    mult, table = best_offer(p, rp, mp, cp, cal, b, _crc(f"offer|{key}"), n_tune, hname)
    h = M.Hirer(b, mult, hname)
    # 2. run the search on the main seasons (the same in every scenario)
    rng = np.random.default_rng(_crc(key))
    pf = population_fit(p, rp, mp, cal, rng)
    out = run(p, rp, mp, cp, cal, h, rng, n, pf)
    s = summarise(cal, out)
    s["offer"] = dict(mult=mult, dollars=h.offer(mp), table={str(k): v for k, v in table.items()})
    r = out["optimal"]
    grid = cal.grid()
    f = r["found"]
    s["day_hist"] = dict(days=grid.tolist(),
                         playoff=[float(((r["day"] == g) & (r["round"] > 0) & f).mean()) for g in grid],
                         bowl=[float(((r["day"] == g) & r["bowl"] & f).mean()) for g in grid],
                         other=[float(((r["day"] == g) & (r["round"] == 0) & ~r["bowl"] & f).mean()) for g in grid])
    s["start_hist"] = np.bincount(np.clip(r["start"][f], 0, 70).astype(int), minlength=71).tolist()
    # by budget gap between the hirer and the coach's old school
    gap = b - r["b_old"]
    bins = [(-1, 0.0), (0.0, 0.25), (0.25, 0.5), (0.5, 1.01)]
    s["by_gap"] = [dict(lo=lo, hi=hi, share=float(((gap >= lo) & (gap < hi) & f).mean()),
                        theta=float(r["theta"][(gap >= lo) & (gap < hi) & f].mean()) if ((gap >= lo) & (gap < hi) & f).any() else None,
                        below=float(r["below_record"][(gap >= lo) & (gap < hi) & f].mean()) if ((gap >= lo) & (gap < hi) & f).any() else None)
                   for lo, hi in bins]
    s["_seasons"] = {k: r[k] for k in ("net", "theta", "money")}
    s["_seasons"]["now_net"] = out["now"]["net"]
    s["_seasons"]["playoff"] = (r["round"] > 0).astype(float)
    return s


def paired(a, b):
    """Mean of b - a over the same seasons, with a 95% margin."""
    d = b - a
    return dict(mean=float(d.mean()), margin=float(1.96 * d.std() / np.sqrt(len(d))))


BUCKETS = [("Dec 1", 0, 0), ("Dec 2-17", 1, 16), ("Dec 18-Jan 3", 17, 33),
           ("Jan 4-13", 34, 43), ("Jan 14 on", 44, 999)]


def summarise(cal, out):
    s = {}
    for k, r in out.items():
        f = r["found"]
        dd = r["day"]
        mean = lambda x: float(np.nanmean(np.where(f, x, np.nan)))
        s[k] = dict(
            share_found=float(f.mean()),
            net=float(r["net"].mean()),
            theta=mean(r["theta"]),
            below_record=mean(r["below_record"]) if "below_record" in r else None,      # None: not worked out
            mean_day=float(dd.mean()), mean_start=mean(r["start"]),
            share_bucket={b: float(((dd >= lo) & (dd <= hi)).mean()) for b, lo, hi in BUCKETS},
            share_playoff_coach=mean(r["round"] > 0),
            share_mid_playoff=mean(r["mid_playoff"]),
            share_bowl_coach=mean(r["bowl"]),
            share_other_coach=mean((r["round"] == 0) & ~r["bowl"]),
            share_exo=mean(r["exo"]),
            share_delayed=mean(r["start"] > r["day"]),
            share_start_after_portal_opens=mean(r["start"] > cal.portal_open),
            b_old=mean(r["b_old"]),
            parts={kk: mean(v) for kk, v in r["parts"].items()},
            money=mean(r["money"]),
        )
    s["value_of_waiting"] = s["optimal"]["net"] - s["now"]["net"]
    return s


# ----------------------------------------------------------------------------
# Scenarios
# ----------------------------------------------------------------------------
REAL = Calendar()
JAN8 = dict(r1=d("2026-12-19"), qf=d("2026-12-26"), sf=d("2027-01-01"), final=d("2027-01-08"))


def after_final(cal, length=14):
    """Portal opens the day after the final (Sec. 117-style window, 2 weeks)."""
    return dict(portal_open=cal.final + 1, portal_len=length)


def scenarios():
    j8 = replace(REAL, **JAN8)
    S = {
        "Current rules": REAL,
        "Sec. 110 ban": replace(REAL, sec110=True),
        "Jan 8 end": j8,
        "Sec. 110 + Jan 8 end": replace(j8, sec110=True),
        "Portal after final": replace(REAL, **after_final(REAL)),
        "Sec. 110 + portal after final": replace(REAL, sec110=True, **after_final(REAL)),
        "Jan 8 end + portal after final": replace(j8, **after_final(j8)),
        "Sec. 110 + Jan 8 end + portal after final": replace(j8, sec110=True, **after_final(j8)),
        "December portal (Dec 8-17)": replace(REAL, portal_open=d("2026-12-08")),
        "Portal one week later (Jan 11-20)": replace(REAL, portal_open=d("2027-01-11")),
        "Act as written (Sec. 110 + money rules)": replace(REAL, sec110=True, money_rules=True),
    }
    return {k: replace(v, name=k) for k, v in S.items()}
