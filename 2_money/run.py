"""Piece 2, money: main runs. Writes 2_money/results.json; 2_money/figures.py draws the figures.

    python3 2_money/run.py          # about 20-30 minutes on one core

Under each set of money rules, each hiring school first picks its offer size (money_model.best_offer,
scored on separate tuning seasons), then runs its search on the main seasons, which are the same under
every rule set so the rule's effect has a small, known error.
"""
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import money_model as M  # noqa: E402

base, R = M.base, M.R
ACT = "Act as written (Sec. 114)"
WHATIF = "What-if: donations also capped (not in the Act)"


def regimes(mp):
    return {
        "Current rules": mp,
        WHATIF: M.pcsa(mp, cap_donations=True),
        ACT: M.pcsa(mp),
    }


def dec1_summary(d):
    """Dec 1 pick by a hirer that counts the money and one that ignores it, from the same pool."""
    a, bl = d["aware"], d["blind"]
    return dict(same_pick=d["same_pick"], n_gettable=d["n_gettable"], found=float(a["ok"].mean()),
                aware_net=float(np.mean(a["net"])), blind_net=float(np.mean(bl["net"])),
                aware_theta=float(a["theta"][a["ok"]].mean()) if a["ok"].any() else None)


def main(seed=20261214):
    t0 = time.time()
    rng = np.random.default_rng(seed)
    p, rp, mp0 = base.Params(), R.RosterParams(), M.MoneyParams()
    res = dict(settings=dict(money=M.MoneyParams().__dict__.copy()), hirers=M.HIRERS, mults=M.MULTS)
    res["settings"]["money"] = {k: (v if np.isfinite(v) else "inf") if isinstance(v, float) else v
                                for k, v in res["settings"]["money"].items()}
    # school money table
    res["money_table"] = {h: dict(salary=float(M.salary(mp0, b)), pool=float(M.pool(mp0, b)),
                                  donor=float(M.donor(mp0, b)), nil=float(M.nil(mp0, b)),
                                  spare=float(M.spare(mp0, b)),
                                  players=float(M.player_dollars(mp0, b, M.salary(mp0, b))[0]))
                          for h, b in M.HIRERS.items()}

    res["offers"], res["best_mult"], res["dec1"] = {}, {}, {}
    res["timing"], res["gap"], res["curse"] = {}, {}, {}
    # All values start from the same point: the players the school could pay under current rules. zero_shift is
    # what a rule set adds to them on its own; value minus zero_shift = value of the hire against the school's
    # own normal roster under those rules.
    res["zero_shift"] = {rn: {h: M.zero_shift(mp, b) for h, b in M.HIRERS.items()} for rn, mp in regimes(mp0).items()}
    hires = {}
    for rname, mp in regimes(mp0).items():
        print(rname, "choosing offers ...", flush=True)
        res["offers"][rname], res["best_mult"][rname], res["dec1"][rname] = {}, {}, {}
        for hname, b in M.HIRERS.items():
            # tuning seasons: the same for every offer size and rule set, apart from the main seasons
            bm_h, table = M.best_offer(p, rp, mp, b, [seed, 7, int(100 * b)], name=hname)
            res["best_mult"][rname][hname] = bm_h
            res["offers"][rname][hname] = {str(k): v for k, v in table.items()}
            d = M.dec1_choice(p, rp, mp, M.Hirer(b, bm_h, hname), np.random.default_rng([seed, 8, int(100 * b)]), 8_000)
            res["dec1"][rname][hname] = dec1_summary(d)
        bm = res["best_mult"][rname]
        print("  best offers:", bm, f"{time.time()-t0:.0f}s", flush=True)
        if rname == WHATIF:
            continue
        res["timing"][rname], res["gap"][rname], res["curse"][rname] = {}, {}, {}
        for hname, b in M.HIRERS.items():
            h = M.Hirer(b, bm[hname], hname)
            # same simulated seasons under every rule set, so the difference has a small, known error
            out = M.run_timing(p, rp, mp, h, np.random.default_rng([seed, int(100 * b)]), 12_000)
            hires[rname, hname] = out["optimal"]
            res["timing"][rname][hname] = M.summarise(out)
            res["gap"][rname][hname] = M.availability_by_gap(p, rp, mp, h, rng)
            if rname == "Current rules":
                res["curse"][rname][hname] = M.winners_curse(p, rp, mp, h, rng)
                # where the hires come from: budget percentile of the hire's school
                r = out["optimal"]
                f = r["found"]
                res["timing"][rname][hname]["b_old_hist"] = np.histogram(r["b_old"][f], bins=10, range=(0, 1))[0].tolist()
                res["timing"][rname][hname]["share_up"] = float((r["b_old"][f] < b - 0.05).mean())
                res["timing"][rname][hname]["share_lateral"] = float((np.abs(r["b_old"][f] - b) <= 0.05).mean())
                res["timing"][rname][hname]["share_down"] = float((r["b_old"][f] > b + 0.05).mean())
                res["timing"][rname][hname]["share_exo"] = float(r["exo"][f].mean())
            print(f"  {hname}: timing/gap done {time.time()-t0:.0f}s", flush=True)

    # what the Act's money rules change, season by season: mean and 95% margin
    def paired(k, hname):
        d = hires[ACT, hname][k] - hires["Current rules", hname][k]
        return dict(mean=float(d.mean()), margin=float(1.96 * d.std() / np.sqrt(len(d))))
    res["act_effect"] = {h: dict(net=paired("net", h), theta=paired("theta", h), zero_shift=res["zero_shift"][ACT][h])
                         for h in M.HIRERS}

    # money no object, top hirer (should look like the roster model): no money cost and no $13M cap
    h = M.Hirer(M.HIRERS["Top (97th, Michigan-like)"], 3.0, "Top, money no object")
    res["no_object"] = M.summarise(M.run_timing(p, rp, M.replace(mp0, money_matters=False, offer_cap=np.inf),
                                                h, rng, 12_000))

    # funding race: poor school (1 SD below average) vs poachers of each budget
    race = base.RaceParams()
    res["race"] = {}
    for rname, mp in regimes(mp0).items():
        if rname == WHATIF:
            continue
        res["race"][rname] = {}
        for hname, b in list(M.HIRERS.items())[1:]:
            poacher = M.Hirer(b, res["best_mult"][rname][hname], hname)
            out = M.funding_race_money(p, race, mp, poacher, rng)
            haz, nr = base.poach_hazard(out)
            summ = base.race_summary(out, race)
            res["race"][rname][hname] = dict(hazard=haz.tolist(), n_risk=nr.tolist(), **summ,
                                             offer=poacher.offer(mp))
    res["runtime_s"] = time.time() - t0
    with open(os.path.join(HERE, "results.json"), "w") as f:
        json.dump(res, f, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist") else str(o))
    print("done", f"{time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
