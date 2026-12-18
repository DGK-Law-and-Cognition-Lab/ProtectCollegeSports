# Piece 4: rivals

Part of the route in `../README.md` (start there). Builds on piece 3 (`../3_calendar/`) and the real-hire
check (`../real_hires/`). Files here: `rivals_model.py` (the model); `calibrate.py` → `calibration.json`
(the one fitted setting); `run.py` → `results.json`; `findings.py` and `sweep.py` → `sweep.json`;
`figures.py` → `figures/` (V1-V4).

## In one paragraph

Piece 3 has one school searching alone. Here every opening of a season searches at once, for the same
coaches, and each school's waiting rule answers what the others do. Each opening can also hire a
coordinator or someone else who is not a sitting head coach, and each school picks its offer against the
others. One setting is fitted: how good those outside candidates are, so that 28% of hires are sitting
FBS head coaches, as in 2021-22 to 2025-26. With rivals, the model's rich schools hire on Dec 1 as real
ones do (71% of the rich school's hires, against 65% of real SEC, Big Ten and Notre Dame hires; 31% with
no rivals). Across all hires, Sec. 110 would have barred 47% of the model's hires; it would have barred
48% of real hires. Rich schools offer the $13M salary ceiling under every set of rules: a larger offer
puts a school ahead of rivals offering less, so they bid up to the ceiling. Rivals cost every school value,
mostly talent: a school that waits loses its coach to another. They barely change the ban's cost on
today's calendar: 0.06 to 0.08 SD for every school. But they take away most of what the calendar sections
(Secs. 206 and 117) are worth. Schools now hire before the playoff ends, so a shorter playoff and a later
portal help few of their hires. With rivals, the calendar sections no longer pay for the ban at the rich
and middle schools, and the whole Act lowers the coaching side at every school but the top one. The
retention fund's player money is still there, so the Act's overall value for rich and top schools stays
positive.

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
| Whole Act (Senate version) | 2.9 | 5.2 → 7.0 | 10.4 → 13 | 13 | yes |
| Whole Act + buyout limit (House version from 2028) | 2.9 → 2.3 | 5.2 → 7.0 | 8.3 → 13 | 13 | no: middle still moving |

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
1.25 → 1.5 times its salary; the model uses 1.5, where the cycle comes back). In both House versions it
was still moving after six rounds (the model uses its last move, 2 times). A model where schools of a
type could post different offers would settle into a spread of offers. At these stakes, and since poor
and middle offers never pass a rich school's $13M, that would likely change little.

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
  after it). In real seasons 45% of all hires would have missed their signing period, against 47% here.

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
| Whole Act (Senate version) | -0.045 / -0.043 | -0.039 / -0.063 | -0.029 / +0.093 | +0.073 / +0.324 |
| Whole Act + buyout limit (House version from 2028) | -0.049 / -0.042 | -0.036 / -0.062 | -0.029 / +0.104 | +0.066 / +0.324 |
| For reference: calendar sections alone | +0.001 / +0.000 | +0.010 / +0.008 | +0.029 / +0.027 | +0.094 / +0.094 |
| For reference: ban + calendar sections, no money rules | -0.047 / -0.045 | -0.044 / -0.066 | -0.027 / -0.030 | +0.072 / +0.072 |

The same table with no rivals (on this piece's seasons, with outside candidates, piece 3's offers) gives
the rich school +0.103 / +0.234 and the middle school +0.028 / +0.021 under the Senate version, close to
piece 3. Keys: `vs_current["rivals"][rules][school]["coach"]` and `["net"]` in `results.json`.

On today's calendar, rivals barely change the ban's cost to the coaching side, and the money rules now
add almost nothing to it: every rich and top school offers $13M either way. Most of the gap from the
no-rivals results is in the calendar sections. Rivals barely shrink the retention fund's player money:
under the Senate version, overall value minus the coaching side is +0.12 SD for the rich school (+0.13
alone) and +0.25 for the top school (the same alone). The middle school's overall value falls more than
its coaching side under the Senate version (-0.063 against -0.039), because with rivals it offers $7.0M
instead of $5.2M.

**8. Outside candidates matter most to the poor school.** Alone, adding them is worth +0.19 SD to the poor
school and +0.02 to the rich and top schools. Piece 3's poor school, which could hire only sitting head
coaches, understated what a poor school can get.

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
each); `calibrate.py` 20 minutes; `sweep.py` about an hour (3,000 seasons per setting).
