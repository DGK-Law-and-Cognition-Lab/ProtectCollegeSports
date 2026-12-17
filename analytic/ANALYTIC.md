# The ban's cost as a formula (companion to piece 3)

Part of the route in `../README.md`. Files here: `ANALYTIC.md` (this derivation), `check.py` → `check.json`
(the formula against piece 3's simulation), `figures.py` → `figures/` (A1).

Piece 3 simulates what Sec. 110 costs a hiring school. This page shows that most of that cost follows from
one short formula, and says exactly what the simulation adds on top of it. All settings are piece 3's
defaults, and all of them are made up; the formula shows how the answer depends on each one.

## Two periods

Split the search at the moment the coach's old team plays its last game, on day ℓ.

- **Period 1: named before his season ends** (day d ≤ ℓ). A bowl coach named before his bowl, or a playoff
  coach named while his team is still playing.
- **Period 2: named after his season ends** (d > ℓ), or a coach whose team had no postseason.

Under current rules a coach starts work the day he is named. Sec. 110 bars him from head-coach work for
the new school until his old team's season is over, so he starts on

```
s = max(d, ℓ + 1)        (the hiring school's own season is over; piece 3's default)
```

In period 2, s = d, so **the ban changes nothing for a period-2 hire**. Its whole cost sits in period-1
hires. That is the first result, and it needs no simulation.

## What a later start costs

In piece 3 a hire's value is talent, plus roster and recruiting terms, minus money. Talent, money,
players' liking of the coach and players who follow him do not depend on the start day. Four terms do.
With a named coach who cannot work yet helping nothing (Sec. 110(a); `named_helps` = 0), starting on day
s instead of day d costs

```
D(d, s) =  e · [μ(s) − μ(d)]                     signing period missed
         + (k/7) · (s − d)                        days with no coach at work
         + β · |[d, s) ∩ P| / |P|                 portal days with no coach
         + γ · a · [m(d) − m(s)]                   portal transfers lost
```

| Symbol | Meaning | Default |
|---|---|---|
| e | recruiting value lost if the coach misses all of the Dec 2-4 signing period | 0.06 |
| μ(x) | share of Dec 2-4 missed when work starts on day x | 0 if work starts by Dec 2, 1 if Dec 5 or later |
| k | steady cost of a week with no coach at work | 0.02 |
| β | loss if no coach is at work for the whole portal window P | 0.30 |
| P | portal window | Jan 4-13 (10 days) |
| γ | value of portal transfers a coach in place on Jan 4 brings in | 0.30 |
| a | how much players like the coach (0 to 1) | his own |
| m(x) | share of the portal market still uncommitted on day x | 1 before Jan 4, then e^−(x − Jan 4)/7 |

There is one offsetting term. Under current rules, taking a coach mid-playoff costs an extra 0.15 (split
attention, a messier transition). Under the ban he keeps coaching his old team until it is out, so that
extra cost goes away. The ban's direct effect on a hire is therefore

```
D_ban = D(d, s) − 0.15 · [named mid-playoff]
```

`check.py` confirms that D_ban is exactly piece 3's own value difference for the same hire, to rounding
error.

## What D is for each kind of hire

| Hire | Starts under the ban | D_ban |
|---|---|---|
| No postseason, or named after his season ended | the day he is named | 0 |
| Bowl coach named Dec 1 (bowls Dec 15 to Jan 2) | the day after his bowl, Dec 16 to Jan 3 | e + (k/7)(ℓ + 1 − d) = 0.06 + 0.04 to 0.09 = **0.10 to 0.15** |
| Playoff coach named Dec 1, out in round 1 (Dec 19) | Dec 20 | 0.06 + 0.05 − 0.15 = **−0.04** (a gain) |
| ... out in the quarterfinal (Jan 1) | Jan 2 | 0.06 + 0.09 − 0.15 = **0.00** |
| ... out in the semifinal (Jan 15) | Jan 16, after the portal closes | 0.06 + 0.13 + 0.30 + 0.25a − 0.15 ≈ **0.46** at a = 0.5 |
| ... in the final (Jan 25) | Jan 26 | 0.06 + 0.16 + 0.30 + 0.29a − 0.15 ≈ **0.51** at a = 0.5 |

Two things stand out.

1. **A bowl coach named early always misses the signing period.** Every bowl falls after Dec 4, so under the
   ban he cannot sign the class of 2027. He does start before the portal opens (every bowl ends by Jan 2).
2. **A playoff coach is costly only if his team goes deep.** A coach whose team loses by Jan 1 starts in
   time for the portal, and avoiding the mid-playoff cost roughly cancels the rest. One whose team reaches
   the semifinal starts after the portal window closes.

## Calendars

A calendar that "binds" (the playoff ends Jan 8, or the portal opens after the final) moves ℓ for playoff
teams, or moves P. It moves neither the bowl dates nor Dec 2-4. So:

- For a **playoff** coach, a binding calendar removes the portal terms: with the playoff ending Jan 8, a
  semifinal loser starts Jan 2, before the portal opens; with the portal after the final, every playoff
  coach starts before it opens.
- For a **bowl** coach nothing changes: D = e + (k/7)(ℓ + 1 − d) on every calendar here.

So a binding calendar removes the ban's cost only for schools whose period-1 hires are deep-running
playoff coaches. A school whose period-1 hires are bowl coaches keeps paying for the signing period and the
days without a coach, whatever the playoff schedule. This is piece 3's finding 5, in closed form.

## The bound: what the simulation adds

Under the ban the school can hire the same coaches, on the same days, knowing the same things. So it can
always keep its old plan, and then it loses exactly D_ban on each hire. If it does better by changing the
plan (another coach, another day, another offer), the ban costs less. With an exactly optimal plan,

```
cost of the ban  ≤  E[D_ban]  =  Σ over kinds of hire:  (share of hires of that kind) × (average D_ban for that kind)
```

The simulation adds one thing to the formula: how much the school gets back by responding. `check.py`
measures the ban's cost three ways on piece 3's own seasons:

- **formula**: keep the plan; the cost is E[D_ban].
- **same day**: on the day it would have hired, the school takes its best option under the ban.
- **full**: the school re-solves everything (piece 3's number).

Piece 3's waiting rule is approximate (about 0.02 SD on average), so the full cost can land slightly above
the formula. A gap well beyond that would point to a problem in the solver, so the check also tests the
solver.

## How much of piece 3's ban cost the formula explains

Run Dec 15, 2026, with the $13M salary ceiling on offers, on piece 3's 10,000 seasons per school (`check.json`,
figure A1). All numbers are costs
in talent SD; up is worse.

**1. The formula is exact for the same hire.** On every season, school and calendar (16 cells), D_ban
equals piece 3's own value difference for the same coach on the same day, to within 9 × 10⁻¹⁶.
`check.py` also reproduces piece 3's numbers exactly before comparing (`matches_piece3` is true in all 16).

**2. It accounts for 80 to 100% of the ban's cost on the real calendar.**

| School | Formula: same plan, later start | Same day, best option under the ban | Full response (piece 3) | Full ÷ formula |
|---|---|---|---|---|
| Poor | 0.104 ± 0.001 | 0.104 ± 0.004 | 0.105 ± 0.004 | 101% |
| Middle | 0.084 ± 0.002 | 0.078 ± 0.004 | 0.071 ± 0.006 | 84% |
| Rich | 0.083 ± 0.003 | 0.080 ± 0.005 | 0.069 ± 0.008 | 83% |
| Top | 0.084 ± 0.003 | 0.075 ± 0.006 | 0.070 ± 0.008 | 82% |

On the other calendars (formula → full):

| Calendar | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Playoff ends Jan 8 | 0.098 → 0.097 | 0.063 → 0.048 | 0.032 → 0.024 | 0.030 → 0.027 |
| Portal after final | 0.097 → 0.095 | 0.060 → 0.046 | 0.022 → 0.013 | 0.019 → 0.015 |
| Both | 0.097 → 0.095 | 0.057 → 0.040 | 0.017 → 0.009 | 0.014 → 0.010 |

**3. The bound holds, so the solver passes.** The full cost never exceeds the formula by more than its
margin; the largest excess is 0.001 (poor school, real calendar). What the school wins back by
responding is 0 to 0.017 SD. Taking a different coach on the same day wins back little (0 to 0.009).
Most of the rest comes from timing. Under the ban the school stops naming coaches before their seasons
end: Dec 1 hires fall from 73% to 43% (poor) and from 26% to 11% (top), and mid-playoff hires at the top
school from 18% to 10%. The poor school changes its timing too but wins back nothing.

**4. Where the cost comes from, by kind of hire (real calendar).** Share of hires × average D_ban:

| School | Bowl coach named before his bowl | Playoff coach named mid-playoff | Named after his season | Bowl share of the formula |
|---|---|---|---|---|
| Poor | 75% × 0.13 = 0.098 | 4% × 0.14 = 0.005 | 22% × 0 | 95% |
| Middle | 50% × 0.13 = 0.066 | 8% × 0.22 = 0.019 | 41% × 0 | 78% |
| Rich | 25% × 0.13 = 0.032 | 18% × 0.29 = 0.051 | 58% × 0 | 39% |
| Top | 24% × 0.13 = 0.031 | 18% × 0.30 = 0.054 | 58% × 0 | 36% |

Each bowl hire costs about 0.13: 0.06 for the signing period and 0.07 for the days with no coach. A
mid-playoff hire costs more at richer schools because they take coaches from teams that go deeper.
With the salary ceiling, the top school can pay little more than the rich school ($13M against $12.45M), so
the two look alike.

**5. The bowl share predicts what a binding calendar can do.** A bowl hire's D does not involve the
playoff or portal dates, so it stays 0.11 to 0.13 on every calendar; its average moves only because
schools name bowl coaches on different days. A mid-playoff hire's D falls from 0.14-0.30 on the real
calendar to between -0.02 and 0.12 on the binding ones. So the part of the cost a calendar can remove
is roughly the playoff share: 5% (poor), 22% (middle), 61% (rich) and 64% (top). With both calendar
changes, piece 3's cost falls by 10%, 44%, 87% and 86%. It falls more than the playoff share at every
school, because on the binding calendars schools also name fewer bowl coaches early (top school: 24% of
hires to 13%), and responding wins back a little more.

**What this means.** The ban's cost is a delay cost that can be written down. Its size per hire is set
by three made-up numbers, e (0.06), k (0.02 a week) and β (0.30), plus the bowl and playoff dates. Its
total is set by the mix of hires, which the simulation supplies. A reader who doubts a setting can redo
the arithmetic with another value. The simulation adds one thing: the school's response, worth 0 to 0.02
SD here.

**Limit.** The formula takes the school's current-rules plan (which coach, which day) from the
simulation. It is a closed form for the ban's cost given that plan, not a closed-form solution of the
whole search.
