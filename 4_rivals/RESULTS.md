# Piece 4: rivals

Part of the route in `../README.md` (start there). Builds on piece 3 (`../3_calendar/`) and the real-hire
check (`../real_hires/`). Files here: `rivals_model.py` (the model); `calibrate.py` → `calibration.json`
(the one fitted setting); `run.py` → `results.json`; `findings.py` and `sweep.py` → `sweep.json`;
`figures.py` → `figures/` (V1-V4).

## In one paragraph

Piece 3 has one school searching alone. Here every opening of a season searches at once, for the same
coaches, and each school's waiting rule answers what the others do. Each opening can also hire a
coordinator or someone else who is not a sitting head coach. One setting is fitted: how good those
outside candidates are, so that 28% of hires are sitting FBS head coaches, as in 2021-22 to 2025-26.
With rivals, the model's rich schools hire on Dec 1 as real ones do (71% of the rich school's hires,
against 65% of real SEC, Big Ten and Notre Dame hires; 31% with no rivals). Across all hires, Sec. 110
would have barred 48% of the model's hires, the same share as real hires. Rivals cost every school value,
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
  Each opening posts the offer its budget type picked in piece 3 under the same rules.
- **Openings left behind.** A sitting head coach hired away leaves his old school open. That school joins
  the search the next decision day, with the budget of the program he left. Real seasons had about 8 such
  openings a year; the model gets 7.8 without being told to, for 28.8 openings a season in all (real:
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
- **The reported school.** Each budget type has one more opening, placed at a random spot among the
  openings of its type. Its result is what the tables report. It is scored three ways on the same
  seasons: with rivals; alone (the same outside candidates, no rivals); and alone with no outside
  candidates, which is piece 3's school.
- **The same as piece 3 when it should be.** With no rivals and no outside candidates, this piece gives
  piece 3's numbers exactly, season by season (rule test 12). No coach is hired twice, and each coach
  hired away leaves exactly one opening (rule test 13).

## The one fitted setting

`calibrate.py` runs the current-rules market at seven values of `out_mu` and finds where the share of
sitting FBS head coaches among all hires crosses the real 28% (40 of 144). It crosses at 0.78; the model
uses 0.8. The real share has a 95% interval of 21% to 36%, which `out_mu` values of 1.04 and 0.48 would
match. The sweep runs both ends (0.5 and 1.0). Nothing else is fitted. Everything in the next section is
left free.

## Does the market hire like real schools? (V1, V2)

Current rules, every opening of the field, against every real FBS hire of 2021-22 to 2025-26. The tier is
the hiring school's conference: A is the SEC, Big Ten and Notre Dame (model: rich and top openings),
B the ACC, Big 12 and Pac-12 (middle), C every other FBS school (poor).

| Measure | Tier A model / real | Tier B model / real | Tier C model / real | All model / real |
|---|---|---|---|---|
| Hired a sitting FBS head coach | 78% / 62% | 37% / 32% | 9% / 15% | 27% / 28% (fitted) |
| Hired an FBS coordinator | 11% / 27% | 32% / 34% | 45% / 41% | 36% / 37% |
| Hired by Dec 1 | 66% / 65% | 78% / 37% | 50% / 20% | 58% / 33% |
| Hired Dec 2-17 | 1% / 23% | 11% / 47% | 41% / 62% | 28% / 51% |
| Head-coach hires: old team still playing | 61% / 88% | 88% / 75% | 89% / 83% | 74% / 83% |
| Sec. 110 would bar the hire | 56% / 65% | 56% / 53% | 43% / 40% | 48% / 48% |

Piece 3, against the same real numbers: tier A hired by Dec 1 26%, barred 42%; tier C barred 78%. All of
piece 3's hires were sitting head coaches.

What rivals fix:

- **Rich schools hire early.** Rivals move the rich and top schools to Dec 1, as real schools in their
  tier do. With no rivals they waited for playoff coaches.
- **Sec. 110 reaches hires as it would have in real seasons.** The model now says the ban would have
  barred 48% of all hires (real: 48%), more at rich schools than at poor ones, as in the real data. Piece
  3 had the order reversed.
- **The pool is wide.** About a third of all hires are coordinators, as in the real data, without fitting.

What they do not fix:

- **Tier B and C schools hire on Dec 1 too often.** Real ones mostly hire Dec 2-17. In the model every
  opening exists on Dec 1; real openings come over several weeks, as schools fire coaches after the
  regular season and after title games. The model has no vacancy dates, and they were not collected.
- **Rich schools still hire too many sitting head coaches and too few coordinators**, and they hire too
  many coaches from schools outside the power conferences (80%, real 56%).
- **The model's barred hires all miss the Dec 2-4 signing period** (every model postseason game comes
  after it). In real seasons 45% of all hires would have missed their signing period, against 48% here.

## Findings

Numbers are for the reported school of each budget type, against the same seasons with no rivals, in
SD of coaching talent. 95% margins are 0.002 to 0.019 SD.

**1. Rivals make every school but the poor one hire sooner** (V2). On Dec 1: middle 48% → 89%, rich 31% →
71%, top 28% → 60%. The poor school already hired early (76% → 81%). The rich school's mean hire day
falls from 20 to 9; it hires a playoff coach in 32% of seasons, against 70% alone.

**2. So Sec. 110 would reach more hires at rich and top schools.** Under current rules the share of hires
whose old team is still playing rises from 43% to 58% (rich) and 41% to 54% (top). At the poor school it
falls, from 57% to 47%, because with rivals it hires mostly outside candidates.

**3. Rivals cost every school value, most of it talent.**

| | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Overall value, rivals minus alone | -0.229 | -0.366 | -0.316 | -0.097 |
| of which talent | -0.317 | -0.440 | -0.371 | -0.137 |
| Share of hires who are sitting head coaches, alone → rivals | 55% → 11% | 82% → 37% | 93% → 73% | 93% → 89% |

A school that waits loses coaches to openings ahead of it, and the coaches left are worse. The top school
loses least, because it acts first. The poor school's talent loss is partly paid back in money: outside
candidates owe no buyout.

**4. Rivals barely change what the ban costs on today's calendar.**

| Effect of Sec. 110, today's calendar | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | -0.061 | -0.064 | -0.075 | -0.082 |
| Alone | -0.077 | -0.072 | -0.069 | -0.074 |
| Alone, no outside candidates (piece 3's school) | -0.104 | -0.077 | -0.070 | -0.073 |

Outside candidates soften the ban for the poor school: it can hire someone the ban does not cover. With
rivals the cost evens out across schools, at 0.06 to 0.08 SD.

**5. Rivals take away most of what the calendar sections are worth.** The Jan 8 end and the portal after
the final, without the ban:

| Calendar sections vs current rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | +0.001 | +0.010 | +0.025 | +0.092 |
| Alone | +0.020 | +0.059 | +0.150 | +0.160 |

Alone, the rich school waits for playoff coaches, and a shorter playoff and a later portal let it start
them sooner. With rivals it hires before the playoff ends, so the calendar helps few of its hires. The top
school, first in line, still waits often enough to gain.

**6. So with rivals the calendar sections no longer pay for the ban, except at the top school** (V3).

| Ban + calendar sections vs current rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | -0.048 | -0.051 | -0.036 | +0.073 |
| Alone | -0.044 | +0.021 | +0.139 | +0.146 |

On the new calendar the ban costs the rich school 0.061 SD with rivals and 0.011 alone.

**7. The whole Act lowers the coaching side at every school but the top one** (V3). Change against
current rules, **coaching side / overall value**:

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Ban alone | -0.062 / -0.061 | -0.066 / -0.064 | -0.074 / -0.075 | -0.082 / -0.082 |
| Ban + money rules, today's calendar | -0.064 / -0.061 | -0.077 / -0.073 | -0.103 / +0.083 | -0.082 / +0.173 |
| Ban + money rules + buyout limit, today's calendar | -0.065 / -0.063 | -0.075 / -0.071 | -0.110 / +0.081 | -0.080 / +0.178 |
| Whole Act (Senate version) | -0.049 / -0.048 | -0.055 / -0.054 | -0.048 / +0.108 | +0.072 / +0.324 |
| Whole Act + buyout limit (House version from 2028) | -0.049 / -0.049 | -0.057 / -0.054 | -0.069 / +0.120 | +0.066 / +0.325 |
| For reference: calendar sections alone | +0.002 / +0.001 | +0.012 / +0.010 | +0.028 / +0.025 | +0.093 / +0.092 |
| For reference: ban + calendar sections, no money rules | -0.048 / -0.048 | -0.051 / -0.051 | -0.033 / -0.036 | +0.073 / +0.073 |

The same table with no rivals (on this piece's seasons, with outside candidates) gives the rich school
+0.103 / +0.234 and the middle school +0.028 / +0.021 under the Senate version, close to piece 3. Keys:
`vs_current["rivals"][rules][school]["coach"]` and `["net"]` in `results.json`.

On today's calendar rivals change little: the ban plus the money rules gives the same overall value with
and without them. The difference is all in the calendar sections. Rivals do not shrink the retention
fund's player money: under the Senate version it is +0.16 SD for the rich school (+0.13 alone) and +0.25
for the top school (the same alone).

**8. Outside candidates matter most to the poor school.** Alone, adding them is worth +0.19 SD to the poor
school and +0.02 to the rich and top schools. Piece 3's poor school, which could hire only sitting head
coaches, understated what a poor school can get.

## Robustness (V4)

`sweep.py` moves each made-up setting of this piece up and down, one at a time: 15 settings in all,
defaults included. At each one it reruns four rule sets (current rules, the ban, the calendar sections,
both), with and without rivals, on 3,000 training and 3,000 test seasons of its own. A finding holds at a
setting if every contrast it names is above zero by more than its 95% margin (`findings.py`). The sweep's
findings 1-6 are findings 1-6 above.

| Finding | Holds | Too close to call |
|---|---|---|
| 1. Rivals make rich and top schools hire on Dec 1 more often | 15 of 15 | - |
| 2. Rivals make rich and top schools hire coaches whose old team is still playing more often | 15 of 15 | - |
| 3. Rivals lower every school's value | 15 of 15 | - |
| 4. With rivals, the ban lowers every school's value (today's calendar) | 14 of 15 | Coordinators' teams all done by Dec 1 |
| 5. With rivals, the calendar sections are worth less to rich and top schools than alone | 15 of 15 | - |
| 6. With rivals, the ban costs the rich school more on the calendar sections than alone | 14 of 15 | Coordinators' teams all done by Dec 1 |

No finding reverses at any setting. The one exception shows where the ban's cost to poor and middle
schools comes from once they have rivals: coordinators whose teams are still playing. If every
coordinator's team were done by Dec 1, the ban would cost the poor and middle schools about 0.01 SD with
rivals (0.04 and 0.05 alone), and Sec. 110 would bar 20% of all hires. In the real seasons it would have
barred 48%, and 81% of the real coordinator hires came from teams with a bowl or playoff game left. So
that setting is far from the data.

The market's fit to the real hires holds across the other settings: tier A schools hire by Dec 1 59% to
72% of the time (real 65%), and Sec. 110 would bar 45% to 52% of all hires (real 48%). The share of
sitting head coaches moves with `out_mu`, from 22% to 35%, as the calibration says it should.
`out_noise` changes only how outside hires turn out, not whom schools pick: a school decides on its
estimate, which is right on average either way. Two of the 60 runs (outside candidates more alike, both
rule sets with the calendar sections) used all 12 learning rounds without settling under the 1-point
limit; their findings hold all the same.

## What this piece leaves out

- **Offers are piece 3's.** Each opening posts the offer its type picked with no rivals. With rivals a
  higher offer also wins coaches from other openings, so rich schools may offer more than they do here.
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
`run.py` takes about 25 minutes with three workers (1.5 GB each); `calibrate.py` 15 minutes; `sweep.py`
about 50 minutes (3,000 seasons per setting).
