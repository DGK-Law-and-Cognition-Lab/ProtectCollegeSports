# Thread figures: one-line explainers

Each figure is a 1600x900 PNG made by `thread_figures.py` from `../0_base/results.json` and `sweep.json`. Numbers in the file name match the tweet in the outline.

**Corrected Dec 14, 2026, after an outside review (Codex).** t04, t07, t08, t11 and t12 changed; t07 now says the opposite of the first version. See `../README.md`.

- **t04_same_record_less_talent.png (tweet 4):** Among coaches with a top-10% record, the ones whose school will let them go average 0.93 SD of talent, against 1.08 for all coaches with the same record and budget, so about 0.15 SD less.
- **t06_winners_curse.png (tweet 6):** Compare each pair of bars. Reading records at face value, you expect 2.75 and get 1.02. Correcting for money and luck, you expect 1.36 and get 1.22. Also reading "he's available," you expect 1.20 and get 1.22.
- **t07_value_of_waiting.png (tweet 7):** Follow the line down. Being able to wait for playoff coaches is worth 0.27 SD when missing the portal is free, 0.09 SD at the default portal cost, and still 0.02 SD at twice the default. The first version said waiting stops paying past a portal cost of about 0.35; its waiting rule could not see which good coaches were still playing.
- **t08_later_deadline_better_hire.png (tweet 8):** Move from left to right. If portal pressure peaks on Jan 16 instead of Jan 2, the best rule waits in 56% of seasons instead of 40%, and the hire's talent rises from 1.21 to 1.24.
- **t09_when_poaching_happens.png (tweet 9):** Look at the orange bar. 20% of breakout coaches at a poor program are poached in the first offseason, 1% in the second, and under 1% after that.
- **t10_still_learning_doubles_poaching.png (tweet 10):** If the current school is still learning what it has, 37% of breakout coaches are poached instead of 21%. Those poached average 0.89 SD instead of 0.72, while coaches who stay average about 1.14 either way.
- **t11_poor_vs_rich_programs.png (tweet 11):** The hireable coach is 0.18 SD worse at poor programs, 0.15 at middle ones and 0.14 at rich ones, each compared with coaches at the same record and budget.
- **t12_how_robust.png (tweet 12):** Blue bars held almost everywhere: 37 to 40 of 40 runs, or 30 of 30 for the deadline result. Orange bars did not. "Gap grows when the school knows more" held in 18 of 35 runs and "gap is bigger at poor programs" in 15 of 40. The two funding results fail almost everywhere (2 and 1 of 40): faster funding does not help a school keep its coaches.

Notes:
- t04's two averages were recomputed from the same model and settings with 3 million simulated coaches.
- In t07 the x axis is the cost of missing the portal window. In the model this cost is a roster cost that jumps when the window closes, plus a small weekly cost that scales with it.
- t08 is a dot chart and its axis does not start at zero, because the differences are hundredths of an SD.
- The figures were designed for the Inter font. Where it is not installed they fall back to a wider font, so some titles were shortened to fit.
- Every figure says "Simulation with illustrative settings" in its footnote.
