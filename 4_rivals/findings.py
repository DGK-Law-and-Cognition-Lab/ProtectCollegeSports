"""Piece 4, rivals: the findings checked in the robustness sweep (sweep.py) and drawn in V5.

Each finding is a list of season-by-season contrasts. v(scenario, school, what, mode) gives one number per
simulated season (mode "rivals" or "alone"), and the same seasons are used in every scenario and mode. A
finding HOLDS at a setting if every contrast is above zero by more than its 95% margin, FAILS if any is
below zero by more than its margin, and is otherwise UNCLEAR (as in ../3_calendar/findings.py).
"""
P, MID, RICH, T = "Poor (20th pct)", "Middle (50th)", "Rich (80th)", "Top (97th, Michigan-like)"
CUR, BAN, CAL, BCAL = ("Current rules", "Sec. 110 ban", "Jan 8 end + portal after final",
                       "Sec. 110 + Jan 8 end + portal after final")
SCENARIOS = (CUR, BAN, CAL, BCAL)
ALL = (P, MID, RICH, T)


def change(v, a, b, h, mode, what="net"):
    return v(b, h, what, mode) - v(a, h, what, mode)


FINDINGS = [
    ("1", "Rivals make rich and top schools hire on Dec 1 more often",
     lambda v: [v(CUR, h, "dec1", "rivals") - v(CUR, h, "dec1", "alone") for h in (RICH, T)]),
    ("2", "Rivals make rich and top schools hire coaches whose old team is still playing more often",
     lambda v: [v(CUR, h, "playing", "rivals") - v(CUR, h, "playing", "alone") for h in (RICH, T)]),
    ("3", "Rivals lower every school's value",
     lambda v: [v(CUR, h, "net", "alone") - v(CUR, h, "net", "rivals") for h in ALL]),
    ("4", "With rivals, the ban lowers every school's value (today's calendar)",
     lambda v: [-change(v, CUR, BAN, h, "rivals") for h in ALL]),
    ("5", "With rivals, the calendar sections are worth less to rich and top schools than alone",
     lambda v: [change(v, CUR, CAL, h, "alone") - change(v, CUR, CAL, h, "rivals") for h in (RICH, T)]),
    ("6", "With rivals, the ban costs the rich school more on the calendar sections than alone",
     lambda v: [change(v, CAL, BCAL, RICH, "alone") - change(v, CAL, BCAL, RICH, "rivals")]),
]


def judge(contrasts):
    """(verdict, [(mean, margin), ...])"""
    stats = [(float(d.mean()), float(1.96 * d.std() / len(d) ** 0.5)) for d in contrasts]
    if all(m > e for m, e in stats):
        return "holds", stats
    return ("fails" if any(m < -e for m, e in stats) else "unclear"), stats
