# Piece 4: rivals

Part of the route in `../README.md` (start there). Builds on piece 3 (`../3_calendar/`) and the real-hire
check (`../real_hires/`). Files here: `rivals_model.py` (the model); `calibrate.py` → `calibration.json`
(the one fitted setting); `run.py` → `results.json`; `findings.py` and `sweep.py` → `sweep.json`;
`ceiling.py` → `ceiling.json` (the salary ceiling); `who.py` → `who.json` (hires against their records);
`fix.py` → `fix.json` (a change to the ban; `fix.py split` adds a check on how it is priced); `prices.py` →
`prices.json` (other prices of lost time); `figures.py` → `figures/` (V1-V4).

## In one paragraph

Piece 3 has one school searching alone. Here every opening of a season searches at once, for the same
coaches, and each school's waiting rule answers what the others do. Each opening can also hire a
coordinator or someone else who is not a sitting head coach, and each school picks its offer against the
others. One setting is fitted: how good those outside candidates are, so that 28% of hires are sitting FBS
head coaches, as in 2021-22 to 2025-26. With rivals, the model's rich schools hire early, as real ones do: the
rich and top schools make 62% of their hires by Dec 1 (real SEC, Big Ten and Notre Dame: 65%), and the rich
school hires on Dec 1 in 75% of seasons, against 31% with no rivals. Sec. 110 would bar 39% of the model's
hires and would have barred 48% of real ones, so the model may understate how often it bites. Rich schools offer
the $13M salary ceiling under every set of rules: a larger offer puts a school ahead of rivals offering less,
so they bid up to the ceiling. Rivals cost every school value, mostly talent: a school that waits loses its
coach to another. **The ban still costs every school coaching value on today's calendar, 0.04 to 0.07 SD, and
all of it is lost time, not a worse coach.** Rivals take away most of what the calendar sections (Secs. 206 and
117) are worth. Schools now hire before the playoff ends, so a shorter playoff and a later portal help few of
their hires. The whole Act with the calendar sections lowers the coaching side at the poor and middle schools, leaves
the rich school's about where it was, and raises the top school's. The retention fund's player money is still there, so
overall value rises for rich and top schools. All of this is at the $13M ceiling, today's top pay. At $15M it
all holds. At $20M rich and top schools bid to that instead, and under the money rules the rich school's offer
keeps going round: they then cost its coaching side 0.01 to 0.07 SD, depending on where the round is.

## What this piece adds

- **The field.** On Dec 1 there are 21 openings: 1 top, 4 rich, 5 middle and 11 poor. These are the
  five-season averages of real openings by tier, less the ones a hire left behind (`../real_hires/`).
  Every opening of a budget type posts the same offer, picked against the rivals (below).
- **Openings left behind.** A sitting head coach hired away leaves his old school open. That school joins
  the search the next decision day, with the budget of the program he left. Real seasons had about 8 such
  openings a year; the model gets 7.9 without being told to, for 28.9 openings a season in all (real:
  28.8).
- **One coach, one job.** Each day, openings act in a fixed order: higher offers first, then openings
  left behind in the order they opened. A coach takes the first offer that meets his price. A school
  that waits can find its coach gone.
- **Outside candidates.** Each opening also has two candidates who are not sitting FBS head coaches. One
  is a coordinator. Three times in four he works at another FBS school, so Sec. 110 covers him; otherwise he is
  the school's own coordinator, whom the ban does not reach (39 of the 53 real coordinator hires came from
  another school). The covered one's season is drawn from those 39: 8 no bowl, 23 a bowl, 8 the
  playoff. If his team is still in the playoff when he is hired, his new school pays the same
  split-attention cost as for a head coach. The other candidate is someone the ban does not cover: an FCS
  head coach, a position coach, an NFL assistant. The school knows both less well than a
  head coach: it sees an estimate, and the truth is the estimate plus noise. They cost the school's going
  salary and carry no buyout. Their average estimate, `out_mu`, is the one fitted setting (below).
- **Waiting against rivals.** A school's waiting rule sees what piece 3's does, plus how many rival
  openings are still searching ahead of it and behind it in the order. Rules are learned by turns. Each
  round, every type learns its best rule against the field, and the field moves halfway to it: its
  predicted gain from waiting becomes the average of the old rule's and the new one's. This repeats
  until the field's hiring stops moving (under 1 point in every share, under 0.3 days in the mean hire
  day). That took 7 to 9 rounds in the eight rule sets. Moving all the way each round leaves the poor
  schools flipping between two rules, a little earlier one round and a little later the next. Rival
  choices rest only on what is public, so they tell a school nothing new about a coach's talent. A school
  sees what the schools ahead of it have done that day, and nothing about those behind it.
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
coaches among all hires crosses the real 28% (40 of 144). It crosses at 0.79; the model uses 0.8. The
real share has a 95% interval of 21% to 36%, which `out_mu` values of 1.05 and 0.50 would match. The
sweep runs both ends (0.5 and 1.0). Nothing else is fitted. Everything in the section after next is left
free.

## Offers against rivals

Each type's offer, piece 3's (picked alone) → picked against rivals, $M a year:

| Rules | Poor | Middle | Rich | Top | Settled? |
|---|---|---|---|---|---|
| Current rules | 2.9 | 5.2 → 7.0 | 12.5 → 13 | 13 | yes |
| Sec. 110 ban | 2.9 | 5.2 | 13 | 13 | yes |
| Calendar sections | 2.9 | 5.2 | 13 | 13 | yes |
| Ban + calendar sections | 2.9 | 5.2 | 13 | 13 | yes |
| Ban + money rules, today's calendar | 2.9 → 2.3 | 5.2 | 8.3 → 13 | 13 | yes |
| Ban + money rules + buyout limit, today's calendar | 2.9 → 2.3 | 5.2 | 8.3 → 13 | 13 | no: poor still moving |
| Whole Act, Senate's first version | 2.9 | 5.2 → 7.0 | 10.4 → 13 | 13 | yes |
| Final Act from 2028 (House version: the same + leaving-buyout limit) | 2.9 → 3.5 | 5.2 → 7.0 | 8.3 → 13 | 13 | no: middle still moving |

**Rich schools bid up to the ceiling.** Against the final field, a rich school offering less than $13M
does worse by 0.09 to 0.14 SD under rules without the money rules, and by 0.04 to 0.09 under the
money rules. Once the other rich schools offer $13M, one offering less acts after all of them. Under the
money rules a rich school alone offered $8.3M to $10.4M: it moved money from its coach to its players
(piece 3). With rivals, middle schools outbid those offers ($8.7M or $10.5M, 2.5 or 3 times their
salary) and take coaches first. The rich schools answer, and the bidding stops at the $13M ceiling. The top school already offered
$13M.

**Poor and middle offers barely matter to them, and some never settle.** Against the final field every
offer size is worth within 0.03 SD of the best to a poor school. The sizes a middle school moves among
(1.5 to 2 times its going salary) are worth within 0.03 SD of each other. Most of these differences are
inside their 95% margins, so which size the search stops at is partly chance. When all of a type's
openings offer a lot, one does better offering less: it gives up little place in the order, since it was
tied with them, and saves money. When all offer little, one does better offering more and going first
among them. In both runs of the final Act ("House version" in the results files) one offer was still moving
after six rounds: the poor school's on today's calendar, the middle school's with the calendar sections.
The model uses the last move. A model where schools of a type could post different offers would settle into
a spread of offers. At these stakes, and since poor and middle offers never pass a rich school's $13M, that
would likely change little.

**These near-ties do affect one comparison.** The middle school offers $7.0M under current rules and $5.2M
under the ban, so under the ban it also saves money. That is why its overall value falls less than its
coaching side below (0.038 against 0.063). Read the coaching side for what the ban costs it.

**What re-picking changes.** It matters most for the money rules (finding 7). A rich school alone drops to
$8.3M under the money rules, and its coaching side then falls by 0.098 SD under the Act on today's calendar.
Against rivals it pays $13M under every set of rules, so the money rules cost its coaching side almost
nothing (0.049, against 0.054 for the ban alone).

## Does the market hire like real schools? (V1, V2)

Current rules, every opening of the field, against every real FBS hire of 2021-22 to 2025-26. The tier is
the hiring school's conference: A is the SEC, Big Ten and Notre Dame (model: rich and top openings),
B the ACC, Big 12 and Pac-12 (middle), C every other FBS school (poor).

| Measure | Tier A model / real | Tier B model / real | Tier C model / real | All model / real |
|---|---|---|---|---|
| Hired a sitting FBS head coach | 79% / 62% | 35% / 32% | 10% / 15% | 27% / 28% (fitted) |
| Hired another FBS school's coordinator | 8% / 12% | 24% / 29% | 33% / 31% | 26% / 27% |
| Hired by Dec 1 | 62% / 65% | 73% / 37% | 47% / 20% | 55% / 33% |
| Hired Dec 2-17 | 2% / 23% | 15% / 47% | 43% / 62% | 30% / 51% |
| Head-coach hires: old team still playing | 58% / 88% | 88% / 75% | 90% / 83% | 73% / 83% |
| Sec. 110 would bar the hire | 51% / 65% | 47% / 53% | 33% / 40% | 39% / 48% |

Piece 3, against the same real numbers: tier A hired by Dec 1 26%, barred 42%; tier C barred 78%. All of
piece 3's hires were sitting head coaches.

What rivals fix:

- **Rich schools hire early.** Rivals move the rich and top schools to Dec 1, as real schools in their
  tier do. With no rivals they waited for playoff coaches.
- **Sec. 110 reaches more hires at rich schools than at poor ones**, as in the real data. Piece 3 had the
  order reversed.
- **The pool is wide.** About a quarter of all hires are coordinators from other FBS schools, as in the real
  data. How many coordinators are candidates is set from the data; how many are hired is not.

What they do not fix:

- **The ban reaches too few hires.** It would bar 39% of the model's hires and would have barred 48% of real
  ones. The model is low in every tier. Two reasons show in the data. Real schools' head-coach hires more often
  had a game left (83%, against 73%). And 4 of the 69 barred real hires were interim head coaches or head
  coaches who had left their jobs that season, whom the model leaves out. So if anything the model understates how
  often the ban would bite.
- **Tier B and C schools hire on Dec 1 too often.** Real ones mostly hire Dec 2-17. In the model every
  opening exists on Dec 1; real openings come over several weeks, as schools fire coaches after the
  regular season and after title games. Piece 5 (`../5_firing/`) lets openings come at different dates.
- **Rich schools still hire too many sitting head coaches** (79%, real 62%), and they hire too many coaches from
  schools outside the power conferences (78%, real 56%).
- **Nearly all the model's barred hires miss signing days** (38% of all hires, against 33% in real seasons),
  because every model postseason game comes after the Dec 2-4 signing period and most of its hires come before.

## Findings

Numbers are for the reported school of each budget type, against the same seasons with no rivals, in
SD of coaching talent. 95% margins are 0.003 to 0.019 SD.

**1. Rivals make every school hire sooner** (V2). On Dec 1: poor 78% → 83%, middle 48% → 89%, rich 31% → 75%,
top 28% → 61%. The rich school's mean hire day falls from 20 to 8; it hires a playoff coach in 29% of
seasons, against 70% alone.

**2. So Sec. 110 would reach more hires at rich and top schools.** Under current rules the share of hires
whose old team is still playing rises from 43% to 59% (rich) and 40% to 54% (top). At the poor school it
falls, from 51% to 36%, because with rivals it hires mostly outside candidates.

**3. Rivals cost every school value, most of it talent.**

| | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Overall value, rivals minus alone | -0.222 | -0.388 | -0.341 | -0.100 |
| of which talent | -0.308 | -0.436 | -0.405 | -0.141 |
| Share of hires who are sitting head coaches, alone → rivals | 55% → 12% | 82% → 35% | 93% → 74% | 93% → 88% |

A school that waits loses coaches to openings ahead of it, and the coaches left are worse. The top school
loses least, because it acts first. The poor school's talent loss is partly paid back in money: outside
candidates owe no buyout.

**4. The ban costs every school coaching value on today's calendar, with rivals or without.** Coaching side:

| Effect of Sec. 110, today's calendar | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | -0.043 ± 0.006 | -0.063 ± 0.010 | -0.054 ± 0.013 | -0.069 ± 0.010 |
| ... of which lost time | -0.038 | -0.063 | -0.073 | -0.075 |
| ... of which how good the coach is | -0.005 ± 0.006 | +0.000 ± 0.009 | +0.020 ± 0.013 | +0.006 ± 0.010 |
| Alone | -0.079 | -0.070 | -0.067 | -0.069 |
| Alone, no outside candidates (piece 3's school) | -0.104 | -0.077 | -0.069 | -0.073 |

All of the cost is time: missed signing days and days without a working coach. How good the coach is does not
fall by more than about 0.01 SD at any school, and at the rich school it rises a little. Outside candidates
soften the ban for the poor school, which can hire someone the ban does not cover, and rivals soften it further,
because a poor school then hires mostly such people. For the rich and top schools rivals make no clear
difference.

**5. Rivals take away most of what the calendar sections are worth.** The Jan 8 end and the portal after
the final, without the ban:

| Calendar sections vs current rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | +0.001 | +0.020 | +0.047 | +0.097 |
| Alone | +0.020 | +0.061 | +0.151 | +0.160 |

Alone, the rich school waits for playoff coaches, and a shorter playoff and a later portal let it start
them sooner. With rivals it hires before the playoff ends, so the calendar helps few of its hires. The top
school, first in line, still waits often enough to gain.

**6. So with rivals the calendar sections pay for the ban only at the top school** (V3). Coaching side:

| Ban + calendar sections vs current rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| With rivals | -0.036 ± 0.006 | -0.052 ± 0.010 | -0.007 ± 0.015 | +0.081 ± 0.014 |
| Alone | -0.047 | +0.027 | +0.145 | +0.147 |

The rich school about breaks even. On the new calendar the ban costs it 0.055 SD with rivals and 0.010 alone.

**7. The whole Act lowers the coaching side at poor and middle schools, and raises it at the top one** (V3).
Change against current rules, **coaching side / overall value**:

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Ban alone | -0.043 / -0.038 | -0.063 / -0.038 | -0.054 / -0.054 | -0.069 / -0.069 |
| Ban + money rules, today's calendar | -0.050 / -0.041 | -0.057 / -0.034 | -0.049 / +0.082 | -0.068 / +0.187 |
| Ban + money rules + buyout limit, today's calendar | -0.047 / -0.038 | -0.054 / -0.032 | -0.046 / +0.092 | -0.074 / +0.184 |
| Whole Act, Senate's first version | -0.030 / -0.028 | -0.036 / -0.037 | -0.002 / +0.120 | +0.080 / +0.332 |
| Final Act from 2028 (House version: the same + leaving-buyout limit) | -0.026 / -0.029 | -0.032 / -0.035 | +0.003 / +0.135 | +0.077 / +0.335 |
| For reference: calendar sections alone | +0.000 / +0.001 | +0.001 / +0.020 | +0.048 / +0.047 | +0.097 / +0.097 |
| For reference: ban + calendar sections, no money rules | -0.036 / -0.031 | -0.052 / -0.029 | -0.007 / -0.009 | +0.081 / +0.081 |

95% margins on the coaching side are 0.006 to 0.015, so the rich school's change under the whole Act cannot be
told from zero. With no rivals (this piece's seasons, outside candidates, piece 3's offers) the rich school gets
+0.103 / +0.233 and the middle school +0.027 / +0.022 under the Senate's first version, close to piece 3. Keys:
`vs_current["rivals"][rules][school]["coach"]` and `["net"]` in `results.json`.

On today's calendar the money rules add almost nothing to the ban's cost: every rich and top school offers
$13M either way. Most of the gap from the no-rivals results is in the calendar sections. Rivals barely shrink the
retention fund's player money: under the Senate version, overall value minus the coaching side is +0.12 SD for the
rich school (+0.13 alone) and +0.25 for the top school (the same alone).

All of this is at the $13M salary ceiling (below, The salary ceiling). At $15M nothing changes: poor and middle
schools lose coaching side under the whole Act, the rich school's change is inside its margin, and the top
school gains. At $20M the rich school's offer under the money rules keeps going round, and its coaching side under
the whole Act ends up anywhere from 0.05 SD lower to 0.01 higher, depending on where the round is.

**8. Outside candidates matter most to the poor school.** Alone, adding them is worth +0.19 SD to the poor
school and +0.02 to the rich and top schools. Piece 3's poor school, which could hire only sitting head
coaches, understated what a poor school can get.

**9. A coach a school can hire is about as good as his record and budget say, and the Act does not change
that** (`who.py`, 10,000 seasons). This is the project's first question (`../0_base/RESULTS.md`) asked of the
full model. Each sitting head coach hired is compared with the average talent of all coaches at his own record
and his old school's budget.

| Sitting head coaches hired | Current rules | Sec. 110 ban | Final Act from 2028, today's calendar |
|---|---|---|---|
| Talent minus what record and budget predict | +0.022 ± 0.005 | +0.024 ± 0.005 | +0.017 ± 0.005 |
| ... hired by a poor school | -0.011 ± 0.010 | -0.009 ± 0.011 | -0.027 ± 0.011 |
| ... hired by a middle school | +0.013 ± 0.010 | +0.025 ± 0.010 | +0.027 ± 0.009 |
| ... hired by a rich school | +0.040 ± 0.008 | +0.036 ± 0.008 | +0.029 ± 0.008 |
| ... hired by the top school | +0.048 ± 0.014 | +0.043 ± 0.014 | +0.036 ± 0.014 |
| How far the record, taken at its word, overstates him | +0.45 | +0.48 | +0.49 |

The last row is an average. A record taken at its word overstates the coach a rich school hires by 0.72 SD and the
top school's by 1.01, and overstates a playoff coach by 1.16. The poor school's hires are about as good as
their records.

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
| 6. With rivals, the ban costs the rich school more on the calendar sections than alone | 15 of 15 | - |

No finding reverses at any setting. At the 14 settings where finding 4 holds, the ban costs a school 0.02 to 0.08 SD of
overall value. The exception shows where the ban's cost to poor and middle schools comes from once they
have rivals: coordinators whose teams are still playing. If every coordinator's team were done by Dec 1, the ban
would cost the poor and middle schools less than 0.01 SD with rivals (0.05 and 0.06 alone), and Sec. 110 would
bar 20% of all hires. In the real seasons it would have barred 48%, and 81% of the real coordinator hires came
from teams with a bowl or playoff game left. So that setting is far from the data.

Finding 6 is the noisiest: its contrast is about 0.05 SD at the defaults, its margin at 3,000 seasons is about
0.025, and at the closest setting (outside candidates less alike) it is 0.024 ± 0.023.

The market's fit to the real hires moves little across the other settings: tier A schools hire by Dec 1 58% to
70% of the time (real 65%), and Sec. 110 would bar 36% to 44% of all hires, always fewer than the real 48%. The
share of sitting head coaches moves with `out_mu`, from 22% to 36%, as the calibration says it should.
`out_noise` changes only how outside hires turn out, not whom schools pick: a school decides on its
estimate, which is right on average either way. One of the 60 runs (more rivals on Dec 1, ban plus calendar
sections) used all 12 learning rounds without settling under the 1-point limit; its findings hold all the same.

## A change to the ban: let a waiting coach do limited work

The ban's cost is lost time, so the change that goes straight at it lets a barred coach do some work for his
new school while he waits. In `fix.py` he may recruit in the December signing period, talk to his new team's
players and hire staff. He still may not run the team, call players at other schools or coach games. In the
main version he gets all of the first two done and half of the third.

Coaching value against current rules, with rivals, SD:

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Sec. 110 ban as written | -0.043 | -0.063 | -0.054 | -0.069 |
| Signing period only | -0.032 | -0.051 | -0.035 | -0.066 |
| New team only (players and staff) | -0.039 | -0.055 | -0.045 | -0.064 |
| **Limited work (both)** | -0.014 | -0.018 | -0.022 | -0.036 |
| *Saved, against the ban as written* | +0.029 ± 0.006 | +0.045 ± 0.009 | +0.031 ± 0.012 | +0.033 ± 0.009 |
| *Share of the ban's cost saved* | 68% | 71% | 59% | 48% |
| Limited work at half strength | -0.036 | -0.055 | -0.043 | -0.068 |
| Limited work, all staff work done too | -0.007 | -0.008 | +0.002 | -0.013 |
| Limited work + calendar sections | -0.014 | -0.020 | +0.024 | +0.079 |
| Final Act from 2028 with limited work, today's calendar | -0.015 | -0.022 | -0.020 | -0.032 |

95% margins 0.004 to 0.014. Offers were picked again under each version, and every search settled. "Current
rules" and the ban repeat `run.py` exactly.

- **Limited work saves about half to 70% of the ban's cost.** It is clearly more than half at poor and middle
  schools (beyond half by 0.008 ± 0.004 and 0.013 ± 0.006). At rich and top schools it is about half, give or
  take (0.005 ± 0.009 and -0.001 ± 0.006). What is left, 0.01 to 0.04 SD, is mostly staff work a coach cannot
  finish from his old job.
- **It takes both halves.** The signing period alone saves 26%, 19%, 35% and 3% (poor to top), work with the new
  team alone 9%, 13%, 16% and 6%. Under the ban a coach hired in the middle of the playoff does nothing for his
  new school, so he is not split between two teams. Any limited work brings the split back, and the model charges
  all of it however little he does. A small change barely covers that charge.
- **It works only if he really can do the work.** At half strength it saves 17%, 12%, 20% and 1%.
- **How the split is priced matters some.** Charged only for the share of the new school's work he does
  (`fix.py split`), limited work saves 57% to 76%, the signing period alone 26% to 40%, work with the new team
  alone 16% to 30%, and half strength 24% to 30%. Both halves together still save much more than either alone.
- **Talent hardly moves:** by about 0.015 SD or less from the ban in every version on today's calendar.

The model puts no value on what the ban does for players on teams still playing. So this shows what the
change saves the new school, not whether the change is right.

## Other prices of lost time

Two settings price the time the ban takes: 0.02 SD for a week without a working coach and 0.06 SD for missing the
whole December signing period. No study measures either one, and the indirect evidence is loose
(`../real_hires/RESULTS.md`, What lost time is worth). So `prices.py` runs the ban, and the ban with limited
work, at prices from zero to the top of what that evidence allows. Coaching value against current rules, with
rivals, SD, **ban as written / ban with limited work**:

| A week | Signing period | Poor | Middle | Rich | Top |
|---|---|---|---|---|---|
| 0 | 0 | -0.003 / -0.004 | -0.002 / -0.004 | +0.000 / -0.001 | -0.008 / -0.018 |
| 0 | 0.02 | -0.014 / -0.001 | -0.012 / +0.004 | +0.003 / +0.004 | -0.011 / -0.010 |
| 0 | 0.06 | -0.031 / -0.002 | -0.025 / -0.003 | -0.014 / -0.003 | -0.030 / -0.024 |
| 0 | 0.1 | -0.035 / -0.001 | -0.048 / -0.003 | -0.023 / -0.004 | -0.047 / -0.016 |
| 0.02 | 0 | -0.038 / -0.023 | -0.044 / -0.020 | -0.033 / -0.025 | -0.042 / -0.038 |
| 0.02 | 0.02 | -0.034 / -0.016 | -0.056 / -0.020 | -0.033 / -0.017 | -0.048 / -0.030 |
| 0.02 | 0.06 | -0.046 / -0.019 | -0.061 / -0.020 | -0.039 / -0.011 | -0.062 / -0.030 |
| 0.02 | 0.1 | -0.062 / -0.021 | -0.085 / -0.022 | -0.063 / -0.033 | -0.083 / -0.030 |
| 0.05 | 0 | -0.067 / -0.035 | -0.087 / -0.050 | -0.069 / -0.046 | -0.093 / -0.061 |
| 0.05 | 0.02 | -0.070 / -0.038 | -0.092 / -0.050 | -0.071 / -0.053 | -0.102 / -0.060 |
| 0.05 | 0.06 | -0.085 / -0.034 | -0.117 / -0.061 | -0.093 / -0.052 | -0.125 / -0.056 |
| 0.05 | 0.1 | -0.097 / -0.037 | -0.122 / -0.052 | -0.108 / -0.048 | -0.142 / -0.063 |

95% margins are 0.01 to 0.03 (3,000 seasons), wider than `run.py`'s, so the default row differs a little from
finding 4. Offers stay at the ones picked at the default prices. Picked again at the lowest and highest prices,
they move the ban's cost by less than 0.01 SD. At zero prices the waiting rules of the ban and of limited work
did not settle.

- **If lost time costs anything much, the ban costs every school.** With a week at 0.02 SD or more, the ban's cost
  is above its margin at all four schools whatever the signing period is worth: 0.03 to 0.14 SD.
- **The week matters more than the signing period.** With a week worth nothing, the rich school's cost is never
  clear of zero, even with the signing period at 0.10.
- **If lost time cost nothing, neither would the ban** (0.01 SD or less). All it does to a school runs through time.
- **Limited work helps wherever the ban clearly hurts.** With a week at 0.02 or more it saves 9% to 75% of the
  cost, usually about half, and least when the signing period is worth nothing. At the rich school the saving is clear of its margin at 5 of
  the 12 price pairs, at the others at 8 to 11.
- **How good the coach is holds at the default prices, less so at the highest.** The ban changes it by 0.03 SD or
  less there. At the top prices it falls by up to 0.04 SD at the poor school, which gives up on coaches it would
  have to wait for, and rises by up to 0.05 at the rich school.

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
| Current rules | 13 / 13 | 15 / 15 | 20 / 20 | 20.8 / 36.6 |
| Sec. 110 ban | 13 / 13 | 15 / 15 | 20 / 20 | 12.5 / 36.6, cycle |
| Ban + calendar sections | 13 / 13 | 15 / 15 | 20 / 20 | 24.9 / 36.6, cycle |
| Ban + money rules, today's calendar | 13 / 13 | 15 / 15 | 20 / 20, no settling | 24.9 / 24.4, cycle |
| Whole Act (Senate version) | 13 / 13 | 15 / 15 | 10.4 / 20, cycle | 20.8 / 24.4, cycle |

**At $15M every search settles, with rich and top schools at the ceiling, as at $13M.** At $20M that still holds
without the money rules. With them the rich school's offer never settles.

**With no ceiling, only current rules settle.** There the top school goes to the largest offer the model tries,
three times its going salary ($36.6M); a wider set of sizes would likely let it go higher. Under every other set
of rules the offers go round in a cycle. Where a search did not settle, the model uses the last offers it picked.

**Why offers go round.** When the rich schools offer a lot, one does better offering less: it stays ahead of the middle
schools and saves money. Once the rich schools offer little, the middle schools outbid them ($8.7M or
$10.5M, 2.5 or 3 times their going salary), and the rich schools bid back up. Under the money rules a
dollar not paid to the coach can go to players (piece 3), so offering less is worth more, and the round
starts at $20M. A ceiling of $13M or $15M stops the climb at a point where no rich school gains by offering less.

**At $13M and $15M the money rules do not touch the rich school's coaching side.** What the money rules add to the
ban, for the rich school, **coaching side ± 95% margin / overall value**, at the offers where each search stopped:

| Ceiling | Today's calendar (ban → ban + money rules) | With the calendar sections (→ whole Act) |
|---|---|---|
| $13M | +0.004 ± 0.010 / +0.136 | +0.004 ± 0.011 / +0.129 |
| $15M | +0.006 ± 0.011 / +0.120 | +0.005 ± 0.011 / +0.111 |
| $20M, one point of a round | -0.022 ± 0.011 / +0.088 | -0.056 ± 0.013 / +0.163 |
| No ceiling, one point of a cycle | +0.050 ± 0.015 / +0.050 | +0.005 ± 0.011 / +0.170 |

The overall gain, the retention fund's player money, is positive at every ceiling.

**At $20M they do, and how much depends on where the round is.** `ceiling.py` scores each offer set there against the
same rule set without the money rules (`cycle` in `ceiling.json`). With the calendar sections the search repeats
itself exactly, a true cycle of five offer sets. On today's calendar the rich school's offer went round the same five
sizes twice in 12 rounds, but the poor and middle offers never repeated exactly, so the range is what to read, not
a cycle. What the money rules add for the rich school, **coaching side ± 95% margin / overall value**:

| Rich school's offer | Today's calendar, first time round | Today's calendar, second time | With the calendar sections |
|---|---|---|---|
| $20.0M | -0.022 ± 0.011 / +0.087 | -0.023 ± 0.011 / +0.087 | -0.016 ± 0.012 / +0.081 |
| $8.3M | -0.045 ± 0.012 / +0.191 | -0.047 ± 0.012 / +0.189 | -0.073 ± 0.014 / +0.174 |
| $10.4M | -0.024 ± 0.011 / +0.187 | -0.026 ± 0.011 / +0.186 | -0.056 ± 0.013 / +0.163 |
| $12.5M | -0.012 ± 0.010 / +0.175 | -0.015 ± 0.010 / +0.172 | -0.035 ± 0.012 / +0.156 |
| $16.6M | -0.017 ± 0.010 / +0.123 | -0.014 ± 0.010 / +0.126 | -0.015 ± 0.012 / +0.121 |

At its lowest offer, $8.3M, the money rules cost the rich school's coaching side 0.05 to 0.07 SD, as much as the ban
itself (0.054), and they add the most to its overall value. That is why, once the middle schools offer little, the
rich schools drop their offers. The model cannot say where in the round a real market would sit, or how it would
mix them.

**The other findings, by ceiling.** Change against current rules, with rivals, coaching side:

| Rules | Ceiling | Poor | Middle | Rich | Top |
|---|---|---|---|---|---|
| Ban alone | $13M | -0.043 | -0.063 | -0.054 | -0.069 |
| | $15M | -0.040 | -0.052 | -0.060 | -0.071 |
| | $20M | -0.039 | -0.055 | -0.054 | -0.071 |
| | none | -0.037 | -0.048 | -0.078 | -0.079 |
| Ban + calendar sections | $13M | -0.036 | -0.052 | -0.007 | +0.081 |
| | $15M | -0.028 | -0.028 | +0.003 | +0.083 |
| | $20M | -0.023 | -0.026 | +0.024 | +0.113 |
| | none | -0.022 | -0.014 | +0.004 | +0.137 |
| Whole Act (Senate version) | $13M | -0.030 | -0.036 | -0.002 | +0.080 |
| | $15M | -0.026 | -0.023 | +0.008 | +0.087 |
| | $20M | -0.032 | -0.042 | -0.032 | +0.113 |
| | none | -0.018 | -0.034 | +0.009 | +0.133 |

95% margins 0.006 to 0.015. Keys: `vs_current[ceiling][rules][school]["coach"]` in `ceiling.json`.

- **The ban costs every school 0.04 to 0.08 SD of coaching side at every ceiling** (finding 4).
- **The calendar sections are worth more to the top school as the ceiling rises.** With the ban, the rich school about
  breaks even at every ceiling but $20M, where it gains 0.02. Alone, the calendar sections turned the ban into a gain of
  +0.14 SD for it, so finding 6 holds in substance: with rivals they pay for the ban clearly only at the top school.
- **The whole Act lowers the coaching side at the poor and middle schools at every ceiling**, by 0.02 to 0.04 SD
  (finding 7). The rich school's does not move by more than its margin at $13M or $15M. At $20M it ends up between 0.05
  lower and 0.01 higher across the cycle's points. The top school's rises (+0.08 to +0.13). Overall value rises
  for rich and top schools at every ceiling: +0.10 to +0.17 SD (rich), +0.32 to +0.33 (top).
- **The market looks the same at every ceiling.** Under current rules, tier A schools hire by Dec 1 60% to 64% of
  the time (real 65%), Sec. 110 would bar 39% of all hires (real 48%), and 27% to 28% of hires are sitting
  head coaches (real 28%). So `out_mu` needs no new fit.
- **A higher ceiling buys the rich school little.** Every rich opening posts the same offer, so bidding up among
  them does not change their order. Under current rules, against the same rules at $13M, the rich school's
  coaching side rises 0.02 SD at $20M and 0.03 with no ceiling, but its overall value falls 0.03 and 0.04,
  because it pays more. At $15M neither moves by more than its margin. Keys: `vs_13[ceiling][rules][school]`.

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

10,000 training seasons and 10,000 test seasons, the same in every rule set, so every difference is measured
season by season. Rules are learned on the training seasons and scored on the test seasons. Offers are
picked first, on 3,000 training and 3,000 test seasons of their own, as piece 3 picked its offers on 3,000
tuning seasons. `run.py` takes about an hour and a half with three workers (under 2 GB each); `calibrate.py`
20 minutes; `sweep.py` about an hour (3,000 seasons per setting; the run time stored in `sweep.json` also
counts hours when the computer slept); `ceiling.py` about three hours (offers picked again at each ceiling,
then 10,000 seasons per rule set, then 40 minutes for the offers at $20M); `fix.py` about an hour and a
quarter and `fix.py split` 12 minutes, on `run.py`'s seasons; `prices.py` about 40 minutes; `who.py` 5
minutes.
