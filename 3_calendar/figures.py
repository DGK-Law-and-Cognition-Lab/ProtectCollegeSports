"""Piece 3, calendar: figures C1-C7. Reads 3_calendar/results.json, sweep.json and versions.json; writes
3_calendar/figures/.
No simulation.

    python3 3_calendar/figures.py     # a few seconds
"""
import json
import os
import sys
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import calendar_model as C  # noqa: E402

FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# Reference palette (dataviz skill), light mode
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

with open(os.path.join(HERE, "results.json")) as f:
    RES = json.load(f)
OUT = RES["out"]
HIRERS = list(RES["hirers"])
HSHORT = {h: h.split(" (")[0] + (" (Michigan-like)" if "Michigan" in h else "") for h in HIRERS}
HCOL = dict(zip(HIRERS, SER[:4]))
SCEN = list(RES["scenarios"])


def footer(fig, extra=""):
    fig.text(0.01, 0.005, NOTE + (" " + extra if extra else ""), fontsize=7.5, color=TXT2, ha="left", va="bottom")


def day_ticks(ax, lo=0, hi=66):
    ticks = [C.d(s) for s in ("2026-12-01", "2026-12-15", "2027-01-01", "2027-01-15", "2027-02-01")]
    ax.set_xticks([t for t in ticks if lo <= t <= hi])
    ax.set_xticklabels([C.label(t) for t in ticks if lo <= t <= hi])
    ax.set_xlim(lo - 1, hi)


# ----------------------------------------------------------------------------
def fig1_calendar():
    """The dated calendar under three schedules, and when hires happen now."""
    sc = RES["scenarios"]
    rows = [("Current rules", "Real 2026-27 calendar"),
            ("Jan 8 end", "Playoff ends Jan 8 (Sec. 206)"),
            ("Portal after final", "Portal opens after the final (Sec. 117-style)")]
    fig, axes = plt.subplots(2, 1, figsize=(11, 7.4), gridspec_kw=dict(height_ratios=[1.25, 1]), sharex=True)
    ax = axes[0]
    ax.grid(False)
    for i, (k, lab) in enumerate(rows):
        y = len(rows) - 1 - i
        c = sc[k]
        ax.add_patch(plt.Rectangle((C.ESP[0], y - 0.32), C.ESP[1] - C.ESP[0] + 1, 0.64, color=SER[3], lw=0))
        ax.add_patch(plt.Rectangle((C.BOWL_DAYS.min(), y - 0.12), C.BOWL_DAYS.max() - C.BOWL_DAYS.min() + 1, 0.24,
                                   color=GRID, lw=0))
        ax.add_patch(plt.Rectangle((c["portal_open"], y - 0.32), c["portal_len"], 0.64, color=SER[0], alpha=0.85, lw=0))
        for rk, nm in (("r1", "R1"), ("qf", "QF"), ("sf", "SF"), ("final", "Final")):
            ax.plot([c[rk]], [y], marker="o", ms=8, color=SER[1], mec="white", mew=2, zorder=3)
            ax.text(c[rk], y + 0.36, nm, ha="center", va="bottom", fontsize=8, color=TXT2)
        ax.text(-1.5, y, lab, ha="right", va="center", fontsize=9)
    ax.set_ylim(-0.6, len(rows) - 0.2)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    ax.set_title("The dated calendar: signing period, bowls, playoff rounds and the portal window", loc="left")
    ax.legend(handles=[Patch(color=SER[3], label="Early signing period (Dec 2-4)"),
                       Patch(color=GRID, label="Non-playoff bowls (Dec 15-Jan 2)"),
                       Patch(color=SER[0], label="Regular portal window"),
                       plt.Line2D([], [], marker="o", color=SER[1], lw=0, label="Last day of a playoff round")],
              loc="upper center", bbox_to_anchor=(0.5, -0.04), ncol=2, fontsize=8)
    ax = axes[1]
    days = np.array(OUT["Current rules"][HIRERS[0]]["day_hist"]["days"])
    w = 0.9
    for j, h in enumerate([HIRERS[0], HIRERS[3]]):
        dh = OUT["Current rules"][h]["day_hist"]
        tot = np.array(dh["playoff"]) + np.array(dh["bowl"]) + np.array(dh["other"])
        off = -0.5 + j
        ax.bar(days + off, tot * 100, width=w, color=SER[0] if j == 0 else SER[1], lw=0)
    ax.legend(handles=[Patch(color=SER[0], label="Poor hiring school"), Patch(color=SER[1], label="Top hiring school (Michigan-like)")],
              loc="upper right", fontsize=8)
    ax.set_ylabel("Share of searches\nthat hire that day (%)")
    ax.set_title("When schools hire under current rules (best plan)", loc="left")
    day_ticks(ax, 0, 72)
    fig.tight_layout(rect=(0.14, 0.03, 1, 1))
    footer(fig)
    fig.savefig(os.path.join(FIG, "c1_calendar_and_hire_dates.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------
def cum(dh):
    days = np.array(dh["days"])
    tot = np.array(dh["playoff"]) + np.array(dh["bowl"]) + np.array(dh["other"])
    return days, np.cumsum(tot)


def fig2_timing():
    """Share of searches done by each day: current rules vs Sec. 110; and when the coach can start."""
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.8), sharey=True)
    for ax, h in zip(axes, HIRERS):
        for k, col, ls, lab in (("Current rules", SER[0], "-", "Hired, current rules"),
                                ("Sec. 110 ban", SER[1], "-", "Hired, Sec. 110")):
            dd, cc = cum(OUT[k][h]["day_hist"])
            ax.step(dd, cc * 100, where="post", color=col, lw=2, ls=ls, label=lab)
        st = np.array(OUT["Sec. 110 ban"][h]["start_hist"], float)
        ax.step(np.arange(len(st)), np.cumsum(st) / st.sum() * 100, where="post", color=SER[1], lw=2, ls=":",
                label="Can start work, Sec. 110")
        ax.axvspan(C.d("2027-01-04"), C.d("2027-01-13") + 1, color=SER[0], alpha=0.08, lw=0)
        ax.set_title(HSHORT[h], loc="left")
        day_ticks(ax, 0, 58)
        ax.set_ylim(0, 102)
    axes[0].set_ylabel("Searches done by that day (%)")
    axes[0].text(C.d("2027-01-04") + 0.5, 4, "portal\nwindow", fontsize=7.5, color=TXT2)
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="upper left", bbox_to_anchor=(0.01, 0.93), ncol=3, fontsize=8)
    fig.suptitle("Under Sec. 110 schools hire later, and many hires still cannot start work when hired", x=0.01,
                 ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.04, 1, 0.86))
    footer(fig)
    fig.savefig(os.path.join(FIG, "c2_when_hired_and_when_working.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------
def grouped_change(ax, scen, metric, title, xlabel, invert=True):
    base_ = {h: OUT["Current rules"][h]["optimal"][metric] for h in HIRERS}
    n = len(scen)
    bh = 0.8 / len(HIRERS)
    for j, h in enumerate(HIRERS):
        vals = [OUT[s][h]["optimal"][metric] - base_[h] for s in scen]
        y = np.arange(n) - 0.4 + bh * (j + 0.5)
        ax.barh(y, vals, height=bh * 0.88, color=HCOL[h], lw=0, label=HSHORT[h])
    ax.axvline(0, color=GRAY, lw=1)
    ax.set_yticks(np.arange(n))
    ax.set_yticklabels(scen)
    if invert:
        ax.invert_yaxis()
    ax.set_title(title, loc="left")
    ax.set_xlabel(xlabel)
    ax.grid(axis="y", visible=False)


def fig3_policies():
    scen = [s for s in SCEN if s != "Current rules"]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 6.2), sharey=True)
    grouped_change(axes[0], scen, "net", "Overall value of the hire", "Change from current rules (talent SD)")
    grouped_change(axes[1], scen, "theta", "Talent of the hire", "Change from current rules (talent SD)", invert=False)
    h_, l_ = axes[0].get_legend_handles_labels()
    fig.legend(h_, l_, loc="upper right", ncol=4, fontsize=8, title="Hiring school's budget", title_fontsize=8)
    fig.suptitle("Which calendar rules help or hurt each hiring school", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 0.90))
    footer(fig, "Overall value = talent + roster + recruiting - costs.")
    fig.savefig(os.path.join(FIG, "c3_policy_effects.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------
PAIRS = [("Real calendar", "Current rules", "Sec. 110 ban"),
         ("Playoff ends Jan 8", "Jan 8 end", "Sec. 110 + Jan 8 end"),
         ("Portal after final", "Portal after final", "Sec. 110 + portal after final"),
         ("Both (binding calendar)", "Jan 8 end + portal after final", "Sec. 110 + Jan 8 end + portal after final")]


def fig4_complements():
    fig, ax = plt.subplots(figsize=(9, 4.6))
    bw = 0.8 / len(HIRERS)
    labs = {"Real calendar": "Real calendar", "Playoff ends Jan 8": "Playoff ends Jan 8",
            "Portal after final": "Portal after final", "Both (binding calendar)": "Both"}
    for j, h in enumerate(HIRERS):
        e = [RES["ban_effect"][labs[p[0]]][h]["net"] for p in PAIRS]
        x = np.arange(len(PAIRS)) - 0.4 + bw * (j + 0.5)
        ax.bar(x, [q["mean"] for q in e], width=bw * 0.88, color=HCOL[h], lw=0, label=HSHORT[h],
               yerr=[q["margin"] for q in e], error_kw=dict(ecolor=TXT2, lw=1, capsize=2))
    ax.axhline(0, color=GRAY, lw=1)
    ax.set_xticks(np.arange(len(PAIRS)))
    ax.set_xticklabels([p[0] for p in PAIRS])
    ax.set_ylabel("Effect of adding Sec. 110\non overall value (talent SD)")
    ax.grid(axis="x", visible=False)
    ax.legend(fontsize=8, title="Hiring school's budget", title_fontsize=8, loc="best")
    ax.set_title("A binding calendar removes the ban's cost for rich and top schools, not poor ones", loc="left")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    footer(fig, "Same simulated seasons with and without the ban; lines show 95% margins.")
    fig.savefig(os.path.join(FIG, "c4_ban_by_calendar.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------
def fig5_who():
    scen = ["Current rules", "Sec. 110 ban", "Jan 8 end", "Sec. 110 + Jan 8 end",
            "Sec. 110 + Jan 8 end + portal after final", "December portal (Dec 8-17)"]
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.8), sharey=True)
    bh = 0.8 / len(HIRERS)
    for k, (metric, title, xl) in enumerate((("share_playoff_coach", "Hires who coached in the playoff", "Share of hires (%)"),
                                             ("share_delayed", "Hires who must wait to start work", "Share of hires (%)"))):
        ax = axes[k]
        for j, h in enumerate(HIRERS):
            v = [OUT[s][h]["optimal"][metric] * 100 for s in scen]
            y = np.arange(len(scen)) - 0.4 + bh * (j + 0.5)
            ax.barh(y, v, height=bh * 0.88, color=HCOL[h], lw=0, label=HSHORT[h])
        ax.set_title(title, loc="left")
        ax.set_xlabel(xl)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(np.arange(len(scen)))
    axes[0].set_yticklabels(scen)
    axes[0].invert_yaxis()
    axes[1].legend(fontsize=8, loc="lower right")
    fig.suptitle("Who gets hired, and whether the new coach can start work right away", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    footer(fig)
    fig.savefig(os.path.join(FIG, "c5_who_gets_hired.png"))
    plt.close(fig)


# ----------------------------------------------------------------------------
def fig6_robustness(findings):
    """findings: list of (code, text, fn); verdicts were worked out season by season in sweep.py."""
    p = os.path.join(HERE, "sweep.json")
    if not os.path.exists(p):
        return None
    with open(p) as f:
        rob = json.load(f)
    keys = list(rob["sweep"])
    nv = len(rob["sweep"][keys[0]]["values"])
    code_of = {"fails": 0.0, "unclear": 1.0, "holds": 2.0}
    cells = np.full((len(findings), len(keys) * nv), np.nan)
    for i, (code, _, _) in enumerate(findings):
        for a, k in enumerate(keys):
            for b, v in enumerate(rob["sweep"][k]["values"]):
                cells[i, a * nv + b] = code_of[rob["verdicts"][k][v][code]["verdict"]]
    # the all-default run sits in every column group: count it once
    dflt = [a * nv + rob["sweep"][k]["values"].index(rob["sweep"][k]["default"]) for a, k in enumerate(keys)]
    once = [j for j in range(cells.shape[1]) if j not in dflt[1:]]
    tally = {c: {n: int((cells[i, once] == x).sum()) for n, x in code_of.items()} for i, (c, _, _) in enumerate(findings)}
    fig, ax = plt.subplots(figsize=(13, 0.55 * len(findings) + 2.6))
    cmap = matplotlib.colors.ListedColormap([SER[7], GRID, SER[5]])
    ax.imshow(cells, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    for i in range(cells.shape[0]):
        for j in range(cells.shape[1]):
            x = int(cells[i, j])
            ax.text(j, i, "✗?✓"[x], ha="center", va="center", color=TXT2 if x == 1 else "white", fontsize=8)
    for a, k in enumerate(keys):       # the value tried, above each column (d = default)
        for b, v in enumerate(rob["sweep"][k]["values"]):
            lab = "d" if v == rob["sweep"][k]["default"] else (f"{float(v):g}" if k != "cal.hirer_last" else C.label(int(v)))
            ax.text(a * nv + b, -0.65, lab, ha="center", va="bottom", fontsize=6, color=TXT2)
    ax.set_yticks(range(len(findings)))
    ax.set_yticklabels([f"{c}. {t}" for c, t, _ in findings], fontsize=8)
    ax.set_xticks([a * nv + 1 for a in range(len(keys))])
    ax.set_xticklabels([textwrap.fill(rob["sweep"][k]["label"], 19) for k in keys], fontsize=6.5, rotation=0)
    for a in range(1, len(keys)):
        ax.axvline(a * nv - 0.5, color="white", lw=3)
    ax.grid(False)
    ax.set_title("Which findings hold as each made-up setting moves (d = default)", loc="left", pad=22)
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    footer(fig, "Check = holds, cross = the reverse is true, ? = too close to call at 95%.")
    fig.savefig(os.path.join(FIG, "c6_robustness_map.png"))
    plt.close(fig)
    return tally


# ----------------------------------------------------------------------------
def fig7_versions():
    """The Senate's first version and the final Act (versions.json), and what the leaving-buyout limit adds."""
    path = os.path.join(HERE, "versions.json")
    if not os.path.exists(path):
        return
    V = json.load(open(path))
    nm = V["names"]
    ban, senate, h_pre, h_post = nm["ban"], nm["senate"], nm["house_pre"], nm["house_post"]
    A = [(ban, "Ban alone (Sec. 110)"),
         (senate, "Senate's first version: ban + Jan 8 end + portal after final + money rules"),
         (h_pre, "Final Act before 2028: ban + calendar sections + buyout limit, no money rules"),
         (h_post, "Final Act from 2028: all of it + buyout limit")]
    B = [("Current rules", "On its own"), ("Sec. 110 ban", "With the ban"),
         ("Ban + calendar sections", "With the ban and the calendar sections"), ("Whole Act", "With the whole Act")]
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    x = np.arange(len(HIRERS))
    w = 0.2
    for ax, rows, get, cols, title, yl in (
            (axes[0], A, lambda k, h: V["vs_current"][k][h]["net"], SER[:4],
             "A. Each version of the bill against current rules", "Value of the hire, change vs current rules (SD)"),
            (axes[1], B, lambda k, h: V["buyout_effect"][k][h]["net"], [SER[4], SER[5], SER[6], SER[7]],
             "B. What the limit on leaving buyouts adds (note the much smaller scale)",
             "Value of the hire, with minus without the limit (SD)")):
        for j, ((k, lab), col) in enumerate(zip(rows, cols)):
            d = [get(k, h) for h in HIRERS]
            ax.bar(x + (j - 1.5) * w, [v["mean"] for v in d], w * 0.9, color=col, label=lab,
                   yerr=[v["margin"] for v in d], error_kw=dict(ecolor=TXT2, lw=1, capsize=2))
        ax.axhline(0, color=TXT2, lw=1)
        ax.set_xticks(x)
        ax.set_xticklabels([HSHORT[h].replace(" (", "\n(") for h in HIRERS], fontsize=9)
        ax.set_title(title, loc="left", fontsize=10)
        ax.set_ylabel(yl)
        ax.legend(fontsize=7.5, loc="upper left", ncol=1)
    for j, (k, lab) in enumerate(B):          # the bound: no buyout at all at $80M+ schools
        d = [V["buyout_effect_bound"][k][h]["net"]["mean"] for h in HIRERS]
        axes[1].plot(x + (j - 1.5) * w, d, "D", color=TXT, ms=4.5, mec="white", mew=0.8, zorder=5,
                     label="Bound: no buyout at all at $80M+ schools" if j == 0 else None)
    lo = min(ax.get_ylim()[0] for ax in axes)
    axes[0].set_ylim(lo * 1.1, max(0.6, axes[0].get_ylim()[1]) * 1.05)
    axes[1].set_ylim(-0.034, 0.026)           # room below zero for the legend
    axes[1].legend(fontsize=7.5, loc="lower left", ncol=1)
    fig.suptitle("The whole Act, first and final versions, for one hiring school whose rivals do not respond",
                 x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95))
    footer(fig, "Bars: 95% margins, same simulated seasons in every scenario. Buyout limit (final Act): what a "
                "coach owes when he leaves,\nunder one year's salary at schools over $80M, applied to every contract. The "
                "final Act has no retention fund before 2028: it delays the ban on pay above the cap, which the fund is an exception to.")
    fig.savefig(os.path.join(FIG, "c7_senate_and_house_versions.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig1_calendar(); fig2_timing(); fig3_policies(); fig4_complements(); fig5_who(); fig7_versions()
    try:
        from findings import FINDINGS
        print(fig6_robustness(FINDINGS))
    except ImportError:
        pass
    print("figures written to", FIG)
