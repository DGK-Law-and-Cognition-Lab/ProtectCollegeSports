# Piece 0, base: what "available" says about a coach, and when to wait

Part of the route in `../README.md` (start there). Files here: `base_model.py` (the model), `run.py` → `results.json`, `sweep.py` → `sweep.json`, `figures.py` → `figures/`.

December 9, 2026. A model-only simulation of the memo "Hiring Proven Winners: Adverse Selection in Coaching Searches." No behavioral experiment. Every number comes from simulated data with made-up settings, so the direction of an effect, and what it depends on, matters more than its size.

**Corrected Dec 14, 2026, after an outside review (Codex).** Three fixes changed this write-up.
(1) The availability discount now compares each gettable coach with all coaches at the same record and
the same budget; before, it compared group averages, which also picked up gettable coaches having lower
records. (2) The rule for when to stop waiting now also sees the best coaches still playing; before, it
saw only the best coach on offer. (3) The funding-race comparison now uses the same coaches. Result 4
reversed (waiting pays), result 7 is wrong, and the discount is about 0.15 SD instead of 0.2.

This pass uses David's answers to the six modeling choices from the first pass (listed at the end) and adds three things: a roster-cost sweep, the funding race with each simplification relaxed on its own, and a robustness sweep over the made-up settings.

## The short version

1. **The coaches you can get are worse than they look.** Take two coaches with the same record at schools with the same budget. The one whose school lets him go is, on average, about 0.15 SD worse, because his school knows him better than you do and fights to keep the good ones. This holds exactly when luck in records varies more than (fit weight − 1) × fit does (0.64 > 0.25 at the defaults). It fails when fit is huge or records are precise.
2. **Expect less from a hire.** An AD who reads the record at face value expects a star and gets an average coach. Correcting for resources and luck gets most of the way. Also reading "he's available" fixes the rest of the overconfidence, but it barely changes which coach you pick.
3. **Poor programs vs rich ones: no clear winner.** At the defaults the gap is a little larger at poor programs (0.18 vs 0.14 SD), but that depends on settings we don't know.
4. **Waiting for playoff coaches pays.** Being able to wait is worth about 0.09 SD over hiring on Dec 1 at the default portal cost, and the best rule waits in about 40% of seasons. The value of waiting falls as missing the portal gets costlier but is still 0.02 SD at twice the default cost. The first version said waiting rarely pays; its waiting rule could not see which good coaches were still playing.
5. **A later portal deadline gives a better hire.** It lets the hirer see who survives the playoff before committing.
6. **Poaching happens right after a breakout or not at all.** About 20% of breakout coaches at a poor school are poached in the offseason right after the breakout season, and almost none later.
7. **Faster funding does not help a school keep its coaches.** Given the same breakout, a school whose budget responds fast to winning keeps its coach about as often as one whose budget never moves (21% poached either way). Counting every coach the school starts with, the fast-funding school loses more of them (34% vs 30%). The first version said the opposite; it compared different sets of breakout coaches, because faster funding also changes who breaks out.

Results 1, 2, 4, 5 and 6 held across nearly all settings tested. Result 3 is fragile, and the "current school's knowledge" result in Figure 3 holds only when records are noisy.

## What's in the folder

- `base_model.py`: the model. Every setting sits in `Params` or `RaceParams` with a comment.
- `run.py`: runs the model and writes `results.json` (Figures 1-9 and the thread figures read it).
- `sweep.py`: the robustness sweep; writes `sweep.json` (Figure 10 reads it).
- `figures.py`: draws Figures 1-10 into `figures/` from the two JSON files.
- Needs numpy, scipy and matplotlib.

## The model in brief

All quantities are in standard-deviation (SD) units of coaching talent.

- **Coaches.** Each has portable talent (what a new school buys) and fit (staff, recruiting base, system), which stays behind if he moves.
- **Record.** Wins = talent + 0.7 × program budget + fit + luck.
- **The current school** sees the coach well (noise SD 0.4). It values him at talent + 2 × fit, since fit counts a lot. When a rich school calls, it matches if that value clears a bar, and a bigger budget lowers the bar. Otherwise he's gettable. 10% are gettable for reasons unrelated to talent.
- **One hiring AD** (Michigan-like, money no object), modeled three ways: face value; corrected for budget and luck; and also reading what availability implies (the Bayesian AD).
- **Timing.** Weeks run Dec 1 to Jan 19. There is a 12-team playoff, and coaches are free once eliminated. New this pass: 25% of playoff coaches will leave mid-playoff, and hiring one costs the AD 0.15 extra. Waiting costs a little each week plus a jump when the portal window closes (default 0.4, centred on Jan 2). The best stopping rule is solved by backward induction.
- **Funding race.** A coach starts at a school one SD below average in budget. The budget moves with wins at rate ρ. Each offseason a rich school looks at recent seasons and makes an offer if it likes what it sees. The coach goes unless his school matches.

## Findings, figure by figure

**Figure 1. Same record, less talent.** Among the top 10% of records, gettable coaches average about 0.15 SD less talent than all coaches with the same record and budget. The first pass said 0.3 to 0.4, and the first version of this pass 0.2; both compared group averages. Because the school weighs fit heavily, it sometimes keeps a coach for fit rather than talent, so availability says less about talent.

**Figure 2. Poor vs rich programs.** At the defaults the gap is a little bigger at poor programs (0.18 vs 0.14). It's clearly bigger at poor programs when a budget helps a school match a lot (0.19 vs 0.08), and bigger at rich programs when a budget doesn't help (0.11 vs 0.17).

**Figure 3. When availability is most telling.** With records as noisy as the default, the gap is about 0.15 SD whenever the current school knows its coach reasonably well, and shrinks only once it knows little (0.05 at the far end). With noisier records (luck SD 1.2) it grows steadily as the current school knows more (0.08 to 0.35). With precise records (luck SD 0.4) it turns slightly negative (−0.02 to −0.04), as the rule in result 1 predicts: the record then already tells you what the current school knows.

**Figure 4. The winner's curse.** Each season the AD hires the best-looking gettable coach.
- Face value expects 2.75 and gets 1.02.
- Correcting for budget and luck expects 1.36 and gets 1.22.
- Also reading availability expects 1.20 and gets 1.22, so the expectation is right.

The last two pick nearly the same coach. Availability lowers everyone in the pool about equally, so it changes expectations more than choices.

**Figure 5. Two filters.** The best coach in the country averages 2.60, and the best whose season is over by Dec 1 is 2.21. The best you can actually get on Dec 1 is 1.78, or 1.82 counting mid-playoff leavers. Waiting until Jan 19 raises that only to 1.93.

**Figure 6. Deadlines.** With the portal pressure on Jan 2, the best rule hires on Dec 1 in 60% of seasons, on Dec 22 in 18%, on Jan 5 in 10% and later in 12%. Of all hires, 46% are playoff coaches and 12% are taken mid-playoff. Move the pressure to Jan 16 and the rule waits more: it hires on Dec 1 in 45% of seasons and on Jan 5 in 22%. The hire's talent rises from 1.21 to 1.24, and talent net of costs from 1.08 to 1.14. Waiting for everyone gets the most talent (1.27) but pays the most in costs (net 0.73 to 0.80).

**Figure 7. Roster cost.** The whole cost curve was scaled from zero up to twice the default.
- With no cost, the option to wait is worth 0.27 SD, the AD hires after Dec 1 in 86% of seasons, and 60% of hires are playoff coaches.
- The value of waiting falls as the cost rises: 0.09 SD at the default (0.4), 0.02 SD at twice the default. It never drops below 0.01 SD in the range tested, so there is no break-even point. The first version put one at about 0.35; its waiting rule missed most of the value of waiting.
- At twice the default the AD still waits in 17% of seasons, and 28% of hires are playoff coaches.

**Figure 8. The funding race, baseline.** Poaching clusters in the offseason right after a breakout: 17 to 24%, depending on how fast the budget responds. In the next offseason it's under 6%, and after that it's essentially zero. Poached coaches average 0.58 to 0.77 talent against about 1.1 for those who stay.

How fast the budget responds does not change whether a school keeps a breakout coach. Panel C shows three measures:
- **Same coaches, same history up to the breakout:** 21.2% poached within five offseasons with no budget response, 20.8% with the fastest. No difference.
- **Every coach the school started with, over 14 seasons:** 30% poached with no budget response, 34% with the fastest.
- **The old measure, breakout coaches only, across budget responses:** 27% falls to 16%. This mixes in a change in who counts as a breakout coach (28% of coaches break out with no budget response, 22% with a fast one), so it compares different coaches.

**Figure 9. Each funding-race simplification relaxed on its own.**
- **Rich school's memory (1, 2, 3 or 4 seasons).** Almost no effect. A longer memory adds a small tail of poaching two or three offseasons out. About 20 to 21% are poached either way.
- **Current school learns over time instead of knowing him from day one.** The biggest change: 37% poached instead of 21%, mostly right after the breakout. Those who leave are better (0.89 vs 0.72), because a school that doesn't yet know what it has lets some real talent go. Adverse selection is weaker when the current school's advantage is still forming.
- **Shape of budget growth.** If big seasons add less money, slightly more coaches are poached (23%). If winning adds money and losing cuts none, 26% are poached and the poached are weaker (0.57). Part of that is a change in who breaks out: with budgets that only grow, more middling coaches post a breakout season.
- In every variant, poaching still clusters right after the breakout, and the poached are still the weaker coaches.

**Figure 10. Robustness map.** Ten settings were each moved across five values, with everything else at default. Eight headline results were checked at each value.

| Headline | Holds in | Where it fails |
|---|---|---|
| H1. Same record, the gettable coach is worse (0.02+) | 37 of 40 | precise records (luck SD 0.4) and large fit (SD 0.75 and 1.0), as the rule in result 1 predicts |
| H2. That gap is bigger at poor programs | 15 of 40 | most settings near the default; the difference is near zero |
| H3. The gap grows when the current school knows more | 18 of 35 | at the default itself, with less luck or more fit, and when the school matches almost everyone |
| H4. A later deadline buys a better hire | 30 of 30 | |
| H5. Poaching clusters right after a breakout | 40 of 40 | |
| H6. Faster funding after a breakout keeps that coach | 2 of 40 | everywhere: the difference is 0.00 to 0.01 |
| H7. Poached coaches are the weaker ones | 39 of 40 | huge fit (SD 1.0) |
| H8. Faster-funding schools keep more of all their coaches | 1 of 40 | everywhere: they lose 2.5 to 3.5 points more |

## Should we keep sweeping?

Yes, in two directions:

- **For the results that held nearly everywhere (H1, H4, H5, H7)**, more sweeping adds little. H1's sign is now known exactly (result 1). They come from the model's structure, not the starting values.
- **For H2 and H3**, the answer depends on real-world quantities. The useful next step is to pin those down from data rather than sweep further: how much fit matters, how much money helps a school match, and how noisy records are. A field check on real coaching moves (memo section 6) would do that.

The sweep moved one setting at a time. Moving two at once could show interactions it misses.

## David's answers to the six choices, and what changed

1. **A budget helps the current school match offers.** Kept at 0.5.
2. **Fit counts a lot.** The school now values talent + 2 × fit (was 1 ×).
3. **Some playoff coaches can leave early.** 25% will leave mid-playoff, at an extra 0.15 cost to the hirer.
4. **Roster cost.** Swept from zero to twice the default; waiting pays across the whole range (0.27 to 0.02 SD).
5. **One hirer.** Kept.
6. **Funding race simplifications.** Each relaxed on its own (Figure 9).

## Caveats

- All settings are made up. Read directions and dependencies, not sizes.
- Poaching clusters partly because the rich school reacts to recent seasons and records regress to the mean. Even with no budget response the hazard drops after the first offseason.
- The Bayesian AD's estimates and the stopping rule come from regressions on simulated data, not exact formulas. Expectations are off by about 0.02 SD on average. At the last decision, where the right choice can be worked out exactly, the stopping rule makes it in effect every time (`tests/test_model_rules.py`).
- The robustness sweep used smaller simulations, so a cell right at the line (an effect near 0.02 SD) could flip with another random seed.
- References in the memo were given from memory and haven't been checked.
