"""Piece 5, firing: figures F1-F6. Reads results.json, calibration.json, payout_check.json and sweep.json, all in
5_firing/; writes 5_firing/figures/. No simulation.

    python3 5_firing/figures.py     # a few seconds
"""
import json
import os
import sys
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import firing_model as F  # noqa: E402

FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
# Reference palette (dataviz skill), light mode, as in the other pieces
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
RES = json.load(open(os.path.join(HERE, "results.json")))
CAL = json.load(open(os.path.join(HERE, "calibration.json")))
MAIN, BOUND = "spare money first", "all from players"
BIG = "$80M+ schools"


def save(fig, name, extra=""):
    fig.text(0.01, 0.005, NOTE + (" " + extra if extra else ""), fontsize=7.5, color=TXT2, ha="left", va="bottom")
    fig.savefig(os.path.join(FIG, name), bbox_inches="tight")
    plt.close(fig)


def title(fig, s):
    fig.suptitle(s, x=0.01, y=0.995, ha="left", va="top", fontsize=12, fontweight="bold")


# ----------------------------------------------------------------------------
def fig1_fit():
    """When coaches are fired: the model against the real seasons it was fitted to."""
    names = {"power": "ACC, Big 12, Big Ten, SEC", "rest": "Every other FBS school"}
    st = CAL[MAIN]["stretches"]
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
    x, w = np.arange(len(st)), 0.27
    for ax, g in zip(axes, names):
        f = CAL[MAIN]["fit"][g]
        now = RES["real"]["2026 season so far"][g]
        for j, (v, col) in enumerate(((f["real"], SER[0]), (f["model"], SER[1]), (np.array(now) / sum(now), GRAY))):
            ax.bar(x + (j - 1) * w, 100 * np.array(v), w * 0.92, color=col)
            for i, y in enumerate(v):
                ax.text(x[i] + (j - 1) * w, 100 * y + 1, f"{100 * y:.0f}", ha="center", fontsize=8, color=TXT2)
        ax.set_xticks(x)
        ax.set_xticklabels(st)
        ax.set_title(names[g], loc="left")
        ax.text(0, -0.17, f"{sum(f['n']):.0f} real firings in five seasons; {sum(now):.0f} so far in 2026", transform=ax.transAxes,
                fontsize=8.5, color=TXT2)
        ax.grid(axis="x", visible=False)
    axes[0].set_ylabel("Share of the season's firings (%)")
    fig.legend(handles=[Patch(color=SER[0], label="Real, 2021-22 to 2025-26 (fitted to)"), Patch(color=SER[1], label="Model, current rules"),
                        Patch(color=GRAY, label="Real, 2026 season so far (not used in the fit)")],
               loc="upper left", bbox_to_anchor=(0.01, 0.94), ncol=3, fontsize=9)
    title(fig, "The model fires at the real rate, but too often in September and too seldom in October")
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    save(fig, "F1_when_fired.png", "Firings from Sep 1 to Jan 31; how often each group fires is fitted exactly.")


def fig2_dates():
    """Firings at $80M+ schools, running total over the season: current buyouts, the cap, no buyouts."""
    days = np.array(RES["date_days"])
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.7), sharey=True)
    sets = (("Without Sec. 110", (F.CUR, F.CAP, F.NONE)), ("With the Sec. 110 ban", (F.BAN, F.BAN_CAP, F.BAN_NONE)))
    labs = ("Current buyouts", "Firing cap (one year)", "No firing buyouts")
    for ax, (t, rules) in zip(axes, sets):
        ends = []
        for s, col in zip(rules, (GRAY, SER[0], SER[1])):
            y = np.cumsum(RES["out"][MAIN][s]["firing"][BIG]["per_date"])
            ax.plot(days, y, color=col, lw=2, marker="o", ms=5, mec="white", mew=1)
            ends.append(y[-1])
        ys = np.array(ends)
        order = np.argsort(ys)
        put = ys.copy()
        for a, b in zip(order[:-1], order[1:]):
            put[b] = max(put[b], put[a] + 0.36)
        for y, p in zip(ys, put):
            ax.text(days[-1] + 2, p, f"{y:.1f}", va="center", fontsize=9)
        ax.set_title(t, loc="left")
        ax.set_xticks(days[::2])
        ax.set_xticklabels(RES["dates"][::2])
        ax.set_xlim(days[0] - 2, days[-1] + 9)
    axes[0].set_ylim(0)
    axes[0].set_ylabel(f"Firings so far, {BIG} (per season)")
    fig.legend(handles=[Line2D([], [], color=c, lw=2, marker="o", ms=5, mec="white", label=n) for c, n in zip((GRAY, SER[0], SER[1]), labs)],
               loc="upper left", bbox_to_anchor=(0.01, 0.94), ncol=3, fontsize=9)
    title(fig, "With a steady buyout, cheaper firing means somewhat more firings on much the same dates")
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    save(fig, "F2_firing_dates.png", "Right of each line: the season's total. Main case: spare money pays the buyout first, and the buyout does not drop during the season.")


def fig3_changes():
    """What the cap and the ban change, in both cases of what a buyout costs."""
    rows = [("Firing cap", "Firing cap, current rules"), ("No firing buyouts", "No firing buyouts, current rules"),
            ("Firing cap, with the ban", "Firing cap, with the ban"),
            ("No firing buyouts, with the ban", "No firing buyouts, with the ban"),
            ("Firing cap, in the final Act", "Firing cap, in the final Act"),
            ("Ban", "Ban, current buyouts"), ("Ban + firing cap", "Ban and firing cap together"),
            ("Final Act, today's calendar", "Final Act, today's calendar"),
            ("Final Act, with the calendar sections", "Final Act, with Secs. 206 and 117")]
    cols = [("Firings per season", "All", "fired", 1), ("Openings per season", "All", "openings", 1),
            (f"Average firing day,\n{BIG}", BIG, "mean firing day", 1)]
    fig, axes = plt.subplots(1, 3, figsize=(12.5, 5.2), sharey=True)
    ys = np.arange(len(rows))[::-1].astype(float)
    ys[:5] += 0.5
    for ax, (t, g, key, k) in zip(axes, cols):
        for case, col, off in ((MAIN, SER[0], 0.14), (BOUND, SER[1], -0.14)):
            for y, (_, r) in zip(ys, rows):
                d = RES["change"][case][r][g][key]
                ax.plot([k * (d["mean"] - d["margin"]), k * (d["mean"] + d["margin"])], [y + off] * 2, color=col, lw=2, solid_capstyle="round")
                ax.plot(k * d["mean"], y + off, "o", ms=7.5, color=col, mec="white", mew=1.2, zorder=3)
        ax.axvline(0, color=TXT2, lw=1)
        ax.axhline((ys[4] + ys[5]) / 2, color=GRID, lw=1)
        ax.set_title(t, loc="left")
        ax.grid(axis="y", visible=False)
    axes[0].set_xlabel("Change per season")
    axes[1].set_xlabel("Change per season")
    axes[2].set_xlabel("Change in days (left of zero = earlier)")
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([r[0] for r in rows], fontsize=9.5, color=TXT)
    fig.legend(handles=[Line2D([], [], color=SER[0], marker="o", ms=7.5, mec="white", lw=2, label="Spare money pays the buyout first (main case)"),
                        Line2D([], [], color=SER[1], marker="o", ms=7.5, mec="white", lw=2, label="Every buyout dollar comes from players (harsher case)")],
               loc="upper left", bbox_to_anchor=(0.01, 0.95), ncol=2, fontsize=9)
    cap, ban = (RES["change"][MAIN][r]["All"]["fired"]["mean"] for r in ("Firing cap, current rules", "Ban, current buyouts"))
    title(fig, f"In the main case the firing cap adds {cap:.1f} firings a season; the Sec. 110 ban takes {-ban:.1f} away")
    fig.tight_layout(rect=(0, 0.04, 1, 0.89))
    save(fig, "F3_changes.png", "Top five rows: what the firing cap adds. Bottom four: against current rules. Lines: 95% margins, same seasons.")


def fig4_owed():
    """What schools owe the coaches they fire."""
    rows = [(F.CUR, "Current rules"), (F.CAP, "Firing cap"), (F.BAN, "Ban"), (F.BAN_CAP, "Ban + firing cap"),
            (F.ACT, "Final Act, today's calendar"), (F.FULL, "Final Act, with the\ncalendar sections")]
    fig, ax = plt.subplots(figsize=(9, 3.9))
    y = np.arange(len(rows))[::-1]
    big = np.array([RES["out"][MAIN][s]["firing"][BIG]["owed_per_year"] for s, _ in rows])
    small = np.array([RES["out"][MAIN][s]["firing"]["Schools under $80M"]["owed_per_year"] for s, _ in rows])
    ax.barh(y, big, height=0.62, color=SER[0])
    ax.barh(y, small, left=big + 1, height=0.62, color=GRAY)
    for yi, b, s in zip(y, big, small):
        ax.text(b + s + 4, yi, f"${b + s:.0f}M", va="center", fontsize=9)
    ax.set_yticks(y)
    ax.set_yticklabels([r[1] for r in rows], color=TXT)
    ax.set_xlabel("Owed to the coaches fired in one season ($M in all)")
    ax.set_xlim(0, (big + small).max() * 1.12)
    ax.grid(axis="y", visible=False)
    fig.legend(handles=[Patch(color=SER[0], label=BIG), Patch(color=GRAY, label="Schools under $80M")],
               loc="upper left", bbox_to_anchor=(0.01, 0.93), ncol=2, fontsize=9)
    title(fig, "The cap cuts what fired coaches are owed by more than half")
    fig.tight_layout(rect=(0, 0.05, 1, 0.88))
    save(fig, "F4_owed.png", "Once every contract at $80M+ schools has been signed under the cap.")


def fig5_payout():
    """How much a buyout holds a school back: whom each answer has schools fire, and what the cap then does."""
    paths = [os.path.join(HERE, x) for x in ("payout_check.json", "sweep.json")]
    if not all(map(os.path.exists, paths)):
        return
    chk, rob = (json.load(open(x)) for x in paths)
    rows = [("Spare money first, over 5 years", "Buyout paid over 5 years", "Spare money first, paid over 5 years"),
            ("Spare money first, over 3 years (main case)", "Defaults", "Spare money first, over 3 years (main case)"),
            ("Spare money first, over 2 years", "Buyout paid over 2 years", "Spare money first, over 2 years"),
            ("All from players, over 3 years", "Every buyout dollar comes from players", "All from players, over 3 years"),
            ("Spare money first, in 1 year", "Buyout paid over 1 year", "Spare money first, all in 1 year")]
    full = {"Defaults": MAIN, "Every buyout dollar comes from players": BOUND}     # run.py's cases: 10,000 seasons

    def adds(sw):
        change = RES["change"][full[sw]]["Firing cap, current rules"] if sw in full else rob["out"][sw]["change"]["cap"]
        return change[BIG]["fired"]

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.4), sharey=True, gridspec_kw=dict(width_ratios=(1.35, 1)))
    y = np.arange(len(rows))[::-1]
    real = sorted(x["years"] for x in chk["real"]["A"])
    axes[0].plot(real, [len(rows)] * len(real), "o", ms=8, color=SER[0], mec="white", mew=1.2)
    for yi, (case, sw, _) in zip(y, rows):
        q = chk["cases"][case]["A"]["fired"]
        axes[0].plot([q[0], q[4]], [yi, yi], color=SER[1], lw=3, solid_capstyle="round")
        axes[0].plot(q[2], yi, "o", ms=8, color=SER[1], mec="white", mew=1.2, zorder=3)
        d = adds(sw)
        axes[1].barh(yi, d["mean"], height=0.55, color=SER[0])
        axes[1].text(d["mean"] + 0.2, yi, f"+{d['mean']:.1f}", va="center", fontsize=9)
    axes[0].axvline(chk["line"], color=TXT2, lw=1, ls=(0, (3, 3)))
    axes[0].set_yticks([len(rows)] + list(y))
    axes[0].set_yticklabels(["Real coaches fired, 2025 and 2026"] + [r[2] for r in rows], fontsize=9, color=TXT)
    axes[0].set_xlim(0)
    axes[0].set_xlabel("Years of pay owed to fired SEC and Big Ten coaches, current rules")
    axes[0].set_title("Whom schools fire", loc="left")
    axes[1].set_xlabel(f"Firings a season the cap adds, {BIG}")
    axes[1].set_title("What the cap then does", loc="left")
    axes[1].set_xlim(0, 1.12 * max(adds(r[1])["mean"] for r in rows))
    for ax in axes:
        ax.grid(axis="y", visible=False)
    title(fig, "The harder buyouts are assumed to bite, the more the cap does, and the worse the model fits whom schools fire")
    fig.tight_layout(rect=(0, 0.05, 1, 0.94))
    save(fig, "F5_payout_check.png", "Orange: the middle 80% of fired coaches and the median. Dashed: 4 years. Every case fires at the real rate.")


def fig6_robustness():
    path = os.path.join(HERE, "sweep.json")
    if not os.path.exists(path):
        return None
    rob = json.load(open(path))
    settings, fids = rob["settings"], list(rob["findings"])
    code = {"fails": 0.0, "unclear": 1.0, "holds": 2.0}
    cells = np.array([[code[rob["out"][s]["findings"][i]["verdict"]] for i in fids] for s in settings])
    fig, ax = plt.subplots(figsize=(11.5, 0.3 * len(settings) + 3.2))
    ax.imshow(cells, cmap=matplotlib.colors.ListedColormap([SER[7], GRID, SER[5]]), vmin=0, vmax=2, aspect="auto")
    for i in range(cells.shape[0]):
        for j in range(cells.shape[1]):
            v = int(cells[i, j])
            ax.text(j, i, "✗?✓"[v], ha="center", va="center", color=TXT2 if v == 1 else "white", fontsize=9)
    for i in range(1, len(settings)):
        ax.axhline(i - 0.5, color="white", lw=2)
    for j in range(1, len(fids)):
        ax.axvline(j - 0.5, color="white", lw=2)
    ax.set_yticks(range(len(settings)))
    ax.set_yticklabels(settings, fontsize=8.5, color=TXT)
    ax.set_xticks(range(len(fids)))
    ax.set_xticklabels([textwrap.fill(f"{f}. {rob['findings'][f]}", 19) for f in fids], fontsize=7.5, color=TXT)
    ax.xaxis.tick_top()
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    title(fig, "Which findings hold as each made-up setting of the firing piece moves")
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    save(fig, "F6_robustness_map.png", f"Check = holds, cross = the reverse is true, ? = too close to call at 95%. {rob['n_test']:,} test seasons per setting.")
    return rob["counts"]


if __name__ == "__main__":
    fig1_fit()
    fig2_dates()
    fig3_changes()
    fig4_owed()
    fig5_payout()
    print(fig6_robustness())
    print("figures written to", FIG)
