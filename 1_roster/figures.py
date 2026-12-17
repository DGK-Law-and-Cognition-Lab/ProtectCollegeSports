"""Piece 1, roster: Figures R1-R5. Reads 1_roster/results.json (from run.py) and 1_roster/sweep.json (from
sweep.py); runs no simulation. Writes 1_roster/figures/r1-r5 PNGs.

    python3 1_roster/figures.py    # a few seconds; runs from any folder
"""
import json
import os
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(HERE, "results.json")) as f:
    R = json.load(f)
with open(os.path.join(HERE, "sweep.json")) as f:
    SWEEP = json.load(f)
P = R["plot_data"]   # exact (unrounded) values the figures draw

C = ["#257de0", "#f47230", "#00b894", "#f2a600"]   # same palette as 0_base/figures.py
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.axisbelow": True, "axes.spines.right": False, "lines.linewidth": 2,
    "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def save(fig, name):
    fig.text(0.01, -0.06, "Simulated data from roster_model.py (made-up settings, not real coaching data).",
             fontsize=8, color=INK2)
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)


# ---------------------------------------------------------------------------
# R1: what hiring later costs in players, by date (average coach)
# ---------------------------------------------------------------------------
r1 = P["r1"]
days = r1["day"]
fig, ax = plt.subplots(figsize=(9, 4.4))
ax.axvspan(P["portal_open"], P["portal_close"] + 1, color=C[0], alpha=0.08, lw=0)
ax.text(P["portal_open"] + 1.5, 0.33, "Portal window\nJan 4-13", fontsize=8, color=INK2, va="top")
ax.plot(days, r1["non_playoff"], color=C[0], label="Roster value, coach from a non-playoff team")
ax.plot(days, r1["semifinal"], color=C[0], ls="--", lw=1.5,
        label="Same, coach whose team played in a semifinal or final")
ax.plot(days, r1["old_cost"], color=C[1], label="Old model: fixed cost of waiting (for comparison)")
for d, lab in [(17, "CFP 1st round"), (30, "Quarterfinals"), (44, "Semifinals"), (55, "Final")]:
    ax.axvline(d, color=INK2, lw=0.8, ls=":")
    ax.text(d + 0.3, 0.33, lab, fontsize=7.5, color=INK2, rotation=90, va="top")
ax.axhline(0, color=INK2, lw=0.8)
ticks = [0, 7, 14, 21, 28, 34, 42, 49, 56]
ax.set_xticks(ticks)
ax.set_xticklabels(["Dec 1", "Dec 8", "Dec 15", "Dec 22", "Dec 29", "Jan 4", "Jan 12", "Jan 19", "Jan 26"])
ax.set_ylabel("Value added by the roster (SD of coaching talent)")
ax.set_ylim(-0.5, 0.35)
ax.set_title("Roster figure R1. Hiring later costs players, mostly inside the portal window", fontsize=11)
ax.legend(loc="lower left", fontsize=8)
save(fig, "r1_roster_value_by_date.png")

# ---------------------------------------------------------------------------
# R2: when to hire, roster-aware vs the old fixed-cost logic
# ---------------------------------------------------------------------------
st = P["r2"]
week_labels = P["week_labels"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw=dict(width_ratios=[1.6, 1]))
x = np.arange(len(week_labels))
wdt = 0.38
a1.bar(x - wdt / 2 - 0.01, st["optimal"]["share_by_week"], wdt, color=C[0], label="Plans around the roster")
a1.bar(x + wdt / 2 + 0.01, st["blind"]["share_by_week"], wdt, color=C[1], label="Old fixed-cost plan")
a1.set_xticks(x)
a1.set_xticklabels(week_labels, fontsize=8)
a1.set_ylabel("Share of seasons hiring that week")
a1.set_title("When the AD hires")
a1.legend(fontsize=8)
names = [("optimal", "Plans around\nthe roster"), ("blind", "Old fixed-\ncost plan"),
         ("now", "Always hire\nDec 1"), ("wait", "Wait for\neveryone")]
vals = [st[k]["net"] for k, _ in names]
th = [st[k]["theta"] for k, _ in names]
xx = np.arange(4)
a2.bar(xx - 0.2, th, 0.38, color=C[2], label="Coach talent alone")
a2.bar(xx + 0.2, vals, 0.38, color=C[0], label="Talent + roster value - costs")
for i, v in enumerate(vals):
    a2.text(i + 0.2, v + 0.02, f"{v:.2f}", ha="center", fontsize=8, color=INK)
    a2.text(i - 0.2, th[i] + 0.02, f"{th[i]:.2f}", ha="center", fontsize=8, color=INK)
a2.set_ylim(0, 1.6)
a2.set_xticks(range(4))
a2.set_xticklabels([n for _, n in names], fontsize=8)
a2.set_ylabel("Average value of the hire (SD)")
a2.set_title("What the hire is worth")
a2.legend(fontsize=8, loc="upper left")
fig.suptitle("Roster figure R2. With the roster in the model, the AD hires on Dec 1 in half of seasons and waits for playoff coaches in the rest",
             fontsize=11)
fig.tight_layout()
save(fig, "r2_when_to_hire.png")

# ---------------------------------------------------------------------------
# R3: the availability discount, split into talent and roster
# ---------------------------------------------------------------------------
cases = ["Appeal tied\nto talent", "Mixed\n(default)", "Appeal tied\nto fit", "Appeal unrelated\nto either"]
r3 = P["r3"]
fig, ax = plt.subplots(figsize=(8, 4.2))
xs = np.arange(len(cases))
tg = [r3[l.replace("\n", " ")]["theta_all"] - r3[l.replace("\n", " ")]["theta_get"] for l in cases]
rg = [r3[l.replace("\n", " ")]["roster_all"] - r3[l.replace("\n", " ")]["roster_get"] for l in cases]
ax.bar(xs, tg, 0.55, color=C[2], label="Less talent")
ax.bar(xs, rg, 0.55, bottom=tg, color=C[3], label="Less roster value (fewer followers, more departures)")
for i in xs:
    ax.text(i, tg[i] + rg[i] + 0.008, f"{tg[i] + rg[i]:.2f}", ha="center", fontsize=8)
ax.set_xticks(xs)
ax.set_xticklabels(cases, fontsize=8.5)
ax.set_ylabel("How much worse the gettable coach is (SD)")
ax.set_ylim(0, 0.36)
ax.set_title("Roster figure R3. At the same record and budget, what the coaches you can get lack",
             fontsize=10)
ax.legend(fontsize=8, loc="upper left")
save(fig, "r3_availability_discount_split.png")

# ---------------------------------------------------------------------------
# R4: who to hire, and the value of seeing how players feel about a coach
# ---------------------------------------------------------------------------
r4 = P["r4"]   # one row per signal noise: none, 2.0, 1.0, 0.5, 0.25, exact
labels = ["Nothing", "Very\nnoisy", "Noisy", "Fair", "Good", "Exact"]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
a1.plot(range(len(r4)), [100 * (1 - r["same_pick"]) for r in r4], marker="o", ms=6, color=C[0])
a1.set_xticks(range(len(r4)))
a1.set_xticklabels(labels, fontsize=8)
a1.set_xlabel("What the AD can see of how players feel about each coach")
a1.set_ylabel("% of seasons the roster changes the pick")
a1.set_title("How often the roster changes who to hire")
a1.set_ylim(bottom=0)
a2.bar(np.arange(len(r4)) - 0.2, [r["roster_gained"] for r in r4], 0.38, color=C[3], label="Roster value gained")
a2.bar(np.arange(len(r4)) + 0.2, [-r["talent_given_up"] for r in r4], 0.38, color=C[2], label="Talent given up (negative)")
a2.plot(range(len(r4)), [r["gain"] for r in r4], marker="o", ms=6, color=INK, lw=1.5, label="Net gain")
a2.axhline(0, color=INK2, lw=0.8)
a2.set_xticks(range(len(r4)))
a2.set_xticklabels(labels, fontsize=8)
a2.set_xlabel("What the AD can see of how players feel about each coach")
a2.set_ylabel("SD, roster-aware pick minus talent-only pick")
a2.set_title("What the roster-aware pick trades")
a2.legend(fontsize=8)
fig.suptitle("Roster figure R4. The roster changes who to hire only when the AD can read how players feel about a coach",
             fontsize=11)
fig.tight_layout()
save(fig, "r4_who_to_hire.png")

# ---------------------------------------------------------------------------
# R5, from sweep.json: which findings hold as each setting moves. The checks
# behind R1-R6 are in sweep.py (evaluate).
# ---------------------------------------------------------------------------
LABELS = {
    "app_talent": "Appeal tied to talent", "app_fit": "Appeal tied to fit",
    "roster_scale": "Size of all roster effects", "loss_blind": "Loss if no coach in window",
    "loss_coach": "Loss from players who dislike him", "gain_in": "Value of incoming transfers",
    "follow": "Value of followers", "market_tau": "Days for portal market to clear",
    "follow_late": "Followers lost if hired after Jan 13",
}
HEADLINES = {
    "R1": "Hire no later than the first days of the portal window",
    "R2": "Wait for quarterfinal losers in many seasons",
    "R3": "Planning around the roster beats the old fixed cost",
    "R4": "Gettable coaches also bring less roster value",
    "R5": "Roster-aware pick comes from a richer program",
    "R6": "Seeing player appeal changes the pick and pays",
}

with plt.rc_context():
    matplotlib.rc_file_defaults()   # this map keeps matplotlib's default style, as it had when sweep.py drew it
    names = list(SWEEP["sweep"].keys())
    heads = list(HEADLINES.keys())
    fig, axes = plt.subplots(1, len(heads), figsize=(15, 5.0), sharey=True)
    cmap = ListedColormap(["#f2f2f2", "#257de0"])
    for ax, h in zip(axes, heads):
        grid = np.full((len(names), 5), np.nan)
        for i, n in enumerate(names):
            for j, row in enumerate(SWEEP["sweep"][n]):
                grid[i, j] = 1.0 if row["holds"][h] else 0.0
        ax.imshow(grid, cmap=cmap, vmin=0, vmax=1, aspect="auto")
        for i in range(len(names)):
            for j in range(5):
                if not np.isnan(grid[i, j]):
                    ax.text(j, i, "yes" if grid[i, j] else "no", ha="center", va="center", fontsize=7,
                            color="white" if grid[i, j] else "#666666")
        ax.set_xticks(range(5))
        ax.set_xticklabels(["low", "", "default", "", "high"], fontsize=8)
        ax.set_title(textwrap.fill(f"{h}. {HEADLINES[h]}", 26), fontsize=8.5)
        ax.set_xticks(np.arange(-0.5, 5, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, len(names), 1), minor=True)
        ax.grid(which="minor", color="white", linewidth=2)
        ax.grid(which="major", visible=False)
        ax.tick_params(which="minor", length=0)
    axes[0].set_yticks(range(len(names)))
    axes[0].set_yticklabels([LABELS[n] for n in names], fontsize=8)
    fig.suptitle("Roster figure R5. Which roster findings hold as each made-up setting moves (one at a time)", fontsize=11)
    fig.text(0.01, -0.03, "Blue 'yes' = the finding holds at that value. Each column is one setting value, "
             "from lowest to highest tested; the middle column is the default.\nSimulated data from roster_model.py "
             "(made-up settings, not real coaching data).", fontsize=8, color="#666666")
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "r5_robustness_map.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)

print("wrote r1-r5 to", OUT)
