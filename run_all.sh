#!/bin/bash
# Run the whole route, one piece after another: the rule checks, then each step's
# run (results.json), sweep (sweep.json) and figures, then the social-media figures. Before their figures,
# the money piece also runs its salary-ceiling check (ceiling.json), the calendar piece the bill's
# first and final versions (versions.json), and the rivals piece its one fitted setting (calibration.json)
# and its own salary-ceiling check (ceiling.json). The firing piece fits its settings first (calibration.json)
# and reruns with the drops found in real contracts (steps.json).
#
#   ./run_all.sh                     everything, in order; logs go to logs/
#   ./run_all.sh 2_money 3_calendar  only those pieces (any of: tests 0_base 1_roster
#                                    2_money 3_calendar analytic real_hires 4_rivals 5_firing
#                                    thread-figures)
#   JOBS=8 ./run_all.sh              workers for the parts that run in parallel (default 4)
#
# Each piece reads only its own results, so pieces can run in any order, with four exceptions:
# analytic and real_hires read 3_calendar/results.json, so they run after 3_calendar; 4_rivals reads
# 3_calendar/results.json and versions.json (piece 3's offers) and real_hires/compare.json; 5_firing reads
# 4_rivals/results.json (piece 4's offers), so it runs after 4_rivals. The data files in real_hires are
# inputs, not results, so 5_firing can read them at any time.
# Pieces run one at a time on purpose: running them all at once filled the
# memory of a 24 GB laptop and stretched one run to 7 hours.
# Needs python3 with numpy, scipy and matplotlib.
set -u
cd "$(dirname "$0")" || exit 1
mkdir -p logs
# One math thread per process: numpy would otherwise start about 12 per worker, and JOBS workers at once
# swamp the machine. Every script that starts workers sets the same default when run on its own.
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
export PYTHONUNBUFFERED=1   # logs fill as the run goes, and keep everything if a run dies
export JOBS=${JOBS:-4}

step() {
    name=$1; script=$2; shift 2          # anything left is passed to the script
    # The log is written on local disk and copied into logs/ at the end. This folder syncs to Google
    # Drive; twice a step failed here with an empty log that a direct run could not reproduce.
    live=$(mktemp -t "coaching-sim-$name")
    echo "$(date +%H:%M) start $name   (live log: $live)"
    python3 "$script" "$@" > "$live" 2>&1
    rc=$?                      # read before anything else resets it
    cp "$live" "logs/$name.log" && rm -f "$live"
    if [ $rc -eq 0 ]; then
        echo "$(date +%H:%M) done  $name"
    else
        echo "$(date +%H:%M) FAILED $name, exit code $rc (see logs/$name.log)"
        exit 1
    fi
}

for piece in ${@:-tests 0_base 1_roster 2_money 3_calendar analytic real_hires 4_rivals 5_firing thread-figures}; do
    case $piece in
        tests)          step tests tests/test_model_rules.py ;;
        thread-figures) step thread_figures thread-figures/thread_figures.py ;;
        real_hires)     step real_hires_compare real_hires/compare.py    # reads 3_calendar/results.json
                        step real_hires_contracts real_hires/contracts.py
                        step real_hires_figures real_hires/figures.py ;;
        analytic)       step analytic_check analytic/check.py        # reads 3_calendar/results.json
                        step analytic_figures analytic/figures.py ;;
        4_rivals)       step 4_rivals_calibrate 4_rivals/calibrate.py   # reads real_hires/compare.json
                        step 4_rivals_run 4_rivals/run.py               # reads 3_calendar results and versions
                        step 4_rivals_sweep 4_rivals/sweep.py           # reads 4_rivals/results.json (offers)
                        step 4_rivals_ceiling 4_rivals/ceiling.py       # reads 4_rivals/results.json (offers)
                        step 4_rivals_who 4_rivals/who.py               # reads 4_rivals/results.json (offers)
                        step 4_rivals_fix 4_rivals/fix.py
                        step 4_rivals_fix_split 4_rivals/fix.py split  # adds to 4_rivals/fix.json
                        step 4_rivals_prices 4_rivals/prices.py         # reads 4_rivals/fix.json (offers)
                        step 4_rivals_figures 4_rivals/figures.py ;;
        5_firing)       step 5_firing_calibrate 5_firing/calibrate.py   # reads 4_rivals/results.json (offers)
                        step 5_firing_run 5_firing/run.py               # reads 5_firing/calibration.json
                        step 5_firing_payout 5_firing/payout_check.py   # reads 5_firing/calibration.json
                        step 5_firing_sweep 5_firing/sweep.py           # reads 5_firing/calibration.json
                        step 5_firing_steps 5_firing/steps.py           # reads real_hires/firing_terms.csv
                        step 5_firing_figures 5_firing/figures.py ;;
        0_base|1_roster|2_money|3_calendar)
                        step "${piece}_run" "$piece/run.py"
                        step "${piece}_sweep" "$piece/sweep.py"
                        if [ "$piece" = 2_money ]; then step 2_money_ceiling 2_money/ceiling.py
                                                       step 2_money_available 2_money/available.py; fi   # reads 2_money/results.json (offers)
                        if [ "$piece" = 3_calendar ]; then step 3_calendar_versions 3_calendar/versions.py; fi
                        step "${piece}_figures" "$piece/figures.py" ;;
        *)              echo "unknown piece: $piece"; exit 1 ;;
    esac
done
echo "ALL DONE"
