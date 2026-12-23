# Piece 5: firing

Part of the route in `../README.md` (start there). Builds on piece 4 (`../4_rivals/`) and the real
departures in `../real_hires/`. Files here: `firing_model.py` (the model); `calibrate.py` →
`calibration.json` (the fitted settings); `run.py` → `results.json`; `payout_check.py` →
`payout_check.json` (how hard buyouts bite); `steps.py` → `steps.json` (the cap with the season-end drops
found in real contracts); `findings.py` and `sweep.py` → `sweep.json`; `figures.py` → `figures/` (F1-F6).

## In one paragraph

Pieces 0-4 take the season's openings as given. Here each of the 130 schools decides, every Sunday from
Sep 13 to the season's end, whether to fire its coach, and its decisions make the openings. The question
is the final Act's cap on firing buyouts (new Sec. 114(e)(3)(B)(ii)): under a year's base salary at
schools with over $80M in athletics revenue. **Cheaper firing opens more jobs, but only a few, and
hardly any earlier.** In the main case the cap adds 0.6 firings and 0.7 openings a season, on 15 and 26, and
the average firing at $80M+ schools comes 0.6 days earlier. In a harsher case, where every buyout dollar comes
out of player money, it adds 1.6 firings and 2.3 openings, 1.9 days earlier. The Sec. 110 ban works the other
way: it makes a new hire worth less, so schools fire 0.7 fewer coaches a season. The cap does not change what the
ban costs a school or the share of hires it reaches. What it does change is money: fired coaches are owed 63%
less. The dates would move more if buyouts dropped at the season's end, because then schools would have a reason
to wait and the cap would take it away. Real contracts rarely do this: of the 50 whose terms are known, one drops
at the end of the 2026 season.

## What this piece adds

- **A firing decision at every school.** Each Sunday a school compares three things. *Keep him:* what it
  thinks he is worth to it, plus `keep_extra`, what it would give up by changing coaches at all. *Fire
  him now:* what an opening like its own is worth on the hiring market, plus a little for each week the
  search starts early (`lead`), less what the buyout takes from its players. *Wait a week* and see
  another game. The best rule is solved exactly, backward from the last date (`thresholds()`).
- **A view that firms up.** By its last game the school knows its coach as well as it did in piece 2.
  Early in the season its view carries extra error (`sd_learn`), which shrinks with each game.
- **A firing buyout, separate from the leaving buyout.** A typical one is 4.5 years of salary times the
  school's budget percentile, with a spread, paid over 3 years. Real ones reported in 2025 and 2026 were
  about 3.5 years of pay in the SEC and Big Ten and 2.75 in the ACC and Big 12
  (`../real_hires/fire_buyouts.csv`). Current rules and the Senate's first version set no limit. The
  final Act's limit is one year at $80M+ schools (`fire_limit`); the model's line leaves 65 of 130
  schools above it. A run with no firing buyout at all at those schools is the outer bound, since the Act
  does not define "base salary" and a coach's base can be a small part of his pay.
- **Openings that come from decisions.** A season's openings are the schools that fired, plus coaches who
  retire, resign or leave for another kind of job (at their real rate and dates), plus, as in piece 4,
  the jobs left behind by coaches hired away. A school can hire 1 to 4 days after its job opens, never
  before Dec 1.
- **Fired coaches in the pool.** They have no leaving buyout and no counteroffer, and they ask for 70% of
  their old pay. Hirers can see that a coach was fired and judge fired coaches as a group of their own.
  Under Sec. 110 a fired coach waits until his old team's last game, since he served that season.
- **Firing and hiring settle together.** More firings mean more schools after the same coaches, which
  makes an opening worth less, which makes firing less attractive. Rounds alternate until neither side
  moves. With nobody fired and the openings fixed, the market is piece 4's exactly
  (`tests/test_model_rules.py`).

**How a buyout is priced.** Before it fires a coach, a school works out what the buyout would take from its
players on top of a new coach. New coaches cost different amounts, so it averages over what schools of its type
have paid. In the main case the cost schools expect matches what they end up paying (0.054 and 0.053 SD a
season). The hire itself is then made as if the buyout were not owed. In 0.6% of hires after a firing (1.7% in
the SEC and Big Ten) the two together would not have fit the budget.

**What pays the buyout is the open question**, so every rule set runs twice. In the *main case*, boosters
and money the school has no room to spend on players pay first, as for coach pay in piece 2. In the
*harsher case*, every buyout dollar comes out of player money.

## Fit to real firings (F1)

`keep_extra` is set so that each type of school fires as often as its real tier did from 2021-22 to
2025-26: 11.5% of schools a year in the SEC and Big Ten, 10.4% in the ACC, Big 12 and Pac-12, 12.3%
elsewhere (77 firings between Sep 1 and Jan 31, 664 school-years). `lead` and `sd_learn` are fitted to
when firings came. **The rate is matched by construction; the dates only roughly.**

| Share of firings, % | Sep | Oct | Nov 1-20 | Nov 21 on |
|---|---|---|---|---|
| Power conferences, real (37 firings) | 24 | 27 | 16 | 32 |
| Power conferences, model | 34 | 14 | 17 | 35 |
| Other schools, real (40) | 2 | 15 | 28 | 55 |
| Other schools, model | 6 | 9 | 24 | 61 |

The model fires too many coaches in September and too few in October. 27% of its power-conference firings
fall on the very first Sunday, because schools that already wanted to fire their coach act at the first
chance; only 4 of the 37 real ones came by Sep 14. By Oct 31 the two agree (51% real, 49% model). The
2026 season so far (14 firings, not used in the fit) also has none in September. So read the model for
how dates *change*, not for the dates themselves.

`keep_extra` comes out large, 2.7 to 3.3 SD. Schools keep most coaches who look worse than a likely
replacement. That covers loyalty, recruiting classes, the cost of a coaching change and everything else
the model leaves out. **The model does not explain why schools fire as often as they do. It asks what
changes when firing gets cheaper.**

## What happens (F2, F3, F4)

| Rules | Firings a season ($80M+ schools) | Openings | Average firing day, $80M+ (Dec 1 = 0) | Hires Sec. 110 reaches | Owed to fired coaches | Harsher case: firings ($80M+) | Harsher case: openings |
|---|---|---|---|---|---|---|---|
| Current rules | 15.1 (7.2) | 26.1 | -38 | 37% | $211M | 15.2 (7.2) | 26.1 |
| **Firing cap** | 15.7 (7.7) | 26.8 | -39 | 37% | $78M | 16.8 (8.9) | 28.4 |
| No firing buyouts at $80M+ schools | 15.8 (7.9) | 27.0 | -39 | 37% | $18M | 17.4 (9.5) | 29.2 |
| Sec. 110 ban | 14.4 (6.8) | 24.9 | -38 | 32% | $200M | 14.4 (6.8) | 24.9 |
| **Ban + firing cap** | 14.9 (7.3) | 25.6 | -38 | 32% | $73M | 16.0 (8.5) | 27.2 |
| Ban + no firing buyouts | 15.0 (7.5) | 25.7 | -38 | 32% | $17M | 16.6 (9.0) | 27.9 |
| Final Act without its firing cap, today's calendar | 13.7 (6.1) | 23.7 | -37 | 32% | $170M | 14.9 (7.2) | 25.4 |
| **Final Act, today's calendar** | 14.6 (7.0) | 24.9 | -38 | 32% | $70M | 16.0 (8.4) | 26.9 |
| Final Act without its firing cap, with Secs. 206 and 117 | 14.0 (6.3) | 24.5 | -37 | 31% | $180M | 15.2 (7.5) | 26.2 |
| **Final Act, with Secs. 206 and 117** | 14.9 (7.3) | 25.7 | -38 | 31% | $74M | 16.4 (8.7) | 27.7 |

"Reaches" means the ban makes, or would make, the coach wait for his old team's last game; he is still
hired. All cap rows assume every contract at $80M+ schools was signed under the cap (see **Phase-in**).
Margins below are 95%, from 10,000 seasons shared by all rule sets. Stopping the rounds where they do
adds about 0.03 firings of its own error.

**1. The cap makes $80M+ schools fire more coaches.** +0.57 ± 0.02 a season without the ban and +0.50 ±
0.01 with it, about 8% more. In the harsher case, +1.72 ± 0.03. No firing buyout at all adds +0.70 ±
0.02 (harsher case: +2.30 ± 0.03), so in the main case the cap already does most of what cheaper firing
could. Schools under the line change by less than 0.1.

**2. More firings open more jobs, a few of them by moving other coaches.** Openings rise by +0.75 ± 0.02
(harsher case: +2.31 ± 0.04), more than firings do, because some of the new jobs go to sitting head
coaches who leave a job behind. With the ban: +0.66 ± 0.02 (harsher case: +2.31 ± 0.04).

**3. With a steady buyout, the jobs do not open much earlier.** The average firing at $80M+ schools moves
-0.6 ± 0.1 days (harsher case: -1.9 ± 0.1). The average hides two things. Schools that would have fired
their coach anyway do it 2 days sooner on average (harsher case: 6): 15% of them go earlier, the rest on
the same Sunday. And the 0.6 coaches fired only because of the cap go at any time in the season. Counted
another way, 0.3 more jobs are open by Oct 31. The average hire comes 0.1 days sooner. Why so little: a
buyout that stays the same costs the same in September as in November, so making it smaller changes
whether a school fires far more than when.

**4. The ban lowers firings.** By -0.72 ± 0.02 a season with today's buyouts and -0.80 ± 0.02 with the
cap. A coach hired in December can start later under the ban, so an opening is worth 0.03 to 0.05 SD less
and fewer coaches are worth replacing. In the main case the ban takes away more openings than the cap
adds: together they leave -0.49 ± 0.03 a season. In the harsher case the cap wins: +1.08 ± 0.04.

**5. The cap does not change what the ban costs.** The share of hires Sec. 110 would reach moves by +0.1 points
(+0.4 in the harsher case). What the ban costs a school with a December opening is the same with and
without the cap: the difference is -0.002 to +0.005 SD, inside its margins of 0.005 to 0.010.

**6. But more firings mean more schools after the same coaches, and inside the final Act that costs rich schools
something.** Under current rules the cap makes an opening worth 0.001 to 0.010 SD less (harsher case: 0.002 to
0.055). Inside the final Act it costs the rich and top schools 0.02 SD on today's calendar and 0.03 to 0.04 with
the calendar sections. Counting coaching value alone, the top school then ends up 0.05 SD ahead of today with the
calendar sections, instead of 0.08.

**7. Fired coaches carry bad news, and more of them do not spoil the pool.** A fired coach is 0.24 SD
less talented than other coaches with his record and budget, and those not fired are 0.03 SD more. That
is the same-record discount of piece 0, now with a reason hirers can see. Schools in the model almost never hire a
fired coach (fewer than 1 hire in 100,000): the best of them is worth far less than the best sitting coach or
outside candidate. (3 of the 144 real hires were coaches fired earlier the same season.) For the coaches a rich
school could get who are still in a job, the cap moves the gap between talent and record by 0.001 SD.

**8. Inside the final Act the cap matters a little more.** It adds +0.91 ± 0.02 firings at $80M+ schools
on today's calendar and +0.98 ± 0.02 with the calendar sections. The retention fund gives rich schools
another use for the money, so a buyout costs them more in players, and capping it frees more. Against
current rules the final Act as a whole changes openings by -1.11 ± 0.04 on today's calendar and -0.31 ±
0.04 with the calendar sections. **The sign of that total is not settled:** in the harsher case it is
+0.81 ± 0.04 and +1.59 ± 0.05.

**9. Fired coaches are owed much less.** $211M a season falls to $78M, although more coaches are fired
(F4). For scale, the 14 buyouts collected for the 2025 season add up to $267M. This is the cap's largest
effect, and it is a transfer from fired coaches to schools. If "base salary" is only a token part of a coach's
pay, the figure is close to the run with no firing buyout: $18M, all of it owed by schools under the $80M line.

## How hard do buyouts bite? (F5)

The size of the cap's effect turns on this, and the firing rate alone cannot settle it. Schools may fire
few coaches because buyouts stop them, or because they would rather keep the coach they have. The two
stories differ on *who* gets fired: if buyouts bite hard, schools fire only coaches with small ones.
`payout_check.py` fits several answers to the real firing rate and compares.

| What pays, and over how long | Median owed to fired SEC and Big Ten coaches, years of pay | Owed more than 4 years | Chance of 4 or more in 8 | Firings the cap adds at $80M+ schools |
|---|---|---|---|---|
| Spare money first, 5 years | 3.6 | 40% | 0.40 | +0.2 |
| Spare money first, 3 years (main case) | 3.5 | 37% | 0.33 | +0.6 |
| Spare money first, 2 years | 3.3 | 31% | 0.21 | +1.6 |
| All from players, 3 years (harsher case) | 3.3 | 30% | 0.19 | +1.7 |
| All from players, 2 years | 3.0 | 14% | 0.02 | not run |
| Spare money first, all in 1 year | 2.6 | 0% | 0 | +8.3 |

The last column is from the main runs for the two cases they cover, and from the sweep for the rest.

Of the 8 SEC and Big Ten coaches fired in 2025 and 2026 whose buyout and pay were both reported, 4 were owed
more than four years of pay (median 2.8 to 4.2). If a buyout had to be found in one year, no school in the
model would fire such a coach, so the real firings rule that case out, and with it the case where the cap
brings a flood of firings. Two years with every dollar from players nearly fails too. The firings cannot
tell the other cases apart. **So the cap adds somewhere between 0.2 and 1.7 firings a season at $80M+
schools**, or about 0.1 if a fired coach's next job covers half of what he is owed (the sweep below). Two
cautions: eight coaches is a small sample, and large buyouts are more likely to be reported than small ones,
which flatters the cases where buyouts bite less.

## When the cap does move the dates

Some contracts cut the buyout if the school waits. UCLA's fell from 70% of the remaining pay to 60% on
Dec 1, a drop of about 15%. The main runs leave such steps out. If every buyout fell 15% at the season's
end, schools would fire later under current rules (day -34 on average, against -38), and the cap would
move the average firing at $80M+ schools by -4.7 days. At 40% it would be -10.9 days. Most buyouts at
these schools are above one year of pay before the drop and after it, so the cap sets both amounts to one
year and waiting saves nothing. So whether the cap opens jobs earlier is a question about contracts: how
many have such steps, and how large.

**The contracts say: few.** Terms are known for 50 of the 68 schools in the SEC, Big Ten, ACC and Big 12 and
Notre Dame (`../real_hires/firing_terms.csv`). One has a sizable drop at the end of the 2026 season (Houston,
72%, on one weak source). Over all the seasons they cover, 10 of 254 season ends bring a drop of 5% or more,
with a median of 25%. `steps.py` gives each $80M+ contract in the model one of these real drops at random, fits
the model again, and reruns the cap:

| Buyouts at $80M+ schools | Average firing there, change from the cap | Firings there, change |
|---|---|---|
| Same all season (main case) | -0.6 ± 0.1 days | +0.57 |
| **Real drops, end of the 2026 season (2 of 50 contracts)** | -0.9 ± 0.1 days | +0.56 |
| **Real drops, any season (11 of 254 season ends)** | -0.9 ± 0.1 days | +0.57 |
| Every buyout drops 15% | -4.7 days | +0.51 |
| Every buyout drops 40% | -10.9 days | +0.39 |

The counts of drops in the table include one of 1.3% (Florida State). **So with real contracts the cap opens
jobs about a day earlier, and its effect is on how many coaches are fired and what they are owed.** If
anything a day is too much: the model puts every drop at its last firing date, Nov 29, while the real ones come
between Dec 2 and Feb 1, when waiting also costs a school the hiring season. 18 schools' terms are unknown, 14
of them private. If all 18 had large drops, the answer would be larger.

## Phase-in

The cap bars "entering into" contracts with larger buyouts, so it appears to spare those already signed,
and the Act gives it no start date of its own. With 30% of $80M+ contracts signed under it, the cap adds
0.2 firings a season; with 60%, 0.4. In the first winter almost every contract predates the Act, so the
effect is close to zero.

## Do the findings survive other settings? (F6)

`sweep.py` moves 23 settings one at a time, refits `keep_extra` where it could change (so schools still
fire at the real rate under current rules), and checks eight findings on 2,500 seasons each. Counts are
out of 24, the defaults included.

| Finding | Holds | Fails | Unclear | Where not |
|---|---|---|---|---|
| 1. The firing cap makes $80M+ schools fire more coaches, with or without the ban | 24 | 0 | 0 |  |
| 2. It opens more jobs in all, with or without the ban | 23 | 0 | 1 | Half of the buyout paid by his next job |
| 3. It opens fewer than two more jobs a year | 21 | 2 | 1 | Buyout paid over 1 year; every buyout dollar from players; unclear at 2 years |
| 4. It moves the average firing at $80M+ schools by less than three days | 21 | 2 | 1 | Buyout falls 15% or 40% at the season's end; unclear if paid over 1 year |
| 5. The ban lowers firings, with or without the cap | 24 | 0 | 0 |  |
| 6. The cap moves the share of hires Sec. 110 bars by less than two points | 23 | 0 | 1 | Buyout paid over 1 year |
| 7. The cap changes the ban's cost to every school by less than 0.02 SD | 1 | 0 | 23 | Too few seasons to tell at most settings. With four times the seasons it holds in the main case (finding 5 above) |
| 8. Fired coaches are less talented than other coaches with the same record and budget | 24 | 0 | 0 |  |

More firings hold everywhere, and more openings everywhere but one; their size does not. The cap adds 0.1 firings
a season at $80M+ schools if a fired coach's next job covers half of what he is owed, and 1.2 if buyouts run a
third larger. The ban lowers firings by 0.6 to 1.0 a season at every setting. Whether the cap or the ban wins on
openings turns on the same settings: together they range from -1.2 to +1.1 openings a season, leaving out the
one-year case, which is ruled out above. If hirers could not see who was fired, almost nobody would hire a fired
coach either (0.04% of hires): their records alone put them behind other candidates. Without any gain from an
early start (`lead` 0), schools wait for the season's end, which real ones do not. Five of the 96 runs, two of
them at `lead` 0, were still moving when they stopped after 30 rounds; one of the five is the sweep's own run of current rules
at the default settings, which gives the same answers as the longer main run.

## Limits

- **Firing levels are fitted, not explained** (`keep_extra`). If a cheaper buyout also changed what
  boosters or boards expect, the model would miss it.
- **The dates fit only fairly**, with too many firings on the first Sunday.
- **The hiring calendar starts on Dec 1.** A school that fires in September can search longer (`lead`),
  but cannot hire in November. 11 of 141 real hires with a known opening date came before Nov 26.
- **Coaches do not ask for more.** A coach promised less if fired may want higher pay. That would hand
  back part of what schools save and shrink the cap's effect.
- **One salary per coach.** The cap counts *base* salary, and the Act does not define it. In the 23 contracts
  that split base from other pay, the median base is 8% of the total (`../real_hires/RESULTS.md`, finding 8). If
  the term means what those contracts mean by it, the cap is close to the no-buyout run; if it means a year of
  all pay, it is the main run. The two differ by 0.1 firings a season and $60M a season in what fired coaches
  are owed.
- **The hiring school's own season is taken as over**, as in piece 3's main runs. Sec. 110(a) stops a
  coach's work only until his old team's season ends, so this fits the text. Under 110(c) he also cannot
  coach the new school's games until both seasons end; the model puts no price on that. Piece 3's sweep
  covers the stricter reading, in which all work waits for both.
- **Some double counting of availability.** Pieces 0-4 let 10% of coaches be available for reasons
  unrelated to talent, and one such reason was being fired. That stays on here so that hiring matches
  piece 4. Halving it is one of the sweep's settings.
- **Offers are piece 4's** under each set of rules; schools do not re-pick them when firing gets cheaper.
- **Preseason firings and firings after Jan 31 are left out** (4 of 81 in five seasons).

## Where the numbers are

`results.json`: `out[case][rules]` has `firing`, `openings`, `hires`, `pool` and `worth`;
`change[case][comparison][group]` has every difference with its margin; `worth_change` has the value of
an opening (`opening`: against keeping a coach at the going salary under the same rules; `net` also
counts the retention fund's player money). Cases are "spare money first" (main) and "all from players"
(harsher case). In the code the final Act's calendar and money rules are piece 4's "House version".
`calibration.json`: the fit. `sweep.json`: `out[setting]["findings"]` and `counts`.

Sources: the Act's text ([House amendments, now the final
text](https://www.govinfo.gov/content/pkg/BILLS-119s4668eah/html/BILLS-119s4668eah.htm)); firing dates
and buyouts, one source per row, in `../real_hires/departures.csv` and `../real_hires/fire_buyouts.csv`.
