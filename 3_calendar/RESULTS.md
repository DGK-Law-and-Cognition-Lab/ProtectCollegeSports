# Piece 3, calendar: the real 2026-27 dates and the coaching ban

Part of the route in `../README.md` (start there). Built on the money piece (`../2_money/`). Files here: `calendar_model.py` (the model and the 11 scenarios), `findings.py` (the findings the sweep tests), `run.py` → `results.json`, `sweep.py` → `sweep.json`, `versions.py` → `versions.json` (the whole Act: the Senate's first version, and the House version, which became the final Act), `figures.py` → `figures/` (C1-C7). Why the ban costs what it does, as a formula: `../analytic/ANALYTIC.md`.
All sizes come from **made-up settings**. Read the directions and rough sizes, not the exact numbers.

## In one paragraph

On the real 2026-27 dates, the coaching ban (Sec. 110) lowers the value of every school's hire by about
0.07 to 0.11 SD. It does this mostly by delaying when the new coach can start work. The hire's talent
does not move for poor and middle schools and falls by only about 0.02 SD for rich and top schools.
For rich and top schools most of the cost disappears if the season ends by Jan 8 or the portal opens
after the final. For poor schools almost none of it does, and for middle schools about a third to a half
does. Poor schools' coaches mostly come from bowl teams, and under the ban a bowl coach misses the
Dec 2-4 signing period whatever the playoff schedule. So the gap memo's claim holds only for schools that
hire playoff coaches: a binding calendar removes the part of the ban's cost that comes from the playoff,
and nothing else. Counting the whole Act (the ban, the bill's own calendar sections and its money rules),
the rich and top schools gain 0.24 and 0.41 SD and the poor school still loses 0.07; the House version,
which both chambers have now passed, gives nearly the same answer (finding 9).

**Changed Dec 15, 2026.** Two changes, both approved by David:
(1) a coach who is named but cannot work yet now gives no help (`named_helps` = 0, was 0.5), because
Sec. 110(a) bars him from "recruiting or contacting prospective or current student athletes" and from
directing staff and roster decisions; (2) each school now picks its coach offer separately under every
scenario (rule 5 in `../README.md`), on 3,000 tuning seasons kept apart from the 10,000 scored ones.
The first change raised the ban's cost from 0.05-0.07 to 0.07-0.11 SD and made the ban move hiring
later again (finding 2). The second changed little: offers are the same in most scenarios, and where
they differ the value curve is flat. The Dec 14 numbers are in `../archive/`.

**Changed later on Dec 15, 2026: a $13M salary ceiling on offers**, the most any coach is paid today
(approved by David; an assumption about the market, not part of the Act). Without the ceiling the top
school offered about $24M. Now the top school offers $13M
(1.06 times its going salary) in every scenario, and the rich school $12.45M or $13M ($8.3M under the
Act). Poor and middle schools are unchanged. For the top school, the ban now costs 0.070 SD (was 0.082),
a later calendar gains less (Jan 8 end +0.12, was +0.14; portal after final +0.14, was +0.18), and the
Act as written gains more (+0.18, was +0.15), because the Act no longer changes its offer. Results
without the ceiling are in `../archive/v4-before-offer-cap-2026-12-15.zip`.

**Corrected Dec 14, 2026, after an outside review (Codex).** Five fixes changed these results:
(1) the school no longer sees playoff results before they happen; (2) the rule for when to stop waiting
now also sees the best coaches still playing; (3) a day with nobody to hire can no longer count as a
hire; (4) the money rules are scored from one starting point; (5) every scenario now uses the same
simulated seasons, so each difference has a 95% margin. The old "budget gap" finding was dropped; it
was not checked after the fixes.

## Terms used here

- **Hiring school / hirer**: the school looking for a head coach. Four budgets: Poor (20th percentile of
  FBS budgets), Middle (50th), Rich (80th), Top (97th, Michigan-like).
- **Talent**: the coach's true skill, in standard deviations (SD) of coaching skill across FBS. 0.1 SD
  is a small but real difference.
- **Overall value of the hire**: talent, plus what the hire does to the roster (players kept, players
  brought in through the portal, players who follow the coach), plus recruiting, minus money and other
  costs, all in the same SD units.
- **Best plan**: the hiring rule that gives the highest expected overall value: each day, hire the best
  available candidate or wait, looking ahead to what later days will reveal.
- **Value of waiting**: overall value under the best plan minus overall value from hiring the best
  candidate on Dec 1.
- **Sec. 110 (the coaching ban)**: a head coach or coordinator who coached an FBS team this season may
  not do head-coach work for another FBS school until his old team's season ends, postseason included
  (110(a), (f)(2)). He may not coach the new school's *games* until the later of the two seasons ends
  (110(c)). In the model, hiring is allowed but the start of work is delayed to the old team's last game.
- **Jan 8 end**: the Act's target that the season end by Jan 8 (Sec. 206). In the model a made-up
  compressed bracket: first round Dec 19, quarterfinals Dec 26, semifinals Jan 1, final Jan 8.
- **Portal after final**: the portal window opens the day after the national final and lasts 14 days,
  as Sec. 117's "after the last competition" wording would allow.
- **Early signing period (ESP)**: Dec 2-4, when most of the high school class of 2027 signs.

## Dates used, and where each came from

| Event | Date in the model | Source |
|---|---|---|
| Early signing period | Dec 2-4, 2026 | Front Office Sports, Dec 2, 2026 |
| Conference title games | Dec 4-5 | fbschedules.com |
| Playoff first round | Dec 18-19 (model uses Dec 19) | NCAA.com, Dec 10, 2026 |
| Quarterfinals | Dec 30 and Jan 1 (model uses Jan 1) | NCAA.com, Dec 10, 2026 |
| Semifinals | Jan 14-15 (model uses Jan 15) | NCAA.com, Dec 10, 2026 |
| Final | Jan 25, Las Vegas | NCAA.com, Dec 10, 2026 |
| Non-playoff bowls | 36 FBS bowls, Dec 15 to Jan 2, on their real dates | NCAA.com, Dec 13, 2026 |
| Winter portal window | Jan 4-13, 2027 (10 days from the first business day after Jan 1) | NCAA.org, Oct 7, 2026 |
| Window after a head coach change | 15 days, starting 5 days after the hire | Front Office Sports, Oct 8, 2025 (news report; not found on an NCAA page) |
| Window for playoff players | 5 days after their last game | Front Office Sports, Oct 8, 2025 |
| Sec. 110 text | Senate text, Sept 17, 2026 | congress.gov PDF |

## What changed from the money version

1. Time is counted in days from Dec 1, 2026, with each real event on its own day, instead of six
   stylized weeks.
2. A coach can be hired on one day and start work on a later day. Under current rules he starts the
   day he is hired. Under Sec. 110 he starts after his old team's last game. (A setting can
   also make him wait for the hiring school's own last game; the main runs take that season as over.)
3. Coaches of the 72 bowl teams (not just the 12 playoff teams) are tied to their old team until
   their bowl date.
4. A new term for recruiting: a coach who is not at work during Dec 2-4 loses part of that class
   (made-up size 0.06 SD at most).
5. A coach who is named but cannot work yet gives no help (`named_helps` = 0; see above). The sweep
   tries half and full help.

## Findings

Numbers are changes in overall value from current rules, in SD, with a 95% margin. Every scenario uses
the same 10,000 simulated seasons per school. The margin covers simulation noise only, not the made-up settings.

| Scenario | Poor | Middle | Rich | Top |
|---|---|---|---|---|
| Sec. 110 ban | -0.105 ± 0.004 | -0.071 ± 0.006 | -0.069 ± 0.008 | -0.070 ± 0.008 |
| Jan 8 end | +0.017 ± 0.002 | +0.053 ± 0.005 | +0.107 ± 0.009 | +0.117 ± 0.009 |
| Sec. 110 + Jan 8 end | -0.079 ± 0.005 | +0.005 ± 0.007 | +0.083 ± 0.010 | +0.090 ± 0.010 |
| Portal after final | +0.018 ± 0.003 | +0.061 ± 0.005 | +0.131 ± 0.010 | +0.141 ± 0.010 |
| Sec. 110 + portal after final | -0.077 ± 0.005 | +0.015 ± 0.008 | +0.118 ± 0.011 | +0.127 ± 0.011 |
| Jan 8 end + portal after final | +0.022 ± 0.003 | +0.071 ± 0.006 | +0.158 ± 0.010 | +0.167 ± 0.011 |
| All three | -0.073 ± 0.005 | +0.030 ± 0.008 | +0.149 ± 0.011 | +0.157 ± 0.011 |
| December portal (Dec 8-17) | -0.053 ± 0.006 | -0.076 ± 0.012 | -0.095 ± 0.012 | -0.101 ± 0.012 |
| Portal one week later (Jan 11-20) | +0.005 ± 0.001 | +0.012 ± 0.003 | +0.024 ± 0.005 | +0.024 ± 0.005 |
| Act as written (Sec. 110 + money rules)* | -0.105 ± 0.004 | -0.071 ± 0.006 | +0.064 ± 0.011 | +0.184 ± 0.008 |

\* Scored from the same starting point as current rules: what the school could pay players under today's
rules. The money rules do not touch poor and middle schools, so their row equals the ban's.

Each school's offer: poor 2.5 times its going salary ($2.9M) and middle 1.5 ($5.2M) in every scenario
(1.25 for middle with a December portal); rich $12.45M (1.5 times) under current rules and $13M (the ceiling)
in every other scenario but the Act, where it offers $8.3M (1.0); top $13M everywhere, the ceiling.

1. **The ban alone costs every school 0.07 to 0.11 SD** (figure c3), the poor school most. The cost is
   mostly time, not talent: the hire's talent does not move for poor and middle schools and falls by
   about 0.02 SD at rich and top schools. Under the ban 71% of the poor school's hires and 25% of the top
   school's cannot start work the day they are hired (figure c5), so they miss the signing period and
   the school goes longer without a coach. At the top school, 23% of hires start after the portal opens
   (18% under current rules).
2. **The ban moves hiring later** (figure c2). The poor school hires on Dec 1 in 73% of searches under
   current rules and 43% under the ban; the top school in 26% and 11%. The average hiring day moves from
   Dec 8 to Dec 14 (poor) and from Dec 24 to Dec 30 (top). Hires in the middle of a coach's playoff run
   fall from 18% to 10% at the top school. The reason: a named coach who cannot work yet gives no help,
   so naming him early buys nothing, and waiting shows more results. The Dec 14 version, with half help,
   found almost no shift (73% to 66%).
3. **The ban does not push schools away from playoff coaches.** It moves them slightly toward them, by 2
   to 4 points (poor school 25% to 27%, top school 76% to 80%), because under the ban a bowl coach must
   wait too. The gap memo predicts the opposite.
4. **A later calendar helps rich and top schools most** (figure c3). Ending the season Jan 8 gives the
   top school +0.12 SD and opening the portal after the final +0.14; doing both gives +0.17. The rich
   school gains about as much. The poor school gains about +0.02 from each. Almost half of the top
   school's gain is talent (+0.06 to +0.07 SD): it can wait for the best playoff coaches and still have
   them in place for the portal.
5. **A binding calendar removes the ban's cost mainly for rich and top schools** (figure c4). The ban's
   cost on each calendar:

   | Calendar | Poor | Middle | Rich | Top |
   |---|---|---|---|---|
   | Real | -0.105 ± 0.004 | -0.071 ± 0.006 | -0.069 ± 0.008 | -0.070 ± 0.008 |
   | Playoff ends Jan 8 | -0.097 ± 0.004 | -0.048 ± 0.005 | -0.024 ± 0.005 | -0.027 ± 0.005 |
   | Portal after final | -0.095 ± 0.004 | -0.046 ± 0.006 | -0.013 ± 0.005 | -0.015 ± 0.004 |
   | Both | -0.095 ± 0.004 | -0.040 ± 0.005 | -0.009 ± 0.004 | -0.010 ± 0.004 |

   The poor school's cost falls by only 0.01. Its hires are mostly bowl coaches, whose bowls end by Jan 2
   on every calendar, so moving the playoff or the portal does not change when they can start. What the
   ban costs it is the signing period, which no calendar here moves. The middle school, which hires
   playoff coaches about half the time, keeps 55-70% of its cost. `../analytic/ANALYTIC.md` derives
   this split from the delay formula.
6. **Moving the portal to December hurts every school** (-0.05 to -0.10). Hirers cannot then have a
   playoff coach in place for the portal, so they settle for less talent. Moving it one week later helps
   a little (+0.005 to +0.024).
7. **The Act as written is a gain for rich and top schools on these settings, for one school whose rivals
   do not respond.** The retention fund improves the money term by about 0.18 SD (rich) and 0.26 SD
   (top), which outweighs the ban's cost. The rich school chooses a smaller coach offer ($8.3M, from
   $12.45M), so its hire's talent falls 0.07 SD. The top school keeps its offer at the $13M ceiling, so its
   hire's talent falls only 0.02 SD (the ban's delay) and it keeps nearly all of the fund's value.
   Whether the gain survives when
   every school uses the fund needs several schools competing (piece 4). The fund is modeled as money
   for any player; Sec. 114(a)(2) limits it to keeping current players, so the gain is probably
   overstated. "The Act as written" here is the ban plus the money rules on today's calendar: it leaves
   out the bill's own calendar sections (Secs. 206 and 117). Finding 9 runs the whole Act, in the
   Senate's first version and in the House version, which is the final Act.
8. **Waiting is worth a lot, and more under the ban.** The best plan beats hiring on Dec 1 by 0.08
   (poor) to 0.14 SD (rich and top) under current rules, and by 0.11 to 0.21 under the ban. Rich and top
   schools hire after the portal closes (after Jan 13) in about a sixth of searches (17% and 18%),
   taking a semifinal or final loser and giving up some roster value for talent.
9. **The whole Act: the Senate's first version and the final Act** (figure c7; `versions.py` →
   `versions.json`). The House passed the bill with changes on Dec 15, 2026, and the Senate accepted them on
   Dec 19-20, so "House" below means the final Act. The changes: a buyout limit (new Sec. 114(e)(3): under one
   year's base salary at schools with over $80M in athletics revenue) and a delay of the pay rules to
   Jan 1, 2028. `versions.py` runs the whole Act in each version on the same seasons as `run.py`; the
   four scenarios both scripts run match exactly. Net value against current rules, SD:

   | Version | Poor | Middle | Rich | Top |
   |---|---|---|---|---|
   | Senate: ban + Jan 8 end + portal after final + money rules | -0.073 ± 0.005 | +0.030 ± 0.008 | +0.238 ± 0.011 | +0.408 ± 0.011 |
   | House, from 2028: the same + buyout limit | -0.061 ± 0.006 | +0.038 ± 0.009 | +0.237 ± 0.013 | +0.415 ± 0.012 |
   | House, from 2028, if the conferences do not take up the calendar sections: ban + money rules + buyout limit | -0.097 ± 0.005 | -0.068 ± 0.006 | +0.064 ± 0.011 | +0.189 ± 0.009 |
   | House, before 2028: ban + calendar sections + buyout limit, no money rules | -0.061 ± 0.006 | +0.038 ± 0.009 | +0.155 ± 0.012 | +0.157 ± 0.012 |
   | House, before 2028, if the calendar sections are not yet in force either | -0.097 ± 0.005 | -0.068 ± 0.006 | -0.073 ± 0.009 | -0.069 ± 0.009 |
   | For comparison: "Act as written" (finding 7: ban + money rules, today's calendar) | -0.105 | -0.071 | +0.064 | +0.184 |

   - The whole Act helps rich and top schools far more than finding 7 says: +0.24 and +0.41 SD. Two parts
     add up: the calendar sections (with the ban, +0.15 and +0.16) and the retention fund on top of them
     (+0.09 and +0.25).
   - The poor school still loses 0.06 to 0.07 SD, and the middle school gains a little (+0.03 to +0.04).
     The calendar sections cannot move the Dec 2-4 signing period past the bowls, and the fund adds room
     above the revenue-sharing cap, which poor and middle schools' budgets do not reach.
   - The buyout limit, on what a coach owes when he leaves, barely matters. It changes any school's value by 0.012 SD or less in every
     combination, and the ban's cost by -0.006 to +0.005 (within the margins). It helps the poor school
     most (+0.006 to +0.012): coaches leaving $80M+ schools get cheaper to hire. The model reads the limit
     generously, as one year of the coach's whole pay; the bill says base salary, often only part of it.
     So each limited run was repeated with no buyout at all at $80M+ schools, the most any reading could
     do: value then moves by 0.021 SD or less, and the ban's cost by at most 0.005.
   - Under the whole Act the rich school's offer is not pinned down: $10.4M in the Senate version, $8.3M
     in the House version, $13M with no buyouts. Its offer sizes are within 0.02 SD of each other in
     value, so a small change tips the pick. Its hire's talent moves with the pick (by up to 0.08 SD); its
     overall value barely does (+0.24 to +0.26).
   - Before 2028 in the House version, rich and top schools still gain (+0.16) if the calendar sections are
     in force, from the calendar alone. If they are not, every school loses 0.07 to 0.10 SD, as under the
     ban alone. These rows have no fund: the House delays the Act's ban on paying above the cap,
     which the fund is an exception to, and keeps the settlement's limit in force (see Limits). In
     practice the only hiring season before 2028 is this winter's, whose playoff and portal dates are
     set, and the buyout limit does not reach contracts already signed. So for this winter the final
     Act is the ban alone (-0.105, -0.071, -0.069, -0.070).
   - **The coaching side and the money, apart** (`split` in `versions.json`, added Dec 17). Each change
     against current rules splits exactly into the hire's talent, its roster effect (recruits and players
     gained or lost, mostly by when the coach starts; the key is `timing`) and money (the coach's pay,
     net of the fund's room to pay players). Talent plus roster is the coaching side. The fund improves
     no school's coaching side; its whole gain is money: +0.12 to +0.18 SD for the rich school and
     +0.25 for the top school. It lowers the rich school's coaching side, because that school moves money
     from its coach to its players: on today's calendar -0.111 against the ban's -0.069; with the
     calendar sections +0.114 (Senate) or +0.062 (House) against +0.155. The ban's cost is almost all
     roster: talent moves 0.02 SD or less.
   - All for one school whose rivals do not respond (piece 4). The fund is modeled as money for any
     player, so its part of the gain is probably overstated.

## Which findings hold (robustness)

See `sweep.json` and figure c6. Each of eight made-up settings was moved to two other values, one at a
time, for 17 settings in all (the default counted once), with 5,000 seasons per cell for the Poor,
Middle and Top schools. At every setting each school re-picks its offer. Every scenario uses the same
simulated seasons. A finding **holds** at a setting if every comparison it makes is above zero by more
than its 95% margin, and is **unclear** if not (no finding was reversed anywhere).

| # | Finding | Holds |
|---|---|---|
| 1 | Sec. 110 lowers value for poor, middle and top schools (real calendar) | 17 of 17 |
| 2 | Ending the playoff Jan 8 raises value for the top school | 17 of 17 |
| 3 | The ban costs the top school less if the playoff ends Jan 8 | 16 of 17 (unclear when a mid-playoff hire costs 0.35 under current rules) |
| 4 | The ban costs the top school less if the portal opens after the final | 17 of 17 |
| 5 | Portal after the final helps the top school more than the poor school | 17 of 17 |
| 6 | The ban makes waiting worth more to the top school | 17 of 17 |
| 7 | Under the ban the poor school hires more playoff coaches | 17 of 17, but by only 1 to 3 points |

Finding 3 goes unclear only where a mid-playoff hire costs 0.35 under current rules. The ban then
costs the top school just 0.04 SD, because it spares the school that cost, so there is little left for a
Jan 8 end to remove (0.011 ± 0.014).

The directions hold; the sizes depend on the made-up settings.
- **Help from a named coach who cannot work yet** matters most. With none (the default) the ban costs
  0.10 (poor), 0.08 (middle) and 0.06 SD (top) in the sweep. With half help (the Dec 14 default) it
  costs 0.07, 0.05 and 0.05; with full help, 0.04, 0.03 and 0.01.
- **Recruiting value at stake Dec 2-4** matters next, most for poor and middle schools. With none, the
  ban costs them 0.06 and 0.05 SD; with a large stake (0.15), 0.18 and 0.14.
- **For the top school**, the ban's cost runs from 0.01 SD (full help from a named coach) to 0.14 SD
  (75% of playoff coaches willing to leave mid-playoff).
- The hiring school's own bowl date barely matters for the top school, because the old team's last
  game usually binds first. A poor school whose own season runs to Jan 2 pays 0.12 SD instead of 0.10.

The first version's seed checks (`check_seeds.py` and its outputs) are in `../archive/v3-after-codex-fixes-2026-12-14.zip`.

## Real-world check

Michigan agreed to hire Jake Dickert from Wake Forest on Dec 10-11, 2026, and he will not coach
Wake's Rose Bowl on Jan 1. Under current rules he can work for Michigan now, before the Jan 4-13
portal window. Under Sec. 110 he could not do head-coach work for Michigan until Wake's playoff run
ends: Jan 1 at the earliest, Jan 25 if Wake reaches the final, which would be after the portal
window closes. That is the case the model's top school faces in almost a quarter of its hires under
the ban (23% start after the portal opens).

All 144 FBS head-coach hires from 2021-22 to 2025-26 are checked against this piece's current-rules runs
in `../real_hires/RESULTS.md`. Real SEC, Big Ten and Notre Dame schools hire faster than the model's rich
and top schools, and from a wider pool. Sec. 110 would have barred 65% of their hires, against the 42% the
model implies. Schools outside the power conferences come closer to the model's poor school.

## Limits

- All sizes rest on made-up settings (listed in `calendar_model.py`, `CalParams`, and the earlier
  pieces' settings).
- One hiring school at a time. Schools do not compete for the same coach; that is piece 4.
- Coordinators are covered by Sec. 110 but not modeled.
- The Jan 8 bracket is made up; the Act gives a target date, not a schedule.
- Each playoff round uses one day (the later day of the round).
- Conference title games for teams outside the playoff are not modeled.
- The 15-day window after a coaching change comes from a news report; I did not find it on an
  NCAA page.
- Spring enrollment and the spring portal are not modeled, so "portal after final" leaves out any
  cost of a late window for players who want to enroll for spring.
- Secs. 110, 117 and 206 were read in the Senate-passed text (Dec 17). Neither calendar section orders a
  calendar. Sec. 206 makes ending the season by Jan 8 ("to the extent practicable") a condition of the 1961
  limit on showing NFL games near college games on fall Friday nights and Saturdays (15 U.S.C. 1293). It
  is not a condition of the colleges' own exemption for pooled TV deals (new Sec. 1(b) of the 1961 act,
  added by Sec. 202). Sec. 117 lets an athletic association enforce a transfer window of 2 to 5 weeks that
  starts after the sport's last game, and Sec. 118 shields such rules from antitrust suits. Sec. 118(c)
  gives that shield only to an association with rules implementing every section on a list that includes
  110 and 117, so an association that wants the shield has a strong reason to adopt a Sec. 117 window.
  What "implementing" asks of a section that says "may" is open. The "Jan 8 end" and "portal after final"
  calendars are what happens if the conferences take them up.
- The final Act's buyout limit is modeled as one year of the coach's whole salary at schools above the 50th
  budget percentile (the model's stand-in for $80M in athletics revenue), applied to every contract as if
  all had been rewritten. The bill says base salary and reaches new contracts; finding 9's bound (no
  buyouts at all) covers any tighter reading. The same rule also limits what a school owes a fired
  coach. This piece has no firing; piece 5 (`../5_firing/`) adds it.
- The House's 2028 delay (new Sec. 123(d), read in the House-passed text on Dec 17) names only the Act's
  ban on paying players above the cap (114(a)(1)(A)) and the third-party certifications (114(c)), and says
  nothing in it affects the settlement's Benefits Pool Limit. It does not name the fund, but the fund is an
  exception to that ban, and the Rules Committee describes the amendment as delaying "the revenue share cap
  and retention fund". The "before 2028" runs have no fund. A reading under which the fund alone overrides
  the settlement's limit before 2028 would make them match the "from 2028" runs. The fund's nine years
  still count from enactment, so in the House version it runs about eight.
- Margins are 95% and cover simulation noise only, not the made-up settings. Compare two scenarios with
  their paired margins (`vs_current` and `ban_effect` in `results.json`), not by subtracting rows.

## Files

- `calendar_model.py`: the day-by-day model and the 11 scenarios.
- `run.py` → `results.json`: main runs (10,000 seasons per cell, the same seasons in every scenario; each
  school's offer picked on 3,000 separate tuning seasons).
- `sweep.py` → `sweep.json`: the sweep.
- `versions.py` → `versions.json`: the Senate's first version and the final Act (the House version), on
  today's calendar and with the calendar sections, with the leaving-buyout limit and its bound, and each result split into talent, roster and
  money (finding 9).
- `findings.py`: the findings tested in the sweep.
- `figures.py` → `figures/`:
  - c1: the dated calendar and when schools hire under current rules
  - c2: when schools hire and when the new coach can start, current rules vs Sec. 110
  - c3: each scenario's effect on overall value and talent, by budget (headline)
  - c4: the ban's cost under the real calendar vs binding calendars
  - c5: share of playoff coaches hired and share who must wait to start
  - c6: which findings hold across made-up settings
  - c7: the whole Act, the Senate's first version and the final Act, and what the leaving-buyout limit adds
