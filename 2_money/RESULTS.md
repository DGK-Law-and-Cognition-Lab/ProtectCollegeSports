# Piece 2, money: buyouts, matching offers and a shared budget

Part of the route in `../README.md` (start there). Files here: `money_model.py` (the model), `run.py` → `results.json`, `sweep.py` → `sweep.json`, `ceiling.py` → `ceiling.json` (the salary-ceiling check), `available.py` → `available.json` (what being available says about a coach, in 33 settings), `figures.py` → `figures/` (M1-M9).

**Corrected Dec 14, 2026 (Sec. 114).** The first version capped booster donations for coach pay at $0.5M
and called that the Act. Sec. 114(e)(1) exempts "a donation or contribution to the athletic department",
so the Act's limit does not bind in this model. The Act now sets no limit on donations, and the donation
cap is kept only as a what-if that is not in the bill. Finding 6, F4, F7 and figures M1, M5, M6 and M8
changed. Results for current rules did not.

**Corrected again Dec 14, 2026, after an outside review (Codex).** (1) The Act's money rules are now scored
from one starting point, the players the school could pay under current rules. (2) The lemons discount now
compares each gettable coach with all coaches at the same record and the same school budget. (3) The rule
for when to stop waiting now also sees the best coaches still playing. (4) A week with nobody to hire no
longer counts as a hire. Findings 2, 4, 6 and 7 changed: waiting pays more, the lemons discount is about
zero, and the Act raises overall value for rich and top hirers instead of having no comparable score.

**Changed Dec 15, 2026: how a school picks its offer.** Before, each school's offer was the one that did
best for a Dec 1 hire, and the waiting plan then used it. Now each school tries every offer size and keeps
the one whose whole search, waiting included, is worth the most, on separate tuning seasons (rule 5 in
`../README.md`). Two current-rules offers fell: rich 2.0 → 1.5 times normal pay, top 2.5 → 2.0. The Act's
cut to the rich hirer's talent shrank from 0.08 to 0.06 SD; everything else moved by 0.01 SD or less.

**Changed later on Dec 15, 2026: a $13M salary ceiling on offers** (`offer_cap`), the most any coach is
paid today (approved by David). It is our assumption about the coaching market, not part of the Act.
Without the ceiling the top hirer offered about $24M. The ceiling binds only for rich
and top hirers: the top hirer can now offer $12.2M (its going salary) or $13M, the rich hirer $8.3M to
$13M. Both now offer $13M under current rules. Three results changed. (1) The Act no longer lowers the top
hirer's offer or its hire's talent; it still lowers the rich hirer's (finding 6). (2) The top hirer can get
45% of top-record coaches, not 74%. (3) Capping donations as well (the what-if) no longer cuts talent
further (F7). The "money no object" benchmark has no ceiling, so it stays an upper bound. Results without
the ceiling are in `../archive/v4-before-offer-cap-2026-12-15.zip`. Figure M9 (added Dec 17) moves the
ceiling from $10M to none; see the end of finding 6.

**All sizes below come from made-up settings.** The real-world figures in the next section set the
scale of salaries and the revenue-sharing cap (the limit on direct pay to players); everything else (how much boosters give, how much a coach
wants to stay, what a dollar of player pay buys) is invented and then moved in the robustness sweep.
Read the numbers as directions and rough sizes, not forecasts.

## Terms

- **SD of coaching talent**: the unit of every value. 1 SD is the gap between an average FBS head
  coach and one better than about 84% of them.
- **Hiring school / hirer**: the school looking for a coach. It is now a setting, not just Michigan.
  Four hirers are run: poor (20th budget percentile), middle (50th), rich (80th) and top (97th,
  Michigan-like).
- **Budget percentile**: where a school's football money ranks among FBS schools, from 0 (poorest)
  to 1 (richest).
- **Budget gap**: the hirer's budget percentile minus the coach's current school's. Positive = the
  coach moves up the ladder to a richer school; near 0 = a lateral move; negative = the coach moves
  to a poorer school (usually a fired coach, or one leaving for reasons unrelated to talent).
- **Offer**: the yearly salary the hirer posts, written as a multiple of the going head-coach salary
  at a school of the hirer's budget (1.0 = the normal salary for a school like it), up to the $13M salary ceiling.
- **Counteroffer / match**: what the coach's current school adds to keep the coach. It rises with
  how good the school thinks the coach is, and is limited by the money it has to spare.
- **Gettable**: the hirer's offer is at least what the coach needs to move (current pay plus the
  counteroffer, with at least a 10% raise, times the coach's own wish to stay).
- **Buyout**: what the hirer pays the old school to release the coach. The hirer sees it.
- **Money cost**: the player value lost because coach pay and buyouts come out of the same money
  as player pay (revenue sharing), after booster money for coaches is used up.
- **Lemons problem / like-for-like discount**: among top-10% records, how much less talented gettable
  coaches are than all coaches with the same record and the same school budget. It measures the effect
  of the old school knowing more and keeping the good ones.
- **Value of waiting**: how much better the best hiring plan does than signing the best coach
  available on Dec 1.
- **PCSA scenario**: two money rules from the Protect College Sports Act (S.4668), applied as a
  policy scenario, not as law. (1) Schools with more than $80M of athletics revenue may not pay a
  coach more than $500,000 from sources other than college sports revenue or donations to the athletic
  department, Sec. 114(e). The model's coach pay comes only from those two sources, so this limit
  changes nothing here. (2) A $22.5M retention fund above the revenue-sharing cap to keep current players who have
  spent a full season at the school, Sec. 114(a)(2) (modeled as 75% of it, about $16.9M, of extra
  room to pay football players). It cannot pay a coach. The House passed the bill with changes, 218-205, on
  Dec 15, 2026, and the Senate accepted them on Dec 19-20 (see `../README.md`).

## Real figures used (with sources)

| Figure | Value | Source |
|---|---|---|
| Revenue-sharing cap, 2026-27 | $21.3M (about 4% above 2025-26) | Sports Illustrated, Dec 5, 2025 and Feb 12, 2026 |
| Revenue-sharing cap, 2025-26 | $20.5M | Front Office Sports, Dec 23, 2025 |
| Football share of the cap | about 70-75% (model: $16M) | Front Office Sports |
| All-in player pay ceiling with outside money | about $40M (one AD's estimate) | Sports Illustrated, Feb 12, 2026 |
| Head-coach pay, 2026 | median $3.5M; 16 coaches at $10M+; top about $13M | USA Today database, via Athletic Business, Dec 2, 2026 |
| Firing buyouts at the top | Smart $92.1M, Cignetti $92.6M | same |
| Buyouts paid for fired coaches in 2025 | $228M in total | InvestigateTV / KBTX, Jan 12, 2026 |
| Dickert's Wake Forest buyout | "believed south of $20M" (not confirmed) | The Athletic, via Heavy |
| Playoff bonuses paid to the old school | LSU paid Kiffin's Ole Miss playoff bonuses ($150k/$250k/$500k) | Sports Illustrated, Jan 9, 2026 |
| PCSA money rules | $500k limit, at $80M+ schools, on coach pay from sources other than sports revenue or donations; $22.5M retention fund + $5M non-revenue | S.4668, Sec. 114 (see the PCSA gap memo) |

Salary in the model is 0.8 + 12.2 b^2.18 ($M per year, b = budget percentile), which gives a median
of about $3.5M and a top of about $13M, matching the USA Today figures. School money for football
pay, booster money and outside player money (NIL) are made up and swept.

| Hiring school | Normal coach salary | School's football pay money | Booster coach money | Outside player money |
|---|---|---|---|---|
| Poor (20th pct) | $1.2M | $5.5M | $0.1M | $0.5M |
| Middle (50th) | $3.5M | $13.5M | $1.9M | $3.0M |
| Rich (80th) | $8.3M | $28.3M | $7.7M | $7.7M |
| Top (97th) | $12.2M | $39.8M | $13.7M | $11.3M |

## What changed from the earlier models

1. **The hirer's budget is a setting.** Every earlier analysis (who is gettable and how much worse
   they are, when to hire, the funding race, the winner's curse) is re-run for four hirers.
2. **Gettable now depends on the offer.** Before, a coach was gettable unless the old school chose to
   match, and matching was free. Now the old school matches with real money, limited by what it can
   spare, so a poor school often cannot keep a good coach even when it wants to.
3. **The old matching rule was replaced.** The earlier rule (a richer old school matches more often)
   is replaced by the money-limited counteroffer above.
4. **Coaches have their own wish to stay.** Without it, a poor school could keep no one against any
   richer offer. It is a made-up spread (default: a coach one SD above average needs about 50% more
   pay to move), and it is swept.
5. **The funding race uses posted offers.** A poacher posts its offer and the breakout coach leaves
   if the offer beats what the coach needs.
6. **Followers fall off down the ladder.** Players follow a coach less when the new school is poorer
   than the old one.

Kept from before: fit counts a lot (fit weight 2), 25% of playoff coaches will leave mid-playoff,
one hirer, the weekly calendar from Dec 1 to Jan 26 with real CFP dates and the Jan 4-13 portal
window from the roster piece. No change to these was needed.

## Findings

Numbers are for current rules unless marked PCSA. Figures are in `figures/`.

### 1. Money mostly changes how much to offer, not whom to hire (M1)

- A hirer that picks a coach while ignoring money picks the same coach as one that counts it in
  91-99% of cases, and loses at most 0.01 SD by ignoring it.
- What money does change is the offer. Under current rules the best offer is 2.5 times normal pay for
  the poor hirer ($2.9M; only an overpay pries anyone loose), 1.25 for the middle hirer ($4.4M), and the
  $13M salary ceiling for the rich hirer (1.57 times its $8.3M) and the top hirer (1.06 times its $12.2M). Each is the
  size whose whole search, waiting included, is worth the most (`offers` in `results.json`, figure M1).
- The value curves are flat near the top: for the rich hirer, 1.5 times ($12.45M) and $13M are within
  0.002 SD of each other, and for the top hirer $12.2M and $13M are within 0.004. So "the best offer" is a
  region, and small changes in settings move it.
- Compared with "money no object" (no money cost and no ceiling, so the top hirer offers 3 times normal pay,
  about $37M), money and the ceiling together cost the top hirer about 0.08 SD of talent (1.86 down to 1.78)
  and about 0.06 SD of overall value (1.85 to 1.80). Before the ceiling the gap was 0.02 SD.

### 2. Every hirer gains from waiting; rich hirers gain most (M4)

| Hiring school | Best offer | Hire Dec 1 | Hire Dec 22 | Hire Jan 5 | Hire after Jan 12 | Playoff coach hired | Value of waiting |
|---|---|---|---|---|---|---|---|
| Poor | 2.5x ($2.9M) | 75% | 15% | 7% | 3% | 26% | 0.09 SD |
| Middle | 1.25x ($4.4M) | 57% | 20% | 15% | 7% | 45% | 0.12 SD |
| Rich | $13M (1.57x) | 33% | 18% | 32% | 17% | 77% | 0.15 SD |
| Top | $13M (1.06x) | 33% | 15% | 33% | 19% | 78% | 0.16 SD |

Waiting pays more the richer the hirer, because a rich hirer can actually get the coaches who break
out in the playoff. Rich and top hirers wait past the portal window in 17-19% of searches,
for a semifinal or final loser. The first version put the value of waiting at 0.01 to 0.07 SD and had
every hirer done by Jan 5; its waiting rule looked only at the best coach on offer each week.

### 3. Where hires come from: usually a poorer school, but not always (M3)

| Hiring school | From a poorer school | Level move | From a richer school | Left for other reasons |
|---|---|---|---|---|
| Poor | 64% | 21% | 15% | 26% |
| Middle | 95% | 3% | 2% | 19% |
| Rich | 98% | 1% | 1% | 11% |
| Top | 99% | 1% | 0% | 13% |

("Level" = within 0.05 of the hirer's budget percentile. "Left for other reasons" = coaches who are
gettable for reasons unrelated to talent, such as being fired, and it overlaps the other columns.)
So the answer to "does the coach always come from a poorer school?" is: almost always for rich
hirers, much less for poor ones.

### 4. Once money decides who can be kept, the lemons discount is about zero (M2)

- For every hirer, gettable coaches are within 0.03 SD of the talent their record and school budget
  predict (-0.024 to +0.008). The base model, where matching is free, puts it at
  0.15 SD. Here a school's money, not just its view of the coach, decides whom it keeps, so being
  gettable says little about talent.
- By budget gap (rich and top hirers), near-peer moves (gap 0 to 0.25) are only about 0.01 to 0.03 SD
  worse than bigger jumps. The first version put this at 0.05 to 0.11 SD and called it the place where the
  lemons problem sits. That came from comparing group averages, which mixes in that gettable coaches
  have lower records; the sweep confirms it does not hold up (F1, 13 of 33 runs).
- In other settings it stays small but does not always stay zero (`available.py`, 33 settings, offers held at
  the main run's; only coaches the school could pay for, buyout included). It runs from 0.16 SD worse than the
  record and budget say to 0.12 better, and is within 0.05 for every school in 24 of the 33. It is bad news when
  luck matters more than here (0.03 to 0.05 SD at a luck SD of 1.0, 0.09 to 0.16 at 1.5) or fit matters less, and
  good news in the reverse cases. That is the same rule as
  the base model's (`../0_base/RESULTS.md`, result 1). With other money settings it stays within 0.05,
  unless schools can nearly always match, when it is up to 0.09 worse at rich and top hirers.
- So the earlier advice, "discount an available coach whose school could have afforded to keep them",
  is not supported once records and budgets are compared exactly. A budget-adjusted reading of the
  record is enough (finding 5).

### 5. Reading a record at face value overrates the coach a lot; correcting for budget and luck fixes it (M7)

Picking the best win record and taking it at its word overrates the hire by 0.38 SD (poor hirer) to
about 1.0 SD (rich and top hirers), mostly because the best record is partly luck and partly the old school's
money. Correcting for the old school's budget and for luck removes all of it (within 0.04 SD); also
correcting for who is gettable adds nothing, since the lemons discount is about zero.

### 6. The Act's money rules: a smaller offer from the rich hirer, more room to pay players (M5, M6)

Same simulated seasons under both rules; 95% margins.

| Hiring school | Talent, current | Talent, Act | Change | Overall value, change | Top-record coaches gettable, current | ... Act |
|---|---|---|---|---|---|---|
| Poor | 1.34 | 1.34 | 0 | 0 | 3% | 3% |
| Middle | 1.55 | 1.55 | 0 | 0 | 10% | 10% |
| Rich | 1.76 | 1.70 | -0.06 ± 0.01 | +0.14 ± 0.01 | 45% | 27% |
| Top | 1.78 | 1.78 | -0.002 ± 0.003 | +0.255 ± 0.003 | 45% | 45% |

- Poor and middle hirers are unaffected.
- The rich hirer gets less talented coaches, for one reason: the retention fund gives it something else
  to buy with the same money, so it chooses a smaller offer, $8.3M (its normal pay) instead of $13M. The
  fund does not help old schools keep their coaches in this model.
- The top hirer keeps its $13M offer under both rules, so whom it can get and whom it hires do not change.
  Without the ceiling its offer fell from about $24M to $15M and its hire's talent fell 0.04 SD. The
  ceiling had already removed the overpay the Act used to trim.
- Overall value still rises for both, because the fund adds room to pay players: worth 0.21 SD (rich)
  and 0.26 SD (top) before any change in whom they hire. That is for one school whose rivals do not respond;
  with every school using the fund the gain could shrink or vanish. Sec. 114(a)(2) limits the fund to
  keeping current players, and the model lets it pay any player, so the gain is probably overstated.
- What-if, not in the Act: if donations were also capped at $0.5M, the top hirer's best offer would fall
  to its normal pay ($12.2M) and the rich hirer's would stay at $8.3M. With the salary ceiling this no longer
  cuts talent further: the extra effect runs from -0.02 to +0.02 SD across the sweep (F7).
- Funding race (a poor school, 1 SD below average, with a breakout coach): under current rules a
  rich or top poacher takes the coach right after the breakout about 97% of the time, and a middle
  one about 57%. Under the Act the first-offseason chance barely moves. If the coach stays a year, the
  rich poacher's chance the next year falls from 80% to 31%, because its offer shrinks; the top
  poacher's does not move (76% and 78%), because it still offers $13M.

**How this depends on the salary ceiling (figure M9, `ceiling.py`, added Dec 17).** The $13M ceiling is
our assumption about the coaching market, not part of the Act, and it decides where this finding lands.
`ceiling.py` repeats the comparison above with the ceiling at $10M, $13M, $16M, $20M and none. Its $13M
row matches the table above exactly.

| Salary ceiling | Rich: offer, current → Act | Rich: talent change | Top: offer, current → Act | Top: talent change |
|---|---|---|---|---|
| $10M | $10M → $8.3M | -0.034 ± 0.007 | $10M → $10M | -0.001 ± 0.002 |
| $13M (default) | $13M → $8.3M | -0.062 ± 0.009 | $13M → $13M | -0.002 ± 0.003 |
| $16M | $16M → $8.3M | -0.079 ± 0.010 | $16M → $16M | -0.006 ± 0.004 |
| $20M | $12.45M → $8.3M | -0.058 ± 0.009 | $20M → $15.3M | -0.026 ± 0.007 |
| None | $12.45M → $8.3M | -0.058 ± 0.009 | $24.4M → $15.3M | -0.038 ± 0.008 |

- The Act cuts the rich hirer's offer to its normal pay at every ceiling, and its hire's talent by 0.03 to
  0.08 SD. It can then get 27% of top-record coaches at every ceiling.
- The Act cuts the top hirer's offer only when the ceiling is $20M or more. With the fund, the top hirer
  would offer about $15M; a ceiling at or below about $16M already holds it there, so the Act has nothing
  to trim.
- So the ceiling decides whether the Act touches the top hirer, not whether it touches the rich hirer.
- At every ceiling the Act widens the talent gap between the top and rich hirers' coaches, by 0.02 to
  0.07 SD. It widens most at $13M to $16M, where both offer the ceiling under current rules.
- Overall value still rises for both at every ceiling (rich +0.14 to +0.15 SD, top +0.23 to +0.26), from
  the fund's room to pay players; the caveats above apply.
- Under current rules the rich hirer's best offer does not rise steadily with the ceiling ($16M at a $16M
  ceiling, $12.45M with none). Its offer sizes are close in value (finding 1), so small changes move the
  pick.

### 7. Hiring by Jan 5 no longer holds for rich hirers

Poor and middle hirers finish 96% and 92% of searches by Jan 5, before the portal closes. Rich and top
hirers finish only 83% and 82%: the rest wait for semifinal and final losers and accept a weaker roster
for more talent. Roster value is about the same for every hirer (0.12 to 0.13 SD).

## Robustness

Each of 8 made-up money settings was moved across 5 values, one at a time, with everything else at
its default (33 runs, 4,000 simulated seasons each). At every setting each hiring school re-picks its
offer. The map is figure M8. F4 and F7 are kept as they were first stated, so the change the salary ceiling made is
visible; F8 was added after the ceiling moved the Act's effect from the top hirer to the rich hirer.

| Finding | Test | Holds in |
|---|---|---|
| F1. The lemons discount is in moves between similar-budget schools | discount for gaps 0-0.25 beats gaps 0.25+ by 0.05 SD (rich hirer) | 13 of 33 runs |
| F2. Waiting pays more the richer the hirer | value of waiting, top minus poor, at least 0.03 SD | 33 of 33 |
| F3. Rich hirers take playoff coaches far more often | share, top minus poor, at least 30 points | 33 of 33 |
| F4. The Act lowers the top hirer's offer and its hire's talent | offer falls and talent falls by 0.03 SD or more | 0 of 33 (offer falls in 6, by $0.8M) |
| F5. Money rarely changes whom to hire | same pick 85%+ (middle hirer) | 33 of 33 |
| F6. Most hires come from poorer schools | 75%+ (middle hirer) | 33 of 33 |
| F7. What-if (not in the Act): also capping donations cuts the top hire's talent further | extra talent drop of 0.01 SD or more | 3 of 33 |
| F8. The Act lowers the rich hirer's offer and its hire's talent (added Dec 15 with the salary ceiling) | offer falls and talent falls by 0.03 SD or more | 29 of 33 (offer falls in 32) |

What this means:
- F2, F3, F5 and F6 hold everywhere tested.
- F1 fails in most runs (holds in 13 of 33); with the exact same-record comparison the gap is -0.01 to
  0.11 SD. Drop it.
- F4 no longer holds anywhere, because of the $13M salary ceiling. The top hirer offers $13M under current rules in
  31 of 33 runs. Under the Act its offer falls to $12.2M in only 6 runs (and rises in 1), and the talent
  drop is at most 0.02 SD. Before the ceiling, F4 held in 26 of 33 runs. Read it as: the Act does not change what the
  top school offers once its offer is already at the top of the market.
- F8 asks the same question of the rich hirer, where the main run finds the effect. Its offer falls under
  the Act in 32 of 33 runs (the other is the lowest value of the school's own player money, where it
  already offers its normal pay), and the talent drop reaches 0.03 SD in 29. The drop is 0.00-0.08 SD.
  Besides that run, it stays under 0.03 where the rich school has a lot of its own money for players
  ($50M or $65M at the top of the scale) or booster money of $30M: there it cuts its offer to 1.25 or
  1.5 times normal pay instead of all the way down.
- F7 no longer holds. With the salary ceiling, also capping donations changes the top hire's talent by -0.02
  to +0.02 SD; before the ceiling it ran from -0.02 to +0.05.

## Caveats

- Offers are posted, not bargained. A real search negotiates, and the coach's agent knows things.
- The candidate pool is FBS head coaches only: no coordinators, no FCS coaches, no NFL coaches.
- Weekly grid; the offer size is chosen once, before the search starts, and kept for the whole search.
- One hirer at a time; several schools poaching both ways is piece 4.
- "$80M+ athletics revenue" is approximated as "above the 50th budget percentile" (used only in the what-if).
- The fund is treated as money for any player. Sec. 114(a)(2) limits it to keeping current players who
  have spent a full season at the school, so its value to a hirer is probably overstated.
- This piece models the PCSA's money rules as the Senate first passed them. The final Act (the House
  version, which the Senate accepted on Dec 19-20, 2026) adds limits on buyouts and starts the pay rules in
  2028. The later start and the limit on what a leaving coach owes are run in the calendar piece
  (`../3_calendar/RESULTS.md`, finding 9); the limit on what a fired coach is owed, in piece 5 (`../5_firing/`).
- The salary ceiling is $13M, the top of today's salaries. A school willing to pay more cannot, and the
  ceiling is a fixed number: if top salaries rise, it should rise with them. Figure M9 shows which
  results depend on it.

## Real-world note

Michigan announced Jake Dickert's hire on Dec 11, 2026, and Wake Forest's AD barred Dickert from coaching
Wake's playoff games (Boston Globe, Dec 11; The Athletic, Dec 12). In the model, a top hirer taking a
coach from a school far down the budget ladder carries no lemons discount (no gettable coach does, once
record and budget are compared exactly), which fits the earlier advice to go after Dickert. Wake's choice to bar Dickert from the playoff shows a cost of hiring
mid-playoff that the model does not yet price; the PCSA's Sec. 110 would make a version of it law.

## Figures (in `figures/`)

| File | What it shows |
|---|---|
| m1_offer_size.png | Value of the hire by offer size, for each hirer, current rules vs PCSA |
| m2_budget_gap.png | Who can be pried loose, and how much worse they are, by budget gap |
| m3_where_hires_come_from.png | Budget of the hire's old school, for each hirer |
| m4_when_to_hire.png | Week of the hire and value of waiting, for each hirer |
| m5_pcsa_effect.png | Talent, overall value and share gettable, current rules vs PCSA |
| m6_funding_race.png | How fast a poor school loses a breakout coach, by poacher budget |
| m7_winners_curse.png | How much each way of reading a record overrates the pick |
| m8_robustness_map.png | Which findings hold as each made-up setting moves |
