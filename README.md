# Coaching-search models of the Protect College Sports Act

Simulations of how a college football program hires, and fires, a head coach under three sets of rules: the
rules in force today, the Protect College Sports Act of 2026 (S. 4668) as the Senate first passed it, and
the final Act. The final Act is the House version of Dec 15, 2026, which the Senate accepted on Dec 19-20;
it awaits the President's signature. In the results files it is called "House version". Built for an
economics and law-review piece. Every number comes from made-up settings: read directions and rough sizes,
not forecasts.

Start here. This page gives the question, the answer under each set of rules, which answer applies when,
and where each number lives.

## The question

**How does the Act change the head coach a school ends up with, by school budget? And does
it work through when the coach can start (Secs. 110, 206 and 117) or through what the school can pay
(Sec. 114)?**

The question is about coaches. The head coach is the biggest single choice a program makes, and the Act's
coaching ban (Sec. 110) aims straight at it. Two smaller questions feed it:

- When a winning coach is available, what does that say about him?
- When should a school stop waiting for coaches still in the playoff?

Players come in two ways, and the model treats them differently:

- **Through timing, inside the question.** A new coach who starts late misses the Dec 2-4 signing period
  and can miss the transfer portal, so the school loses recruits and players. This is how the ban does its
  damage, and why the portal's dates (Sec. 117) belong to the coaching question.
- **Through money, outside it.** The retention fund (Sec. 114(a)(2)) pays players, not coaches. The model
  counts the fund's money so the totals add up. Who gets that money and what it buys is a separate athlete
  question, not answered here.

## How a hire is valued

A hire's value is what it adds to next season's result, in standard deviations (SD) of coaching talent
across FBS; 0.1 SD is small but real. Every change splits into three parts that add up exactly:

| Part | What it counts |
|---|---|
| Talent | The coach's own talent |
| Roster | Recruits and players the hire gains or loses: the Dec 2-4 signing period, the portal, players who follow him or leave. Most of it turns on when he can start work |
| Money | The coach's pay, counted as the players that money could have paid, net of the retention fund's extra room to pay players |

**The coaching side** is talent plus roster: what the hire itself brings. **Overall value** adds money.
The coaching side answers the question. The money part is where the fund shows up.

## The answer under each set of rules

The four schools differ only in budget: poor (20th percentile of FBS budgets), middle (50th), rich (80th)
and top (97th). The first three parts below are for one hiring school whose rivals do not respond
(piece 3). **With rivals** says what changes when every opening of a season searches at once (piece 4).

### Now: current rules

Each day a school with an opening decides whether to hire the best coach it can get or wait for coaches
still in the playoff. Three things drive the choice:

- **The better coaches are still coaching.** Coaches whose teams reach the playoff tend to be better, and
  they come free later.
- **A record overstates the coach, but being available says little about him.** A record mixes talent, the
  school's budget and luck. A school that picks the best record and takes it at its word overrates its hire
  by about 0.4 SD (poor school) to 1.0 SD (rich and top; `2_money/RESULTS.md`, finding 5). Allow for the
  budget and the luck and the gap is gone: the coaches schools hire are 0.04 to 0.08 SD better than their
  records and budgets predict. In the simplest model, where a school can always match an offer, a coach it lets go is
  0.15 SD worse than others with the same record (`0_base/`). Once money decides who can be kept, that
  difference is about zero. Across 33 settings it runs from 0.16 SD worse to 0.12 better, and it is bad news
  when records are mostly luck (`2_money/available.json`).
  With rivals the sitting head coaches schools hire are about 0.02 SD better than their records and budgets
  predict, and the Act does not change that (`4_rivals/who.json`).
- **Waiting costs time.** Today a coach hired mid-playoff can start the new job at once. But the later the
  hire, the more the school risks missing the Dec 2-4 signing period and the portal, which opens Jan 4.

Waiting is worth 0.08 SD (poor school) to 0.14 SD (rich and top) over hiring the best coach on Dec 1. The
poor school still hires on Dec 1 in 73% of seasons, mostly a coach from a bowl team. Rich and top schools
wait: they hire on Dec 1 in 26% of seasons and take a playoff coach in about 75%. Their offers are $2.9M
(poor), $5.2M (middle), $12.45M (rich) and $13M (top, the model's salary ceiling).

**Real schools do not wait like that.** In the five hiring seasons from 2021-22 to 2025-26, SEC, Big Ten
and Notre Dame hires came by Dec 1 65% of the time, mostly from teams that still had a bowl or playoff
game; only 3 of 8 came from playoff teams in the 12-team years. Schools outside the power conferences
behave much as the model's poor school does. So Sec. 110 would have reached real rich schools more often
than the model says (65% of their hires, against 42%) and other schools less often (40%, against 78%).
The likely reason is rivals (`real_hires/`). With them, the model's rich and top schools hire by Dec 1 62% of the
time, close to the real 65%. Sec. 110 would bar 39% of the model's hires, against 48% in the real seasons, so
the model may understate how often the ban bites (`4_rivals/`).

### The Senate's first version

Superseded, but it shows the Act's three channels at full strength from the first day.

1. **The ban (Sec. 110) turns waiting into delay.** A coach still coaching his old team may not do
   head-coach work for the new school until his old team's season ends (Sec. 110(a)), and may not coach
   the new school's games until both seasons end (110(c)). On today's
   calendar that costs every school 0.07 to 0.10 SD of coaching value, almost all of it roster, not
   talent: missed signing days, days without a coach, a missed portal.
2. **The calendar sections (Secs. 206 and 117) shorten the delay, but only for schools that hire playoff
   coaches.** Neither section orders anything. Sec. 206 adds a condition to the 1961 law that keeps NFL
   games off TV near college games on fall Friday nights and Saturdays (15 U.S.C. 1293): the college
   season must end by Jan 8, "to the extent practicable". Sec. 117 lets an athletic association enforce a
   transfer window of 2 to 5 weeks if it starts after the sport's last game, and Sec. 118 shields such
   rules from antitrust suits. But an association gets Sec. 118's shield at all only if it has rules
   implementing every section on a list that includes 110 and 117 (118(c)), so Sec. 117 may be less optional
   than it looks. If the conferences take both up, the rich and top schools end up 0.16 SD ahead of today
   on the coaching side, and the middle school 0.04 ahead. The poor school still loses 0.07: its coaches
   come from bowl teams, and they miss Dec 2-4 on any playoff schedule.
3. **The retention fund (Sec. 114(a)(2)) improves no school's coach.** It lets a school pay players up to
   $22.5M a year above the revenue-sharing cap, and only rich and top schools reach the cap. The rich
   school answers by moving money from its coach to its players: its offer falls to $10.4M, from $13M
   without the fund, and its coaching side falls 0.04 SD. The top school keeps its $13M offer. The fund's
   whole gain is player money: +0.12 SD for the rich school, +0.25 for the top school.

### The final Act (the House version)

The same ban and calendar sections, plus two changes.

- **Limits on two buyouts (new Sec. 114(e)(3)).** At schools with over $80M in athletics revenue, a new
  contract may not make a coach who leaves early owe a year's base salary or more, or promise a fired coach
  that much. The limit on leaving barely matters: 0.02 SD or less for any school. It helps the poor school
  most, because coaches leaving big schools get cheaper to hire. The limit on firing is under **With
  firing** below. Both reach only contracts signed after the Act, which gives them no start date of their
  own.
- **The pay rules wait until Jan 1, 2028 (new Sec. 123(d)).** The final Act delays its ban on paying
  players above the cap and keeps the settlement's own limit in force. The fund is an exception to that
  ban, so it cannot be used before 2028; the House Rules Committee describes the amendment the same way.
  The fund's nine years still count from enactment, so it runs about eight.

From 2028 the final Act matches the Senate's first version, with one difference. The rich school cuts its offer
further, to $8.3M, so its coaching side is lower (+0.06 against +0.11) and its player money higher. That
pick rests on a near tie: the rich school's offers are within about 0.02 SD of each other in overall
value, and with no buyouts at all it picks $13M again. So the rich school's split between coach and
players under the fund is fragile. Its overall value under the whole Act is not: +0.24 to +0.26 in
each run.

### With rivals

Piece 4 puts every opening of a season into one market: 21 on Dec 1, plus the openings left when a
sitting head coach is hired away (about 8 a season, as in the real seasons). Each school can also hire a
coordinator or someone else who is not a sitting head coach. Each school's waiting rule answers what the
others do, and so does its offer: a larger offer now also puts a school ahead of rivals offering less.
One setting is fitted to the real hires: how good those other candidates are, so that 28% of hires are
sitting head coaches.

- **Rich schools bid up to the $13M salary ceiling under every set of rules.** Alone, under the money
  rules, the rich school offered $8.3M; with rivals, middle schools outbid that, and offering less than
  $13M costs a rich school 0.04 to 0.14 SD. Poor and middle offers barely matter to those schools, and
  in both runs of the final Act one of them was still moving when the search stopped (`4_rivals/RESULTS.md`).
  At a ceiling of $15M or $20M rich and top schools bid to that instead, except the rich school under the
  money rules at $20M; with no ceiling the bidding settles only under current rules (`4_rivals/ceiling.py`).
- **Rivals push schools to hire early.** A school that waits loses its coach to another. The rich school
  hires on Dec 1 in 75% of seasons, against 31% alone, and takes a playoff coach in 29%, against 70%. Its
  hires come in 0.41 SD less talented.
- **The ban costs every school 0.04 to 0.07 SD of coaching value** on today's calendar: 0.04 at the poor school,
  0.06 at the middle one, 0.05 at the rich one and 0.07 at the top one. All of it is lost time. How good the
  coach is does not fall by more than about 0.01 SD at any school.
- **The calendar sections are worth little.** Schools now hire before the playoff ends, so a shorter
  playoff and a later portal help few of their hires: +0.05 SD for the rich school, against +0.15 alone.
  With the ban, the calendar sections turn its cost into a gain only at the top school. The rich school about
  breaks even.
- **So the whole Act lowers the coaching side at poor and middle schools and raises it at the top one.**
  Overall value rises for rich and top schools, through the retention fund's player money. The rich school's
  coaching side ends up about where it is today at a ceiling of $13M or $15M; at $20M it ends up anywhere from 0.05 SD
  lower to 0.01 higher, depending on where its offer is in a cycle. Poor and middle schools lose at every ceiling.
- **At the $13M ceiling, the money rules no longer cost the rich school's coaching side.** It offers $13M
  with or without them; with piece 3's offers it dropped to $8.3M under them and lost coaches to rivals.
  The same holds at a $15M ceiling. At $20M its offer under them keeps going round instead of settling, and they
  cost its coaching side 0.01 to 0.07 SD, which at its lowest offer is as much as the ban.

- **Letting a waiting coach do limited work would save about half to 70% of the ban's cost:** 48% (top school)
  to 71% (middle), leaving 0.01 to 0.04 SD. He would recruit in the December signing period, talk to his new
  team's players and hire staff, but not run the team. Either half of that work alone saves much less, and so
  does doing only half as much of it (`4_rivals/fix.py`).
- **The size of the ban's cost depends on what lost time is worth, which no one has measured.** If a week without
  a working coach costs 0.02 SD or more, the ban costs every school 0.03 to 0.14 SD. If lost time cost nothing,
  neither would the ban (`4_rivals/prices.py`).

Change against current rules, with rivals, SD: **coaching side / overall value**.

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Ban alone | -0.043 / -0.038 | -0.063 / -0.038 | -0.054 / -0.054 | -0.069 / -0.069 |
| Ban + money rules, today's calendar | -0.050 / -0.041 | -0.057 / -0.034 | -0.049 / +0.082 | -0.068 / +0.187 |
| **Final Act from 2028, today's calendar** (ban + money rules + leaving-buyout limit) | -0.047 / -0.038 | -0.054 / -0.032 | -0.046 / +0.092 | -0.074 / +0.184 |
| Senate's first version, with the calendar sections | -0.030 / -0.028 | -0.036 / -0.037 | -0.002 / +0.120 | +0.080 / +0.332 |
| **Final Act from 2028, with the calendar sections** | -0.026 / -0.029 | -0.032 / -0.035 | +0.003 / +0.135 | +0.077 / +0.335 |
| For reference: ban + calendar sections, no money rules | -0.036 / -0.031 | -0.052 / -0.029 | -0.007 / -0.009 | +0.081 / +0.081 |

95% margins 0.003 to 0.015. Keys: `vs_current["rivals"][...][school]["coach"]` and `["net"]` in
`4_rivals/results.json`. Offers are picked against rivals under each set of rules. The tables in the
next section are piece 3's, one school searching alone: read the two together. On today's calendar the
ban costs a school a little less with rivals, most of all the poor school. The two tables part where the calendar sections apply, and on what the money rules do to
the rich school's coaching side.

### With firing

Piece 5 makes the openings themselves a choice. Each Sunday from Sep 13 to the season's end every school
weighs its coach against what an opening is worth, net of the firing buyout. How often schools fire is
set to the real rate; the model asks what changes when firing gets cheaper. The final Act caps the firing
buyout at under a year's base salary at schools with over $80M in athletics revenue (new Sec.
114(e)(3)(B)(ii)).

- **Cheaper firing opens more jobs, but only a few.** In the main case, +0.6 firings and +0.7 openings a
  season, on 15 and 26. The size depends on how hard buyouts bite: from +0.2 to +1.7 firings at $80M+
  schools across the cases that fit the buyouts of coaches really fired.
- **Jobs open hardly any earlier.** With a buyout that is the same all season, the average firing at $80M+
  schools comes 0.6 days earlier. If every buyout dropped at the season's end, schools would have a reason to
  wait and the cap would remove it: 5 days earlier with a 15% drop, 11 with a 40% drop. Real contracts rarely
  drop: of 50 with known terms, one does at the end of the 2026 season, and over all seasons 4% of season ends
  bring a drop of 5% or more. With those real drops the average firing comes 0.9 days earlier.
- **The ban lowers firings, by about 0.7 a season**, because a December hire is worth less under it. In
  the main case the ban and the cap together leave slightly fewer openings than today (-0.5); if buyouts
  bite harder, more (+1.1).
- **The cap does not change what the ban costs a school**, or the share of hires Sec. 110 reaches (by less than
  half a point).
- **But more firings mean more schools after the same coaches.** Inside the final Act that lowers the coaching
  side by 0.02 SD at rich and top schools on today's calendar, and by 0.03 to 0.04 with the calendar sections. The top
  school's gain there falls from 0.08 SD to 0.05.
- **Fired coaches are bad news, and hirers can see it.** They are 0.24 SD less talented than other
  coaches with the same record and budget. Schools in the model almost never hire one (3 of 144 real hires
  were), so more firings do not worsen the pool of coaches still in jobs.
- **The cap's largest effect is on money.** Coaches fired in a season are owed about $78M instead of
  $211M, once every contract at those schools is signed under it. The Act seems to spare contracts
  already signed. The size turns on "base salary", which the Act does not define: in contracts that split it
  out, the median base is 8% of a coach's pay (`real_hires/` R3).

Details, margins and limits: `5_firing/RESULTS.md`. The tables below hold openings fixed, as pieces 3 and
4 do.

## Which numbers apply when

Sec. 110 has no delayed start, so it applies as soon as the Act becomes law. The calendar sections apply
only if the conferences take them up, and this season's playoff and portal dates are already set.

| Hiring season | Final Act | Senate's first version (superseded) |
|---|---|---|
| This winter (for the 2027 season), hires made after the Act becomes law | Ban alone: no fund for the 2027 roster, and the buyout limits do not reach contracts already signed | Ban + money rules, today's calendar |
| Later seasons, if the conferences do not take up Secs. 206 and 117 | Final Act from 2028, today's calendar; the buyout limits phase in as contracts are signed | Ban + money rules, today's calendar |
| Later seasons, if they do | Final Act from 2028, with the calendar sections | Whole Act |

Change against current rules, SD: **coaching side / overall value**.

| Rules | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Ban alone | -0.104 / -0.105 | -0.071 / -0.071 | -0.069 / -0.069 | -0.070 / -0.070 |
| Ban + money rules, today's calendar | -0.104 / -0.105 | -0.071 / -0.071 | -0.111 / +0.064 | -0.071 / +0.184 |
| **Final Act from 2028, today's calendar** (ban + money rules + leaving-buyout limit) | -0.095 / -0.097 | -0.070 / -0.068 | -0.114 / +0.064 | -0.069 / +0.189 |
| Senate's first version, with the calendar sections | -0.072 / -0.073 | +0.037 / +0.030 | +0.114 / +0.238 | +0.156 / +0.408 |
| **Final Act from 2028, with the calendar sections** | -0.058 / -0.061 | +0.040 / +0.038 | +0.062 / +0.237 | +0.157 / +0.415 |
| For reference: ban + calendar sections, no money rules | -0.072 / -0.073 | +0.037 / +0.030 | +0.155 / +0.149 | +0.157 / +0.157 |

95% margins 0.004 to 0.013. Each school re-picks its offer under every set of rules. Keys:
`split[...][school]["coach"]` and `vs_current[...][school]["net"]` in `3_calendar/versions.json`. With
rivals, the rows with the calendar sections fall for every school but the top one, and the rich school's
coaching side loses no more under the money rules than under the ban alone (see **With rivals** above).

What this says about coaches:

- **On today's calendar the Act lowers every school's coaching value, in both versions.** The fund cannot
  offset that on the coaching side. It only adds player money for rich and top schools.
- **The calendar sections decide whether the Act helps or hurts coaching** at middle, rich and top
  schools. They matter more than the House's changes did. With rivals they decide much less: schools hire
  before the playoff ends, and only the top school comes out clearly ahead on the coaching side.
- **The poor school loses in every row.**
- **The House's changes matter most in the first season.** The Senate's first version gave rich and top
  schools the fund at once: more overall value, but a worse coach at the rich school. The final Act does not.

One caution on the first-season row: schools hiring this winter started their searches without knowing
the ban was coming, and the model assumes a school knows the rules from the start. Read that row as rough.

## What the model says about each part of the Act

| Part of the Act | What the House changed | What the model finds | Depends on the $13M salary ceiling? |
|---|---|---|---|
| Sec. 110, coaching ban | Nothing | On today's calendar, lowers every school's coaching value by 0.07 to 0.10 SD, the poor school's most. Roster, not talent: missed signing days, days without a coach, a missed portal (`3_calendar` C3; `analytic/` A1) | Barely: the top school's cost is 0.070 SD with it, 0.082 without. With rivals the ban costs every school 0.04 to 0.08 SD of coaching side at every ceiling from $13M to none (`4_rivals/ceiling.json`) |
| Sec. 206 (season ends by Jan 8 "to the extent practicable") and Sec. 117 (a protected transfer window only after the last game) | Nothing | Conditions, not orders: Sec. 206 on college football's protection from NFL games on fall Saturdays, Sec. 117 on antitrust protection. On their own, a gain for rich and top schools (+0.16, +0.17 SD overall with both) and little for the poor school (+0.02). With the ban, they turn its cost into a gain for middle, rich and top schools, but the poor school still loses 0.07 (C4). With rivals most of the gain goes (+0.05 rich, +0.10 top), because schools hire before the playoff ends; with the ban, only the top school still gains (`4_rivals` V3) | Alone, no. With rivals and the ban, the top school's gain grows as the ceiling rises (+0.08 SD at $13M, +0.14 with none, where offers cycle), and the rich school about breaks even except at $20M, where it gains 0.02; poor and middle schools lose 0.01 to 0.05 at every ceiling (`4_rivals/ceiling.json`) |
| Sec. 114(a)(2), retention fund | Not the amounts, but the start: it delayed the Act's ban on paying players above the cap (Sec. 114(a)(1)(A)) to Jan 1, 2028 and kept the settlement's own limit in force (new Sec. 123(d)). The fund is an exception to that ban, so it cannot be used before 2028 | Improves no school's coach. The rich school moves money from coach to players: its offer falls ($13M to $10.4M in the Senate's first version, $8.3M in the final Act) and so does its coaching side. The gain is player money: +0.12 to +0.18 SD for the rich school, +0.25 for the top school. The model lets the fund pay any player; the bill limits it to keeping current players, so the gain is probably overstated (`2_money` M5). With rivals the rich school keeps its $13M offer, so its coach does not get worse, and its player money is about the same (+0.12 SD in the Senate's first version) (`4_rivals`) | The rich school's cut holds at every ceiling from $10M to none; the top school's offer falls only at $20M or more (M9). With rivals, the money rules do not touch the rich school's coaching side at $13M and $15M. At $20M its offer under them keeps going round, and they cost its coaching side 0.01 to 0.07 SD, depending on where. Its overall gain from them stays positive (+0.05 to +0.19 SD) (`4_rivals/ceiling.json`) |
| Sec. 114(e)(1), $0.5M limit on coach pay from money other than college sports revenue or gifts to the athletic department | Nothing | Changes nothing: the model pays coaches only from sports revenue and donations | No |
| New Sec. 114(e)(3)(B)(i), what a coach owes when he **leaves**: under a year's base salary at schools over $80M in athletics revenue | Added it | Barely matters: moves any school's value by 0.012 SD or less and leaves the ban's cost where it was. Even no buyout at all at those schools moves value by 0.021 SD or less. Helps the poor school most (`3_calendar` C7, finding 9) | Not tested (run at $13M only) |
| New Sec. 114(e)(3)(B)(ii), what a school owes when it **fires** a coach: same limit, same schools | Added it | Opens a few more jobs (+0.7 a season in the main case, +2.3 if every buyout dollar comes from players). Opens them about a day earlier, because few contracts let the buyout drop at the season's end. Cuts what fired coaches are owed by 63%. Leaves the ban's cost where it was, but puts more schools after the same coaches, which costs rich and top schools 0.02 to 0.04 SD inside the final Act (`5_firing` F2-F5) | Not tested (run at $13M only) |

The $13M salary ceiling is the model's assumption about the coaching market, not part of the Act.
Bill text: [Senate's first version](https://www.govinfo.gov/content/pkg/BILLS-119s4668es/html/BILLS-119s4668es.htm),
[House amendments, now the final Act's text](https://www.govinfo.gov/content/pkg/BILLS-119s4668eah/html/BILLS-119s4668eah.htm),
[House Rules Committee page](https://rules.house.gov/bill/119/s-4668).

## What the model leaves out

- **A spread of offers.** In piece 4 every opening of a budget type posts the same offer. Poor and middle
  offers can go round in a cycle (one school gains by outbidding the rest, or by undercutting them once
  all bid high), where real schools would settle into a spread of offers; the model picks one. Those
  offers are worth little to the schools posting them (`4_rivals/`).
- **Hires before December.** Openings come at their own dates in piece 5, but the hiring calendar starts on
  Dec 1 in every piece, so no school can hire in November. Of 141 real hires with a known opening date, 11
  came before Nov 26.
- **The athlete question.** Who gets the fund's money, and where players go through the portal, are left
  for later. The model counts players only through what the hire gains or loses.
- **Coordinators and other candidates, before piece 4.** Sec. 110 covers coordinators; pieces 0-3 have
  sitting FBS head coaches only. Of real hires from 2021-22 to 2025-26, 28% were sitting FBS head coaches
  and 37% coordinators; the rest were position coaches, FCS and NFL coaches, and people out of coaching
  (`real_hires/`). Piece 4 adds two such candidates per opening and matches both shares (`4_rivals/`). About a
  quarter of the real coordinators hired were promoted from inside, and the ban does not reach them.
- **Why schools fire as often as they do.** Piece 5 sets how often each type of school fires to the real
  rate and asks what changes when firing gets cheaper. It also leaves out what coaches might ask for in
  return for a smaller guarantee, such as higher pay (`5_firing/`).

## What kind of model this is

One school hires one head coach. It knows the model but not the coaches' true talent, and each day it
decides whether to hire its best option or wait. Formally it is a **Bayesian optimal-stopping problem with
adverse selection**: the coaches it can get are the ones their current schools chose not to keep. The
models simulate many seasons. In each, the school plays as well as it can with what it may know that day.
Every other actor (current schools, coaches, players) follows a fixed rule.

In pieces 0-3 only one agent optimizes, and nobody reacts to anybody. Piece 4 makes every opening an
agent: each school's waiting rule is its best answer to the others' rules, found by turns until no school
type's hiring moves (an equilibrium in waiting rules). Offers are then picked by turns too: each type
moves to a better offer size if one is clearly better against the field, and the field settles again.

Piece 5 adds a second decision, at every school: whether and when to fire its coach. That is an
optimal-stopping problem too, solved exactly, and it settles together with the hiring market: firings make
the openings, and what an opening is worth decides who gets fired.

None of this has a closed form once players, money and a real calendar are added, so the models simulate.
The ban's cost does have one, given whom and when the school hires: see `analytic/`.

## The route: six pieces, each adding one thing

| Piece | Folder | Adds | Answers |
|---|---|---|---|
| 0. Base | `0_base/` | Hidden talent, fit and luck; current schools keep the coaches they value; a 12-team playoff; a rule for when to stop waiting | What does "available" say about a coach? When does waiting pay? |
| 1. Roster | `1_roster/` | Players who stay, leave or follow the coach, with the real portal window | What does hiring later cost in players? |
| 2. Money | `2_money/` | Budgets, salaries, buyouts, counteroffers, one budget for coach and players; the Act's money rules (Sec. 114) | Whom can a school afford, and what do the money rules change? |
| 3. Calendar | `3_calendar/` | The real 2026-27 dates, day by day; the coaching ban; other calendars; the Senate's first version and the final Act | **The main question** |
| Analytic check | `analytic/` | The ban's cost as a formula, checked against piece 3 | Why the ban costs what it does |
| Real-hire check | `real_hires/` | The 144 FBS head-coach hires of 2021-22 to 2025-26, set against piece 3 under current rules | Do the model's schools hire like real ones? How often would Sec. 110 have reached a real hire? |
| 4. Rivals | `4_rivals/` | Every opening of a season searching at once for the same coaches; openings left behind by coaches hired away; candidates who are not sitting head coaches; offers picked against rivals | What happens when rivals respond? Does the model now hire like real schools? |
| 5. Firing | `5_firing/` | A firing decision at every school, on twelve Sundays from September to the season's end; a firing buyout; openings at their own dates; fired coaches in the pool | Does the Act's cap on firing buyouts open more jobs, and open them earlier? |

Each piece's model imports the one before it and changes nothing in it: `base_model.py` ←
`roster_model.py` ← `money_model.py` ← `calendar_model.py` ← `rivals_model.py` ← `firing_model.py`. When
two pieces answer the same question, **use the later one**, because it has more of the world in it. For
example, base finds a 0.15 SD "available coaches are worse" discount; money finds it is about zero once a
school's money, not just its view of the coach, decides whom it keeps. For the Act, **The answer** gives
piece 3's tables and piece 4's beside them (**With rivals**); where they differ (the calendar sections,
and what the money rules do to the rich school's coach), piece 4 has more of the world in it.

## How each piece is built

Every piece folder has the same files, and data flows one way:

```
<piece>_model.py ──► run.py   ──► results.json ──┐
                 └─► sweep.py ──► sweep.json  ───┴─► figures.py ──► figures/*.png
                                                    RESULTS.md quotes results.json and sweep.json
```

| File | What it does |
|---|---|
| `<piece>_model.py` | The model: functions and settings only; running it does nothing |
| `run.py` | Runs the model at its default settings; writes `results.json` |
| `sweep.py` | Moves each made-up setting up and down; records which findings still hold; writes `sweep.json` |
| `figures.py` | Draws every figure from the JSON files; simulates nothing |
| `RESULTS.md` | The findings in plain words, with numbers, figures and caveats |

Scripts import model files; from piece 4 on, some also share functions with their piece's other scripts.
Each script says at the top what it reads, what it writes and how long it takes. Two pieces have one extra
script each: `2_money/ceiling.py` → `ceiling.json` repeats the money piece's Act comparison at five salary
ceilings (figure M9), and `3_calendar/versions.py` → `versions.json` runs the Senate's first version and
the final Act, on today's calendar and with the calendar sections, and splits each result into talent,
roster and money (figure C7).

Other folders:

- `analytic/`: `ANALYTIC.md` (the formula), `check.py` → `check.json`, `figures.py` → A1.
- `real_hires/`: the hires, departures, firing buyouts, contract terms, base salaries, postseason games and
  calendars as CSV files with sources; `compare.py` → `compare.json` and `hire_days.csv`; `contracts.py` →
  `contracts.json`, what 50 coaches' contracts say about being fired; `figures.py` → R1-R3; `RESULTS.md`.
- `4_rivals/` has the usual files plus `calibrate.py` → `calibration.json`, which fits its one setting
  (how good the candidates who are not sitting head coaches are) to the real share of sitting head
  coaches; `findings.py`, the findings its sweep checks; `ceiling.py` → `ceiling.json`, which picks
  offers again and reruns five sets of rules at salary ceilings of $15M, $20M and none; `who.py` →
  `who.json`, which compares the coaches hired with their records; `fix.py` → `fix.json`, a change to the
  ban (`fix.py split` adds a check on how that change is priced); and `prices.py` → `prices.json`, the ban and that change at other prices of lost time.
- `5_firing/` has the usual files plus `calibrate.py` → `calibration.json`, which fits how often and when
  schools fire to the real firings of five seasons; `payout_check.py` → `payout_check.json`, which asks how
  hard buyouts bite, given the buyouts of coaches really fired; `steps.py` → `steps.json`, which reruns the
  firing cap with the season-end drops found in real contracts; and `findings.py`, the findings its sweep
  checks.
- `tests/`: checks that the models keep their own rules (see below).
- `thread-figures/`: figures for a planned X thread, drawn from `0_base/` results.
- `logs/` and `archive/` stay on the authors' machine and are not in this repository: the logs hold local
  file paths, and `archive/` holds zipped earlier versions that the `RESULTS.md` files cite.

## Run it

```bash
./run_all.sh
```

This runs the rule checks, then each piece's run, sweep and figures, then the analytic check and the
thread figures, one piece at a time. Logs go to `logs/`; `JOBS` sets the workers for the parallel parts
(default 4). Each worker uses one math thread (numpy would otherwise start about 12 per worker);
`run_all.sh` sets this, and so does every script that starts workers, when run on its own. The full run
took about an hour on a 12-core Mac with `JOBS=6` and little else running; the calendar sweep is about
half of it. Piece 4 adds about eight hours with `JOBS=3` (its calibration, run, sweep, salary-ceiling check,
and the runs on hired coaches, the change to the ban and prices); each of its workers needs about 2 GB. Piece 5
adds about two hours with `JOBS=3`.

To run part of it, name the pieces: `./run_all.sh 3_calendar analytic`, or `./run_all.sh tests`. Pieces
read only their own results, so any order works, with these exceptions: `analytic` and `real_hires` read
`3_calendar/results.json`, `4_rivals` reads `3_calendar/results.json`, `3_calendar/versions.json`
(piece 3's offers, where its offer search starts) and `real_hires/compare.json`, and `5_firing` reads
`4_rivals/results.json` (piece 4's offers), `real_hires/departures.csv` and `real_hires/firing_terms.csv`.
To redraw one piece's figures without rerunning it: `python3 3_calendar/figures.py`.

Needs Python 3 with numpy, scipy and matplotlib.

## The rules every piece follows

**1. When "available" is bad news.** Record = talent + 0.7 × resources + fit + luck. The current school
keeps coaches it rates highly on talent + *w* × fit. Among coaches with the same record and budget, the ones
it lets go are less talented on average exactly when

> luck variance > (*w* − 1) × fit variance

At the defaults that is 0.64 > 0.25, so availability is bad news. It reverses if fit matters enough
(*w* = 4) or records are precise enough (luck SD 0.4). This is exact (`discount_condition` in
`base_model.py`). In the money piece, whether a school can afford to match matters too.

**2. The same-record discount.** Each available coach is compared with the average talent of all coaches
with his own record and budget. Comparing group averages instead mixes in the fact that available coaches
also have lower records.

**3. When to stop waiting.** Each day the school can hire its best option or wait. The rule works backward
from the last day (the Longstaff-Schwartz method). It estimates the gain from waiting from everything the
school can see that day: its best hire, the best coach whose season is over, and the best two still
playing. It is fitted on one set of simulated seasons and scored on another. If the search ends with nobody
to hire, the school gets an average coach at its going salary.

**4. What the school may know.** A school never uses playoff results that haven't happened. For a coach
still playing, it averages over how far his team could go, given record, budget and first-round bye.

**5. How a school picks its offer.** Under each set of rules, each school tries offers of 1, 1.25, 1.5, 2,
2.5 and 3 times its own going salary, up to the $13M salary ceiling, and keeps the one whose whole search,
waiting included, is worth the most. It tries them on separate tuning seasons, so a lucky draw cannot both
pick the offer and flatter it.

**6. Rivals (piece 4).** Each day the openings act in a fixed order, higher offers first. A coach takes the
first offer that meets his price and is then gone for everyone else; a sitting head coach hired away
leaves an opening at his old school. Each school's waiting rule is its best answer to the others' rules,
and so is its offer: starting from piece 3's, each school type moves to the offer size worth the most
against the field if it beats the current one by more than its 95% margin. With no rivals and no outside
candidates, piece 4 gives piece 3's numbers exactly.

**7. Firing (piece 5).** Each Sunday from Sep 13 to the end of the regular season, a school compares three
things: firing its coach now, waiting another week to see more games, and keeping him. Firing is worth what
an opening like its own is worth on the hiring market, less what the buyout takes from its players. The
school's view of its coach starts out rough and firms up with each game. The best rule is solved backward
from the last date. How much a school prefers to keep the coach it has is set so that each type of school
fires as often as real ones do under current rules; every other set of rules keeps that setting.

`tests/test_model_rules.py` checks each rule (about 5-10 minutes).

## How scenarios are compared

- **Same seasons.** Every scenario runs on the same simulated seasons, so a difference between two
  scenarios is measured season by season, with a 95% margin. The margin covers simulation noise only, not
  the made-up settings.
- **Same starting point.** Overall value is measured from the players the school could pay under current
  rules, under every set of rules.
- **Schools respond.** Under each set of rules, the school re-picks its offer (rule 5) and its waiting rule
  (rule 3); in piece 4, against the other schools (rule 6). A rule's effect includes those responses.
- **Sweeps.** A finding "holds" at a setting if every contrast it needs is above zero by more than its
  margin, "fails" if any is below zero by more than its margin, and is otherwise "unclear". Settings move
  one at a time, so the sweeps miss settings that interact.

## Where each answer lives

Each claim, the figure that shows it, the number behind it, and whether the sweep tested it. Keys are in
that piece's `results.json` unless another file is named. "Finding n" is the numbered finding in that
piece's `RESULTS.md`; sweep counts are out of the settings tried.

| Claim | Figure | Key | Sweep |
|---|---|---|---|
| The ban lowers every school's value by 0.07-0.11 SD | `3_calendar` C3 | `vs_current["Sec. 110 ban"]` | calendar finding 1: 17 of 17 |
| The cost is roster, not talent | C2, C5 | `3_calendar/versions.json` `split["Sec. 110 ban"]`; `out["Sec. 110 ban"][school]["optimal"]["share_delayed"]` | not tested |
| The ban moves hiring later | C2 | `out[scenario][school]["day_hist"]` | not tested |
| A binding calendar removes most of the cost for rich and top schools, little for poor | C4 | `ban_effect` | calendar findings 3-4 (top school): 16 and 17 of 17 |
| The delay formula accounts for the ban's cost | A1 | `analytic/check.json` | exact check, not a sweep |
| A later calendar helps rich schools most | C3 | `vs_current["Portal after final"]`, `vs_current["Jan 8 end"]` | calendar findings 2 and 5: 17 of 17 |
| The ban moves schools slightly toward playoff coaches | C5 | `vs_current[...]["playoff"]` | calendar finding 7: 17 of 17 (1-3 points) |
| The ban makes waiting worth more | not drawn | `out[scenario][school]["value_of_waiting"]` | calendar finding 6: 17 of 17 |
| The fund improves no school's coach; its gain is player money | not drawn | `3_calendar/versions.json` `split` (talent, roster as `timing`, money, `coach`) | not swept |
| Each version, on today's calendar and with the calendar sections; the limit on leaving buyouts barely matters | `3_calendar` C7 | `3_calendar/versions.json` `vs_current`, `split`, `buyout_effect` | not swept; the buyout limit also run at its bound |
| The Act on today's calendar is an overall gain for rich and top schools, if rivals do not respond | C3; `2_money` M5 | `vs_current["Act as written (Sec. 110 + money rules)"]`; `2_money` `act_effect` | money F8 (rich school's offer falls): 29 of 33; F4 (top school's) no longer holds, 0 of 33 |
| The Act lowers the rich school's offer at every salary ceiling, the top school's only at $20M or more | `2_money` M9 | `2_money/ceiling.json` | five ceilings, $10M to none (not a sweep of made-up settings) |
| Base: an available coach is about 0.15 SD worse than his record says | `0_base` fig1 | `0_base` `t04_same_record` | base H1: 37 of 40 (fails where rule 1 says it should) |
| Money: once money decides whom a school keeps, that discount is about zero | `2_money` M2 | `2_money` `gap` | money F1 dropped: 13 of 33 |
| Waiting pays more the richer the school | `2_money` M4 | `2_money` `timing` | money F2: 33 of 33 |
| Rich schools hire playoff coaches far more often | `2_money` M4 | `2_money` `timing` | money F3: 33 of 33 |
| Real rich schools hire faster than the model's, from teams still playing, and from a wider pool | `real_hires` R1 | `real_hires/compare.json` `real[period][tier]`, `model[school]` | not a sweep: 144 real hires, 2021-22 to 2025-26 |
| Sec. 110 would have barred 48% of real hires for a median 23 days: 65% at SEC, Big Ten and Notre Dame, 40% elsewhere, the reverse of the model's order | `real_hires` R1, R2 | `real_hires/compare.json` `real[period][tier]["barred_narrow"]`, `model[school]["still_playing"]` | not a sweep |
| With rivals, rich schools hire on Dec 1 as real ones do, and Sec. 110 would bar 39% of all hires (48% in the real seasons) | `4_rivals` V1, V2 | `4_rivals/results.json` `field["Current rules"]["by_tier"]` | tier A by Dec 1 58-70% at every setting; all hires barred 36-44% at 14 of 15 (20% if every coordinator's team is done by Dec 1): `sweep.json` `field_current` |
| Rivals make rich and top schools hire on Dec 1 more often, and take coaches still playing more often | `4_rivals` V2 | `rival_effect["Current rules"][school]["dec1"]`, `["playing"]` | rivals findings 1-2: 15 of 15 |
| Rivals cost every school value, most of it talent | not drawn | `rival_effect["Current rules"][school]["net"]`, `["theta"]` | rivals finding 3: 15 of 15 |
| With rivals the ban still costs every school 0.04-0.07 SD of coaching value on today's calendar, all of it lost time | `4_rivals` V3 | `split["rivals"]["Sec. 110 ban"][school]` | rivals finding 4: 14 of 15 (too close to call if every coordinator's team is done by Dec 1) |
| Limited work for a waiting coach saves 48% to 71% of the ban's cost; half as much work saves 1% to 20% | not drawn | `4_rivals/fix.json` `vs_ban[version][school]["coach"]` | nine versions, each with its offers picked again |
| With a week without a coach at 0.02 SD or more, the ban costs every school 0.03 to 0.14 SD | not drawn | `4_rivals/prices.json` | twelve pairs of prices |
| Hired head coaches are about 0.02 SD better than their records and budgets predict, with or without the Act | not drawn | `4_rivals/who.json` `rules[rule set]["hired"]` | `2_money/available.py`: the sign turns if records are mostly luck |
| With rivals the calendar sections are worth little, and clearly outweigh the ban only at the top school | `4_rivals` V3 | `calendar_effect`, `ban_effect["Calendar sections"]`, `vs_current["rivals"]` | rivals findings 5-6: 15 of 15 |
| With rivals, rich schools offer the $13M salary ceiling under every set of rules; poor and middle offers barely matter and do not always settle | not drawn | `4_rivals/results.json` `info[rules]["offers"]`, `["offer_search"]` | not swept: the sweep holds offers at these |
| With rivals, rich and top schools bid to a salary ceiling of $15M too, and the money rules do not touch the rich school's coaching side at $13M or $15M; at $20M its offer under them keeps going round and they cost it 0.01 to 0.07 SD, depending on where; with no ceiling the bidding settles only under current rules | not drawn | `4_rivals/ceiling.json` `info[ceiling][rules]["offers"]`, `money_rules[ceiling][school]`, `cycle["points"]` | four ceilings, $13M to none (not a sweep of made-up settings) |
| The cap on firing buyouts makes $80M+ schools fire more coaches, and opens more jobs | `5_firing` F2, F3 | `change[case]["Firing cap, current rules"]` | firing findings 1-2: 24 and 23 of 24 |
| With a steady buyout the cap moves the average firing by less than three days | `5_firing` F2, F3 | `...["$80M+ schools"]["mean firing day"]` | firing finding 4: 21 of 24; fails if buyouts drop at the season's end |
| With the season-end drops found in real contracts, by about one day | none | `5_firing/steps.json` `variants[pool]["change"]["Firing cap, current rules"]["$80M+ schools"]` | the same for both sets of contracts |
| Real buyouts almost never drop at the season's end, and all 50 known ones exceed a year of pay | none | `real_hires/contracts.json` `drops`, `years_of_pay` | not a sweep: 50 of 68 contracts |
| Base salary is a small part of most coaches' pay | `real_hires` R3 | `real_hires/contracts.json` `base` | not a sweep: the 23 contracts that split it |
| The ban lowers firings | `5_firing` F3 | `change[case]["Ban, current buyouts"]` | firing finding 5: 24 of 24 |
| The cap does not change the ban's cost to a school | none | `worth_change[case]["Ban's cost: change from the firing cap"]` | firing finding 7: 1 of 24, the rest unclear (too few seasons); the main run, with four times as many, is clear |
| The cap cuts what fired coaches are owed by more than half | `5_firing` F4 | `out[case][rules]["firing"]["All"]["owed_per_year"]` | not tested |
| Buyouts do not bite so hard that they must be found in one year | `5_firing` F5 | `5_firing/payout_check.json` `cases` | not tested |

## Settings that shape the answers

Our modeling choices: a budget helps the current school match offers; fit counts a lot (the school values
talent + 2 × fit); 25% of playoff coaches will leave mid-playoff; one hiring school at a time (pieces
0-3); model only, no behavioral experiment.

Made-up settings that matter most for the main question (the calendar sweep moves each one):

- **A named coach who cannot work yet helps nothing** (`named_helps` = 0). Sec. 110(a) bars him from
  "recruiting or contacting prospective or current student athletes" and from directing staff and roster
  decisions. The sweep tries 0.5 and 1.
- **Recruiting value at stake Dec 2-4** (`esp_loss` = 0.06 SD).
- **Loss if no coach is at work for the whole portal window** (`loss_blind` = 0.30 SD).

**How good the candidates who are not sitting head coaches are** (`out_mu`, piece 4 only) is fitted, not
made up: 0.8, where 28% of the market's hires are sitting head coaches, as in the real seasons. The real
share's 95% interval (21% to 36%) allows 0.5 to 1.0; the rivals sweep runs both ends
(`4_rivals/calibration.json`).

**What a firing buyout costs the school** (piece 5 only) is not known. The main case has boosters and
money the school has no room to spend on players pay first, over 3 years; a harsher case takes every
dollar from players. The buyouts of coaches really fired rule out only that schools must find the whole
sum in one year (`5_firing/payout_check.py`). How often schools fire is fitted, through `keep_extra`, so
the model does not explain it.

**A salary ceiling of $13M a year** (`offer_cap`): no school offers a head coach more than the top of the
USA Today 2026 salary database, which also sets the model's going salaries: Curt Cignetti's $13.025M a
year (Dec 1, 2026). It is our assumption about the coaching market, not a rule in the Act. Without it the
top school's best offer was about $24M, which no school pays; the ceiling stands in for limits the model
leaves out (pay norms, boards, public pressure). It binds only for rich and top schools: the top school
can offer $12.2M (its going salary) or $13M, the rich school $8.3M to $13M. `2_money/ceiling.py` (figure
M9) moves the ceiling from $10M to none: the Act lowers the rich school's offer at every ceiling, and the
top school's only at $20M or more. The "money no object" benchmark in `2_money` has no ceiling, so it
stays an upper bound. `4_rivals/ceiling.py` moves the ceiling to $15M, $20M and none with rivals. At $15M rich and
top schools bid to it and the piece's findings hold. At $20M the same is true without the money rules; under them
the rich school's offer keeps going round, and what they cost its coaching side depends on where it is: 0.01 to
0.07 SD. With no ceiling the bidding settles only under current rules, where the top school reaches the largest offer the
model tries, $36.6M. A higher ceiling buys the rich school little: under current rules its overall value falls 0.03 SD
at $20M and 0.04 with no ceiling (`4_rivals/RESULTS.md`, The salary ceiling).

Three other limits are called caps elsewhere, and none of them is this ceiling: the **revenue-sharing
cap** on direct pay to players (current rules, and Sec. 114(a)), the **donation cap** on coach pay (a
what-if, not in the Act), and the Act's two **buyout limits**: on what a leaving coach owes
(`money_model.house_buyouts`, run in `3_calendar/versions.py`) and on what a fired coach is owed
(`fire_limit` in `5_firing/firing_model.py`).

## License

The code (every `.py` and `.sh` file) is under the MIT License: see [`LICENSE`](LICENSE). The write-ups,
figures, result files and data files (every `.md`, `.png`, `.json` and `.csv` file) are under Creative
Commons Attribution 4.0 (CC BY 4.0): see [`LICENSE-CC-BY.md`](LICENSE-CC-BY.md). Both let anyone reuse the work if they credit it.
