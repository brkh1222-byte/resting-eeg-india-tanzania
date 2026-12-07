"""Central settings for the pipeline.

Every analysis choice that the pre-registration fixes lives here, so the
code and preregistration/prereg.md can be checked against each other line
by line. Do not change a PRIMARY value after the pre-registration commit;
add a dated amendment instead (see CLAUDE.md).
"""
from pathlib import Path

# ---------------------------------------------------------------- paths
import os

ROOT = Path(__file__).resolve().parents[1]
# Simulation mode: if ALPHA_SIM_ROOT is set, every data, derivative, result and
# figure path points inside that folder (outside the repository, or under the
# git-ignored data/sim/), so tests on
# SIMULATED recordings (src/simulate.py, tests/) can never read or overwrite the
# real data or the real results. The pre-registration guard is unchanged: the
# main() of every spectral script still refuses to run until prereg.md is committed.
SIM_ROOT = os.environ.get("ALPHA_SIM_ROOT")
SIMULATION = bool(SIM_ROOT)
BASE = Path(SIM_ROOT).resolve() if SIMULATION else ROOT
if SIMULATION and (BASE == ROOT or ROOT in BASE.parents) and (ROOT / "data" / "sim") not in BASE.parents:
    raise RuntimeError("ALPHA_SIM_ROOT must be outside the repository or inside data/sim/")
DATA = BASE / "data" / "ds007358"          # git-ignored raw data
DERIV = BASE / "data" / "derivatives"      # git-ignored intermediate files
RESULTS = BASE / "results"                 # derived tables only (committed)
FIGURES = BASE / "paper" / "figures"

DATASET_ID = "ds007358"
DATASET_VERSION = "1.0.0"
S3_BASE = "https://s3.amazonaws.com/openneuro.org/ds007358"
TASKS = ("ec", "eo")                       # eyes closed, eyes open; Raven's task ("pc") not used

# ------------------------------------------------------- sample rules
ADULT_AGE_GROUPS = ["18-20", "21-24", "25-34", "35-44", "45-54",
                    "55-64", "65-74", "75-84", "85+"]
AGE_GROUP_FIXES = {"21": "21-24"}          # stray label in participants.tsv
SEX_FIXES = {"महिला": "F"}                  # Hindi for "female"
# Bin midpoints in years, used for linear age slopes.
AGE_MIDPOINTS = {"18-20": 19.0, "21-24": 22.5, "25-34": 29.5, "35-44": 39.5,
                 "45-54": 49.5, "55-64": 59.5, "65-74": 69.5, "75-84": 79.5,
                 "85+": 87.0}
MIN_CLUSTER_SIZE = 10                      # smaller researcher groups -> "other"

# --------------------------------------------------------- channels
ROI_PRIMARY = ["O1", "O2"]
ROI_POSTERIOR4 = ["O1", "O2", "P7", "P8"]
NON_EEG_PREFIXES = ("CQ_", "EQ_", "POW", "MOT", "PM_")
NON_EEG_NAMES = {
    "TIME_STAMP_s", "TIME_STAMP_ms", "OR_TIME_STAMP_s", "OR_TIME_STAMP_ms",
    "COUNTER", "INTERPOLATED", "HighBitFlex", "SaturationFlag", "RAW_CQ",
    "BATTERY", "BATTERY_PERCENT", "MarkerIndex", "MarkerType",
    "FwBufferSize", "FwClockTime",          # firmware counters in 89 Indian files, not electrodes
    "MarkerValueInt", "MARKER_HARDWARE",
}
FRONTAL_BLINK_CHANNELS = ["AF3", "AF4", "Fp1", "Fp2"]  # first two present are used

# ----------------------------------------------------- preprocessing
L_FREQ, H_FREQ = 1.0, 45.0
EPOCH_SEC = 4.0
EPOCH_OVERLAP = 0.5                        # 50% overlap
REJECT_ROBUST_Z = 3.0                      # epoch variance outlier rule
MIN_CLEAN_SEC = 60.0

# --------------------------------------------------------- spectra
WELCH_AVERAGE = "median"

# ------------------------------------------------------- specparam (PRIMARY)
FIT_RANGE = (2.0, 40.0)
APERIODIC_MODE = "fixed"
PEAK_WIDTH_LIMITS = (1.0, 8.0)
MAX_N_PEAKS = 6
MIN_PEAK_HEIGHT = 0.1                      # log10 power above the aperiodic fit
PEAK_THRESHOLD = 2.0                       # specparam default (SD units)

# ------------------------------------------------- DECISION SWITCHES
# Each switch below is one open item of notes/prereg_review.md. On 2026-12-08 the
# researcher accepted every recommendation of the review; the values below are those
# recommendations (the draft value is given in each comment). They must match
# preregistration/prereg.md when it is committed.
#
# A1. What counts as "alpha present" (tallest fitted peak centred in ALPHA_BAND):
#   "any_peak"      draft: any peak returned by the fit
#   "fixed_height"  fitted height >= PRESENCE_MIN_FITTED_HEIGHT
#   "noise_scaled"  fitted height >= PRESENCE_NOISE_K x the fit's mean absolute error
#                   (and never below PRESENCE_NOISE_FLOOR)
PRESENCE_RULE = "fixed_height"             # draft: "any_peak"
PRESENCE_MIN_FITTED_HEIGHT = 0.25
PRESENCE_NOISE_K = 4.0
PRESENCE_NOISE_FLOOR = 0.10
# A3. Which fits enter H3-H5:
#   "r2"   draft: R^2 >= R2_FLOOR
#   "mae"  mean absolute fit error <= MAE_CEILING (does not depend on the exponent)
FIT_QUALITY_RULE = "mae"                   # draft: "r2"; R^2 >= R2_FLOOR kept as a robustness version
MAE_CEILING = 0.10
# C2. Estimator for the H2 logistic model: "ml" (draft) or "firth" (penalised)
H2_ESTIMATOR = "firth"                     # draft: "ml"
# A2. H2b (income, India): "absence_or" (draft: odds ratio for a missing peak within
#   EQUIV_OR_BOUNDS) or "band_power" (income slope on 1/f-removed alpha-band power,
#   all usable recordings, within +/- EQUIV_INCOME_STD SD per SD of income rank)
H2B_OUTCOME = "band_power"                 # draft: "absence_or"
EQUIV_INCOME_STD = 0.10
# C3. If the smaller outcome class of H2 has fewer than this many cases per model
#   parameter, the confirmatory H2 model drops the field-researcher term (both reported).
H2_MIN_EVENTS_PER_PARAM = 10
ALPHA_BAND = (7.0, 14.0)
THETA_BAND = (4.0, 7.0)
R2_FLOOR = 0.90
REACTIVITY_HALF_WIDTH = 2.0                # IAF +/- 2 Hz

# ------------------------------------------------- robustness grid
GRID = {
    "roi": ["O1O2", "posterior4", "any_posterior"],
    "fit_range": [(2.0, 40.0), (1.0, 40.0), (3.0, 30.0)],
    "aperiodic_mode": ["fixed", "knee"],
    "min_peak_height": [0.05, 0.1, 0.15, 0.2, 0.25, 0.3],   # used when PRESENCE_RULE = "any_peak" (draft)
    "fixed_height": [0.15, 0.2, 0.25, 0.3, 0.35, 0.4],       # used when PRESENCE_RULE = "fixed_height"
    "noise_k": [3.0, 3.5, 4.0, 4.5, 5.0, 6.0],               # used when PRESENCE_RULE = "noise_scaled"
    "r2_floor": [0.90, 0.80, 0.0],                           # used when FIT_QUALITY_RULE = "r2" (draft); 0 = none
    "mae_ceiling": [0.10, 0.15, 9.0],                         # used when FIT_QUALITY_RULE = "mae"; 9 = none
}

if SIMULATION and os.environ.get("ALPHA_SIM_SMALL_GRID"):
    # Tests only: a 2 x 1 x 1 x 2 x 2 grid keeps the simulated end-to-end test fast.
    # Ignored outside simulation mode, so the real analysis always uses the full grid.
    GRID = {"roi": ["O1O2", "posterior4"], "fit_range": [(2.0, 40.0)], "aperiodic_mode": ["fixed"],
            "min_peak_height": [0.1, 0.3], "fixed_height": [0.25, 0.4], "noise_k": [4.0, 6.0],
            "r2_floor": [0.90, 0.0], "mae_ceiling": [0.10, 9.0]}

# ------------------------------------------------- statistics
ALPHA_LEVEL = 0.05
EQUIV_OR_BOUNDS = (0.80, 1.25)             # H2 income, per SD of within-site rank
EQUIV_STD_SLOPE = 0.10                     # H5, SD of alpha power per decade
PRESENCE_BAR = 0.80                        # H1 and V1

# ------------------------------------------------- simulation-only overrides
if SIMULATION and os.environ.get("ALPHA_SIM_CONFIG"):
    # Tests and simulation studies can switch the decision switches without editing
    # this file, e.g. ALPHA_SIM_CONFIG='{"PRESENCE_RULE": "noise_scaled"}'.
    # Ignored outside simulation mode: the real analysis always uses the values above.
    import json as _json
    _allowed = {"PRESENCE_RULE", "PRESENCE_MIN_FITTED_HEIGHT", "PRESENCE_NOISE_K", "PRESENCE_NOISE_FLOOR",
                "FIT_QUALITY_RULE", "MAE_CEILING", "H2_ESTIMATOR", "H2B_OUTCOME",
                "H2_MIN_EVENTS_PER_PARAM"}
    for _k, _v in _json.loads(os.environ["ALPHA_SIM_CONFIG"]).items():
        if _k not in _allowed:
            raise KeyError(f"ALPHA_SIM_CONFIG: {_k} is not a decision switch")
        globals()[_k] = _v
