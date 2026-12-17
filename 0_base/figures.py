"""Piece 0, base: Figures 1-10. Reads 0_base/results.json (from run.py) and 0_base/sweep.json (from
sweep.py); runs no simulation. Writes 0_base/figures/fig1-fig10 PNGs.

    python3 0_base/figures.py      # a few seconds; runs from any folder
"""
import json
import os
import textwrap

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "figures")
os.makedirs(OUT, exist_ok=True)

with open(os.path.join(HERE, "results.json")) as f:
    R = json.load(f)
with open(os.path.join(HERE, "sweep.json")) as f:
    SWEEP = json.load(f)
P = R["plot_data"]   # exact (unrounded) values the figures draw
WEEK_LABELS = P["week_labels"]

# reference palette (light mode), categorical slots in fixed order
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]
INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "lines.linewidth": 2,
    "legend.frameon": False, "figure.dpi": 150, "savefig.bbox": "tight",
})


def note(fig, text="Simulated data from base_model.py (illustrative parameters, not real coaching data)."):
    fig.text(0.01, -0.07, text, fontsize=8, color=INK2, ha="left")


def save(fig, name):
    note(fig)
    fig.savefig(os.path.join(OUT, name))
    plt.close(fig)


# ---------------------------------------------------------------------------
# Figure 1: same record, different talent (all vs gettable), by resources
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(10, 4), sharey=True)
for ax, label in zip(axes, ["Low-resource programs (bottom third)", "High-resource programs (top third)"]):
    d = P["fig1"][label]
    ax.plot(d["record_bin_mid"], d["same_record_and_budget"], "-o", color=C[0], ms=4,
            label="All coaches with the same record and budget")
    ax.plot(d["record_bin_mid"], d["gettable"], "-o", color=C[1], ms=4, label="Gettable coaches")
    ax.set_title(label, fontsize=10, color=INK)
    ax.set_xlabel("Record (wins, standardized)")
axes[0].set_ylabel("Average true talent")
axes[0].legend(loc="upper left")
fig.suptitle("Same record, less talent: the coaches you can get are worse", color=INK, fontsize=11)
save(fig, "fig1_same_record_less_talent.png")

# ---------------------------------------------------------------------------
# Figure 2: availability discount among top records, by resources and gamma
# ---------------------------------------------------------------------------
terciles = ["Low", "Middle", "High"]
gammas = [0.0, 0.5, 1.0]
fig, ax = plt.subplots(figsize=(6.5, 4))
x = np.arange(3)
w = 0.26
for j, g in enumerate(gammas):
    disc = [P["fig2"][f"gamma={g}"][t] for t in terciles]
    ax.bar(x + (j - 1) * w, disc, w * 0.92, color=C[j],
           label={0.0: "Budget doesn't help matching", 0.5: "Moderate (default)",
                  1.0: "Budget helps a lot"}[g])
ax.set_xticks(x, [t + " resources" for t in terciles])
ax.set_ylabel("Talent gap at the same record and budget:\nall coaches minus gettable (top 10% of records)")
ax.set_title("Where availability is bad news depends on who can match offers", color=INK, fontsize=11)
ax.legend(title="How much a budget helps the incumbent match", title_fontsize=8, fontsize=8)
save(fig, "fig2_discount_by_resources.png")

# ---------------------------------------------------------------------------
# Figure 3: discount vs incumbent's information, for three levels of luck
# ---------------------------------------------------------------------------
sd_incs = np.array(R["fig3_discount_vs_incumbent_info"]["sd_inc"])
fig, ax = plt.subplots(figsize=(6.5, 4))
for j, luck in enumerate([0.4, 0.8, 1.2]):
    ds = P["fig3"][f"sd_luck={luck}"]
    ax.plot(sd_incs, ds, "-o", ms=4, color=C[j], label=f"Luck SD {luck}" + (" (default)" if luck == 0.8 else ""))
ax.set_xscale("log")
ax.set_xticks([0.05, 0.1, 0.2, 0.5, 1, 2, 3], ["0.05", "0.1", "0.2", "0.5", "1", "2", "3"])
ax.set_xlabel("Noise in the current school's view of the coach (lower = knows him better)")
ax.set_ylabel("Availability discount\n(talent gap at the same record and budget)")
ax.set_title("Availability says most when records are noisy and the current school knows more",
             color=INK, fontsize=10.5)
ax.legend()
save(fig, "fig3_discount_vs_incumbent_info.png")

# ---------------------------------------------------------------------------
# Figure 4: winner's curse - what each kind of AD expects vs gets
# ---------------------------------------------------------------------------
hp = R["fig4_winners_curse"]
names = ["Face value", "Resource-adjusted", "Model-aware (Bayesian)"]
fig, ax = plt.subplots(figsize=(6.5, 4))
x = np.arange(3)
pred = [hp[n]["predicted"] for n in names]
real = [hp[n]["realized"] for n in names]
ax.bar(x - 0.2, pred, 0.38, color=C[0], label="What the AD expects")
ax.bar(x + 0.2, real, 0.38, color=C[1], label="What the hire actually brings")
for i in range(3):
    ax.text(x[i] - 0.2, pred[i] + 0.04, f"{pred[i]:.2f}", ha="center", fontsize=8, color=INK)
    ax.text(x[i] + 0.2, real[i] + 0.04, f"{real[i]:.2f}", ha="center", fontsize=8, color=INK)
ax.axhline(hp["_best_overall"], color=INK2, lw=1, ls="--")
ax.text(2.45, hp["_best_overall"] + 0.04, "best coach in the country", fontsize=8, color=INK2, ha="right")
ax.set_xticks(x, ["Reads record\nat face value", "Adjusts for resources\nand luck",
                  "Also reads\navailability"])
ax.set_ylabel("Talent of the coach hired")
ax.set_title("Picking the best-looking available coach: expectation vs result", color=INK, fontsize=11)
ax.legend(loc="upper right", bbox_to_anchor=(1.0, 0.92))
save(fig, "fig4_winners_curse.png")

# ---------------------------------------------------------------------------
# Figure 5: the two filters, and the assumed cost of waiting
# ---------------------------------------------------------------------------
q5 = P["fig5"]
best_overall = q5["best_overall"]
weeks = np.arange(len(WEEK_LABELS))
deadlines = [2.5, 3.5, 4.5, 5.5, 6.5]
dl_label = {2.5: "Dec 19", 3.5: "Dec 26", 4.5: "Jan 2*", 5.5: "Jan 9", 6.5: "Jan 16"}

fig, axes = plt.subplots(1, 2, figsize=(11, 4))
ax = axes[0]
ax.plot(weeks, np.full_like(weeks, best_overall, dtype=float), "--", color=INK2, lw=1)
ax.text(0.05, best_overall + 0.03, "best coach in the country", fontsize=8, color=INK2)
ax.plot(weeks, q5["best_free_by_week"], "-o", ms=4, color=C[0], label="Best coach whose season is over")
ax.plot(weeks, q5["best_gettable_incl_mid_playoff_by_week"], "-o", ms=4, color=C[2],
        label="Best you could get, counting mid-playoff leavers")
ax.plot(weeks, q5["best_gettable_by_week"], "-o", ms=4, color=C[1], label="Best you could get, season over only")
ax.set_xticks(weeks, WEEK_LABELS, rotation=45)
ax.set_ylabel("True talent of the best candidate")
ax.set_title("Two filters: the calendar and the incumbent", color=INK, fontsize=10.5)
ax.legend(loc="center left", fontsize=8)
ax = axes[1]
tt = q5["roster_cost_week"]
for j, D in enumerate([2.5, 4.5, 6.5]):
    ax.plot(tt, q5["roster_cost_by_deadline"][str(D)], color=C[j], label=f"Portal pressure peaks {dl_label[D]}")
ax.set_xticks(weeks, WEEK_LABELS, rotation=45)
ax.set_ylabel("Roster cost of not having a coach yet")
ax.set_title("Assumed cost of waiting (talent units; * = default)", color=INK, fontsize=10.5)
ax.legend(fontsize=8)
save(fig, "fig5_timing_filters_and_costs.png")

# ---------------------------------------------------------------------------
# Figure 6: when the optimal rule hires, and what a later deadline buys
# ---------------------------------------------------------------------------
timing = {D: R["fig6_deadline_sweep"][str(D)] for D in deadlines}
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
ax = axes[0]
bottom = np.zeros(len(deadlines))
groups = [("Dec 1 (season just ended)", [0]), ("Dec 22 (after 1st round)", [3]),
          ("Jan 5 (after quarterfinals)", [5]), ("Other weeks", [1, 2, 4, 6, 7])]
xd = np.arange(len(deadlines))
for j, (lab, wk) in enumerate(groups):
    share = np.array([sum(timing[D]["hire_week_share"][w] for w in wk) for D in deadlines])
    ax.bar(xd, share, 0.6, bottom=bottom, color=C[j], label=lab, edgecolor="white", linewidth=2)
    bottom += share
ax.set_xticks(xd, [dl_label[D] for D in deadlines])
ax.set_xlabel("When the portal pressure peaks (* = default)")
ax.set_ylabel("Share of seasons")
ax.set_title("When the optimal rule hires", color=INK, fontsize=10.5)
ax.legend(fontsize=8, loc="upper left", bbox_to_anchor=(1.0, 1.0))
ax = axes[1]
for j, (pol, lab) in enumerate([("optimal", "Optimal stopping rule"), ("now", "Hire on Dec 1"),
                                ("wait", "Wait for everyone")]):
    ax.plot(xd, [timing[D][f"{pol}_talent"] for D in deadlines], "-o", ms=4, color=C[j], label=f"{lab}: talent")
    ax.plot(xd, [timing[D][f"{pol}_net"] for D in deadlines], "--o", ms=4, color=C[j], lw=1.5,
            label=f"{lab}: talent minus costs")
ax.set_xticks(xd, [dl_label[D] for D in deadlines])
ax.set_xlabel("When the portal pressure peaks (* = default)")
ax.set_ylabel("Average talent of the hire")
ax.set_title("A later deadline buys a better hire", color=INK, fontsize=10.5)
ax.legend(fontsize=7.5, loc="upper left", bbox_to_anchor=(1.0, 1.0))
fig.tight_layout()
save(fig, "fig6_deadline_effects.png")

# ---------------------------------------------------------------------------
# Figure 7: roster-cost sweep and the break-even point
# ---------------------------------------------------------------------------
s7 = R["fig7_roster_cost_sweep"]
jumps = np.array(s7["cost_jump"])
sweep = {float(cj): s7["by_cost"][str(float(cj))] for cj in jumps}
gain = np.array([sweep[float(cj)]["gain_from_waiting"] for cj in jumps])
after = np.array([sweep[float(cj)]["hire_after_dec1_share"] for cj in jumps])
break_even = s7["break_even_cost_jump"]
fig, axes = plt.subplots(1, 2, figsize=(11, 4))
ax = axes[0]
ax.plot(jumps, gain, "-o", ms=4, color=C[0])
ax.axhline(0.01, color=INK2, lw=1, ls=":")
if break_even is not None:
    ax.axvline(break_even, color=INK2, lw=1, ls="--")
    ax.text(break_even + 0.01, gain.max() * 0.9, f"break-even about {break_even:.2f}", fontsize=8, color=INK2)
ax.axvline(0.4, color=C[1], lw=1, ls=":")
ax.text(0.41, gain.max() * 0.7, "default", fontsize=8, color=C[1])
ax.set_xlabel("Size of the portal-deadline cost (talent SDs; whole cost curve scaled)")
ax.set_ylabel("Gain from being able to wait\n(vs. always hiring Dec 1)")
ax.set_title("Waiting pays less as the roster cost rises", color=INK, fontsize=10.5)
ax = axes[1]
ax.plot(jumps, after, "-o", ms=4, color=C[0], label="Hires after Dec 1")
ax.plot(jumps, [sweep[float(cj)]["playoff_hire_share"] for cj in jumps], "-o", ms=4, color=C[1],
        label="Hires a playoff coach (any week)")
ax.plot(jumps, [sweep[float(cj)]["mid_playoff_hire_share"] for cj in jumps], "-o", ms=4, color=C[2],
        label="Hires a coach mid-playoff")
ax.set_xlabel("Size of the portal-deadline cost (talent SDs)")
ax.set_ylabel("Share of seasons")
ax.set_ylim(0, 1.05)
ax.set_title("What the optimal rule does as waiting gets dearer", color=INK, fontsize=10.5)
ax.legend(fontsize=8)
fig.tight_layout()
save(fig, "fig7_roster_cost_breakeven.png")

# ---------------------------------------------------------------------------
# Figure 8: the funding race (baseline)
# ---------------------------------------------------------------------------
rhos_line = [0.0, 0.1, 0.25, 0.5]
s8 = R["fig8_funding_race"]
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
axes = axes.ravel()
K = 5
for j, rho in enumerate(rhos_line):
    haz = P["fig8"][str(rho)]["hazard_by_offseason"]
    path = P["fig8"][str(rho)]["budget_after_breakout"]
    axes[0].plot(np.arange(K + 1), haz, "-o", ms=4, color=C[j], label=f"Budget response {rho}" + (" (default)" if rho == 0.25 else ""))
    axes[1].plot(np.arange(7), path, "-o", ms=4, color=C[j], label=f"Budget response {rho}")
axes[0].set_xticks(range(K + 1), ["Right after\nbreakout"] + [f"+{k}" for k in range(1, K + 1)])
axes[0].set_xlabel("Offseasons since the breakout season")
axes[0].set_ylabel("Chance of being poached that offseason\n(among coaches still there)")
axes[0].set_title("Poaching clusters right after a breakout", color=INK, fontsize=10.5)
axes[0].legend(fontsize=8)
axes[1].set_xlabel("Seasons since breakout")
axes[1].set_ylabel("Program budget (SD units; average program = 0)")
axes[1].set_title("Budgets lag the record", color=INK, fontsize=10.5)
axes[1].axhline(0, color=INK2, lw=1, ls=":")
rhos = np.array(s8["rho_grid"])
summ, fair = s8["summary_by_rho"], s8["summary_same_history"]
axes[2].plot(rhos, [s_["share_poached_all"] for s_ in summ], "-o", ms=4, color=C[0],
             label="All coaches the school started with (14 seasons)")
axes[2].plot(rhos, [s_["share_poached"] for s_ in fair], "-o", ms=4, color=C[1],
             label="Breakout coaches, same history up to the breakout")
axes[2].plot(rhos, [s_["share_poached"] for s_ in summ], ":o", ms=4, color=INK2, lw=1.5,
             label="Breakout coaches, mixing in who breaks out (old measure)")
axes[2].set_xlabel("Budget response to winning (rho)")
axes[2].set_ylabel("Share poached")
axes[2].set_ylim(0, 0.5)
axes[2].set_title("Faster funding alone does not keep more coaches", color=INK, fontsize=10.5)
axes[2].legend(fontsize=7.5)
axes[3].plot(rhos, [s_["talent_poached"] for s_ in summ], "-o", ms=4, color=C[1], label="Poached within 5 offseasons")
axes[3].plot(rhos, [s_["talent_stayed"] for s_ in summ], "-o", ms=4, color=C[2], label="Stayed")
axes[3].set_xlabel("Budget response to winning (rho)")
axes[3].set_ylabel("Average true talent")
axes[3].set_ylim(0, 1.6)
axes[3].set_title("The ones who leave are the weaker breakout coaches", color=INK, fontsize=10.5)
axes[3].legend(fontsize=8)
fig.tight_layout()
save(fig, "fig8_funding_race.png")

# ---------------------------------------------------------------------------
# Figure 9: relax each funding-race simplification on its own
# ---------------------------------------------------------------------------
titles = {"memory": "1. How far back the rich school looks",
          "knowledge": "2. What the current school knows",
          "budget": "3. How the budget responds to winning"}
fig, axes = plt.subplots(2, 2, figsize=(11, 8))
axes = axes.ravel()
summary_rows = P["fig9"]["summary_rows"]
for ax, (key, by_lab) in zip(axes[:3], P["fig9"]["hazard"].items()):
    for j, (lab, haz) in enumerate(by_lab.items()):
        ax.plot(np.arange(K + 1), haz, "-o", ms=4, color=C[j], label=lab)
    ax.set_xticks(range(K + 1), ["Right after"] + [f"+{k}" for k in range(1, K + 1)])
    ax.set_xlabel("Offseasons since the breakout season")
    ax.set_ylabel("Chance of being poached that offseason")
    ax.set_title(titles[key], color=INK, fontsize=10.5)
    ax.legend(fontsize=8)
ax = axes[3]
y = np.arange(len(summary_rows))[::-1]
ax.barh(y + 0.2, [r[1]["talent_stayed"] for r in summary_rows], 0.38, color=C[2], label="Talent of those who stayed")
ax.barh(y - 0.2, [r[1]["talent_poached"] for r in summary_rows], 0.38, color=C[1], label="Talent of those poached")
for yi, r in zip(y, summary_rows):
    ax.text(0.02, yi + 0.42, f"{r[1]['share_poached']:.0%} poached", fontsize=7.5, color=INK, va="bottom")
ax.set_yticks(y, [r[0] for r in summary_rows], fontsize=8)
ax.set_xlabel("Average true talent of breakout coaches")
ax.set_title("Each change on its own", color=INK, fontsize=10.5)
ax.legend(fontsize=7.5, loc="lower right")
fig.tight_layout()
save(fig, "fig9_funding_race_relaxed.png")

# ---------------------------------------------------------------------------
# Figure 10, from sweep.json: rows = settings, columns = headline results; each
# cell shows one square per tested value (left to right, low to high).
# Filled = holds. The checks behind H1-H8 are in sweep.py (check).
# ---------------------------------------------------------------------------
HEADLINES = [
    ("H1", "Same record, the gettable coach is worse"),
    ("H2", "That gap is bigger at poor programs"),
    ("H3", "Gap grows when the current school knows more"),
    ("H4", "A later deadline buys a better hire"),
    ("H5", "Poaching clusters right after a breakout"),
    ("H6", "Faster funding after a breakout keeps that coach"),
    ("H7", "Coaches who get poached are the weaker ones"),
    ("H8", "Faster-funding schools keep more of all their coaches"),
]
HOLD, FAIL, NA = "#257de0", "#f47230", "#f0f0f0"

with plt.rc_context():
    matplotlib.rc_file_defaults()   # this map keeps matplotlib's default style, as it had when sweep.py drew it
    nrow, ncol = len(SWEEP), len(HEADLINES)
    fig, ax = plt.subplots(figsize=(13, 0.55 * nrow + 2.2))
    cell_w, sq, gap = 1.0, 0.15, 0.03
    for i, (key, s) in enumerate(SWEEP.items()):
        label, values = s["label"], s["values"]
        y = nrow - 1 - i
        dflt = values.index(s["default"]) if s["default"] in values else None
        for j, (h, _) in enumerate(HEADLINES):
            x0 = j * cell_w + 0.1
            for k, chk in enumerate(s["checks"]):
                x = x0 + k * (sq + gap)
                if h in chk:
                    color = HOLD if chk[h]["holds"] else FAIL
                    ax.add_patch(Rectangle((x, y + 0.3), sq, 0.4, color=color))
                    if k == dflt:
                        ax.add_patch(Rectangle((x - 0.012, y + 0.26), sq + 0.024, 0.48, fill=False, ec=INK, lw=1.2))
                else:
                    ax.add_patch(Rectangle((x, y + 0.3), sq, 0.4, color=NA))
        vals = ", ".join(f"{v:g}" for v in values)
        ax.text(-0.1, y + 0.5, f"{label}\n({vals})", ha="right", va="center", fontsize=8, color=INK)
    for j, (h, desc) in enumerate(HEADLINES):
        ax.text(j * cell_w + 0.5, nrow + 0.15, h + "\n" + "\n".join(textwrap.wrap(desc, 18)),
                ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.set_xlim(-3.2, ncol * cell_w)
    ax.set_ylim(-0.6, nrow + 1.6)
    ax.axis("off")
    ax.add_patch(Rectangle((-3.1, -0.5), 0.15, 0.3, color=HOLD)); ax.text(-2.9, -0.35, "holds", va="center", fontsize=8)
    ax.add_patch(Rectangle((-2.4, -0.5), 0.15, 0.3, color=FAIL)); ax.text(-2.2, -0.35, "fails", va="center", fontsize=8)
    ax.add_patch(Rectangle((-1.7, -0.5), 0.15, 0.3, color=NA)); ax.text(-1.5, -0.35, "not tested", va="center", fontsize=8)
    ax.text(-0.9, -0.35, "Squares run from the lowest to the highest value tested; the outlined square is the default.",
            va="center", fontsize=8, color=INK2)
    ax.set_title("Where each headline result holds as one made-up setting changes (others at default)",
                 color=INK, fontsize=11, loc="left", x=-0.2)
    fig.text(0.01, -0.02, "Simulated data from base_model.py (illustrative parameters, not real coaching data).",
             fontsize=8, color=INK2)
    fig.savefig(os.path.join(OUT, "fig10_robustness_map.png"), dpi=150, bbox_inches="tight")
    plt.close(fig)

print("wrote fig1-fig10 to", OUT)
