"""Piece 4, rivals: figures V1-V4. Reads 4_rivals/results.json and sweep.json, and real_hires/compare.json;
writes 4_rivals/figures/. No simulation.

    python3 4_rivals/figures.py     # a few seconds
"""
import json
import os
import re
import sys
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import findings as F  # noqa: E402

FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)

# Reference palette (dataviz skill), light mode, as in 3_calendar/figures.py
TXT, TXT2, GRID = "#191919", "#666666", "#e4e4e4"
SER = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
GRAY = "#9c9c9c"
RAMP = ["#84b9f3", "#519ced", "#257de0", "#1b64be", "#0e3d7e"]       # blue 250-700: ordinal, early to late
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRAY, "axes.labelcolor": TXT, "xtick.color": TXT2,
    "ytick.color": TXT2, "text.color": TXT, "axes.titlesize": 11, "axes.titleweight": "bold",
    "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "legend.frameon": False, "figure.dpi": 150,
})
NOTE = "Simulated with made-up settings: read directions and rough sizes, not forecasts."

RES = json.load(open(os.path.join(HERE, "results.json")))
CMP = json.load(open(os.path.join(ROOT, "real_hires", "compare.json")))
OUT, FLD, NM = RES["out"], RES["field"], RES["names"]
HIRERS = list(RES["hirers"])
HSHORT = {h: h.split(" (")[0] + (" (Michigan-like)" if "Michigan" in h else "") for h in HIRERS}
CUR = NM["current"]
TIERS = {"A": "SEC, Big Ten, Notre Dame", "B": "ACC, Big 12, Pac-12", "C": "Every other FBS school"}
TIER_OF = {"Poor (20th pct)": "C", "Middle (50th)": "B", "Rich (80th)": "A", "Top (97th, Michigan-like)": "A"}
ALL, LATE = "All five cycles", "2024-25 and 2025-26"
BUCKETS = ["Dec 1", "Dec 2-17", "Dec 18-Jan 3", "Jan 4-13", "Jan 14 on"]


def footer(fig, extra=""):
    fig.text(0.01, 0.005, NOTE + (" " + extra if extra else ""), fontsize=7.5, color=TXT2, ha="left", va="bottom")


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * (p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5 / den
    return dict(share=p, lo=mid - half, hi=mid + half, k=k, n=n)


# ----------------------------------------------------------------------------
def fig1_market_vs_real():
    """The real-hire comparison of real_hires/ R1 again, with piece 4's field of rivals added."""
    def jan4(s):
        return wilson(s["timing"]["Jan 4-13"]["k"] + s["timing"]["Jan 14 on"]["k"], s["n"])

    rows = [  # label, real, piece 3 school (real_hires/compare.json), piece 4 field (this piece), period
        ("Hired a sitting FBS head coach", lambda s: s["sitting_fbs_hc"], lambda m: 1.0,
         lambda f: f["sitting_fbs_hc"], ALL),
        ("Hired by Dec 1", lambda s: s["timing"]["By Dec 1"], lambda m: m["timing"]["Dec 1"],
         lambda f: f["timing"]["By Dec 1"], ALL),
        ("Hired Jan 4 or later", jan4, lambda m: m["timing"]["Jan 4-13"] + m["timing"]["Jan 14 on"],
         lambda f: f["timing"]["Jan 4-13"] + f["timing"]["Jan 14 on"], ALL),
        ("Head-coach hires: old team\nstill had a bowl or playoff game", lambda s: s["hc_still_playing"],
         lambda m: m["still_playing"], lambda f: f["hc_still_playing"], ALL),
        ("Head-coach hires: old team\nin the 12-team playoff (2024-26)", lambda s: s["old_post"]["playoff"],
         lambda m: m["old_post"]["playoff"], lambda f: f["hc_playoff"], LATE),
        ("Head-coach hires: old school\noutside the power conferences", lambda s: s["old_tier"]["C"],
         lambda m: m["old_tier"]["C"], lambda f: f["hc_old_tier"]["C"], ALL),
        ("Sec. 110 would bar the hire\n(old team still playing)", lambda s: s["barred_narrow"],
         lambda m: m["still_playing"], lambda f: f["barred"], ALL),
    ]
    fig, axes = plt.subplots(1, 3, figsize=(12, 5.8), sharey=True)
    ys = list(range(len(rows)))[::-1]
    for ax, t in zip(axes, TIERS):
        fld = FLD[CUR]["by_tier"][t]
        for y, (label, rf, mf, ff, period) in zip(ys, rows):
            s = rf(CMP["real"][period][t])
            if s["share"] is not None:
                ax.plot([100 * s["lo"], 100 * s["hi"]], [y, y], color=SER[0], lw=2, solid_capstyle="round")
                ax.plot(100 * s["share"], y, "o", ms=8, color=SER[0], mec="white", mew=1.5, zorder=3)
                ax.text(121, y, f"{s['k']}/{s['n']}", fontsize=8, color=TXT2, va="center", ha="right")
            for hn in CMP["model_for_tier"][t]:
                ax.plot(100 * mf(CMP["model"][hn]), y, "D", ms=7, color="white", mec=GRAY, mew=1.5, zorder=4)
            v = ff(fld)
            if v is not None:
                ax.plot(100 * v, y, "D", ms=7.5, color=SER[1], mec="white", mew=1.2, zorder=5)
        ax.set_xlim(-3, 122)
        ax.spines["bottom"].set_bounds(0, 100)
        ax.set_xticks([0, 25, 50, 75, 100])
        ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
        ax.set_title(TIERS[t], loc="left", pad=16)
        n_open = fld["openings"]
        ax.text(0, 1.01, f"tier {t}; model: {n_open:.0f} openings a season; right: real count", transform=ax.transAxes,
                fontsize=8.5, color=TXT2)
        ax.grid(axis="y", visible=False)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([r[0] for r in rows], fontsize=9)
    handles = [Line2D([], [], color=SER[0], marker="o", ms=8, mec="white", lw=2, label="Real hires, 2021-22 to 2025-26 (95% interval)"),
               Line2D([], [], color="white", marker="D", ms=7, mec=GRAY, mew=1.5, lw=0, label="Piece 3: one school, no rivals"),
               Line2D([], [], color=SER[1], marker="D", ms=7.5, mec="white", lw=0, label="Piece 4: every opening, with rivals")]
    fig.suptitle("With rivals, the model's hiring moves toward the real hires: faster, and from a wider pool",
                 x=0.01, y=0.995, ha="left", va="top", fontsize=12, fontweight="bold")
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=3, fontsize=9)
    fig.tight_layout(rect=(0, 0.03, 1, 0.91))
    footer(fig, "Current rules. Only the share of sitting head coaches (all tiers together) is fitted to the real data.")
    fig.savefig(os.path.join(FIG, "V1_market_vs_real.png"), bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------
def fig2_timing():
    """When each school hires: alone, with rivals, and the real hires of its tier."""
    fig, ax = plt.subplots(figsize=(11, 6.2))
    labels, y = [], 0
    ticks, bold = [], []
    for h in HIRERS:
        t = TIER_OF[h]
        real = CMP["real"][ALL][t]["timing"]
        bold.append(len(labels))
        labels.append(HSHORT[h])
        ticks.append(y)
        y += 0.85
        bars = [("Alone", [OUT[CUR]["alone"][h]["share_bucket"][b] for b in BUCKETS]),
                ("With rivals", [OUT[CUR]["rivals"][h]["share_bucket"][b] for b in BUCKETS]),
                (f"Real, tier {t}", [real["By Dec 1" if b == "Dec 1" else b]["share"] for b in BUCKETS])]
        for lab, v in bars:
            left = 0.0
            tot = sum(v)
            for j, x in enumerate(v):
                ax.barh(y, 100 * x / tot, left=100 * left / tot, height=0.78, color=RAMP[j], lw=0)
                if x / tot >= 0.07:
                    ax.text(100 * (left + x / 2) / tot, y, f"{100 * x / tot:.0f}", ha="center", va="center",
                            fontsize=7.5, color="white" if j >= 2 else TXT)
                left += x
            ax.barh(y, 100, height=0.78, color="none", edgecolor="white", lw=2)      # 2px surface gap
            labels.append(lab)
            ticks.append(y)
            y += 1
        y += 0.5
    ax.set_yticks(ticks)
    ax.set_yticklabels(labels, fontsize=8.5)
    for i in bold:
        ax.get_yticklabels()[i].set_fontweight("bold")
        ax.get_yticklabels()[i].set_color(TXT)
        ax.get_yticklabels()[i].set_fontsize(9.5)
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of hires (%)")
    ax.grid(False)
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    handles = [Patch(color=RAMP[j], label=b) for j, b in enumerate(BUCKETS)]
    fig.suptitle("Rivals push the rich and top schools to hire on Dec 1, as real schools in their tier do",
                 x=0.01, y=0.995, va="top", ha="left", fontweight="bold", fontsize=12)
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 0.955), ncol=5, fontsize=8.5,
               title="Day the hire was announced", title_fontsize=8.5, alignment="left")
    fig.tight_layout(rect=(0, 0.04, 1, 0.885))
    footer(fig, "Current rules. Model: the reported school of each budget type; real: every FBS hire in that "
                "school's tier, 2021-22 to 2025-26.")
    fig.savefig(os.path.join(FIG, "V2_when_hired.png"), bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------
SHORT = {NM["ban"]: "Sec. 110 ban", NM["calendar"]: "Calendar sections only\n(Jan 8 end + portal after final)",
         NM["ban_calendar"]: "Ban + calendar sections", NM["act_today"]: "Act as written, today's calendar\n(ban + money rules)",
         NM["house_today"]: "Final Act, today's calendar\n(+ buyout limit)",
         NM["senate"]: "Senate's first version\n(ban + calendar + money rules)",
         NM["house_post"]: "Final Act from 2028\n(Senate's + buyout limit)"}


def fig3_policies():
    """Each rule set's effect on overall value against current rules, alone and with rivals."""
    scen = [s for s in RES["scenarios"] if s != CUR]
    fig, axes = plt.subplots(1, 4, figsize=(13, 6.2), sharey=True, sharex=True)
    ys = np.arange(len(scen))[::-1]
    for ax, h in zip(axes, HIRERS):
        for mode, col, mk, dy in (("alone", SER[0], "o", 0.17), ("rivals", SER[1], "D", -0.17)):
            for y, s in zip(ys, scen):
                e = RES["vs_current"][mode][s][h]["net"]
                ax.plot([e["mean"] - e["margin"], e["mean"] + e["margin"]], [y + dy] * 2, color=col, lw=2,
                        solid_capstyle="round")
                ax.plot(e["mean"], y + dy, mk, ms=7, color=col, mec="white", mew=1.2, zorder=3)
        ax.axvline(0, color=GRAY, lw=1)
        ax.set_title(HSHORT[h], loc="left")
        ax.grid(axis="y", visible=False)
        ax.set_xlabel("Change from current rules\n(talent SD)", fontsize=9)
    axes[0].set_yticks(ys)
    axes[0].set_yticklabels([SHORT[s] for s in scen], fontsize=8.5)
    handles = [Line2D([], [], color=SER[0], marker="o", ms=7, mec="white", lw=2, label="Alone (no rivals)"),
               Line2D([], [], color=SER[1], marker="D", ms=7, mec="white", lw=2, label="With rivals")]
    fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.01, 0.93), ncol=2, fontsize=9)
    fig.suptitle("With rivals, the calendar sections clearly outweigh the ban only at the top school",
                 x=0.01, ha="left", fontweight="bold", fontsize=12)
    fig.tight_layout(rect=(0, 0.04, 1, 0.88))
    mx = max(RES["vs_current"][m][s][h]["net"]["margin"] for m in ("alone", "rivals") for s in scen for h in HIRERS)
    footer(fig, "Overall value of the hire = talent + roster - money. Offers: with rivals, picked against them; "
                "alone, piece 3's. Same seasons in every rule set;\n"
                f"95% margins are {np.ceil(mx * 100) / 100:.2f} SD or less, inside the markers.")
    fig.savefig(os.path.join(FIG, "V3_policy_effects.png"), bbox_inches="tight")
    plt.close(fig)


# ----------------------------------------------------------------------------
def fig4_robustness():
    p = os.path.join(HERE, "sweep.json")
    if not os.path.exists(p):
        return None
    rob = json.load(open(p))
    settings = list(rob["out"])
    fids = [f["id"] for f in rob["findings"]]
    code_of = {"fails": 0.0, "unclear": 1.0, "holds": 2.0}
    cells = np.array([[code_of[rob["out"][s]["findings"][i]["verdict"]] for s in settings] for i in fids])
    fig, ax = plt.subplots(figsize=(13, 0.55 * len(fids) + 4.2))
    cmap = matplotlib.colors.ListedColormap([SER[7], GRID, SER[5]])
    ax.imshow(cells, cmap=cmap, vmin=0, vmax=2, aspect="auto")
    for i in range(cells.shape[0]):
        for j in range(cells.shape[1]):
            x = int(cells[i, j])
            ax.text(j, i, "✗?✓"[x], ha="center", va="center", color=TXT2 if x == 1 else "white", fontsize=9)
    for j in range(1, len(settings)):
        ax.axvline(j - 0.5, color="white", lw=2)
    for i in range(1, len(fids)):
        ax.axhline(i - 0.5, color="white", lw=2)
    ax.set_yticks(range(len(fids)))
    ax.set_yticklabels([textwrap.fill(f"{f['id']}. {f['text']}", 52) for f in rob["findings"]], fontsize=8)
    ax.set_xticks(range(len(settings)))
    ax.set_xticklabels([re.sub(r":[^)]*\)", ")", s) for s in settings], fontsize=7.5, rotation=35, ha="left",
                       rotation_mode="anchor")
    ax.xaxis.tick_top()
    ax.grid(False)
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(length=0)
    fig.suptitle("Which findings hold as each made-up setting of the rivals piece moves", x=0.01, ha="left",
                 fontweight="bold", fontsize=12)
    fig.tight_layout(rect=(0, 0.04, 1, 0.95))
    footer(fig, f"Check = holds, cross = the reverse is true, ? = too close to call at 95%. "
                f"{rob['n_seasons']:,} training and test seasons per setting.")
    fig.savefig(os.path.join(FIG, "V4_robustness_map.png"), bbox_inches="tight")
    plt.close(fig)
    return rob["count"]


if __name__ == "__main__":
    fig1_market_vs_real()
    fig2_timing()
    fig3_policies()
    print(fig4_robustness())
    print("figures written to", FIG)
