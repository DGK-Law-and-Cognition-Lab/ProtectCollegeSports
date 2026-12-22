# Piece 4: rivals

Part of the route in `../README.md` (start there). Builds on piece 3 (`../3_calendar/`) and the real-hire
check (`../real_hires/`). Files here: `rivals_model.py` (the model); `calibrate.py` → `calibration.json`
(the one fitted setting); `run.py` → `results.json`; `findings.py` and `sweep.py` → `sweep.json`;
`ceiling.py` → `ceiling.json` (the salary ceiling); `who.py` → `who.json` (hires against their records);
`fix.py` → `fix.json` and `prices.py` → `prices.json` (a change to the ban, and other prices of lost time); `figures.py` → `figures/` (V1-V4).

## In one paragraph

Piece 3 has one school searching alone. Here every opening of a season searches at once, for the same
coaches, and each school's waiting rule answers what the others do. Each opening can also hire a
coordinator or someone else who is not a sitting head coach, and each school picks its offer against the
others. One setting is fitted: how good those outside candidates are, so that 28% of hires are sitting FBS
head coaches, as in 2021-22 to 2025-26. With rivals, the model's rich schools hire on Dec 1 as real ones
do (71% of the rich school's hires, against 65% of real SEC, Big Ten and Notre Dame hires; 31% with no
rivals). Across all hires, Sec. 110 would have barred 47% of the model's hires; it would have barred 48%
of real hires. Rich schools offer the $13M salary ceiling under every set of rules: a larger offer puts a
school ahead of rivals offering less, so they bid up to the ceiling. Rivals cost every school value,
mostly talent: a school that waits loses its coach to another. They barely change the ban's cost on
today's calendar: 0.06 to 0.08 SD for every school. But they take away most of what the calendar sections
(Secs. 206 and 117) are worth. Schools now hire before the playoff ends, so a shorter playoff and a later
portal help few of their hires. With rivals, the calendar sections no longer pay for the ban at the rich
and middle schools, and the whole Act lowers the coaching side at every school but the top one. The
retention fund's player money is still there, so the Act's overall value for rich and top schools stays
positive. All of this is at the $13M ceiling, today's top pay. At $15M or $20M rich and top schools bid to
that instead, and with no ceiling the bidding never settles. At $15M the findings hold, except that the
whole Act leaves the rich school's coaching side about unchanged. At $20M the rich school's offer under
the money rules goes round in a cycle, and what the money rules cost its coaching side depends on where
the cycle is: from almost nothing to as much as the ban itself.

## What this piece adds

- **The field.** On Dec 1 there are 21 openings: 1 top, 4 rich, 5 middle and 11 poor. These are the
  five-season averages of real openings by tier, less the ones a hire left behind (`../real_hires/`).
  Every opening of a budget type posts the same offer, picked against the rivals (below).
- **Openings left behind.** A sitting head coach hired away leaves his old school open. That school joins
  the search the next decision day, with the budget of the program he left. Real seasons had about 8 such
  openings a year; the model gets 7.6 without being told to, for 28.6 openings a season in all (real:
  28.8).
- **One coach, one job.** Each day, openings act in a fixed order: higher offers first, then openings
  left behind in the order they opened. A coach takes the first offer that meets his price. A school
  that waits can find its coach gone.
- **Outside candidates.** Each opening also has two candidates who are not sitting FBS head coaches. One
  is a coordinator at another FBS school, whom Sec. 110 covers. His team's season is drawn from the real
  coordinator hires: 19% no bowl, 62% a bowl, 19% the playoff. The other is someone the ban does not
  cover: an FCS head coach, a position coach, an NFL assistant. The school knows both less well than a
  head coach: it sees an estimate, and the truth is the estimate plus noise. They cost the school's going
  salary and carry no buyout. Their average estimate, `out_mu`, is the one fitted setting (below).
- **Waiting against rivals.** A school's waiting rule sees what piece 3's does, plus how many rival
  openings are still searching ahead of it and behind it in the order. Rules are learned by turns. Each
  round, every type learns its best rule against the field, and the field moves halfway to it: its
  predicted gain from waiting becomes the average of the old rule's and the new one's. This repeats
  until the field's hiring stops moving (under 1 point in every share, under 0.3 days in the mean hire
  day). That took 6 to 11 rounds in the eight rule sets. Moving all the way each round leaves the poor
  schools flipping between two rules, a little earlier one round and a little later the next. Rival
  choices rest only on what is public, so they tell a school nothing new about a coach's talent.
- **Offers against rivals.** Each budget type tries every offer size piece 3 allows (1 to 3 times its
  going salary, up to the $13M ceiling) against the settled field. A larger offer reaches coaches who cost
  more, costs more, and now also moves the school ahead of rivals posting less. A type moves to a new
  size only if it beats its current one by more than the 95% margin, and the field then settles again
  (`offer_search`). See **Offers against rivals** below.
- **The reported school.** Each budget type has one more opening. With its type's offer it sits at a
  random spot among the openings of its type. Its result is what the tables report. It is scored three
  ways on the same seasons: with rivals; alone (the same outside candidates, no rivals, piece 3's offer);
  and alone with no outside candidates, which is piece 3's school.
- **The same as piece 3 when it should be.** With no rivals and no outside candidates, this piece gives
  piece 3's numbers exactly, season by season (rule test 12). No coach is hired twice, and each coach
  hired away leaves exactly one opening (rule test 13). A larger offer acts earlier (rule test 14).

## The one fitted setting

`calibrate.py` first picks offers against rivals under current rules, then runs the current-rules
market at seven values of `out_mu` with those offers and finds where the share of sitting FBS head
coaches among all hires crosses the real 28% (40 of 144). It crosses at 0.76; the model uses 0.8. The
real share has a 95% interval of 21% to 36%, which `out_mu` values of 1.02 and 0.46 would match. The
sweep runs both ends (0.5 and 1.0). Nothing else is fitted. Everything in the section after next is left
free.

## Offers against rivals

Each type's offer, piece 3's (picked alone) → picked against rivals, $M a year:

| Rules | Poor | Middle | Rich | Top | Settled? |
|---|---|---|---|---|---|
| Current rules | 2.9 → 3.5 | 5.2 | 12.5 → 13 | 13 | yes |
| Sec. 110 ban | 2.9 | 5.2 | 13 | 13 | yes |
| Calendar sections | 2.9 → 3.5 | 5.2 | 13 | 13 | no: middle cycles |
| Ban + calendar sections | 2.9 | 5.2 → 7.0 | 13 | 13 | yes |
| Ban + money rules, today's calendar | 2.9 → 3.5 | 5.2 | 8.3 → 13 | 13 | yes |
| Ban + money rules + buyout limit, today's calendar | 2.9 → 3.5 | 5.2 → 7.0 | 8.3 → 13 | 13 | no: middle still moving |
| Whole Act, Senate's first version | 2.9 | 5.2 → 7.0 | 10.4 → 13 | 13 | yes |
| Final Act from 2028 (House version: the same + leaving-buyout limit) | 2.9 → 2.3 | 5.2 → 7.0 | 8.3 → 13 | 13 | no: middle still moving |

**Rich schools bid up to the ceiling.** Against the final field, a rich school offering less than $13M
does worse by 0.10 to 0.12 SD under rules without the money rules, and by 0.04 to 0.05 under the
money rules. Once the other rich schools offer $13M, one offering less acts after all of them. Under the
money rules a rich school alone offered $8.3M to $10.4M: it moved money from its coach to its players
(piece 3). With rivals, middle schools outbid those offers ($8.7M or $10.5M, 2.5 or 3 times their
salary) and take coaches first. The rich schools answer, and the bidding stops at the $13M ceiling. The top school already offered
$13M.

**Poor and middle offers barely matter to them, and some never settle.** Against the final field every
offer size is worth within 0.015 SD of the best to a poor school. The sizes a middle school moves among
(1.25 to 2 times its going salary) are worth within 0.05 SD of each other. Most of these differences are
inside their 95% margins. Without the margin rule the offers go round in a cycle. When all of a type's
openings offer a lot, one does better offering less: it gives up little place in the order, since it was
tied with them, and saves money. When all offer little, one does better offering more and going first
among them. Even with the margin the middle school's offer cycles under the calendar sections (1.5 → 2 →
1.25 → 1.5 times its salary; the model uses 1.5, where the cycle comes back). In both runs of the final
Act ("House version" in the results files) it was still moving after six rounds (the model uses its last
move, 2 times). A model where schools of a type could post different offers would settle into a spread
of offers. At these stakes, and since poor and middle offers never pass a rich school's $13M, that would
likely change little.

**What re-picking changes.** Little in the market's fit or in findings 1-6 below (0.015 SD or less).
It matters for the money rules (finding 7). With piece 3's offers the rich school dropped to $8.3M under
the money rules and lost coaches to rivals: its coaching side fell 0.103 SD under the Act on today's
calendar. Now it pays $13M under every set of rules, so the money rules cost its coaching side almost
nothing (0.075, against 0.073 for the ban alone). Its overall gain is smaller, because it pays more for
its coach: +0.055 SD, against +0.083 with piece 3's offers.

## Does the market hire like real schools? (V1, V2)

Current rules, every opening of the field, against every real FBS hire of 2021-22 to 2025-26. The tier is
the hiring school's conference: A is the SEC, Big Ten and Notre Dame (model: rich and top openings),
B the ACC, Big 12 and Pac-12 (middle), C every other FBS school (poor).

| Measure | Tier A model / real | Tier B model / real | Tier C model / real | All model / real |
|---|---|---|---|---|
| Hired a sitting FBS head coach | 78% / 62% | 37% / 32% | 8% / 15% | 27% / 28% (fitted) |
| Hired an FBS coordinator | 11% / 27% | 31% / 34% | 46% / 41% | 37% / 37% |
| Hired by Dec 1 | 65% / 65% | 78% / 37% | 50% / 20% | 58% / 33% |
| Hired Dec 2-17 | 1% / 23% | 10% / 47% | 42% / 62% | 28% / 51% |
| Head-coach hires: old team still playing | 60% / 88% | 88% / 75% | 90% / 83% | 74% / 83% |
| Sec. 110 would bar the hire | 55% / 65% | 56% / 53% | 42% / 40% | 47% / 48% |

Piece 3, against the same real numbers: tier A hired by Dec 1 26%, barred 42%; tier C barred 78%. All of
piece 3's hires were sitting head coaches.

What rivals fix:

- **Rich schools hire early.** Rivals move the rich and top schools to Dec 1, as real schools in their
  tier do. With no rivals they waited for playoff coaches.
- **Sec. 110 reaches hires as it would have in real seasons.** The model now says the ban would have
  barred 47% of all hires (real: 48%), more at rich schools than at poor ones, as in the real data. Piece
  3 had the order reversed.
- **The pool is wide.** About a third of all hires are coordinators, as in the real data, without fitting.

What they do not fix:

- **Tier B and C schools hire on Dec 1 too often.** Real ones mostly hire Dec 2-17. In the model every
  opening exists on Dec 1; real openings come over several weeks, as schools fire coaches after the
  regular season and after title games. The model has no vacancy dates, and they were not collected.
- **Rich schools still hire too many sitting head coaches and too few coordinators**, and they hire too
  many coaches from schools outside the power conferences (79%, real 56%).
- **The model's barred hires all miss the Dec 2-4 signing period** (every model postseason game comes
  after it). In real seasons 42% of all hires would have missed their signing period, against 47% here.

## Findings

Numbers are for the reported school of each budget type, against the same seasons with no rivals, in
SD of coaching talent. 95% margins are 0.003 to 0.019 SD.

**1. Rivals make every school but the poor one hire sooner** (V2). On Dec 1: middle 48% → 89%, rich 31% →
71%, top 28% → 60%. The poor school already hired early (76% → 83%). The rich school's mean hire day
falls from 20 to 9; it hires a playoff coach in 33% of seasons, against 70% alone.

**2. So Sec. 110 would reach more hires at rich and top schools.** Under current rules the share of hires
whose old team is still playing rises from 43% to 58% (rich) and 41% to 54% (top). At the poor school it
falls, from 57% to 46%, because with rivals it hires mostly outside candidates.

**3. Rivals cost every school value, most of it talent.**

| | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Overall value, rivals minus alone | -0.229 | -0.364 | -0.319 | -0.098 |
| of which talent | -0.314 | -0.438 | -0.371 | -0.139 |
| Share of hires who are sitting head coaches, alone → rivals | 55% → 10% | 82% → 37% | 93% → 73% | 93% → 89% |

A school that waits loses coaches to openings ahead of it, and the coaches left are worse. The top school
loses least, because it acts first. The poor school's talent loss is partly paid back in money: outside
candidates owe no buyout.

**4. Rivals barely change what the ban costs on today's calendar.**

| Effect of Sec. 110, today's calendar | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | -0.061 | -0.066 | -0.073 | -0.081 |
| Alone | -0.077 | -0.072 | -0.069 | -0.074 |
| Alone, no outside candidates (piece 3's school) | -0.104 | -0.077 | -0.070 | -0.073 |

Outside candidates soften the ban for the poor school: it can hire someone the ban does not cover. With
rivals the cost evens out across schools, at 0.06 to 0.08 SD.

**5. Rivals take away most of what the calendar sections are worth.** The Jan 8 end and the portal after
the final, without the ban:

| Calendar sections vs current rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | +0.000 | +0.008 | +0.027 | +0.094 |
| Alone | +0.020 | +0.059 | +0.150 | +0.160 |

Alone, the rich school waits for playoff coaches, and a shorter playoff and a later portal let it start
them sooner. With rivals it hires before the playoff ends, so the calendar helps few of its hires. The top
school, first in line, still waits often enough to gain.

**6. So with rivals the calendar sections no longer pay for the ban, except at the top school** (V3).

| Ban + calendar sections vs current rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | -0.045 | -0.066 | -0.030 | +0.072 |
| Alone | -0.044 | +0.021 | +0.139 | +0.146 |

On the new calendar the ban costs the rich school 0.057 SD with rivals and 0.011 alone.

**7. The whole Act lowers the coaching side at every school but the top one** (V3). Change against
current rules, **coaching side / overall value**:

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Ban alone | -0.066 / -0.061 | -0.067 / -0.066 | -0.073 / -0.073 | -0.081 / -0.081 |
| Ban + money rules, today's calendar | -0.069 / -0.068 | -0.069 / -0.069 | -0.075 / +0.055 | -0.078 / +0.177 |
| Ban + money rules + buyout limit, today's calendar | -0.059 / -0.063 | -0.050 / -0.073 | -0.075 / +0.063 | -0.081 / +0.177 |
| Whole Act, Senate's first version | -0.045 / -0.043 | -0.039 / -0.063 | -0.029 / +0.093 | +0.073 / +0.324 |
| Final Act from 2028 (House version: the same + leaving-buyout limit) | -0.049 / -0.042 | -0.036 / -0.062 | -0.029 / +0.104 | +0.066 / +0.324 |
| For reference: calendar sections alone | +0.001 / +0.000 | +0.010 / +0.008 | +0.029 / +0.027 | +0.094 / +0.094 |
| For reference: ban + calendar sections, no money rules | -0.047 / -0.045 | -0.044 / -0.066 | -0.027 / -0.030 | +0.072 / +0.072 |

The same table with no rivals (on this piece's seasons, with outside candidates, piece 3's offers) gives
the rich school +0.103 / +0.234 and the middle school +0.028 / +0.021 under the Senate's first version, close to
piece 3. Keys: `vs_current["rivals"][rules][school]["coach"]` and `["net"]` in `results.json`.

On today's calendar, rivals barely change the ban's cost to the coaching side, and the money rules now
add almost nothing to it: every rich and top school offers $13M either way. Most of the gap from the
no-rivals results is in the calendar sections. Rivals barely shrink the retention fund's player money:
under the Senate version, overall value minus the coaching side is +0.12 SD for the rich school (+0.13
alone) and +0.25 for the top school (the same alone). The middle school's overall value falls more than
its coaching side under the Senate version (-0.063 against -0.039), because with rivals it offers $7.0M
instead of $5.2M.

All of this is at the $13M salary ceiling (below, The salary ceiling). At $15M the poor and middle
schools still lose coaching side under the whole Act, but the rich school's change is inside its margin.
From $20M up the rich school's offer under the money rules cycles, and its coaching side under the whole
Act falls by anywhere from about nothing to 0.06 SD, depending on where the cycle is.

**8. Outside candidates matter most to the poor school.** Alone, adding them is worth +0.19 SD to the poor
school and +0.02 to the rich and top schools. Piece 3's poor school, which could hire only sitting head
coaches, understated what a poor school can get.

**9. A coach a school can hire is about as good as his record and budget say, and the Act does not change
that** (`who.py`, 6,000 seasons). This is the project's first question (`../0_base/RESULTS.md`) asked of the
full model. Each sitting head coach hired is compared with the average talent of all coaches at his own record
and his old school's budget.

| Sitting head coaches hired | Current rules | Sec. 110 ban | Final Act from 2028, today's calendar |
|---|---|---|---|
| Talent minus what record and budget predict | +0.026 ± 0.006 | +0.023 ± 0.006 | +0.019 ± 0.006 |
| ... hired by a poor school | -0.019 ± 0.014 | -0.022 ± 0.014 | -0.012 ± 0.014 |
| ... hired by a rich school | +0.040 ± 0.010 | +0.039 ± 0.010 | +0.032 ± 0.011 |
| How far the record, taken at its word, overstates him | +0.44 | +0.47 | +0.51 |

So being available is not bad news here, and the ban does not push schools toward coaches their old schools
were glad to lose. This is at the default settings. How much of a record is luck decides the sign
(`../2_money/RESULTS.md`, finding 4).

## Robustness (V4)

`sweep.py` moves each made-up setting of this piece up and down, one at a time: 15 settings in all,
defaults included. At each one it reruns four rule sets (current rules, the ban, the calendar sections,
both), with and without rivals, on 3,000 training and 3,000 test seasons of its own. Offers stay at the
ones picked at the default settings. A finding holds at a setting if every contrast it names is above
zero by more than its 95% margin (`findings.py`). The sweep's findings 1-6 are findings 1-6 above.

| Finding | Holds | Too close to call |
|---|---|---|
| 1. Rivals make rich and top schools hire on Dec 1 more often | 15 of 15 | - |
| 2. Rivals make rich and top schools hire coaches whose old team is still playing more often | 15 of 15 | - |
| 3. Rivals lower every school's value | 15 of 15 | - |
| 4. With rivals, the ban lowers every school's value (today's calendar) | 14 of 15 | Coordinators' teams all done by Dec 1 |
| 5. With rivals, the calendar sections are worth less to rich and top schools than alone | 15 of 15 | - |
| 6. With rivals, the ban costs the rich school more on the calendar sections than alone | 14 of 15 | Less at stake Dec 2-4 (`esp_loss` 0.03) |

No finding reverses at any setting. Finding 4's exception shows where the ban's cost to poor and middle
schools comes from once they have rivals: coordinators whose teams are still playing. If every
coordinator's team were done by Dec 1, the ban would cost the poor and middle schools about 0.01 SD with
rivals (0.04 and 0.05 alone), and Sec. 110 would bar 20% of all hires. In the real seasons it would have
barred 48%, and 81% of the real coordinator hires came from teams with a bowl or playoff game left. So
that setting is far from the data.

Finding 6 is the noisiest: its contrast is about 0.05 SD, and its margin at 3,000 seasons is about
0.025. With half as much at stake on signing days, the gap shrinks to 0.017 ± 0.024.

The market's fit to the real hires holds across the other settings: tier A schools hire by Dec 1 59% to
72% of the time (real 65%), and Sec. 110 would bar 45% to 51% of all hires (real 48%). The share of
sitting head coaches moves with `out_mu`, from 22% to 35%, as the calibration says it should.
`out_noise` changes only how outside hires turn out, not whom schools pick: a school decides on its
estimate, which is right on average either way. One of the 60 runs (outside candidates more alike, ban
plus calendar sections) used all 12 learning rounds without settling under the 1-point limit; its
findings hold all the same.

## A change to the ban: let a waiting coach do limited work

The ban's cost is lost time, so the change that goes straight at it lets a barred coach do some work for his
new school while he waits. In `fix.py` he may recruit in the December signing period, talk to his new team's
players and hire staff. He still may not run the team, call players at other schools or coach games. In the
main version he gets all of the first two done and half of the third.

Coaching value against current rules, with rivals, SD:

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Sec. 110 ban as written | -0.066 | -0.067 | -0.073 | -0.081 |
| Signing period only | -0.039 | -0.031 | -0.053 | -0.076 |
| New team only (players and staff) | -0.045 | -0.050 | -0.056 | -0.071 |
| **Limited work (both)** | -0.020 | -0.024 | -0.031 | -0.036 |
| *Share of the ban's cost it saves* | 69% | 65% | 57% | 56% |
| Limited work at half strength | -0.038 | -0.036 | -0.059 | -0.076 |
| Limited work, all staff work done too | -0.005 | -0.007 | -0.011 | -0.014 |
| Limited work + calendar sections | -0.018 | -0.017 | +0.009 | +0.077 |
| Final Act from 2028 with limited work, today's calendar | -0.015 | -0.015 | -0.024 | -0.036 |

95% margins 0.003 to 0.014. Offers were picked again under each version, and every search settled. "Current
rules" and the ban repeat `run.py` exactly.

- **Limited work saves more than half of the ban's cost at every school.** What is left, 0.02 to 0.04 SD, is
  mostly staff work a coach cannot finish from his old job.
- **It takes both halves.** The signing period alone saves 41% and 54% at poor and middle schools, 27% at the
  rich school and 6% at the top. Under the ban a coach hired in the middle of the playoff does nothing for his
  new school, so he is not split between two teams. That is worth 0.03 SD to the top school. Any limited work
  brings the split back, and the model charges all of it however little he does. A small change barely covers
  that charge at the top.
- **It works only if he really can do the work.** At half strength it saves 43% and 46% at poor and middle
  schools, 19% at the rich school and 6% at the top.
- **Talent hardly moves:** by about 0.01 SD or less from the ban in every version on today's calendar.

The model puts no value on what the ban does for players on teams still playing. So this shows what the
change saves the new school, not whether the change is right.

## The salary ceiling

The $13M salary ceiling is our assumption about the coaching market, not part of either version of the
Act. It is today's top pay: Curt Cignetti's $13.025M a year, the highest in the USA Today database of
Dec 1, 2026. Rich schools bid up to it under every set of rules, so `ceiling.py` moves it to $15M, $20M
and none. At each ceiling, five rule sets pick their offers against rivals again: current rules, the
ban, the ban with the calendar sections, the ban with the money rules on today's calendar, and the whole
Act (Senate version). Each is then run with rivals on `run.py`'s seasons, so every difference across
ceilings is measured season by season. The $13M rows repeat `results.json` exactly. `out_mu` stays at
0.8.

Rich and top schools' offers, $M a year:

| Rules | $13M | $15M | $20M | No ceiling |
|---|---|---|---|---|
| Current rules | 13 / 13 | 15 / 15 | 20 / 20 | 24.9 / 36.6, no settling |
| Sec. 110 ban | 13 / 13 | 15 / 15 | 20 / 20 | 20.8 / 36.6, no settling |
| Ban + calendar sections | 13 / 13 | 15 / 15 | 20 / 20 | 24.9 / 36.6, no settling |
| Ban + money rules, today's calendar | 13 / 13 | 15 / 15 | 16.6 / 20, no settling | 16.6 / 18.3, no settling |
| Whole Act (Senate version) | 13 / 13 | 15 / 15 | 16.6 / 20, no settling | 12.5 / 30.5, no settling |

**At $15M and $20M, rich and top schools bid to the ceiling, as at $13M**, except under the money rules
at $20M. With the money rules on today's calendar at $15M, the middle school's offer was still moving
after six rounds; the rich school's had settled at $15M.

**With no ceiling, no set of rules settles.** The top school goes to the largest offer the model tries,
three times its going salary ($36.6M), under every set of rules without the money rules; a wider set of
sizes would likely let it go higher. The rich school's offer cycles, between $10.4M and $24.9M. Where an
offer did not settle, the model uses the last one the search picked, as with the middle school at $13M.

**The cycle.** It is the cycle that poor and middle offers showed at $13M, now between rich and middle
schools. When the rich schools offer a lot, one does better offering less: it stays ahead of the middle
schools and saves money. Once the rich schools offer little, the middle schools outbid them ($8.7M or
$10.5M, 2.5 or 3 times their going salary), and the rich schools bid back up. Under the money rules a
dollar not paid to the coach can go to players (piece 3), so offering less is worth more, and the cycle
starts at $20M. Without them it starts only with no ceiling. A ceiling of $13M or $15M stops the climb
at a point where no rich school gains by offering less.

**At the offers where each search stops, the money rules still barely touch the rich school's coaching
side.** What the money rules add to the ban, for the rich school, **coaching side ± 95% margin / overall
value**:

| Ceiling | Today's calendar (ban → ban + money rules) | With the calendar sections (→ whole Act) |
|---|---|---|
| $13M | -0.003 ± 0.011 / +0.128 | -0.002 ± 0.010 / +0.123 |
| $15M | -0.005 ± 0.011 / +0.107 | +0.006 ± 0.011 / +0.111 |
| $20M | -0.003 ± 0.011 / +0.137 | -0.016 ± 0.012 / +0.120 |
| No ceiling | -0.015 ± 0.010 / +0.141 | -0.022 ± 0.013 / +0.245 |

At these offers the cost is 0.022 SD or less at every ceiling; with piece 3's offers it was about 0.03
(0.103 under the Act on today's calendar, against 0.073 for the ban alone). The overall gain, the
retention fund's player money, stays at +0.11 to +0.25 SD.

**But from $20M up it depends on where the cycle is.** At $20M the ban's rule sets settle and only the
money rules' cycle, so `ceiling.py` also scores every offer set of the cycle, against the same rule set
without the money rules (`cycle` in `ceiling.json`). What the money rules add for the rich school, in
the order the cycle runs, **coaching side ± 95% margin / overall value**:

| Rich school's offer (middle school's) | Today's calendar | With the calendar sections |
|---|---|---|
| $20.0M ($3.5M) | -0.010 ± 0.011 / +0.098 | -0.012 ± 0.012 / +0.086 |
| $8.3M ($4.4M) | -0.033 ± 0.012 / +0.205 | -0.073 ± 0.014 / +0.175 |
| $10.4M ($8.7M) | -0.019 ± 0.011 / +0.193 | -0.060 ± 0.013 / +0.159 |
| $12.5M ($10.5M) | -0.011 ± 0.011 / +0.175 | -0.035 ± 0.012 / +0.156 |
| $16.6M ($4.4M), where the search stopped | -0.003 ± 0.011 / +0.137 | -0.016 ± 0.012 / +0.120 |

The lower the rich school's offer, the more the money rules cost its coaching side and the more they add
to its overall value. At $8.3M they cost it 0.033 SD on today's calendar and 0.073 with the calendar
sections, as much as the ban itself costs it (0.075), and they add the most overall. That is why, once
the middle schools offer little, the rich schools drop their offers. So at $20M the finding holds only
near the top of the cycle; near its bottom the money rules cost the rich school's coaching side as much
as with piece 3's offers, or more. The overall gain is positive at every point (+0.09 to +0.21 SD). The
model cannot say where in the cycle a real market would sit, or how it would mix them. With no ceiling
every rule set cycles, so each number there is one point of a cycle. In one of the ten cycle runs (with
the calendar sections, the rich school at $20M) the waiting rules used all 12 learning rounds without
settling under the 1-point limit.

**The other findings, by ceiling.** Change against current rules, with rivals, coaching side:

| Rules | Ceiling | Poor | Middle | Rich | Top |
|---|---|---|---|---|---|
| Ban alone | $13M | -0.066 | -0.067 | -0.073 | -0.081 |
| | $15M | -0.066 | -0.068 | -0.069 | -0.080 |
| | $20M | -0.059 | -0.050 | -0.075 | -0.076 |
| | none | -0.078 | -0.089 | -0.064 | -0.079 |
| Ban + calendar sections | $13M | -0.047 | -0.044 | -0.027 | +0.072 |
| | $15M | -0.046 | -0.040 | -0.015 | +0.080 |
| | $20M | -0.045 | -0.034 | +0.010 | +0.111 |
| | none | -0.049 | -0.043 | +0.008 | +0.140 |
| Whole Act (Senate version) | $13M | -0.045 | -0.039 | -0.029 | +0.073 |
| | $15M | -0.049 | -0.033 | -0.009 | +0.082 |
| | $20M | -0.055 | -0.053 | -0.006 | +0.113 |
| | none | -0.042 | -0.075 | -0.014 | +0.145 |

95% margins 0.007 to 0.015. Keys: `vs_current[ceiling][rules][school]["coach"]` in `ceiling.json`.

- **The ban costs every school 0.05 to 0.09 SD of coaching side at every ceiling** (finding 4). With no
  ceiling, the rich school's overall value falls only 0.008, because under the ban its offer sits lower
  in its cycle ($20.8M against $24.9M) and it saves money. That is a point in a cycle, not an effect of
  the ban.
- **The calendar sections are worth more to the top school as the ceiling rises**, and the rich school's
  loss under the ban with the calendar sections goes to about zero from $15M up (within its margin of
  0.015). Poor and middle schools still lose 0.03 to 0.05 SD at every ceiling. Alone, the calendar
  sections turned the ban into a gain of +0.14 SD for the rich school, so finding 6 holds in substance:
  with rivals they no longer pay for the ban, except at the top school.
- **So the whole Act lowers the coaching side at the poor and middle schools at every ceiling** (finding
  7). The rich school's falls 0.029 SD at $13M and less than its margin at $15M. From $20M up it
  depends on the cycle: at $20M it falls by 0.002 to 0.063 SD across the cycle's points. The top school's
  rises, more as the ceiling rises (+0.07 to +0.15). Overall value rises for rich and top schools at
  every ceiling: +0.09 to +0.23 SD (rich), +0.25 to +0.33 (top).
- **The market fits the real hires at every ceiling.** Under current rules, tier A schools hire by Dec 1
  65% to 68% of the time (real 65%), Sec. 110 would bar 47% of all hires (real 48%), and 26% to 27% of
  hires are sitting head coaches (real 28%). So `out_mu` needs no new fit.
- **A higher ceiling costs rich schools and buys them almost nothing.** Every rich opening posts the same
  offer, so bidding up among them does not change their order. Under current rules, against the same
  rules at $13M, the rich school's coaching side rises 0.012 SD at $20M and 0.010 with no ceiling, but
  its overall value falls 0.037 and 0.113, because it pays more for about the same coaches. The ceiling
  keeps rich schools from bidding against each other. Keys: `vs_13[ceiling][rules][school]`.

## What this piece leaves out

- **One offer per type.** Every opening of a budget type posts the same offer, and a type changes it only
  when another size is clearly better. Where poor and middle offers cycle, the real answer is a spread of
  offers within a type; the model picks one.
- **Every opening exists on Dec 1.** Real openings come over several weeks; this is the likely reason the
  model's tier B and C schools hire on Dec 1 too often.
- **The order is fixed.** Each day higher offers act first, and openings left behind act after the rest.
  Coaches take the first offer that meets their price; they do not hold out for a better job later in
  the season.
- **Outside candidates belong to one opening.** No two schools compete for the same coordinator.
- **The narrow reading of Sec. 110 only**: a hire is barred while his old team still has a game, not
  while the hiring school does.
- **Players.** Rival schools do not compete for the same transfer players; players come in only through
  each hire's timing, as in piece 3.

## How the numbers were made

10,000 training seasons and 10,000 test seasons, the same in every rule set, so every difference is
measured season by season. Rules are learned on the training seasons and scored on the test seasons.
Offers are picked first, on 3,000 training and 3,000 test seasons of their own, as piece 3 picked its
offers on 3,000 tuning seasons. `run.py` takes about an hour and a half with three workers (under 2 GB
each); `calibrate.py` 20 minutes; `sweep.py` about an hour (3,000 seasons per setting); `ceiling.py`
about 2 hours 45 minutes (offers picked again at each ceiling, then 10,000 seasons per rule set); `fix.py`
about an hour and a quarter, on `run.py`'s seasons; `prices.py` about 45 minutes; `who.py` about 20 minutes
with one worker (6,000 seasons).
