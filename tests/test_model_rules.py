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
11. The House buyout limit holds buyouts under one year's salary at schools over the $80M line, touches no
    other school, and changes nothing when it is off.
12. Piece 4 with no rivals and no outside candidates is piece 3, season by season.
13. In piece 4 a coach goes to one school at most; each sitting head coach hired away leaves exactly one
    opening at his old school, filled later; and the reported school never hires a coach the field took
    before its turn.
14. In piece 4 a larger offer acts earlier each day (a larger budget breaks ties), and an opening posting its
    type's offer shares that type's place in the order.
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
    """House version (new Sec. 114(e)(3)): buyouts under one year's salary at schools above limit_b only."""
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

if __name__ == "__main__":
    bad = 0
    for name, f in [(k, v) for k, v in list(globals().items()) if k.startswith("test_")]:
        try:
            f(); print("pass", name, flush=True)
        except AssertionError as e:
            bad += 1; print("FAIL", name, e, flush=True)
    sys.exit(bad)
