"""Analytic check: figure A1. Reads analytic/check.json (from check.py); writes analytic/figures/. No simulation.

    python3 analytic/figures.py       # a few seconds; runs from any folder
"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# same palette and style as 3_calendar/figures.py
TXT, TXT2, GRID = "#191919", "#666666", "#e4e4e4"
SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRAY = "#9c9c9c"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRAY, "axes.labelcolor": TXT, "xtick.color": TXT2,
    "ytick.color": TXT2, "text.color": TXT, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "figure.dpi": 150,
})
NOTE = "Simulated with made-up settings: read directions and rough sizes, not forecasts."
PARTS = [("signing", "Signing period missed", SER[0]), ("no_coach", "Days with no coach at work", SER[3]),
         ("portal", "Portal days and transfers lost", SER[1]), ("mid_playoff", "No mid-playoff cost (a saving)", SER[2])]

with open(os.path.join(HERE, "check.json")) as f:
    CHK = json.load(f)


def short(h):
    return h.split(" (")[0]


def fig_a1():
    labs = list(CHK["pairs"])                                   # fixed order: real calendar first
    hirers = list(CHK["results"][labs[0]])                      # check.py stores them poor to top
    fig, axes = plt.subplots(1, len(labs), figsize=(13, 4.8), sharey=True)
    x = np.arange(len(hirers))
    lo, hi = 0.0, 0.0
    for ax, lab in zip(axes, labs):
        rs = [CHK["results"][lab][h] for h in hirers]
        up, down = np.zeros(len(hirers)), np.zeros(len(hirers))
        for key, _, col in PARTS:
            v = np.array([r["formula_parts"][key] for r in rs])
            ax.bar(x, np.where(v > 0, v, 0), bottom=up, width=0.6, color=col, lw=0)
            ax.bar(x, np.where(v < 0, v, 0), bottom=down, width=0.6, color=col, lw=0)
            up += np.where(v > 0, v, 0)
            down += np.where(v < 0, v, 0)
        lo, hi = min(lo, down.min()), max(hi, up.max())
        tot = [r["cost"]["formula"]["mean"] for r in rs]
        ax.scatter(x, tot, marker="_", s=500, color=TXT, lw=2, zorder=3)
        sd = [r["cost"]["same_day"]["mean"] for r in rs]
        ax.scatter(x + 0.18, sd, marker="D", s=28, facecolor="white", edgecolor=TXT, lw=1.2, zorder=4)
        full = [r["cost"]["full"] for r in rs]
        ax.errorbar(x + 0.36, [q["mean"] for q in full], yerr=[q["margin"] for q in full], fmt="o", ms=5,
                    color=TXT, ecolor=TXT, elinewidth=1, capsize=2, zorder=4)
        ax.axhline(0, color=GRAY, lw=1)
        ax.set_xticks(x + 0.12)
        ax.set_xticklabels([short(h) for h in hirers])
        ax.set_title(lab, loc="left")
        ax.grid(axis="x", visible=False)
    axes[0].set_ylim(lo * 1.15, hi * 1.06)   # every stacked bar in view
    axes[0].set_ylabel("Cost of Sec. 110 (talent SD; up = worse)")
    handles = [Patch(color=c, label=l) for _, l, c in PARTS] + [
        Line2D([], [], marker="_", ms=14, mew=2, ls="", color=TXT, label="Formula: same plan, later start"),
        Line2D([], [], marker="D", ms=5, ls="", mfc="white", mec=TXT, label="Same day, best option under the ban"),
        Line2D([], [], marker="o", ms=5, ls="", color=TXT, label="Full response (piece 3), 95% margin")]
    fig.legend(handles=handles, loc="lower center", ncol=4, fontsize=8, bbox_to_anchor=(0.5, 0.05))
    fig.suptitle("The ban's cost: the delay formula (bars) against the simulation (markers), by calendar",
                 x=0.01, ha="left", fontweight="bold", fontsize=12)
    fig.tight_layout(rect=(0, 0.17, 1, 0.96))
    fig.text(0.01, 0.005, NOTE + " Same simulated seasons in every comparison.", fontsize=7.5, color=TXT2,
             ha="left", va="bottom")
    fig.savefig(os.path.join(FIG, "a1_formula_vs_simulation.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig_a1()
    print("wrote a1 to", FIG)
