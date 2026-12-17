"""Clean, single-point figures for the X thread (1600x900 PNG each).

Reads 0_base/results.json (from 0_base/run.py, which also computes Figure t04's numbers) and
0_base/sweep.json (from 0_base/sweep.py); runs no simulation. Writes the t04-t12 PNGs next to this file.

    python3 thread-figures/thread_figures.py    # a few seconds; runs from any folder
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "..", "0_base")

OUT = HERE

R = json.load(open(os.path.join(BASE, "results.json")))
ROB = json.load(open(os.path.join(BASE, "sweep.json")))

BLUE, ORANGE, GREEN, GOLD = "#257de0", "#f47230", "#00b894", "#f2a600"
LIGHT = "#b9d6f5"
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"

for f in font_manager.findSystemFonts():
    if "Inter" in f:
        font_manager.fontManager.addfont(f)
plt.rcParams.update({
    "font.family": "Inter",
    "font.size": 15,
    "axes.edgecolor": INK2,
    "axes.labelcolor": INK,
    "xtick.color": INK,
    "ytick.color": INK2,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.titlelocation": "left",
})

FOOT = "Simulation with illustrative settings. Talent in standard deviations (SD) of coaching talent."


def new_fig(left=0.06, bottom=0.21, width=0.90, top=0.71):
    fig = plt.figure(figsize=(8, 4.5), dpi=200)
    ax = fig.add_axes([left, bottom, width, top - bottom])
    return fig, ax


def finish(fig, name, title, subtitle, foot=FOOT):
    fig.text(0.04, 0.93, title, fontsize=19, fontweight="bold", color=INK, va="top")
    fig.text(0.04, 0.845, subtitle, fontsize=12.5, color=INK2, va="top")
    fig.text(0.04, 0.022, foot, fontsize=9, color=INK2)
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=200, facecolor="white")
    plt.close(fig)
    print("wrote", path)


def bar_labels(ax, bars, fmt, color=INK, size=15, pad=0.02):
    top = ax.get_ylim()[1]
    for b in bars:
        h = b.get_height()
        ax.text(b.get_x() + b.get_width() / 2, h + pad * top, fmt(h),
                ha="center", va="bottom", fontsize=size, fontweight="bold", color=color)


# t04: same record, less talent -----------------------------------------
def t04():
    t = R["t04_same_record"]
    all_m, av_m, gap = t["all"], t["gettable"], t["gap"]
    fig, ax = new_fig()
    bars = ax.bar([0, 1], [all_m, av_m], width=0.55, color=[LIGHT, BLUE])
    ax.set_ylim(0, 1.5)
    ax.set_xticks([0, 1], ["Other coaches with the\nsame record and budget", "The ones whose school\nwill let them go"],
                  fontsize=14)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    bar_labels(ax, bars, lambda h: f"{h:.2f}", size=17)
    ax.annotate("", xy=(0.74, av_m + 0.05), xytext=(0.30, all_m - 0.02),
                arrowprops=dict(arrowstyle="->", color=ORANGE, lw=2))
    ax.text(0.52, all_m + 0.08, f"about {gap:.2f} SD less talent", ha="center",
            fontsize=14, color=ORANGE, fontweight="bold")
    finish(fig, "t04_same_record_less_talent.png",
           "Same record, less talent",
           "Average talent of coaches with a top-10% record. The ones you can hire are the\n"
           "ones their current school, which knows them best, chose not to keep.")
    return all_m, av_m, gap


# t06: winner's curse -----------------------------------------------------
def t06():
    w = R["fig4_winners_curse"]
    keys = ["Face value", "Resource-adjusted", "Model-aware (Bayesian)"]
    names = ["Reads the record\nat face value", "Corrects for\nmoney and luck",
             "Also reads\n\"he's available\""]
    exp = [w[k]["predicted"] for k in keys]
    got = [w[k]["realized"] for k in keys]
    fig, ax = new_fig()
    x = np.arange(3)
    b1 = ax.bar(x - 0.19, exp, width=0.36, color=LIGHT)
    b2 = ax.bar(x + 0.19, got, width=0.36, color=BLUE)
    ax.set_ylim(0, 3.2)
    ax.set_xticks(x, names, fontsize=14)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    bar_labels(ax, b1, lambda h: f"{h:.2f}", color=INK2, size=14)
    bar_labels(ax, b2, lambda h: f"{h:.2f}", size=14)
    ax.text(-0.19, exp[0] / 2, "Expected", rotation=90, ha="center", va="center",
            fontsize=12, color=INK)
    ax.text(0.19, got[0] / 2, "Got", rotation=90, ha="center", va="center",
            fontsize=12, color="white", fontweight="bold")
    finish(fig, "t06_winners_curse.png",
           "Read records at face value, expect far too much",
           "Each season an athletic director hires the best-looking coach they can get.\n"
           "Light bar: the talent they expected. Dark bar: the talent they got.")


# t07: value of waiting vs portal cost ------------------------------------
def t07():
    s = R["fig7_roster_cost_sweep"]
    x = np.array(s["cost_jump"])
    g = np.array([s["by_cost"][str(c)]["gain_from_waiting"]
                  for c in s["cost_jump"]])
    be = s["break_even_cost_jump"]
    fig, ax = new_fig(left=0.11, bottom=0.24, width=0.85, top=0.70)
    ax.plot(x, g, color=BLUE, lw=3)
    ax.scatter([x[0]], [g[0]], color=BLUE, s=40, zorder=3)
    d = int(np.argmin(np.abs(x - 0.4)))
    ax.scatter([x[d]], [g[d]], color=ORANGE, s=60, zorder=3)
    ax.text(x[d] + 0.015, g[d] + 0.012, f"default: {g[d]:.2f} SD", color=ORANGE, fontsize=13,
            fontweight="bold", va="bottom")
    ax.text(x[-1], g[-1] + 0.012, f"{g[-1]:.2f} SD at twice\nthe default", color=INK2, fontsize=12,
            va="bottom", ha="right")
    ax.text(x[0] + 0.015, g[0], f"{g[0]:.2f} SD", color=BLUE, fontsize=13, va="center",
            fontweight="bold")
    ax.set_xlim(-0.02, 0.82)
    ax.set_ylim(0, 0.3)
    ax.set_yticks([0, 0.1, 0.2, 0.3])
    ax.yaxis.grid(True, color=GRID)
    ax.set_axisbelow(True)
    ax.set_xlabel("Cost of missing the transfer-portal window (SD of talent)", fontsize=13)
    ax.set_ylabel("Value of being able to wait", fontsize=13)
    finish(fig, "t07_value_of_waiting.png",
           "Waiting for playoff coaches pays",
           "The best coaches are still in the playoff when the portal opens. Waiting is worth\n"
           "most when missing the portal costs your roster little, but it never drops to zero here.")


# t08: later deadline, better hire ----------------------------------------
def t08():
    d = R["fig6_deadline_sweep"]
    keys = ["2.5", "3.5", "4.5", "5.5", "6.5"]
    labels = ["Dec 19", "Dec 26", "Jan 2", "Jan 9", "Jan 16"]
    tal = [d[k]["optimal_talent"] for k in keys]
    wait = [d[k]["hire_after_dec1_share"] for k in keys]
    fig, ax = new_fig(left=0.06, bottom=0.24, width=0.90, top=0.70)
    x = np.arange(5)
    ax.plot(x, tal, color=BLUE, lw=3, zorder=2)
    ax.scatter(x, tal, s=[90, 90, 140, 90, 140], color=[BLUE] * 5, zorder=3,
               edgecolor="white", linewidth=1.5)
    for i, (t, w) in enumerate(zip(tal, wait)):
        ax.text(i, t + 0.012, f"{t:.2f}", ha="center", va="bottom", fontsize=17, fontweight="bold")
        ax.text(i, min(tal) - 0.05, f"waits in {w:.0%}\nof seasons", ha="center", va="bottom",
                fontsize=10.5, color=INK2)
    ax.text(2, tal[2] + 0.034, "default", ha="center", va="bottom", fontsize=11, color=INK2)
    ax.set_xlim(-0.5, 4.5)
    ax.set_ylim(min(tal) - 0.06, max(tal) + 0.05)
    ax.set_xticks(x, labels, fontsize=14)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_xlabel("When the portal pressure peaks", fontsize=13)
    finish(fig, "t08_later_deadline_better_hire.png",
           "A later portal deadline buys a better hire",
           "Talent of the coach hired under the best waiting rule. With more time, the\n"
           "athletic director can see who survives the playoff before committing.")


# t09: when poaching happens ----------------------------------------------
def t09():
    h = R["fig8_funding_race"]["by_rho_lines"]["0.25"]["hazard_by_offseason"]
    fig, ax = new_fig(bottom=0.24)
    cols = [ORANGE] + [LIGHT] * (len(h) - 1)
    bars = ax.bar(range(len(h)), h, width=0.6, color=cols)
    ax.set_ylim(0, 0.25)
    ax.set_xticks(range(len(h)), ["1st", "2nd", "3rd", "4th", "5th", "6th"], fontsize=14)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    for i, v in enumerate(h):
        ax.text(i, v + 0.005, f"{v:.0%}" if v >= 0.005 else "<1%", ha="center", va="bottom",
                fontsize=16, fontweight="bold", color=ORANGE if i == 0 else INK2)
    ax.set_xlabel("Offseason after the breakout season", fontsize=13)
    finish(fig, "t09_when_poaching_happens.png",
           "Poached right after the breakout, or almost never",
           "Coaches who break out at a poor program. Share of those still there who get poached\n"
           "by a rich school in each offseason. Winning raises the budget, but slowly.")


# t10: the current school still learning ------------------------------------
def t10():
    k = R["fig9_funding_race_relaxed"]["knowledge"]
    a = k["Knows him well from day one (baseline)"]
    b = k["Starts vague, learns each season"]
    fig, ax = new_fig()
    bars = ax.bar([0, 1], [a["share_poached"], b["share_poached"]], width=0.5, color=[LIGHT, ORANGE])
    ax.set_ylim(0, 0.45)
    ax.set_xticks([0, 1], ["Current school knows\nits coach from day one", "Current school is still\nlearning what it has"],
                  fontsize=14)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    for i, r in enumerate([a, b]):
        ax.text(i, r["share_poached"] + 0.01, f"{r['share_poached']:.0%}", ha="center", va="bottom",
                fontsize=18, fontweight="bold", color=INK if i == 0 else ORANGE)
        ax.text(i, r["share_poached"] / 2, f"talent of those\npoached: {r['talent_poached']:.2f}",
                ha="center", va="center", fontsize=11.5, color=INK if i == 0 else "white")
    finish(fig, "t10_still_learning_doubles_poaching.png",
           "A school still learning what it has loses more",
           "Share of breakout coaches at a poor program poached within five offseasons.\n"
           "Coaches who stay average about 1.14 either way, so the poached are the weaker ones.")


# t11: poor vs rich programs ------------------------------------------------
def t11():
    d = R["fig2_discount_by_resources"]["gamma=0.5"]
    vals = [d["Low"], d["Middle"], d["High"]]
    fig, ax = new_fig()
    bars = ax.bar(range(3), vals, width=0.55, color=BLUE)
    ax.set_ylim(0, 0.32)
    ax.set_xticks(range(3), ["Poor programs", "Middle", "Rich programs"], fontsize=14)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    bar_labels(ax, bars, lambda h: f"{h:.2f} SD", size=16)
    finish(fig, "t11_poor_vs_rich_programs.png",
           "Being available is the tell, not a thin budget",
           "How much less talented the hireable coach is than others with the same top\n"
           "record and budget, by the coach's current program. A bit larger at poor ones.")


# t12: robustness ------------------------------------------------------------
HEAD = [
    ("H1", "Same record, hireable coach is worse"),
    ("H4", "A later deadline buys a better hire"),
    ("H5", "Poaching comes right after the breakout"),
    ("H6", "Fast funding keeps breakout coaches"),
    ("H8", "Fast funding keeps more coaches"),
    ("H7", "Poached coaches are the weaker ones"),
    ("H3", "Gap grows when the school knows more"),
    ("H2", "The gap is bigger at poor programs"),
]


def t12():
    counts = []
    for h, _ in HEAD:
        n = held = 0
        for s in ROB.values():
            for c in s["checks"]:
                if h in c:
                    n += 1
                    held += bool(c[h]["holds"])
        counts.append((held, n))
    fig = plt.figure(figsize=(8, 4.5), dpi=200)
    ax = fig.add_axes([0.50, 0.10, 0.37, 0.60])
    y = np.arange(len(HEAD))[::-1]
    shares = [a / b for a, b in counts]
    cols = [BLUE if s >= 0.9 else ORANGE for s in shares]
    ax.barh(y, shares, height=0.62, color=cols)
    ax.barh(y, [1] * len(y), height=0.62, color="none", edgecolor=GRID, lw=1)
    ax.set_xlim(0, 1)
    ax.set_yticks(y, [t for _, t in HEAD], fontsize=12.5, color=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xticks([])
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_visible(False)
    for yi, (a, b), s, c in zip(y, counts, shares, cols):
        ax.text(1.02, yi, f"{a} of {b}", va="center", fontsize=13, fontweight="bold", color=c,
                transform=ax.get_yaxis_transform())
    finish(fig, "t12_how_robust.png",
           f"{sum(a / b >= 0.9 for a, b in counts)} of {len(counts)} results hold almost everywhere",
           "Ten made-up settings, each moved across five values. How many of those runs\n"
           "each result held in.",
           foot="Simulation with illustrative settings. One setting moved at a time; the deadline "
                "result was tested on six of the ten settings.")
    return dict(zip([h for h, _ in HEAD], counts))


if __name__ == "__main__":
    print("t04", t04())
    t06(); t07(); t08(); t09(); t10(); t11()
    print("t12", t12())
