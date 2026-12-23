# Real-hire check: five hiring seasons against the calendar model

Part of the route in `../README.md` (start there). Checks piece 3 (`../3_calendar/`) under current rules.
Files here: `hires.csv`, `postseason.csv` and `calendar.csv` (the data, each row with its source);
`departures.csv` and `fire_buyouts.csv` (when jobs opened and what fired coaches were owed, used by piece 5);
`firing_terms.csv` and `base_salary.csv` (what coaches' contracts say about being fired and about base
salary); `compare.py` → `compare.json` and `hire_days.csv`; `contracts.py` → `contracts.json`; `class_check.py` →
`class_check.json` (late hires and recruiting classes; needs data that is not in the repository); `figures.py` →
`figures/` (R1-R3).

## In one paragraph

Every FBS head-coach hire from 2021-22 to 2025-26 (144 hires) was checked against what the model's
schools do under current rules. The model gets the poorest schools roughly right and the richest schools
wrong. Real SEC, Big Ten and Notre Dame hires came fast: 65% by Dec 1, against 26% for the model's rich
and top schools. Their old teams usually still had a bowl or playoff game left (14 of 16 sitting head
coaches), against 42% in the model. And they came from a wider pool: only 62% were sitting FBS head
coaches, against all of them in the model. So Sec. 110 would have reached real rich schools more often
than the model says, not less: 65% of their hires would have been barred for a while, against the
model's 42%. Schools outside the power conferences would have been reached less often: 40%, against the
model's 78%. They hire many people the ban does not cover: FCS head coaches, position coaches, their own
assistants. Across all 144 hires, 48% would have been barred, for a median of 23 days, and in 33% the ban
would have cost the new school the rest of its early signing period. The likely reason for the gap is the one piece 4 is meant
to add: rivals. Power-conference schools had five or more openings a year (ten in 2025-26), and only one
or two playoff teams a year came from outside those conferences. A real rich school that waits risks
losing its coach to another school. The model's school has no one to lose him to.

## What was collected

- **Hires (`hires.csv`).** Every FBS head-coach hire in Wikipedia's coaching-change tables for the 2021
  to 2025 seasons, 144 in all; interim-only appointments are left out. The hire date is the first public
  report or the school's announcement. 68 of the 144 dates were checked against the coach's own article
  or a school release. 76 are the table's own date: a spot check of 15 found 14 right and one wrong
  (Tony Elliott, Dec 2 → Dec 10, fixed). Each hire's previous job is coded as a sitting FBS head coach, an
  FBS head coach fired earlier that season, an interim head coach, a coordinator, a position coach, an FCS
  head coach, an NFL coach, or someone not coaching (including one high-school coach). Each hire is also
  marked as internal or not.
- **Postseason (`postseason.csv`).** Every bowl, College Football Playoff game and conference
  championship game, 2021 to 2025 seasons, from Wikipedia's season and bowl articles. The five 2021 bowls
  that were canceled are left out.
- **Departures (`departures.csv`).** Every FBS head coach who left a job, for the 2021 season through
  Dec 19, 2026: 170 rows with the date, the reason as Wikipedia's season pages give it, and the coach
  who followed. Each is coded as fired (95), hired as a head coach by another FBS school (46) or other (29:
  retired, resigned, died, or left for another kind of job). The four listed only as "parted ways" are
  coded as fired.
- **Firing buyouts (`fire_buyouts.csv`).** What 26 coaches fired in the 2025 and 2026 seasons were owed, with
  pay, payment terms and whether a new job reduces it, where the reports give them. From news reports, one
  source per row. It is not a random sample: large buyouts get reported and small ones often do not (one row
  is a school outside the power conferences with both numbers known).
- **Firing terms (`firing_terms.csv`).** What each head coach's contract says the school owes if it fires him
  without cause, for the 68 schools of the SEC, Big Ten, ACC and Big 12 and Notre Dame: the share of
  remaining pay, any date on which the amount drops or rises, and the amount owed on Dec 1, 2026. Terms
  were found for 50 schools (SEC 14 of 16, Big Ten 15 of 18, Big 12 13 of 16, ACC 8 of 17). Of the 18
  unknown, 14 are private and need not disclose. Most terms come from news reports of contracts or term
  sheets, some from the contract. Each row gives its sources and how sure the reading is. The file has 82
  rows; the extra ones are coaches fired or replaced in 2025 and 2026, and are not in the counts.
- **Base salary (`base_salary.csv`).** For the same 68 schools, how the contract or the reports split "base
  salary" from other pay. 23 contracts split it, 4 call all of the pay base, in 10 the press calls the whole
  amount base without showing the contract, and 31 are unknown or only partly known.
- **Calendar (`calendar.csv`).** Each cycle's early signing period (with a source), the last Saturday of
  the regular season, and the Army-Navy date. The signing period moved from Dec 15-23 (2021 to 2023) to
  Dec 3-6 (2024 and 2025), close to the model's Dec 2-4.

## How the comparison works

- **Tiers.** Each hire is grouped by the hiring school's conference in the season just played, a stand-in
  for budget. Tier A is the SEC, Big Ten and Notre Dame, set against the model's rich (80th percentile)
  and top (97th) schools. Tier B is the ACC, Big 12 and Pac-12, set against the middle school (50th).
  Tier C is every other FBS school, set against the poor school (20th). Of 136 FBS schools in 2025, 35
  were in each of A and B and 66 in C.
- **Model side.** `compare.py` reruns each school's current-rules search on the same 10,000 seasons as
  `../3_calendar/run.py`, with the offer that run picked. It keeps one thing `results.json` does not: the
  day of the hired coach's last game with his old team. The rerun reproduces `results.json` exactly; the
  script stops if it does not.
- **Sec. 110.** A hire is **covered** if he was a head coach or coordinator (offensive, defensive or
  special teams) at another FBS school that season (Sec. 110(a), (f)(3)). A head coach fired earlier that
  season counts, since he "has served at any point during a competitive season". He is **barred** if his
  old team still had a game left on the day he was hired. The bar on work then lasts through the old
  team's last game (Sec. 110(a), (f)(2)). Until the later of the two schools' last games he also cannot
  coach the new school's games (Sec. 110(c)). The **broad reading** lets that later date stop all work,
  even when only the new school is still playing. Unless a line says otherwise, figures use the narrow
  reading.
- **Comparable years.** Timing compares well only in 2024-25 and 2025-26, when the signing period was in
  early December as in the model. Playoff shares compare only in those two years, the 12-team playoff's
  first two. Both are shown, each labeled.

## Findings

Real shares carry 95% intervals in `compare.json`. Counts are small in tier A (26 hires, 16 of them
sitting head coaches), so read the direction, not the exact size.

**1. The model's candidate pool is too narrow.** In the model every hire is a sitting FBS head coach. In
fact 28% were (40 of 144): 62% in tier A, 32% in B, 15% in C. The largest group is coordinators (53, or
37%), then position coaches (16), FCS head coaches (12), interim head coaches (8), people out of coaching
(7), NFL coaches (5) and head coaches fired earlier that season (3). 17% were internal. Coordinators
matter for the bill: Sec. 110 covers them, and the model leaves them out.

**2. Real schools hire fast, and the richest fastest. The model's richest schools wait.** By Dec 17, 84%
of real hires had been announced: 88% in tier A, 84% in B, 82% in C. Only 12 of 144 came after Jan 3,
and 10 of those were in 2023-24, when Alabama's January opening set off a chain (Washington, then
Arizona, then San Jose State). The model's poor school matches this: 77% by Dec 17, 3% after Jan 3. Its
middle school is slower (56%, 11%). Its rich and top schools are much slower: 37% by Dec 17, 27% after
Jan 3. They wait to see how playoff coaches do. Real tier A schools hired 65% of their coaches by Dec 1
(17 of 26); the model's did 26% (R1).

**3. Real rich schools hire coaches whose teams are still playing.** Among sitting head coaches, 14 of 16
tier A hires came from a team that still had a bowl or playoff game, against 42% in the model. For tier
C the model is close: 10 of 12, against 78%.

**4. Real rich schools hire fewer playoff coaches and fewer coaches from poor schools.** In the two
12-team years, 3 of 8 tier A head-coach hires came from playoff teams, against 75% in the model. Over
all five years, 9 of 16 came from tier C schools, against 80-84% in the model. Tier B shows the same
pattern: 6 of 12 came from tier C, against 96%. Real power schools also hire sitting head coaches from
each other (Kelly, Notre Dame to LSU; Kiffin, Ole Miss to LSU; Campbell, Iowa State to Penn State;
Whittingham, Utah to Michigan). The model's playoff is not the cause. About 2 of its 12 playoff teams a
season come from the bottom half of budgets, close to the real 1 or 2. The cause is scarcity. In
2025-26 tier A had ten openings and two playoff coaches from outside the power conferences. Both went
to tier A schools (Sumrall, Tulane to Florida; Chesney, James Madison to UCLA). The model has one hiring
school, so the scarce coaches are always there for it.

**5. Sec. 110 would have reached real hires about as often overall, but in the opposite pattern.** Under
current rules, 58% of the 144 hires were people Sec. 110 covers. 48% (69) were hired while their old team
still had a game, so the ban would have barred them; under the broad reading the figure is 50% (72). The
median bar is 23 days (longest, 41). 33% (48) were hired with signing days still to come and would have been
barred through the last of them. Coaches hired after signing closed are not counted, since they missed it
anyway. In 2024-25 and 2025-26, with the signing period in early December, the figure is 26% (16 of 61).
(Broad reading: 23 days, 35% and 30%.) By tier:

| Tier | Real: barred | Real, 2024-26 | Model: barred (old team still playing) |
|---|---|---|---|
| A: SEC, Big Ten, Notre Dame | 65% (17 of 26) | 73% (8 of 11) | 42% (rich and top) |
| B: ACC, Big 12, Pac-12 | 53% (20 of 38) | 64% (9 of 14) | 59% (middle) |
| C: every other FBS school | 40% (32 of 80) | 33% (12 of 36) | 78% (poor) |

The model's ordering is the reverse of the real one. Rich and top schools in the model often wait past
their coach's last game anyway, so the ban rarely binds for them; real ones do not wait. Tier C schools
hire many people the ban does not cover: 49% of their hires were internal, position coaches, FCS head
coaches, NFL coaches or out of coaching. Conference title games add no barred hires: every barred hire's
old team also had a bowl or playoff game left, except three hired in November with regular-season games
left (Helton, Kill, Don Brown). R2 shows each barred hire from 2024-25 and 2025-26 and how long the bar
would have lasted.

## What the contracts say

Two questions from piece 5 turn on contracts: do firing buyouts drop at the season's end, and what is the
"base salary" the Act's limit is measured by? Numbers are in `contracts.json`.

**6. Buyouts almost never drop on a set date.** None of the 50 known contracts had a sizable drop by Dec 15,
2026, and one had one at the end of the 2026 season (Houston, on Dec 31, from $19.0M to about $5.4M, on a
single weak source). Over all their seasons the contracts have 10 drops of 5% or more in 254 season ends, 3.9%
a year, with a median size of 25%. They sit in 8 contracts: Clemson (2), Tennessee (2), Cincinnati, Houston,
Arizona, Georgia, Oklahoma State and Oklahoma. Most contracts owe a flat share of whatever pay remains, which
runs down month by month and gives a school no date to wait for. Of the 46 that state a share, 12 owe all of
it, 24 owe 75-99%, and 10 owe less (lowest, West Virginia's 50%).

**7. Every known contract owes more than a year of pay.** The median is 3.2 years of average pay in the SEC and
Big Ten (29 contracts) and in the ACC and Big 12 (21). So the Act's limit would bind on all 50 if they were
signed under it, even at its most generous reading.

**8. "Base salary" is a small part of most coaches' pay (R3).** In the 23 contracts that split it, the median
base is 8% of total pay. It is under 10% in 14 and over 50% in 6. For the 21 coaches with both numbers known,
schools owed $673M on Dec 1, 2026. A year of all their pay is $172M. A year of their base pay is $40M. The Act
does not define the term, so which of the last two is the limit is a legal question, and parties to future
contracts can choose the label.

## What lost time is worth

The rivals model puts two prices on the time the ban takes. A week without a working coach costs 0.02 SD of
coaching talent, and missing the whole December signing period costs 0.06 SD. Both were my assumptions, and no
study measures either one. This section says what indirect evidence allows. It bounds the prices loosely and
does not establish them, so the ban's cost should be read across the whole range in `../4_rivals/prices.json`.

**Turning places into SD.** This takes two steps, and neither is measured directly.

- *Places to points.* Pifer and Huml (2019) find that each national place a recruiting class loses costs 0.039
  to 0.045 points of team rating once that class are juniors. In their model of win share, which also controls
  for teams drifting back to average, the link between classes and results is not significant.
- *Points to coaching talent.* One SD of coaching talent is worth somewhere between 3.5 and 6.2 points of team
  rating a season. Berry and Fowler (2021) find that coaches explain 0.294 of the variation in a season's scoring
  margin. That gives 3.5 or 4.6 points, depending on how the spread of a school's own ratings is measured (6.5
  or 8.5 points). The model's own settings give 6.2. The model's figure of 53% for talent is a share of a
  record built over several seasons, so it is not directly comparable with their 29% for one season.

**The signing period.** `class_check.py` compares each new coach's first high school class with the school's
previous two, for 139 of the 144 hires.

| Comparison | Places lost | 95% range |
|---|---|---|
| New coach, against teams that kept theirs | 12.4 | 8.0 to 16.8 |
| Hired before signing opened (85) | 9.2 | 3.4 to 15.0 |
| Hired on or after the first day (54) | 17.6 | 11.5 to 23.6 |
| The gap between those two | 8.4 | 0.2 to 16.6 |
| The same gap among hires only, with the school's tier controlled | 5.6 | -4.5 to 15.7 |
| The gap if "late" starts one, two or three days after the first day | 6.8, 8.6, 8.9 | -1.5 to 17.3 |
| Hires only, missing the whole period against none of it | 6.0 | -3.8 to 15.8 |
| The same, for the 108 whose job was open before signing began | 3.6 | -8.8 to 16.1 |

Late hires do sign weaker classes, but most of these ranges include zero. The last row is the closest to what the
ban does, because it leaves out jobs that opened too late for anyone to fill in time, and it is the least
certain. Schools that hire late may also differ in ways this does not control for.

A gap of 3.6 to 8.4 places is worth about 0.02 to 0.11 SD in that class's junior season. Freshmen play less, so
the cost next season is probably lower. The average drop in Pifer and Huml (3.7 places, before the December
period existed) gives 0.02 to 0.05. So 0.06 is possible, a lower price is just as possible, and zero cannot be
ruled out.

**The week.** Here there are only bounds. Pifer and Huml find that a change of coach has no clear average effect
in the first season (0.93 points up, with a standard error of 0.69). If the low end of that range came entirely
from three weeks with no coach, a week would cost 0.02 to 0.04 SD. The data here cannot settle it: next
season's rating is 3.3 points lower after a late hire, with a standard error of 2.8.

**What follows.** `../4_rivals/prices.py` reruns the ban with the week at 0, 0.02 and 0.05, and the signing period
at 0, 0.02, 0.06 and 0.10. With the week at 0.02 or more, the ban costs every school 0.03 to 0.14 SD, whatever the
signing period is worth. With the week at 0 the cost is smaller, and at the rich school it cannot be told from
zero. With both at 0 the ban costs nothing.

Sources: [Berry and Fowler 2021](https://doi.org/10.1126/sciadv.abe3404);
[Pifer and Huml 2019](https://doi.org/10.3233/jsa-190362), Tables 5, 6, 9 and 10.

## What this means for the model's answers

This check compared the hires with piece 3, where one school searches alone. It pointed to three gaps, and piece 4
(`../4_rivals/`) fills each one.

- **Rich schools really hire early, from teams still playing.** Piece 3's rich school waits. With rivals the
  model's rich and top schools hire by Dec 1 62% of the time (real 65%), and the ban costs them 0.05 and 0.07 SD,
  about what piece 3 found.
- **Poor schools can hire people the ban does not reach.** Piece 3's poor school could hire only sitting head
  coaches. With other candidates and rivals the ban costs it 0.04 SD instead of 0.10.
- **The ban may change whom schools hire, not only when.** In piece 4 it does, a little: people the ban does not
  reach go from 46% to 50% of hires.
- **The model may still understate how often the ban bites.** It would bar 39% of piece 4's hires, against 48% of
  the real ones.
- **Directions, not sizes.** This check compares who and when, not value. It does not test the model's
  talent, roster or money terms.
- **The buyout limit changes how many coaches are fired more than when.** Schools with a steady buyout have
  no reason to wait for a date, so there is nothing for the limit to undo (`../5_firing/RESULTS.md`, "When
  the cap does move the dates").

## What the check does not test

- Pay and offers (not collected).
- How good the hires turned out to be.
- The ban itself: no hire in the data was made under it.
- When each job opened. The model's search starts on Dec 1 for every school. Real openings range from
  September firings to February departures, and one hire can open another job. The dates are in
  `departures.csv`; piece 5 (`../5_firing/`) uses them, and this check does not.

## Limits

- The list comes from Wikipedia's tables, checked against coaches' articles and school releases; no
  independent list was checked.
- A hire date is an announcement or first report. An agreement can come a day or two earlier.
- Conference is a rough stand-in for budget, and conference membership changed over these years. Washington
  State and Oregon State, the two schools left in the Pac-12 in 2024-25 and 2025-26, are counted in tier B.
- A team without a postseason game counts as playing until the last Saturday of November. That date may
  run a day or two past a team's real last game. Exceptions: Army and Navy play until their game, and USC
  in 2021 until Dec 4, when its game with Cal was made up (usctrojans.com, Nov 9, 2021). Teams whose
  2021 bowl was canceled, or who withdrew from one, count as done after their last game played.
- Reading of Sec. 110. "Run game" and "passing game" coordinators are counted as position coaches, though
  the definition's "including" could reach them (Stan Drayton, Dell McGee). FCS head coaches are not
  covered, since the section applies only to FBS schools (Sec. 110(e)). Internal hires are not covered,
  since the section bars work "for another institution".
- From 2021-22 to 2023-24 the playoff had 4 teams and signing came in mid to late December, so those
  years compare less well on timing and playoff shares.
- Firing terms and base salary rest mostly on press reports, with the private schools largely missing. The
  weakest are Houston's drop (one source; another reads the clause differently), Missouri's (left unknown,
  because reports conflict) and LSU's $400,000 base (one source).
- The 2026-27 hiring season now under way is not included; for one case from it (Dickert, Wake Forest
  to Michigan), see `../3_calendar/RESULTS.md`, "Real-world check".

## Files

- `hires.csv`: one row per hire. Columns: the hiring school and conference, the hire date, the previous
  job (team, conference, title, and a code in `prev_kind`), `internal`, `date_check` (`checked` against
  the coach's article or a release; `table` = the table's own date), and the source.
- `departures.csv`: one row per departure. `fire_buyouts.csv`: one row per fired coach with a reported buyout.
- `firing_terms.csv`: one row per contract. `drops` lists each date on which the amount owed changes and by how
  much; `first_season` and `last_season` give the season ends it covers. `base_salary.csv`: one row per school.
- `postseason.csv`: every bowl, playoff and conference title game, 2021 to 2025 seasons.
- `calendar.csv`: signing periods (with sources), regular-season ends, Army-Navy dates.
- `compare.py` → `compare.json` (real and model measures; real shares with 95% Wilson intervals) and
  `hire_days.csv` (each hire with its tier, day, old and new schools' last games, Sec. 110 coverage,
  bar and delay).
- `contracts.py` → `contracts.json` (the counts and medians in findings 6-8). It takes a second and needs no
  model run.
- `class_check.py` → `class_check.json` (hire dates against first recruiting classes). Its two input files are
  not in the repository, because their owners state no license to republish; the script says where to get them.
- `figures.py` → `figures/R1_model_vs_real.png` (seven measures by tier, real against model),
  `figures/R2_sec110_delays.png` (each 2024-25 and 2025-26 hire Sec. 110 would have barred) and
  `figures/R3_base_salary.png` (owed if fired, one year of all pay and one year of base, 21 coaches).
