"""Piece 5, firing: the findings checked in the robustness sweep (sweep.py) and drawn in F6.

Each finding is a list of (mean, 95% margin) contrasts from the same simulated seasons. A finding HOLDS at a
setting if every contrast is above zero by more than its margin, FAILS if any is below zero by more than its
margin, and is otherwise UNCLEAR (as in ../3_calendar/findings.py). "Less than x" findings test x minus the
size of the change.
"""
import firing_model as F

CUR, CAP, BAN, BAN_CAP = F.CUR, F.CAP, F.BAN, F.BAN_CAP
BIG, ALL = "$80M+ schools", "All"
PAIRS = {"cap": (CUR, CAP), "cap, with the ban": (BAN, BAN_CAP), "ban": (CUR, BAN), "ban, with the cap": (CAP, BAN_CAP),
         "both": (CUR, BAN_CAP)}
TEXT = {
    "1": "The firing cap makes $80M+ schools fire more coaches, with or without the ban",
    "2": "It opens more jobs in all, with or without the ban",
    "3": "It opens fewer than two more jobs a year",
    "4": "It moves the average firing at $80M+ schools by less than three days",
    "5": "The ban lowers firings, with or without the cap",
    "6": "The cap moves the share of hires Sec. 110 bars by less than two points",
    "7": "The cap changes the ban's cost to every school by less than 0.02 SD",
    "8": "Fired coaches are less talented than other coaches with the same record and budget",
}


def _p(a, b, key):
    return F.C.paired(a[key], b[key])


def check(x, worth):
    """x[rules]: report()'s arrays; worth[rules][type]["net"]: value of an opening by season."""
    up = lambda d: (d["mean"], d["margin"])                                                  # noqa: E731
    down = lambda d: (-d["mean"], d["margin"])                                               # noqa: E731
    within = lambda d, most: (most - abs(d["mean"]), d["margin"])                            # noqa: E731
    two = (("cap", CUR, CAP), ("cap with the ban", BAN, BAN_CAP))
    day = lambda a, b: F.ratio_change(x[a][f"fired day|{BIG}"], x[a][f"fired|{BIG}"],        # noqa: E731
                                      x[b][f"fired day|{BIG}"], x[b][f"fired|{BIG}"])
    bar = lambda a, b: F.ratio_change(x[a][f"barred|{ALL}"], x[a][f"hires|{ALL}"],           # noqa: E731
                                      x[b][f"barred|{ALL}"], x[b][f"hires|{ALL}"])
    cost = lambda k: F.C.paired(worth[BAN][k]["net"] - worth[CUR][k]["net"],                 # noqa: E731
                                worth[BAN_CAP][k]["net"] - worth[CAP][k]["net"])
    c = x[CUR]
    stats = {
        "1": [up(_p(x[a], x[b], f"fired|{BIG}")) for _, a, b in two],
        "2": [up(_p(x[a], x[b], f"openings|{ALL}")) for _, a, b in two],
        "3": [within(_p(x[a], x[b], f"openings|{ALL}"), 2.0) for _, a, b in two],
        "4": [within(day(a, b), 3.0) for _, a, b in two],
        "5": [down(_p(x[a], x[b], f"fired|{ALL}")) for a, b in ((CUR, BAN), (CAP, BAN_CAP))],
        "6": [within(bar(a, b), 0.02) for _, a, b in two],
        "7": [within(cost(k), 0.02) for k in F.NAMES],
        "8": [down(F.ratio_change(c["gap|not fired"], c["n|not fired"], c["gap|fired"], c["n|fired"]))],
    }
    return {f: dict(verdict=judge(v), contrasts=v) for f, v in stats.items()}


def judge(stats):
    if all(m > e for m, e in stats):
        return "holds"
    return "fails" if any(m < -e for m, e in stats) else "unclear"
