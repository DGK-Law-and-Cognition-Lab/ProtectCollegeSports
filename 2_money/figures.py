"""Piece 2, money: figures M1-M9. Reads 2_money/results.json, sweep.json and ceiling.json; writes
2_money/figures/.
No simulation.

    python3 2_money/figures.py        # a few seconds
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

C = ["#257de0", "#f47230", "#00b894", "#f2a600"]        # same palette as the roster figures
RAMP = ["#9cc3f0", "#5c9ee8", "#257de0", "#164f91"]     # hirer budget, poor -> top (one hue, light -> dark)
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.axisbelow": True, "axes.spines.right": False, "lines.linewidth": 2,
    "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
})
WEEKS = ["Dec 1", "Dec 8", "Dec 15", "Dec 22", "Dec 29", "Jan 5", "Jan 12", "Jan 19", "Jan 26"]
CUR, LIM, PCSA = ("Current rules", "What-if: donations also capped (not in the Act)",
                  "Act as written (Sec. 114)")

r = json.load(open(os.path.join(HERE, "results.json")))
HIRERS = list(r["hirers"].keys())
SHORT = {h: h.split(" (")[0] + f" ({int(round(100 * r['hirers'][h]))}th pct)" for h in HIRERS}
SHORT[HIRERS[-1]] = "Top (97th pct, Michigan-like)"


def save(fig, name, note=""):
    fig.text(0.01, -0.04, (note + "\n" if note else "") +
             "Simulated data from money_model.py (made-up settings, not real coaching data).",
             fontsize=8, color=INK2, va="top")
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)


# M1: net value by offer size, per hirer, current rules vs PCSA -------------------------
fig, axes = plt.subplots(1, 4, figsize=(15, 4.2), sharey=True)
for ax, h in zip(axes, HIRERS):
    for rname, col, ls in ((CUR, C[0], "-"), (LIM, C[2], ":"), (PCSA, C[1], "--")):
        g = r["offers"][rname][h]
        sal = r["money_table"][h]["salary"]
        xs = [g[k]["offer"] / sal for k in g]        # the multiple actually paid, after the $13M salary ceiling
        ys = [g[k]["net"] for k in g]
        ax.plot(xs, ys, ls, color=col, marker="o", ms=5, label=rname)
        bm = str(r["best_mult"][rname][h])
        ax.plot([g[bm]["offer"] / sal], [g[bm]["net"]], "o", ms=10, mfc="none", mec=col, mew=1.5)
    ax.set_title(SHORT[h], fontsize=10)
    ax.set_xlabel("Offer, as a multiple of the\nhirer's normal head-coach salary")
axes[0].set_ylabel("Value of the whole search (talent + roster\n- money cost), SD of coaching talent")
axes[3].legend(fontsize=8, loc="lower left")
fig.suptitle("Money figure M1. How big an offer to post, by hiring school's budget "
             "(circled = best offer)", fontsize=11)
fig.tight_layout()
save(fig, "m1_offer_size.png",
     "Bigger offers widen the set of coaches you can get but cost player money. Each offer size is scored on the same tuning seasons,\n"
     "with the best waiting rule for that offer; a search that finds nobody counts as an average coach at the school's going salary.\n"
     "Offers stop at the $13M salary ceiling, the most any coach is paid today, so the rich and top schools try fewer sizes.")

# M2: lemons by budget gap -------------------------------------------------------------
labels = ["Down\n(gap below -0.25)", "Slightly down\n(-0.25 to 0)", "Slightly up\n(0 to 0.25)",
          "Up\n(0.25 to 0.5)", "Far up\n(0.5+)"]
fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
w = 0.2
for i, h in enumerate(HIRERS):
    bins = r["gap"][CUR][h]["bins"]
    sg = [b["share_get"] if b["n"] > 200 else np.nan for b in bins]
    dc = [b["disc"] if (b["n_get"] > 200 and b["disc"] is not None) else np.nan for b in bins]
    x = np.arange(5) + (i - 1.5) * w
    axes[0].bar(x, sg, w * 0.92, color=RAMP[i], label=SHORT[h])
    axes[1].bar(x, dc, w * 0.92, color=RAMP[i], label=SHORT[h])
for ax in axes:
    ax.set_xticks(range(5))
    ax.set_xticklabels(labels, fontsize=8)
    ax.set_xlabel("Budget gap = hirer's budget percentile minus the coach's current school's")
axes[0].set_ylabel("Share of top-10%-record coaches\nthe hirer can get")
axes[0].set_title("A. Who can be pried loose", fontsize=10)
axes[1].set_ylabel("Like-for-like talent discount of gettable coaches,\nSD (bigger = worse lemons problem)")
axes[1].set_title("B. How much worse the gettable ones are", fontsize=10)
axes[0].legend(fontsize=8, title="Hiring school", title_fontsize=8)
fig.suptitle("Money figure M2. Who can be pried loose depends on the budget gap; how much worse they are, hardly at all",
             fontsize=11)
fig.tight_layout()
save(fig, "m2_budget_gap.png",
     "Bars missing where fewer than 200 coaches fall in that group. 'Like-for-like' compares coaches with the same record and the same school budget.")

# M3: where hires come from ---------------------------------------------------------------
fig, axes = plt.subplots(1, 4, figsize=(15, 3.8), sharey=True)
for i, (ax, h) in enumerate(zip(axes, HIRERS)):
    t = r["timing"][CUR][h]
    hist = np.array(t["b_old_hist"], float)
    hist = hist / hist.sum()
    ax.bar(np.arange(10) * 0.1 + 0.05, hist, 0.092, color=RAMP[i])
    ax.axvline(r["hirers"][h], color=INK, lw=1.2, ls="--")
    ax.set_title(f"{SHORT[h]}\nup {t['share_up']:.0%}, level {t['share_lateral']:.0%}, down {t['share_down']:.0%}",
                 fontsize=9)
    ax.set_xlabel("Budget percentile of the coach's\ncurrent school")
    ax.set_xlim(0, 1)
axes[0].set_ylabel("Share of hires")
fig.suptitle("Money figure M3. Where each kind of school's hire comes from (dashed line = the hiring school's own budget)",
             fontsize=11)
fig.tight_layout()
save(fig, "m3_where_hires_come_from.png",
     "Up = coach's school at least 0.05 below the hirer in budget percentile; level = within 0.05; down = at least 0.05 above.")

# M4: when to hire, by hirer budget ---------------------------------------------------------
fig, axes = plt.subplots(1, 4, figsize=(15, 3.8), sharey=True)
for i, (ax, h) in enumerate(zip(axes, HIRERS)):
    t = r["timing"][CUR][h]
    ax.bar(range(9), t["optimal"]["share_by_week"], 0.8, color=RAMP[i])
    ax.set_xticks(range(9))
    ax.set_xticklabels(WEEKS, rotation=60, fontsize=8)
    ax.set_title(f"{SHORT[h]}\nplayoff coaches {t['optimal']['share_playoff_coach']:.0%}; "
                 f"value of waiting {t['value_of_waiting_option']:.2f} SD", fontsize=9)
axes[0].set_ylabel("Share of searches that hire that week")
fig.suptitle("Money figure M4. When the best plan hires, by hiring school's budget (current rules)", fontsize=11)
fig.tight_layout()
save(fig, "m4_when_to_hire.png",
     "Value of waiting = how much better the best plan does than signing the best coach available on Dec 1.")

# M5: PCSA effect by hirer -------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(15, 4.0))
x = np.arange(4)
for j, (rname, col) in enumerate(((CUR, C[0]), (PCSA, C[1]))):
    th = [r["timing"][rname][h]["optimal"]["theta"] for h in HIRERS]
    net = [r["timing"][rname][h]["optimal"]["net"] for h in HIRERS]
    sg = [r["gap"][rname][h]["share_get"] for h in HIRERS]
    for ax, ys in zip(axes, (th, net, sg)):
        ax.bar(x + (j - 0.5) * 0.38, ys, 0.36, color=col, label=rname)
shift = np.array([r["zero_shift"][PCSA][h] for h in HIRERS])
axes[1].bar(x + 0.19, shift, 0.36, bottom=np.array([r["timing"][PCSA][h]["optimal"]["net"] for h in HIRERS]) - shift,
            color="none", edgecolor="white", hatch="///", lw=0)
from matplotlib.patches import Patch
hh, ll = axes[1].get_legend_handles_labels()
axes[1].legend(hh + [Patch(facecolor=C[1], edgecolor="white", hatch="///")], ll + ["of which: more room to pay players"],
               fontsize=8, loc="upper left")
axes[1].set_ylim(0, axes[1].get_ylim()[1] * 1.18)
for ax, t, yl in zip(axes, ("A. Talent of the hire", "B. Overall value of the hire", "C. Who can be pried loose"),
                     ("SD of coaching talent", "Talent + roster - money cost, SD", "Share of top-10%-record coaches gettable")):
    ax.set_xticks(x)
    ax.set_xticklabels([SHORT[h].replace(" (", "\n(").replace(", ", ",\n") for h in HIRERS], fontsize=8)
    ax.set_title(t, fontsize=10)
    ax.set_ylabel(yl)
axes[0].legend(fontsize=8, loc="upper left")
fig.suptitle("Money figure M5. What the Protect College Sports Act's money rules change, by hiring school's budget",
             fontsize=11)
fig.tight_layout()
save(fig, "m5_pcsa_effect.png",
     "Act as written = a \\$22.5M fund above the revenue-sharing cap to keep current players (75% to football). Its \\$500k coach-pay limit exempts donations\n"
     "to the athletic department, so it changes nothing in this model. Both bars in panel B start from what the school could pay players\n"
     "under current rules. Hatched = what the extra room to pay players adds with no change in who is hired. A policy scenario, not current law.")

# M6: funding race ------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(8, 4.4))
names = list(r["race"][CUR].keys())
for i, h in enumerate(names):
    for rname, ls in ((CUR, "-"), (PCSA, "--")):
        haz = r["race"][rname][h]["hazard"]
        ax.plot(range(len(haz)), haz, ls, color=RAMP[i + 1], marker="o", ms=4,
                label=f"{SHORT[h]}, {'current' if rname == CUR else 'PCSA'}")
ax.set_xlabel("Offseasons after the coach's breakout year (0 = the one right after)")
ax.set_ylabel("Chance a breakout coach still at the\npoor school is hired away that offseason")
ax.set_ylim(0, 1)
ax.legend(fontsize=7, ncol=1, loc="upper right")
fig.suptitle("Money figure M6. How fast a poor school (1 SD below average) loses a breakout coach,\n"
             "by the poacher's budget (solid = current rules, dashed = PCSA)", fontsize=11)
fig.tight_layout()
save(fig, "m6_funding_race.png", "Later years are based on few coaches; read the first two points. The two middle-budget lines lie on top of each other.")

# M7: winner's curse ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(9, 4.2))
methods = ["Face value", "Resource-adjusted", "Model-aware"]
for j, mth in enumerate(methods):
    ys = [r["curse"][CUR][h][mth]["expected"] - r["curse"][CUR][h][mth]["realised"] for h in HIRERS]
    ax.bar(np.arange(4) + (j - 1) * 0.27, ys, 0.25, color=C[j], label=mth)
ax.axhline(0, color=INK2, lw=0.8)
ax.set_xticks(range(4))
ax.set_xticklabels([SHORT[h].replace(" (", "\n(").replace(", ", ",\n") for h in HIRERS], fontsize=8)
ax.set_ylabel("Expected minus actual talent of the hire, SD\n(above 0 = disappointed)")
ax.legend(fontsize=8)
fig.suptitle("Money figure M7. How much each way of reading a record overrates the coach it picks", fontsize=11)
fig.tight_layout()
save(fig, "m7_winners_curse.png",
     "Face value = takes the win record at its word. Resource-adjusted = corrects for the old school's budget and luck.\n"
     "Model-aware = also corrects for who is gettable. Among gettable, affordable coaches not in the playoff.")

# M8: robustness map ---------------------------------------------------------------------
rob_path = os.path.join(HERE, "sweep.json")
if os.path.exists(rob_path):
    rob = json.load(open(rob_path))
    TH = {"F1": lambda v: v >= 0.05, "F2": lambda v: v >= 0.03, "F3": lambda v: v >= 0.3, "F4": lambda v: v >= 0.03,
          "F5": lambda v: v >= 0.85, "F6": lambda v: v >= 0.75, "F7": lambda v: v >= 0.01, "F8": lambda v: v >= 0.03}
    finds = rob["findings"]
    keys = list(rob["table"].keys())
    fig, axes = plt.subplots(1, len(finds), figsize=(2.7 * len(finds), 5.2), sharey=True)
    cmap = ListedColormap(["#f2f2f2", "#257de0"])
    for ax, (fk, ftxt) in zip(axes, finds):
        grid = np.full((len(keys), 5), np.nan)
        for i, k in enumerate(keys):
            for jj, row in enumerate(rob["table"][k]["results"]):
                v = row.get(fk)
                if v is not None and v == v:
                    grid[i, jj] = 1.0 if TH[fk](v) else 0.0
        ax.imshow(grid, cmap=cmap, vmin=0, vmax=1, aspect="auto")
        for i in range(len(keys)):
            for jj in range(5):
                g = grid[i, jj]
                ax.text(jj, i, "n/a" if np.isnan(g) else ("yes" if g else "no"), ha="center", va="center",
                        fontsize=7, color="white" if g == 1 else INK2)
        ax.set_xticks(range(5))
        ax.set_xticklabels(["low", "", "default", "", "high"], fontsize=8)
        ax.set_title(textwrap.fill(f"{fk}. {ftxt}", 28), fontsize=8)
        ax.set_xticks(np.arange(-0.5, 5, 1), minor=True)
        ax.set_yticks(np.arange(-0.5, len(keys), 1), minor=True)
        ax.grid(which="minor", color="white", linewidth=2)
        ax.grid(which="major", visible=False)
        ax.tick_params(which="minor", length=0)
    axes[0].set_yticks(range(len(keys)))
    axes[0].set_yticklabels([textwrap.fill(rob["table"][k]["label"], 38) for k in keys], fontsize=8)
    fig.suptitle("Money figure M8. Which money findings hold as each made-up setting moves (one at a time)", fontsize=11)
    fig.tight_layout()
    save(fig, "m8_robustness_map.png",
         "Blue 'yes' = the finding holds at that value. Columns run from the lowest to the highest value tried; "
         "the middle column is the default. n/a = too few coaches to measure.")
# M9: the salary ceiling ---------------------------------------------------------------------
ceil_path = os.path.join(HERE, "ceiling.json")
if os.path.exists(ceil_path):
    from matplotlib.lines import Line2D
    ce = json.load(open(ceil_path))
    labs = ce["ceilings"]                                   # "10", "13", "16", "20", "none"
    x = np.arange(len(labs))
    xt = [("none" if c == "none" else f"${c}M") + ("\n(model default)" if c == "13" else "") for c in labs]
    who = {ce["hirers"][0]: (RAMP[2], "o", "Rich (80th)"), ce["hirers"][1]: (RAMP[3], "s", "Top (97th)")}
    cur_r, act_r = ce["rules"]
    rules = ((cur_r, "-", "current"), (act_r, "--", "Act"))
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.4))
    for ax in axes:
        ax.axvspan(0.6, 1.4, color="#f2f2f2", zorder=0, lw=0)      # today's top salary
    # A. offers; B. share of top-record coaches each school can get. Lines named at their right ends.
    for ax, key, scale in ((axes[0], "offer", 1), (axes[1], "share_get", 100)):
        for h, (col, mk, name) in who.items():
            for rule, ls, rname in rules:
                y = [scale * ce["results"][c][h][rule][key] for c in labs]
                ax.plot(x, y, ls, color=col, marker=mk, ms=6, mec="white", mew=1.2)
                ax.annotate(f"{name.split(' (')[0]}, {rname}", (x[-1], y[-1]), xytext=(7, 0),
                            textcoords="offset points", va="center", fontsize=8, color=INK)
        ax.set_xlim(-0.3, len(labs) - 0.3 + 0.9)
    axes[0].set_ylabel("Offer to the coach, $M a year")
    axes[0].set_ylim(0, 27)
    axes[0].text(0.0, 21.5, "Current rules: both schools offer\nthe ceiling up to $16M", fontsize=8, color=INK2)
    axes[0].legend([Line2D([], [], color=INK2, ls="-"), Line2D([], [], color=INK2, ls="--")],
                   ["Current rules", "The Act's money rules"], fontsize=8, loc="lower right",
                   bbox_to_anchor=(0.84, 0.0))
    axes[1].set_ylabel("Share of top-10%-record coaches gettable, %")
    axes[1].set_ylim(0, 85)
    # C. what the Act does to the hire's talent, with 95% margins
    for k, (h, (col, mk, name)) in enumerate(who.items()):
        d = [ce["results"][c][h]["act_theta"] for c in labs]
        axes[2].errorbar(x + (k - 0.5) * 0.16, [v["mean"] for v in d], yerr=[v["margin"] for v in d], fmt=mk,
                         color=col, ms=6, mec="white", mew=1.2, capsize=3, lw=1.5, label=name)
    axes[2].axhline(0, color=INK2, lw=1)
    axes[2].set_ylabel("Talent of the hire, Act minus current rules, SD")
    axes[2].set_ylim(-0.1, 0.02)
    axes[2].legend(fontsize=8, loc="lower left")
    for ax, t in zip(axes, ("A. The offer each school picks", "B. Whom each school can pry loose",
                            "C. What the Act does to the hire's talent")):
        ax.set_xticks(x)
        ax.set_xticklabels(xt, fontsize=8)
        ax.set_xlabel("Salary ceiling: the most any school offers a head coach")
        ax.set_title(t, fontsize=10)
    fig.suptitle("Money figure M9. How the Act's money rules (Sec. 114) depend on the salary ceiling, "
                 "an assumption of the model, not part of the Act", fontsize=11)
    fig.tight_layout()
    save(fig, "m9_salary_ceiling.png",
         "Solid = current rules; dashed = the Act's money rules. Grey band = \\$13M, the top head-coach salary paid "
         "today and the model's default. Each school re-picks its offer at every ceiling and under each set of rules.\n"
         "Poor and middle schools are left out: their offers (\\$2.9M, \\$4.4M) sit below every ceiling. "
         "Panel C: same simulated seasons under both rules; bars are 95% margins.")
print("figures written to", OUT)
