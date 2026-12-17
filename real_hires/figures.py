"""Real-hire check: figures R1-R2. Reads real_hires/compare.json and hire_days.csv; writes real_hires/figures/.
No simulation.

    python3 real_hires/figures.py     # a few seconds
"""
import csv
import json
import os
from datetime import date

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# Reference palette (dataviz skill), light mode, as in 3_calendar/figures.py
TXT, TXT2, GRID = "#191919", "#666666", "#e4e4e4"
SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRAY, BAND = "#9c9c9c", "#efefef"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRAY, "axes.labelcolor": TXT, "xtick.color": TXT2,
    "ytick.color": TXT2, "text.color": TXT, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "figure.dpi": 150,
})
TIERS = {"A": "SEC, Big Ten, Notre Dame", "B": "ACC, Big 12, Pac-12", "C": "Every other FBS school"}

with open(os.path.join(HERE, "compare.json")) as f:
    CMP = json.load(f)
with open(os.path.join(HERE, "hire_days.csv"), newline="") as f:
    ROWS = list(csv.DictReader(f))
ALL, LATE = "All five cycles", "2024-25 and 2025-26"


def footer(fig, text):
    fig.text(0.01, 0.005, text, fontsize=7.5, color=TXT2, ha="left", va="bottom")


# ----------------------------------------------------------------------------
def fig1_model_vs_real():
    """Six measures, real hires against the model's current-rules hires, one panel per tier."""
    def jan4(s):
        k = s["timing"]["Jan 4-13"]["k"] + s["timing"]["Jan 14 on"]["k"]
        n = s["n"]
        z = 1.96
        ph = k / n
        den = 1 + z * z / n
        mid = (ph + z * z / (2 * n)) / den
        half = z * (ph * (1 - ph) / n + z * z / (4 * n * n)) ** 0.5 / den
        return dict(share=ph, lo=mid - half, hi=mid + half, k=k, n=n)

    rows = [  # label, real measure, model measure, period
        ("Hired a sitting FBS head coach", lambda s: s["sitting_fbs_hc"], lambda m: 1.0, ALL),
        ("Hired by Dec 1", lambda s: s["timing"]["By Dec 1"], lambda m: m["timing"]["Dec 1"], ALL),
        ("Hired Jan 4 or later", jan4, lambda m: m["timing"]["Jan 4-13"] + m["timing"]["Jan 14 on"], ALL),
        ("Head-coach hires: old team\nstill had a bowl or playoff game", lambda s: s["hc_still_playing"],
         lambda m: m["still_playing"], ALL),
        ("Head-coach hires: old team\nin the 12-team playoff (2024-26)", lambda s: s["old_post"]["playoff"],
         lambda m: m["old_post"]["playoff"], LATE),
        ("Head-coach hires: old school\noutside the power conferences", lambda s: s["old_tier"]["C"],
         lambda m: m["old_tier"]["C"], ALL),
        ("Sec. 110 would bar the hire\n(old team still playing)", lambda s: s["barred_narrow"],
         lambda m: m["still_playing"], ALL),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.6), sharey=True)
    ys = list(range(len(rows)))[::-1]
    for ax, t in zip(axes, TIERS):
        for y, (label, rf, mf, period) in zip(ys, rows):
            s = rf(CMP["real"][period][t])
            if s["share"] is not None:
                ax.plot([100 * s["lo"], 100 * s["hi"]], [y, y], color=SER[0], lw=2, solid_capstyle="round")
                ax.plot(100 * s["share"], y, "o", ms=8, color=SER[0], mec="white", mew=1.5, zorder=3)
                ax.text(121, y, f"{s['k']}/{s['n']}", fontsize=8, color=TXT2, va="center", ha="right")
            for hn in CMP["model_for_tier"][t]:
                ax.plot(100 * mf(CMP["model"][hn]), y, "D", ms=7.5, color=SER[1], mec="white", mew=1.2, zorder=4)
        ax.set_xlim(-3, 122)
        ax.spines["bottom"].set_bounds(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        names = " and ".join(h.split(" (")[0] for h in CMP["model_for_tier"][t])
        ax.set_title(TIERS[t], loc="left", pad=16)
        ax.text(0, 1.01, f"tier {t}; model: {names} school; right: real count", transform=ax.transAxes,
                fontsize=8.5, color=TXT2)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([r[0] for r in rows], fontsize=9)
    handles = [Line2D([], [], color=SER[0], marker="o", ms=8, mec="white", lw=2, label="Real hires, 2021-22 to 2025-26 (dot and 95% interval; count shown)"),
               Line2D([], [], color=SER[1], marker="D", ms=7.5, mec="white", lw=0, label="Model, current rules (10,000 simulated seasons)")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 1.0), ncol=2, fontsize=9)
    fig.suptitle("Real hiring moves faster and draws wider than the model, most of all at the richest schools",
                 x=0.01, y=0.955, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout(rect=(0, 0.03, 1, 0.93))
    footer(fig, "Real: 144 FBS head-coach hires (Wikipedia coaching-change tables; dates checked against coaches' "
                "pages and school releases). Tier = the hiring school's conference. Model sizes rest on made-up settings.")
    fig.savefig(os.path.join(FIG, "R1_model_vs_real.png"), bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------
def fig2_delays():
    """Each 2024-25 and 2025-26 hire Sec. 110 would have barred: hire day to the day he could start."""
    cycles = ["2024-25", "2025-26"]
    sets = {c: sorted([r for r in ROWS if r["cycle"] == c and r["barred_broad"] == "True"],
                      key=lambda r: (r["hire_date"], -int(r["delay_days"]))) for c in cycles}
    sig = {c: next(r for r in csv.DictReader(open(os.path.join(HERE, "calendar.csv"))) if r["cycle"] == c) for c in cycles}
    hts = [len(sets[c]) for c in cycles]
    H = 0.28 * sum(hts) + 2.4      # figure height, inches; title and legend are placed in inches from the top
    fig, axes = plt.subplots(2, 1, figsize=(10, H), gridspec_kw=dict(height_ratios=hts))
    col = dict(zip(TIERS, SER[:3]))
    for ax, c in zip(axes, cycles):
        dec1 = date(int(c[:4]), 12, 1)
        day = lambda s: (date.fromisoformat(s) - dec1).days          # noqa: E731
        s0, s1 = day(sig[c]["signing_start"]), day(sig[c]["signing_end"])
        ax.axvspan(s0 - 0.5, s1 + 0.5, color=BAND, zorder=0)
        ax.text((s0 + s1) / 2, len(sets[c]) - 0.3, "early\nsigning", ha="center", va="bottom", fontsize=7.5, color=TXT2)
        for i, r in enumerate(sets[c][::-1]):
            a = day(r["hire_date"])
            b = a + int(r["delay_days"])
            ls = "-" if r["barred_narrow"] == "True" else (0, (2, 1.5))
            ax.plot([a, b], [i, i], color=col[r["tier"]], lw=2.2, ls=ls, solid_capstyle="round")
            ax.plot(a, i, "o", ms=6, color=col[r["tier"]], mec="white", mew=1)
            ax.plot(b, i, "|", ms=8, mew=2, color=col[r["tier"]])
        ax.set_yticks(range(len(sets[c])))
        ax.set_yticklabels([f"{r['new_coach']}: {r['prev_team']} → {r['school']}" for r in sets[c][::-1]], fontsize=8)
        ticks = [-30, -14, 0, 14, 31, 45]
        ax.set_xticks(ticks)
        ax.set_xticklabels([(dec1.fromordinal(dec1.toordinal() + t)).strftime("%b %-d") for t in ticks])
        ax.set_xlim(-32, 42)
        ax.set_ylim(-0.7, len(sets[c]) + 0.9)
        ax.grid(axis="y", visible=False)
        n_all = sum(1 for r in ROWS if r["cycle"] == c)
        broad = sum(1 for r in sets[c] if r["barred_narrow"] != "True")
        ax.set_title(f"{c}: {len(sets[c])} of {n_all} hires barred ({broad} only under the broad reading)", loc="left")
    tiers = [Line2D([], [], color=col[t], lw=2.2, marker="o", ms=6, mec="white", label=TIERS[t]) for t in TIERS]
    styles = [Line2D([], [], color=GRAY, lw=2.2, label="old team still playing at the hire"),
              Line2D([], [], color=GRAY, lw=2.2, ls=(0, (2, 1.5)), label="only the hiring school still playing (broad reading)")]
    handles = [tiers[0], styles[0], tiers[1], styles[1], tiers[2]]   # legend fills by column: tiers on row 1
    fig.suptitle("Under Sec. 110, these hires could not have started work until the line ends",
                 x=0.01, y=1 - 0.12 / H, ha="left", va="top", fontsize=12, fontweight="bold")
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 1 - 0.45 / H), ncol=3, fontsize=8.5)
    fig.tight_layout(rect=(0, 0.3 / H, 1, 1 - 1.05 / H))
    footer(fig, "Dot: hire announced. Line end: the day after the later of the two schools' last games (bowl, playoff, "
                "conference title or regular season). Head coaches and coordinators only (Sec. 110(f)(3)); internal hires excluded.")
    fig.savefig(os.path.join(FIG, "R2_sec110_delays.png"), bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    fig1_model_vs_real()
    fig2_delays()
    print("figures written to", FIG)
