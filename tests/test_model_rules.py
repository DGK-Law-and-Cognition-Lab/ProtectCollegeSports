"""Checks that the models keep to their own rules. Run:  python3 tests/test_model_rules.py   (about 5-10 minutes)

1. A hirer never uses playoff results that haven't happened yet.
2. The same-record discount is zero when theory says zero, and has the sign theory gives it.
3. Values under different money rules share one starting point.
4. A search with nobody to hire is never counted as a hire, and no season drops out.
5. At the last decision, where the right answer can be worked out exactly, the waiting rule finds it.
6. Comparing budget responses after a breakout uses the same coaches with the same history.
7. The Act does not cap donations (Sec. 114(e)(1)).
8. Under Sec. 110 a coach who is named but cannot work yet saves nothing (named_helps = 0): the school is
   where it would be had it hired him the day he starts.
9. A school's offer is the best one on its tuning seasons, and those are not the seasons it is scored on.
10. Offers stop at the $13M salary ceiling.
11. The final Act's limit holds leaving buyouts under one year's salary at schools over the $80M line, touches no
    other school, and changes nothing when it is off.
12. Piece 4 with no rivals and no outside candidates is piece 3, season by season.
13. In piece 4 a coach goes to one school at most; each sitting head coach hired away leaves exactly one
    opening at his old school, filled later; and the reported school never hires a coach the field took
    before its turn.
14. In piece 4 a larger offer acts earlier each day (a larger budget breaks ties), and an opening posting its
    type's offer shares that type's place in the order.
15. In piece 5 the firing cap holds what a school owes a fired coach to the limit at schools over the $80M line,
    touches no other school and no leaving buyout, and changes nothing when it is off.
16. The firing rule is the best one: no nearby rule does better on simulated coaches; with nothing gained by an
    early start nobody is fired before the season ends; and with the market held fixed, a cheaper buyout
    never saves a coach or delays his firing.
17. A school's early view of its coach does not lean on what it cannot know yet: next week's view is, on
    average, this week's.
18. In piece 5 every firing opens exactly one job, on its date, and no job is filled before its school is ready;
    no coach is hired twice; coaches who retired are never hired; only a sitting coach leaves an opening behind.
19. Piece 5's market, given piece 4's openings and nobody fired, is piece 4's market, hire by hire.
20. Letting a barred coach do some work (Calendar.wait_sign, wait_talk, wait_staff) saves only the cost that work
    goes with, changes nothing without the ban, and never makes a hire worth more than it is with no ban.
21. With rivals, a school never sees today's decision of a school that acts after it (pieces 4 and 5).
22. Odds for coordinators' playoff teams do not lean on how the season being scored turned out.
23. A coordinator hired in the middle of his team's playoff costs the same split attention as a head coach, in what
    the school expects and in what it gets. The school's own coordinator is never barred.
24. A coach hired after the signing period closed did not miss it because of the ban.
25. Between the savings the firing rule is solved for, it never fires a coach the exact rule would keep.
26. A firing buyout is priced on top of new coaches' real spread of costs, not on top of one average.
"""
import os
import sys
from dataclasses import replace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "3_calendar"))
import calendar_model as C  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "4_rivals"))
import rivals_model as V  # noqa: E402
sys.path.insert(0, os.path.join(HERE, "..", "5_firing"))
import firing_model as F  # noqa: E402

M, R, base = C.M, C.R, C.base
p, rp, mp, cp = base.Params(), R.RosterParams(), M.MoneyParams(), C.CalParams()


def scramble_future(c, done, free_by_round, rng, last_by_round=None):
    """Same season up to now, different playoff results from here on."""
    c = dict(c)
    k = c["round"] > done
    new = c["round"].copy()
    new[k] = rng.integers(done + 1, 5, k.sum())
    c["round"] = new
    key = "free" if "free" in c else "free_week"
    c[key] = np.where(k, free_by_round[new], c[key])
    if last_by_round is not None:
        c["last"] = np.where(k, last_by_round[new], c["last"])
    return c


def same(a, b):
    return all(np.array_equal(np.nan_to_num(x, neginf=-99), np.nan_to_num(y, neginf=-99)) for x, y in zip(a, b))


def test_no_peeking():
    rng = np.random.default_rng(1)
    for sname, cal in list(C.scenarios().items())[:6] + [("December portal", C.scenarios()["December portal (Dec 8-17)"])]:
        for b, mult in ((0.2, 2.5), (0.97, 2.0)):
            h = M.Hirer(b, mult)
            ex = C.fit_expect(p, rp, mp, cal, h, rng, 1500)
            c = C.simulate(p, rp, mp, cal, 150, rng)
            out = C.daily_best(p, rp, mp, cp, cal, h, c, ex)
            for i, day in enumerate(cal.grid()):
                c2 = scramble_future(c, cal.rounds_done(day), cal.free_day(), rng, cal.last_game())
                out2 = C.daily_best(p, rp, mp, cp, cal, h, c2, ex)
                assert same([x[i] for x in out], [x[i] for x in out2]), (sname, b, int(day))
    h = M.Hirer(0.97, 2.0)
    ex = M.fit_expect(p, rp, mp, h, rng, 1500)
    c = M.simulate(p, rp, mp, 400, rng)
    out = M.weekly_best(p, rp, mp, h, c, ex)
    for t in range(R.T_LAST + 1):
        out2 = M.weekly_best(p, rp, mp, h, scramble_future(c, R.ROUNDS_DONE[t], R.FREE_WEEK, rng), ex)
        assert same([x[t] for x in out], [x[t] for x in out2]), ("money", t)
    hirer = base.fit_timing_hirer(p, rng, 1500)
    c = base.simulate_seasons(p, 400, rng)
    out = base.best_by_week(p, c, hirer)
    for t in range(base.T_LAST + 1):
        out2 = base.best_by_week(p, scramble_future(c, base.ROUNDS_DONE[t], base.FREE_WEEK, rng), hirer)
        assert same([x[t] for x in out], [x[t] for x in out2]), ("base", t)


def test_exit_odds_are_honest():
    rng = np.random.default_rng(2)
    cal, h = C.scenarios()["Sec. 110 ban"], M.Hirer(0.97, 2.0)
    ex = C.fit_expect(p, rp, mp, cal, h, rng, 6000)
    c = C.simulate(p, rp, mp, cal, 6000, rng)
    k = M.gettable(mp, h, c) & (c["round"] > 0)
    P = C.exit_odds(ex.exits, c, k, 0)
    real = np.stack([(c["round"][k] == r).mean() for r in range(1, 5)])
    assert np.abs(P.mean(axis=0) - real).max() < 0.02, (P.mean(axis=0), real)


def test_same_record_discount():
    rng = np.random.default_rng(3)
    zero = replace(p, sd_match=0.8, sd_luck=0.8, beta_res=0.0, gamma_res=0.0)
    assert abs(base.discount_condition(zero)) < 1e-12
    assert abs(base.availability_discount(zero, rng, 3_000_000)[2]) < 0.008
    for q in (p, replace(p, fit_weight=4.0), replace(p, sd_luck=0.4), replace(p, sd_match=1.0)):
        d = base.availability_discount(q, rng, 3_000_000)[2]
        assert np.sign(d) == np.sign(base.discount_condition(q)), (q, d)
    # the exact appeal formula used by the roster version
    c = R.simulate_seasons(p, rp, 8000, rng)
    miss = (c["pa"] - R.expected_appeal_pct(p, rp, c["record"], c["res"]))
    assert abs(miss[c["record"] > 2].mean()) < 0.01


def test_one_starting_point():
    act = M.pcsa(mp)
    K = np.linspace(0.5, 45, 200)
    for b in M.HIRERS.values():
        now, new = M.money_cost(mp, b, K), M.money_cost(act, b, K)
        assert np.all(new <= now + 1e-12)          # more room to pay players can't cost one school anything
        assert M.zero_shift(mp, b) == 0.0
    assert abs(M.zero_shift(act, 0.97) - 0.259) < 0.002


def test_act_leaves_donations_alone():
    act = M.pcsa(mp)
    for b in M.HIRERS.values():
        assert M.donor(act, b) == M.donor(mp, b)        # Sec. 114(e)(1) exempts donations


def test_empty_pool():
    rng = np.random.default_rng(4)
    for cal in (C.scenarios()["Current rules"], C.scenarios()["Sec. 110 ban"]):
        h = M.Hirer(0.97, 2.0)
        ex = C.fit_expect(p, rp, mp, cal, h, rng, 1500)
        c = C.simulate(p, rp, mp, cal, 300, rng)
        c["need"] = np.where(c["round"] == 4, 1.0, 1e9)       # only finalists can be hired ...
        c["bo"][:] = 1.0                                       # ... with buyouts the school can pay ...
        c["willing_early"][:] = False                          # ... and none will leave mid-playoff
        B, pick, ap, S = C.daily_best(p, rp, mp, cp, cal, h, c, ex)
        step, found = base.when_to_hire(B, S, None, "now")
        r = C.realised(p, rp, mp, cp, cal, h, c, step, found, pick, ap)
        assert found.all() and (r["day"] > cal.final).all()    # waits for them instead of "hiring" on Dec 1
        c["need"][:] = 1e9
        B, pick, ap, S = C.daily_best(p, rp, mp, cp, cal, h, c, ex)
        for pol in ("now", "wait"):
            step, found = base.when_to_hire(B, S, None, pol)
            r = C.realised(p, rp, mp, cp, cal, h, c, step, found, pick, ap)
            want = C.no_hire_value(p, rp, mp, cp, cal, h, cal.grid()[-1])
            assert not found.any() and np.allclose(r["net"], want) and np.all(r["theta"] == p.no_hire_talent)
    w, ok = M.weekly_best(p, rp, mp, M.Hirer(0.97, 2.0), dict(M.simulate(p, rp, mp, 50, rng), need=np.full((50, 130), 1e9)),
                          M.fit_expect(p, rp, mp, M.Hirer(0.97, 2.0), rng, 800)), None
    assert not np.isfinite(w[0]).any()


def last_decision_errors(q, n=12_000, seed=5):
    """Share of wrong calls in the next-to-last week of the base model, where every finalist is known and
    waiting a week frees them without the mid-playoff cost, so the better choice can be worked out exactly."""
    rng = np.random.default_rng(seed)
    hirer = base.fit_timing_hirer(q, rng, 20_000)
    tr, te = base.simulate_seasons(q, n, rng), base.simulate_seasons(q, n, rng)
    t = base.T_LAST - 1
    B, _, _, S = base.best_by_week(q, tr, hirer)
    now, st = base._net_of_roster_cost(q, B, S)
    fits = base.solve_waiting(now, st, 0.0)
    B2, _, _, S2 = base.best_by_week(q, te, hirer)
    now2, st2 = base._net_of_roster_cost(q, B2, S2)
    gain = now2[t + 1] - now2[t]                       # both sides use only what is public in week t
    says_hire = base.waiting_gain(fits[t], now2[t], st2[t]) <= 0
    # the old rule: a cubic in today's best value only
    x = now[t]; lo, hi = np.quantile(x, [0.005, 0.995])
    old = np.polyval(np.polyfit(np.clip(x, lo, hi), now[t + 1] - x, 3), np.clip(now2[t], lo, hi)) <= 0
    wrong = lambda hire: float(((hire & (gain > 0)) | (~hire & (gain < 0))).mean())
    lost = lambda hire: float((np.where(hire, np.maximum(gain, 0), np.maximum(-gain, 0))).mean())
    return wrong(old), wrong(says_hire), lost(old), lost(says_hire)


def test_last_decision():
    q = replace(p, p_early=1.0)
    old, new, lost_old, lost_new = last_decision_errors(q)
    print(f"   wrong calls at the last decision: old rule {old:.1%} (costs {lost_old:.4f} SD), new rule {new:.1%} (costs {lost_new:.4f} SD)")
    assert new < old / 2 and lost_new < 0.002


def test_same_breakouts():
    outs = [base.funding_race(p, replace(base.RaceParams(), rho=r), np.random.default_rng(6), 60_000, rho_before=0.25)
            for r in (0.0, 0.5)]
    a, b = outs
    assert np.array_equal(a["breakout"], b["breakout"])
    first = (a["breakout"] >= 0) & (a["poached"] == a["breakout"])
    assert np.array_equal(first, (b["breakout"] >= 0) & (b["poached"] == b["breakout"]))


def test_named_coach_cannot_work():
    cal = replace(C.REAL, sec110=True)
    named, start = np.int64(5), np.int64(45)          # named Dec 6, may work from Jan 15
    a = C.value_terms(p, rp, mp, cp, cal, M.Hirer(0.5, 1.5), named, start, 0.5, 0.5, np.int64(2), np.int64(44), False)[1]
    b = C.value_terms(p, rp, mp, cp, cal, M.Hirer(0.5, 1.5), start, start, 0.5, 0.5, np.int64(2), np.int64(44), False)[1]
    assert cp.named_helps == 0.0
    for part in ("blind", "steady"):
        assert abs(float(a[part]) - float(b[part])) < 1e-12, part
    helped = replace(cp, named_helps=0.5)
    c = C.value_terms(p, rp, mp, helped, cal, M.Hirer(0.5, 1.5), named, start, 0.5, 0.5, np.int64(2), np.int64(44), False)[1]
    assert float(c["steady"]) > float(a["steady"])     # the old default let him save some of it


def test_limited_work():
    ban = replace(C.REAL, sec110=True)
    named, start = np.int64(2), np.int64(38)          # named Dec 3, may work from Jan 8, inside the portal window
    v = lambda cal, st, alive=True: C.value_terms(p, rp, mp, cp, cal, M.Hirer(0.5, 1.5), named, st, 0.5, 0.5,  # noqa: E731
                                                  np.int64(2), start - 1, alive)
    base_t, base_p = v(ban, start)
    free_t, free_p = v(C.REAL, named)
    for switch, part in (("wait_sign", "esp"), ("wait_talk", "blind"), ("wait_staff", "steady")):
        for w in (0.5, 1.0):
            t, q = v(replace(ban, **{switch: w}), start)
            for key in q:
                if key == part:                       # saves that share of what the wait costs
                    want = float(base_p[key]) + w * (float(free_p[key]) - float(base_p[key]))
                    assert float(q[key]) > float(base_p[key]) and abs(float(q[key]) - want) < 1e-12, (switch, w)
                elif key == "early":                  # his attention is split again
                    assert float(base_p[key]) == -cp.early_cost_110 and float(q[key]) == -p.early_cost
                else:
                    assert float(q[key]) == float(base_p[key]), (switch, key)
        assert float(v(replace(C.REAL, **{switch: 1.0}), named)[0]) == float(free_t), switch
    everything = replace(ban, wait_sign=1.0, wait_talk=1.0, wait_staff=1.0)
    assert float(v(everything, start)[0]) <= float(free_t) + 1e-12
    assert float(v(everything, start, False)[0]) > float(v(ban, start, False)[0])


def test_offer_from_tuning_seasons():
    m, table = M.best_offer(p, rp, mp, 0.5, [1, 2, 3], 1_000)
    assert m == max(table, key=lambda k: table[k]["net"])
    assert (m, table) == M.best_offer(p, rp, mp, 0.5, [1, 2, 3], 1_000)      # same seed, same choice
    s = C.run_case(C.REAL, "Middle (50th)", 0.5, n=800, n_tune=800)
    tuned = s["offer"]["table"][str(s["offer"]["mult"])]["net"]
    assert abs(s["optimal"]["net"] - tuned) > 1e-9                            # scored on other seasons


def test_offer_cap():
    """No school offers more than $13M a year, and no two offer sizes it tries pay the same."""
    for b in M.HIRERS.values():
        for mult in M.MULTS:
            assert M.Hirer(b, mult).offer(mp) <= mp.offer_cap + 1e-12
        tried = [M.Hirer(b, m).offer(mp) for m in M.offer_sizes(mp, b)]
        assert all(y > x for x, y in zip(tried, tried[1:]))
    assert M.offer_sizes(mp, 0.2) == list(M.MULTS)                  # the cap never binds for a poor school


def test_house_buyout_limit():
    """Final Act (new Sec. 114(e)(3)(B)(i)): leaving buyouts under one year's salary at schools above limit_b only."""
    c0 = M.simulate(p, rp, mp, 300, np.random.default_rng(11))
    c1 = M.simulate(p, rp, M.house_buyouts(mp), 300, np.random.default_rng(11))
    big = c0["res_pct"] >= mp.limit_b
    assert np.all(c1["bo"][big] <= c1["S_o"][big] + 1e-9)              # limited where the rule applies
    assert np.array_equal(c1["bo"][~big], c0["bo"][~big])             # untouched elsewhere
    assert np.array_equal(c1["bo"][big], np.minimum(c0["bo"][big], c0["S_o"][big]))   # same draws, only capped
    assert (c0["bo"][big] > c0["S_o"][big]).mean() > 0.5              # the limit binds for most such coaches
    for k in ("theta", "need", "counter", "est"):                     # nothing else moves
        assert np.array_equal(c0[k], c1[k])
    c2 = M.simulate(p, rp, replace(mp, bo_limit=np.inf), 300, np.random.default_rng(11))
    assert np.array_equal(c2["bo"], c0["bo"])                         # off by default


def test_rivals_reduce_to_piece3():
    """With no rivals and no outside candidates, piece 4's search is piece 3's, number for number."""
    rng = np.random.default_rng(12)
    k = "Rich (80th)"
    for sname in ("Current rules", "Sec. 110 ban"):
        cal = C.scenarios()[sname]
        h = M.Hirer(V.HIRERS[k], 2.0, k)
        ex = C.fit_expect(p, rp, mp, cal, h, rng, 1500)
        tr, te = C.simulate(p, rp, mp, cal, 400, rng), C.simulate(p, rp, mp, cal, 400, rng)
        Bt, _, _, St = C.daily_best(p, rp, mp, cp, cal, h, tr, ex)                       # piece 3
        fits = base.solve_waiting(Bt, St, C.no_hire_value(p, rp, mp, cp, cal, h, cal.grid()[-1]))
        B, pick, ap, S = C.daily_best(p, rp, mp, cp, cal, h, te, ex)
        step, ok = base.when_to_hire(B, S, fits, "optimal")
        want = C.realised(p, rp, mp, cp, cal, h, te, step, ok, pick, ap)["net"]
        mk = V.MarketParams(outside=False, chains=False, field=())                         # piece 4
        mkt = V.Market(p, rp, mp, cp, cal, mk, {kk: 2.0 for kk in V.HIRERS}, ex_seed=lambda kk: 0, n_fit=300)
        mkt.school[k] = mkt.alone_school[k] = V.School(p, rp, mp, cp, cal, h, ex)
        pos = {kk: np.zeros(400, int) for kk in V.HIRERS}
        r = mkt.run(V.Season(tr, None, None, pos=pos), {}, alone=True)["focal"][k]
        f4 = V.solve_waiting(r["now"], r["states"], r["extras"], mkt.none_value(k))
        sea = V.Season(te, None, None, pos=pos)
        r = mkt.run(sea, {}, alone=True)["focal"][k]
        s4, ok4 = V.when_to_hire(r["now"], r["states"], r["extras"], f4)
        got = mkt.realised(k, sea, 2, s4, ok4, r["pick"], r["mid"])["net"]
        assert np.array_equal(got, want), sname


def test_one_coach_one_job():
    rng = np.random.default_rng(13)
    S, N = 300, p.n_programs
    mkt = V.Market(p, rp, mp, cp, C.REAL, V.MarketParams(), {k: 2.0 for k in V.HIRERS}, ex_seed=lambda k: 13, n_fit=1500)
    sea = mkt.seasons(S, rng, rng, rng)
    rules = mkt.learn(mkt.run(sea, {}, alone=True)["focal"])
    out = mkt.run(sea, rules)
    f = out["field"]
    assert f["dropped"] == 0
    for s in range(S):
        hired = (f["pick"][s] >= 0) & (f["pick"][s] < N)
        coaches = f["pick"][s][hired]
        assert len(coaches) == len(set(coaches))                          # nobody hired twice
        left = f["exists"][s] & f["chain"][0]
        assert sorted(f["prog"][s][left]) == sorted(coaches)              # one opening per coach hired away
        for j in np.where(left)[0]:                                       # filled after he left
            when = f["day"][s][hired][list(coaches).index(f["prog"][s][j])]
            assert f["day"][s][j] < 0 or f["day"][s][j] > when
    rows = np.arange(S)
    for k in mkt.names:                                                   # the reported school sees what is left
        r = out["focal"][k]
        step, ok = V.when_to_hire(r["now"], r["states"], r["extras"], rules[k])
        who, day = r["pick"][step, rows], mkt.grid[step]
        o = mkt.start[k] + sea.pos[k]
        for s in np.where(ok & (who < N))[0]:
            for j in np.where(f["pick"][s] == who[s])[0]:
                assert f["day"][s, j] > day[s] or (f["day"][s, j] == day[s] and j >= o[s]), (k, s)



def test_offer_sets_place():
    offers = {"Poor (20th pct)": 2.5, "Middle (50th)": 1.5, "Rich (80th)": 1.0, "Top (97th, Michigan-like)": 1.25}
    mkt = V.Market(p, rp, mp, cp, C.REAL, V.MarketParams(), offers, ex_seed=lambda k: 14, n_fit=300)
    for k in mkt.names:
        assert mkt.place(k, mkt.school[k]) == (mkt.start[k], True), k
    mid, poor = "Middle (50th)", "Poor (20th pct)"
    assert mkt.place(mid, mkt.school_for(mid, 2.0)) == (5, False)      # $7.0M: after top and the 4 rich ($8.3M)
    assert mkt.place(mid, mkt.school_for(mid, 2.5)) == (1, False)      # $8.7M: ahead of the rich, after top ($13M)
    assert mkt.place(poor, mkt.school_for(poor, 3.0)) == (10, False)   # first of the poor
    assert mkt.place(poor, mkt.school_for(poor, 1.0)) == (21, False)   # last of all


OFFERS = {"Poor (20th pct)": 2.5, "Middle (50th)": 1.5, "Rich (80th)": 1.0, "Top (97th, Michigan-like)": 1.25}
FP = F.FireParams(keep_extra=(2.7, 2.9, 3.2, 3.4), lead=(0.004, 0.02, 0.02, 0.02))


def firing_season(fp=FP, n=60, seed=31, mp_=mp):
    mkt = F.Market(p, rp, mp_, cp, C.REAL, V.MarketParams(), fp, OFFERS)
    sea = mkt.seasons(n, *(np.random.default_rng(seed + j) for j in range(3)))
    return mkt, sea, mkt.fire(sea, mkt.first_rule())


def test_firing_cap():
    mkt, sea, c = firing_season()
    over = c["res_pct"] >= mp.limit_b
    for limit in (1.0, 0.0):
        _, _, k = firing_season(replace(FP, fire_limit=limit))
        assert (k["fire_owed"][over] <= limit * k["S_o"][over] + 1e-9).all()
        assert np.array_equal(k["fire_owed"][~over], c["fire_owed"][~over])
        sit = ~(c["fired"] | k["fired"])
        assert np.array_equal(k["bo"][sit], c["bo"][sit])                  # leaving buyouts untouched
    assert (c["fire_owed"][over] > c["S_o"][over]).mean() > 0.9             # it bites
    _, _, k = firing_season(replace(FP, fire_limit=99.0))                   # a limit nobody reaches
    assert all(np.array_equal(k[x], c[x]) for x in ("fired", "left_day", "fire_owed", "need", "bo"))
    _, _, k = firing_season(mp_=M.house_buyouts(mp, 1.0))                   # the leaving cap does not cap firing buyouts
    assert np.array_equal(k["fire_owed"], c["fire_owed"])


def test_real_drops():
    """fire_steps gives each contract at an $80M+ school its own drop, and changes nothing else."""
    mkt, sea, c = firing_season()
    over = c["res_pct"] >= mp.limit_b
    _, _, k = firing_season(replace(FP, fire_steps=(0.0,)))                 # no drops: the main model exactly
    assert all(np.array_equal(k[x], c[x]) for x in ("fired", "left_day", "fire_owed", "fire_cost"))
    mix = replace(FP, fire_steps=(0.0, 0.0, 0.0, 0.25))
    share = F.step_down(mp, mix, c["res_pct"], sea.draws)
    assert (share[~over] == 0).all() and set(np.unique(share)) == {0.0, 0.25} and abs((share[over] > 0).mean() - 0.25) < 0.03
    early, late = F.firing_buyout(mp, mix, c["res_pct"], c["S_o"], sea.draws)
    assert np.allclose(late, early * (1 - share))
    _, _, a = firing_season(replace(FP, fire_steps=(0.25,)))                # every contract the same: fire_step
    _, _, b = firing_season(replace(FP, fire_step=0.25))
    assert np.array_equal(a["fired"][over], b["fired"][over]) and np.array_equal(a["left_day"][over], b["left_day"][over])


def test_firing_rule_is_best():
    fp = replace(FP, lead=(0.0,) * 4)
    rng = np.random.default_rng(5)
    for g in np.r_[1.2, rng.uniform(0.8, 2.0, 40)]:                        # nothing to gain early: always wait
        assert np.isneginf(F.thresholds(p, fp, np.full(12, g))[:-1]).all(), g
    G = 1.2 + 0.03 * np.maximum(0, (-4 - F.DATES) / 7)
    cut = F.thresholds(p, fp, G)
    n, v = 400_000, F.var_est(p) * F.shrink(p, fp)
    z = -0.2 + np.sqrt(v[0]) * rng.normal(size=n)
    path = [z]
    for j in range(1, 12):
        path.append(path[-1] + np.sqrt(v[j] - v[j - 1]) * rng.normal(size=n))
    path = np.array(path)

    def value(cut):
        out, live = path[-1].copy(), np.ones(n, bool)
        for j in range(12):
            go = live & (path[j] < cut[j])
            out[go] = G[j]
            live &= ~go
        return out
    best = value(cut)
    for d in (-0.4, -0.15, 0.15, 0.4):
        for j in (slice(None), slice(0, 4), slice(8, 11), slice(11, 12)):
            other = cut.copy()
            other[j] += d
            diff = best - value(other)
            assert diff.mean() > -2.5 * diff.std() / np.sqrt(n), (d, j, diff.mean())
    for step in (0.0, 0.3):                                                # cheaper: fired whenever he was, and no later
        a = firing_season(replace(FP, fire_step=step))[2]
        b = firing_season(replace(FP, fire_step=step, fire_limit=1.0))[2]
        fired = a["fired"] & ~b["gone"]
        assert step > 0 or (b["fired"][fired].all() and (b["left_day"][fired] <= a["left_day"][fired]).all())
        assert b["fired"].sum() >= a["fired"].sum()


def test_early_view_is_honest():
    mkt, sea, c = firing_season(n=600)
    rho = F.shrink(p, FP)
    view = rho * (c["est"][..., None] + FP.sd_learn * sea.draws["walk"])
    for j in (0, 4, 9):
        x, y = view[..., j].ravel(), view[..., j + 1].ravel()
        slope = np.cov(x, y)[0, 1] / x.var()
        assert abs(slope - 1) < 0.02, (j, slope)
    assert np.allclose(view[..., -1], c["est"], atol=1e-5)                  # by the last game: the money piece's view


def test_firing_openings():
    mkt, sea, c = firing_season(n=80)
    mkt.learn_values(c)
    alone = mkt.run(sea, {}, who=mkt.probes())["focal"]
    rules = {k: V.solve_waiting(alone[(k, 0)]["now"], alone[(k, 0)]["states"], None, mkt.none_value(k)) for k in mkt.names}
    f = mkt.run(sea, rules)["field"]
    N = c["record"].shape[1]
    for s in range(len(f["pick"])):
        e = f["exists"][s]
        first, chain = e & (f["kind"][s] < 2), e & (f["kind"][s] == 2)
        assert sorted(f["prog"][s][first]) == sorted(np.where(c["fired"][s] | c["gone"][s])[0])
        assert np.array_equal(f["left"][s][first], c["left_day"][s][f["prog"][s][first]])
        filled = e & (f["day"][s] >= 0)
        assert (f["day"][s][filled] >= f["ready"][s][filled]).all()
        hired = f["pick"][s][filled & (f["pick"][s] < N)]
        assert len(hired) == len(set(hired)) and not c["gone"][s][hired].any()
        assert sorted(f["prog"][s][chain]) == sorted(hired[~c["fired"][s][hired]])


def test_firing_market_is_piece4():
    n = 80
    mk = V.MarketParams()
    m4 = V.Market(p, rp, mp, cp, C.REAL, mk, OFFERS, ex_seed=lambda k: 14, n_fit=1_500)
    s4 = m4.seasons(n, *(np.random.default_rng(50 + j) for j in range(3)))
    J = len(m4.slots)
    for key, v in s4.oc_field.items():                       # programs 0..20 stand in for piece 4's openings
        if isinstance(v, np.ndarray) and v.ndim >= 2:
            s4.oc_prog[key][:, :J] = v
    rules = m4.learn(m4.run(s4, {}, alone=True)["focal"])
    a = m4.run(s4, rules, focal=False)["field"]
    m5 = F.Market(p, rp, mp, cp, C.REAL, mk, replace(FP, search_days=(0,) * 4), OFFERS)
    for k in m5.names:
        m5.school[k].ex = m4.school[k].ex
    m5._schools["exits"] = m4.exits_all()
    c = dict(s4.c, fired=np.zeros(s4.c["record"].shape, bool), out=np.zeros(s4.c["record"].shape, bool))
    sea = F.Season(s4.c, {}, s4.oc_prog, s4.oc_focal, {}, m5.type_of(s4.c["res_pct"]), c)
    tile = lambda x: np.tile(np.asarray(x), (n, 1))                          # noqa: E731
    m5.openings = lambda sea: dict(prog=tile(np.arange(J)), ready=tile(np.zeros(J, int)), left=tile(np.full(J, -30)),
                                   q=tile([m5.names.index(k) for k in m4.slots]), kind=tile(np.ones(J, int)),
                                   key=tile(np.arange(J, dtype=float)))
    b = m5.run(sea, rules)["field"]
    for key in ("pick", "day", "mid"):
        assert np.array_equal(a[key], b[key]), (key, (a[key] != b[key]).mean())
    assert a["chain"].sum() == b["chain"].sum() and (a["exists"] & a["chain"]).any()


NOW = [(np.r_[-1.0, np.zeros(V.N_BASE - 1)], np.zeros(V.N_BASE), np.ones(V.N_BASE), [(0.0, 1.0)] * 4)] * 99   # hire at once


def test_no_view_of_later_schools():
    m4 = V.Market(p, rp, mp, cp, C.REAL, V.MarketParams(), OFFERS, ex_seed=lambda k: 21, n_fit=1_500)
    k = m4.slots[0]                                                          # acts first, or ties with its own type
    s4 = m4.seasons(60, *(np.random.default_rng(70 + j) for j in range(3)))
    m5, s5, c = firing_season(n=60)
    m5.learn_values(c)
    op, q = m5.openings(s5), m5.names.index(k)
    ahead = (op["key"] < m5.ready(-30, q) * 10.0 + m5.rank_of[q] + s5.pos[k][:, None]).sum(axis=1)
    for mkt, sea, first, kw, key in ((m4, s4, s4.pos[k] == 0, {}, k), (m5, s5, ahead == 0, dict(who=m5.probes()), (k, 0))):
        assert first.sum() >= 10
        wait, go = (mkt.run(sea, {t: r for t in mkt.names}, **kw)["focal"][key] for r in (None, NOW))
        for x in ("now", "states", "extras", "pick"):                        # everyone else acts after it today
            assert np.array_equal(wait[x][0][..., first], go[x][0][..., first]), x


def test_playoff_odds_are_frozen():
    mkt = V.Market(p, rp, mp, cp, C.REAL, V.MarketParams(), OFFERS, ex_seed=lambda k: 22, n_fit=1_500)
    c = C.simulate(p, rp, mp, C.REAL, 200, np.random.default_rng(23))
    last = C.REAL.last_game()
    c2 = scramble_future(c, 0, np.array([0] + [last[r] + 1 for r in range(1, 5)]), np.random.default_rng(24),
                         np.array([0] + [last[r] for r in range(1, 5)]))
    assert (c2["round"] != c["round"]).any()
    a, b = (mkt.oc_values(V.draw_outside(mkt.mk, x, 4, np.random.default_rng(25)), mkt.exits_all(), 0, np.arange(4)) for x in (c, c2))
    assert np.array_equal(a, b)


def test_coordinator_split_attention():
    c = C.simulate(p, rp, mp, C.REAL, 300, np.random.default_rng(26))
    mk = V.MarketParams()
    oc = V.draw_outside(mk, c, 4, np.random.default_rng(27))
    away, alive = oc["covered"], oc["covered"] & (oc["round"] > 0)
    assert not away[..., 1].any() and abs(away[..., 0].mean() - mk.coord_away) < 0.04
    assert (oc["last"][~away] == -1).all() and (oc["round"][~away] == 0).all()       # no old team to wait for
    ban, free = replace(C.REAL, sec110=True), replace(p, early_cost=0.0)
    for cal, fee in ((C.REAL, p.early_cost), (ban, 0.0), (replace(ban, wait_sign=0.5), p.early_cost)):
        mkt = V.Market(p, rp, mp, cp, cal, mk, OFFERS, ex_seed=lambda k: 28, n_fit=1_500)
        with_fee, without = (V.outside_terms(x, rp, mp, cp, cal, oc, 0, mkt.exits_all()) for x in (p, free))
        assert np.allclose((without - with_fee)[alive], fee) and np.allclose((without - with_fee)[~alive], 0)
        # what the school gets: every season's search ends on Dec 1 with the coordinator
        S, N = c["record"].shape
        sea = V.Season(c, None, oc)
        T = len(mkt.grid)
        got = mkt.realised(mkt.names[1], sea, 1, np.zeros(S, int), np.ones(S, bool), np.full((T, S), N), np.zeros((T, S), bool))
        assert np.allclose(got["parts"]["early"], np.where(alive[:, 1, 0], -fee, 0.0))
        assert np.array_equal(got["kind"], np.where(away[:, 1, 0], 1, 2)) and not got["still_playing"][~away[:, 1, 0]].any()


def test_signing_days_lost_to_the_ban():
    a, b = C.ESP
    day, start = np.array([a - 5, a, b, b + 1, a - 5, a - 5]), np.array([b + 9, b + 9, b + 9, b + 9, b, a - 5])
    assert C.misses_signing(day, start).tolist() == [True, True, True, False, False, False]


def test_firing_rule_between_drops():
    fp = replace(FP, fire_steps=(0.0, 0.15), lead=(0.015,) * 4)
    rule = F.Rule(p, fp, np.tile([[1.1], [1.2], [1.45], [1.7]], (1, 12)), np.ones((4, 9)))
    end = np.arange(12) == 11
    held = 0
    for x in np.r_[0.01379, np.random.default_rng(29).uniform(0, 0.3, 30)]:
        for q in range(4):
            exact = F.thresholds(p, fp, rule.worth[q] + fp.lead[q] * F.weeks_early(fp, q) + x * end)
            got = np.array([float(rule.cut(np.array([q]), j, np.array([x]))[0]) for j in range(12)])
            held += np.isneginf(exact).sum()
            assert np.isneginf(got[np.isneginf(exact)]).all(), (x, q)                 # waiting is better: it waits
            k = np.isfinite(got)                                                     # else never above the exact cutoff
            assert (got[k] < exact[k] + 0.005).all() and np.median(exact[k] - got[k]) < 0.02, (x, q, got, exact)
    assert held > 100


def test_buyout_on_top_of_real_costs():
    b, F_ = np.array([0.3, 0.6, 0.85, 0.99]), np.array([4.0, 15.0, 30.0, 40.0])
    costs = np.linspace(0.8, 2.4, 9) * np.array([[3.0], [5.0], [8.0], [11.0]])       # $M a year
    each = np.array([F.buyout_cost(mp, FP, b, F_, costs[:, [j]]) for j in range(9)])
    dearest = np.where(np.isfinite(each), each, -np.inf).max(axis=0)                 # stands in for pairs out of reach
    assert np.isfinite(dearest).all() and np.isinf(each).any() and np.isfinite(each[:, 2:]).all()
    assert np.allclose(F.buyout_cost(mp, FP, b, F_, costs), np.where(np.isfinite(each), each, dearest).mean(axis=0))
    assert np.isinf(F.buyout_cost(mp, FP, b, np.full(4, 1e4), costs)).all()


def test_buyout_priced_at_the_offers_schools_post():
    """Schools of a type post one offer, so two that owe the same buyout pay the same for it, whatever each pays
    its old coach."""
    b, pay, s1 = np.full(2, 0.6), np.array([4.0, 8.0]), 0.5
    dr = dict(spread=np.array([s1, s1 - np.log(2) / FP.fire_sd]), u_new=np.ones(2), u_step=np.ones(2))
    owed, _, cost, _ = F.firing_costs(mp, FP, b, pay, dr, np.tile([3.5, 7.0], (2, 1)))
    assert np.isclose(*owed) and cost[0] > 0 and np.isclose(*cost)


if __name__ == "__main__":
    bad = 0
    only = sys.argv[1:]                                                     # names to run (default all)
    for name, f in [(k, v) for k, v in list(globals().items()) if k.startswith("test_") and (not only or k in only)]:
        try:
            f(); print("pass", name, flush=True)
        except AssertionError as e:
            bad += 1; print("FAIL", name, e, flush=True)
    sys.exit(bad)
