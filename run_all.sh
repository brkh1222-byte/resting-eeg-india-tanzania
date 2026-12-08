#!/bin/sh
# One command for the pre-registered analysis.
#
# REAL DATA (only after the researcher has approved and committed
# preregistration/prereg.md; every step refuses to start before that):
#     sh run_all.sh               # 2 worker processes, low priority
#     JOBS=1 sh run_all.sh        # on a busy machine
#
# DRESS REHEARSAL ON SIMULATED DATA (allowed at any time; never touches real data):
#     SIM_ROOT=data/sim/study sh run_all.sh
#     SIM_ROOT=data/sim/study_rec SIM_CONFIG='{"PRESENCE_RULE":"noise_scaled"}' sh run_all.sh
#   builds a simulated copy of the dataset as EDF files (SIM_N per site, default 150)
#   and runs every script on it, from metadata to figures.
#
# Restartable: finished spectra and fits are kept and not recomputed.
# Logs: results/run_logs/ (real) or $SIM_ROOT/results/run_logs/ (simulated).
set -eu
cd "$(dirname "$0")"
PY=.venv/bin/python
JOBS="${JOBS:-2}"

if [ -n "${SIM_ROOT:-}" ]; then
    mkdir -p "$SIM_ROOT"
    ALPHA_SIM_ROOT="$(cd "$SIM_ROOT" && pwd)"
    export ALPHA_SIM_ROOT
    if [ -n "${SIM_CONFIG:-}" ]; then ALPHA_SIM_CONFIG="$SIM_CONFIG"; export ALPHA_SIM_CONFIG; fi
    LOGS="$ALPHA_SIM_ROOT/results/run_logs"
    echo "== SIMULATED DATA in $ALPHA_SIM_ROOT"
else
    unset ALPHA_SIM_ROOT ALPHA_SIM_SMALL_GRID ALPHA_SIM_CONFIG || true
    LOGS="results/run_logs"
fi
mkdir -p "$LOGS"

step() {
    name="$1"; shift
    echo "== $name  ($(date '+%Y-%m-%d %H:%M:%S'))"
    if nice "$PY" -W ignore "$@" > "$LOGS/$name.log" 2>&1; then
        tail -n 25 "$LOGS/$name.log"
    else
        tail -n 25 "$LOGS/$name.log"
        echo "== STOPPED: step $name failed (full log: $LOGS/$name.log)"
        exit 1
    fi
}

if [ -n "${SIM_ROOT:-}" ]; then
    step sim_build     src/sim_study.py --n-per-site "${SIM_N:-150}"
    step metadata      src/metadata.py
    step preprocess    src/preprocess.py --jobs "$JOBS"
    step psd           src/sim_step.py psd --jobs "$JOBS"
    step fit_specparam src/sim_step.py fit_specparam --jobs "$JOBS"
    step models        src/sim_step.py models
    step robustness    src/sim_step.py robustness
    step figures       src/sim_step.py figures
    step compare       src/sim_step.py compare
    echo "== simulated run finished; estimates vs planted truth: $ALPHA_SIM_ROOT/results/recovery.csv"
else
    step psd           src/psd.py --jobs "$JOBS"
    step fit_specparam src/fit_specparam.py --jobs "$JOBS"
    step models        src/models.py
    step robustness    src/robustness.py
    step figures       src/figures.py
    step exploratory   src/exploratory.py
    echo "== done. Next: copy the numbers from results/confirmatory.csv and"
    echo "   results/robustness_summary.csv into paper/notes.md, then into paper/main.tex."
fi
