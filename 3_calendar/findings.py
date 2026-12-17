"""Piece 3, calendar: the findings checked in the robustness sweep (sweep.py) and drawn in C6.

Each finding is a list of season-by-season contrasts. v(scenario, hirer, what) gives one number per simulated
season, and the same seasons are used in every scenario. A finding HOLDS at a setting if every contrast is above
zero by more than its 95% margin, FAILS if any is below zero by more than its margin, and is otherwise UNCLEAR.
"""
P, MID, T = "Poor (20th pct)", "Middle (50th)", "Top (97th, Michigan-like)"
CUR, BAN, J8, BJ8, PAF, BPAF = ("Current rules", "Sec. 110 ban", "Jan 8 end", "Sec. 110 + Jan 8 end",
                                "Portal after final", "Sec. 110 + portal after final")


def ban(v, a, b, h):
    return v(b, h, "net") - v(a, h, "net")


FINDINGS = [
    ("1", "Sec. 110 lowers value for poor, middle and top hiring schools (real calendar)",
     lambda v: [-ban(v, CUR, BAN, h) for h in (P, MID, T)]),
    ("2", "Ending the playoff Jan 8 raises value for the top school",
     lambda v: [v(J8, T, "net") - v(CUR, T, "net")]),
    ("3", "The ban costs the top school less if the playoff ends Jan 8",
     lambda v: [ban(v, J8, BJ8, T) - ban(v, CUR, BAN, T)]),
    ("4", "The ban costs the top school less if the portal opens after the final",
     lambda v: [ban(v, PAF, BPAF, T) - ban(v, CUR, BAN, T)]),
    ("5", "Portal after the final helps the top school more than the poor school",
     lambda v: [(v(PAF, T, "net") - v(CUR, T, "net")) - (v(PAF, P, "net") - v(CUR, P, "net"))]),
    ("6", "The ban makes waiting worth more to the top school",
     lambda v: [(v(BAN, T, "net") - v(BAN, T, "now_net")) - (v(CUR, T, "net") - v(CUR, T, "now_net"))]),
    ("7", "Under the ban the poor school hires more playoff coaches",
     lambda v: [v(BAN, P, "playoff") - v(CUR, P, "playoff")]),
]


def judge(contrasts):
    """(verdict, [(mean, margin), ...])"""
    stats = [(float(d.mean()), float(1.96 * d.std() / len(d) ** 0.5)) for d in contrasts]
    if all(m > e for m, e in stats):
        return "holds", stats
    return ("fails" if any(m < -e for m, e in stats) else "unclear"), stats
