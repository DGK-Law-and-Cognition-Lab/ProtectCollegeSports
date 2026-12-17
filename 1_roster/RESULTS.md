# Piece 1, roster: adding the players

Part of the route in `../README.md` (start there). Files here: `roster_model.py` (the model), `run.py` → `results.json`, `sweep.py` → `sweep.json`, `figures.py` → `figures/`.

December 14, 2026. Model only, no behavioral experiment. **Every number below comes from simulated data with made-up settings.** Read the direction of each effect and what it depends on, not its size.

**Corrected Dec 14, 2026, after an outside review (Codex).** The rule for when to stop waiting now also
sees the best coaches still playing, a week with nobody to hire no longer counts as a hire, and the
availability discount compares each gettable coach with coaches at the same record and the same budget.
Finding 1 changed most: waiting for playoff coaches now pays in about half of seasons, and some hires come
after the portal window.

The base model (`../0_base/RESULTS.md`) treated the players as one fixed cost of waiting: a jump in cost around January 2. This pass replaces that cost with the players themselves. A hire is now worth the coach's talent plus what happens to the roster when he arrives.

## Terms used here

- **SD (standard deviation) units.** All values are measured in SD of coaching talent, as in the earlier model. A value of 0.10 is one-tenth of the gap between an average coach and a clearly good one.
- **AD.** The athletic director doing the hiring (one Michigan-like school, money no object, as before).
- **Gettable.** A coach whose current school would not match an outside offer, so he can be hired.
- **Transfer portal window.** The dates when college football players may enter the transfer portal (the NCAA's list of players who want to transfer).
- **Player appeal.** How much players take to a coach. In the model it is a number with an average of 0 and an SD of 1. The **appeal percentile** turns it into a 0 to 1 scale.
- **Fit.** The part of a coach's success that stays at his current school (his staff, his system, his recruiting base), as in the earlier model.
- **Followers.** Players at the coach's old school who transfer with him.

## Dates the model uses (checked December 14, 2026)

| Event | Date | Source |
|---|---|---|
| Regular FBS portal window | Jan 4-13, 2027 (10 days from the first business day after Jan 1) | NCAA.org, "Division I Cabinet approves new transfer windows in several sports" (Oct 7, 2026); NCAA.org proposal of June 24, 2026 says effective Jan 1, 2027 |
| Window after a head coaching change | 15 days, starting 5 days after the new head coach is hired | ESPN and Front Office Sports (Oct 2025), Spokesman-Review (June 2026, says this stays). The Oct 2026 NCAA.org page does not mention it |
| Window for teams still playing | 5 days after the team's last game | Spokesman-Review (June 2026); ESPN (Oct 2025) |
| Early signing period, class of 2027 | Dec 2-4, 2026 | Front Office Sports (Dec 2, 2026) |
| College Football Playoff (CFP) | First round Dec 18-19; quarterfinals Dec 30 and Jan 1; semifinals Jan 14-15; final Jan 25 | collegefootballplayoff.com (June 2026 schedule) |

Two notes on the dates:

- The two dates you saw before were both right for different years. Jan 2-16 (ESPN) was the 15-day window for the 2025-26 cycle. The NCAA has since cut it to 10 days, which makes Jan 4-13 for this cycle. Jan 2-11 (Front Office Sports) was an early report of the 2025 change.
- One secondary source (NextCommit, via Ball Exclusives) says the coaching-change window applies only if the new coach is hired on or after Jan 2, or if no one is hired within 30 days. I could not confirm that on an NCAA page, so the model does not use it. If true, it would make an early hire even safer, because players could then leave only in the regular window, after they know who the coach is.

## What the roster adds to the model

A hire's value = coach talent + roster value − costs. The roster value has four parts:

1. **Players who leave before a coach is named.** Each day of the Jan 4-13 window that passes with no coach, some players leave without knowing who is coming. Default: losing the whole window costs 0.30 SD.
2. **Players who leave because they don't take to the coach.** This depends on his appeal, not on timing, because the coaching-change window always gives them a way out. Default: up to 0.25 SD for a coach players dislike.
3. **Transfers he brings in.** A coach in place by Jan 4 can recruit from the full portal market. After that the market clears, so he gets less the later he arrives. Default: up to 0.30 SD for a coach with high appeal; the market falls by about 63% every 7 days after Jan 4.
4. **Followers from his old school.** More if players like him, and more if his old school is rich (better players). Default: up to 0.25 SD. If he is hired after Jan 13, his players must wait for their old school to hire someone, so 30% of the followers are lost, unless his team played into the semifinals.

Player appeal can be tied to the coach's talent, to his fit, or to neither. The default ties it to both, equally (0.4 each). The AD cannot see appeal directly unless stated.

The full list of settings, with comments, is in `RosterParams` in `roster_model.py`.

### What changed from the earlier model, and what didn't

- **Changed:** the weekly calendar now runs Dec 1 to Jan 26 and uses the real 2026-27 playoff dates. The roster timing needed this, because the portal window has to line up with the playoff. The earlier calendar ended Jan 19 and had the final then.
- **Changed:** the fixed cost jump near Jan 2 is gone. The roster terms replace it. A small steady cost of 0.02 SD per week without a coach stays.
- **Kept:** a budget helps the current school match, fit counts a lot (fit weight 2), 25% of playoff coaches will leave mid-playoff at an extra 0.15 cost, and there is one hirer. Talent, records and the current school's decision are reused unchanged from `../0_base/base_model.py`.

## Findings

### 1. Hire on Dec 1, or wait for a playoff coach (Figures R1, R2)

Figure R1 shows what the roster adds for an average coach, by hire date. It drifts down slowly through
December, then falls fast from Jan 4: players leave without a coach, and the market for incoming
transfers clears. By Jan 13 most of the value is gone.

With the roster in the model, the best plan hires:

- on Dec 1 in 48% of seasons,
- on Dec 22 (after the first round) in 20%,
- on Jan 5 (after the quarterfinals) in 18%; 89% of these are quarterfinal losers,
- on Jan 19 or Jan 26 (after the semifinals or final) in 15%.

So in about half of seasons the AD waits for a playoff coach whose team is still playing, and in one
season in seven it waits past the portal window, accepting a weaker roster for a better coach. Hiring
mid-playoff is rare (12% of hires). The first version had no hires after Jan 5; its waiting rule looked
only at the best coach on offer each week, not at who was still playing.

What each plan's hire is worth on average:

| Plan | Talent | Total (talent + roster − costs) |
|---|---|---|
| Plan around the roster | 1.23 | **1.26** |
| Old fixed-cost plan | 1.19 | 1.24 |
| Always hire Dec 1 | 1.02 | 1.13 |
| Wait for everyone (Jan 26) | 1.25 | 0.79 |

Being able to wait is worth 0.13 SD over hiring on Dec 1. Planning around the roster instead of the old
fixed cost adds only 0.015 SD. Waiting for everyone gets the most talent but loses so many players that
it is clearly worst.

### 2. The coaches you can get also bring less with them (Figure R3)

Among coaches with top-10% records, the gettable ones have about 0.14 SD less talent than all coaches
with the same record and the same budget (1.07 vs 0.94; the first version, comparing group averages,
said 0.20). The roster adds to that gap:

| Player appeal tied to | Extra roster gap |
|---|---|
| Talent only | 0.02 |
| Both (default) | 0.05 |
| Fit only | 0.07 |
| Neither | 0.00 |

The gap is biggest when appeal is tied to fit. The current school values fit a lot, so it keeps the coaches with high fit. If players' attachment to a coach comes from the same place as fit, then the coaches who are let go are also the ones players are least attached to. The coaches you can get bring fewer followers and lose more of your players.

### 3. The roster changes who to hire only if the AD can tell how players feel about a coach (Figure R4)

On Dec 1, compare the AD who ranks coaches by expected talent with the AD who ranks them by talent plus expected roster value.

- **If the AD sees only records and budgets,** the two pick the same coach 93% of the time. The roster-aware pick is worth only 0.004 SD more. A record says little about how players feel about a coach beyond what it already says about talent.
- **If the AD can see appeal fairly well** (for example, from how players and recruits talk about a coach), the picks differ 30% of the time. The roster-aware pick gives up about 0.03 SD of talent for about 0.08 SD of roster value, a net gain of about 0.05.
- **Either way, the roster-aware pick comes from a richer program** (0.10 SD richer with no view of appeal, 0.21 SD with a fair view). That's because followers from a rich program are better players. This result rests on that assumption.

### 4. Hiring a coach takes players from his old school too

The average hire brings 0.04 to 0.06 SD of followers. That value comes out of his old school's roster. This piece doesn't yet model that loss for the other school; it comes with piece 4 (several schools poaching both ways).

## How robust is this? (Figure R5)

Nine made-up roster settings were each moved across five values, with everything else at default. Each run used 6,000 simulated seasons. Six findings were checked at each value:

| Finding | Holds in | Notes |
|---|---|---|
| R1. Hire no later than the first days of the portal window (90%+ of hires by Jan 5) | 2 of 45 runs | 80-92% of hires come by Jan 5; the rest wait for semifinal or final losers |
| R2. Wait for the quarterfinal losers in many seasons (20%+ hire Jan 5) | 20 of 45 | 18% at defaults; fails when losing the window costs more or nobody leaves for dislike |
| R3. Planning around the roster beats the old fixed cost (by 0.01+) | 14 of 45 | the gain runs from -0.005 to 0.034 SD: small or none |
| R4. Gettable coaches also bring less roster value (0.02+) | 43 of 45 | fails when appeal is unrelated to fit, or roster effects are a quarter of the default |
| R5. The roster-aware pick comes from a richer program | 42 of 45 | fails when followers are worth half the default or less, or roster effects are a quarter of the default |
| R6. Seeing player appeal changes the pick and pays (0.02+) | 41 of 45 | fails when appeal is almost all talent, roster effects are half the default or less, or nobody leaves for dislike |

R4, R5 and R6 hold almost everywhere: gettable coaches bring less, and the roster-aware pick comes from a
richer program and pays when the AD can read how players feel. The advice to finish hiring by Jan 5 does
not hold once the waiting rule sees who is still playing: in about one season in seven, a playoff coach
is worth losing part of the portal for. Planning around the roster
rather than a fixed cost matters little.

## Caveats

- All roster settings are made up. The sizes depend on them.
- The roster parts are added together. In reality a player who already left can't also leave for dislike; the sum slightly overstates losses when both are large.
- The calendar is weekly. A daily calendar would let the AD hire on Jan 2 or 3, between the quarterfinals and the window (the calendar piece does this).
- The AD's view of player appeal is hypothetical. How well an AD can read it in practice is an open question.
- Money is not modeled yet (buyouts, matching offers, player pay). That is piece 2.
- The coaching-change window rule comes from news reports, not an NCAA page.
- Expected values come from regressions on simulated data, as in the earlier model. The robustness runs are smaller, so cells right at a cutoff could flip with another random seed.

## Files

- `roster_model.py`: the roster model (reuses `../0_base/base_model.py`).
- `run.py`: runs the model and writes `results.json`.
- `sweep.py`: the robustness sweep; writes `sweep.json`.
- `figures.py`: draws Figures R1-R5 into `figures/` from the two JSON files.
- Needs numpy, scipy and matplotlib.
