"""Configuration for the program-synthesis pipeline.

Reuses the misconception_modeling pipeline's outputs (items, empirical answer
distributions, misconception taxonomy) as inputs.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).parent
OUT_DIR = ROOT / "outputs"

# Upstream pipeline (data + shared Claude helpers live there).
MM_DIR = ROOT.parent / "misconception_modeling"
if str(MM_DIR) not in sys.path:
    sys.path.insert(0, str(MM_DIR))

MM_OUT = MM_DIR / "outputs"
ITEMS_JSON = MM_OUT / "items.json"
ERROR_DIST_CSV = MM_OUT / "error_distributions.csv"
INFERENCES_JSONL = MM_OUT / "misconception_inferences.jsonl"
TAXONOMY_JSON = MM_OUT / "taxonomy.json"

# This pipeline's outputs.
CHART_SPECS_JSONL = OUT_DIR / "chart_specs.jsonl"
PROGRAMS_JSONL = OUT_DIR / "programs.jsonl"
POLICY_DISTS_JSONL = OUT_DIR / "policy_distributions.jsonl"
FITTED_WEIGHTS_JSON = OUT_DIR / "fitted_weights.json"
PREDICTIONS_JSON = OUT_DIR / "predictions.json"
EVAL_CSV = OUT_DIR / "evaluation.csv"
EVAL_SUMMARY_JSON = OUT_DIR / "evaluation_summary.json"
LLM_DIRECT_JSONL = OUT_DIR / "baseline_llm_direct.jsonl"

# Model + API (claude_utils reads MODEL/MAX_TOKENS from the mm config module;
# these are for this package's own calls).
MODEL = "claude-opus-5"
MAX_TOKENS = 8000

# Train/test split (by item, stratified by test battery).
TEST_FRACTION = 0.3
SPLIT_SEED = 7

# Monte-Carlo execution.
N_READERS_PER_POLICY = 200
EXEC_SEED = 11

# Mixture model.
LAPSE_MAX = 0.15  # upper bound on the uniform-guess lapse rate when fitting

# Synthesis refinement (train items only; MDA-style residual feedback).
MAX_REFINE_ROUNDS = 2
REFINE_JSD_THRESHOLD = 0.15  # re-synthesize train items whose JSD exceeds this

# ---------------------------------------------------------------------------
# Resource-rational execution tier (fixed at literature values, never fitted).
# ---------------------------------------------------------------------------

# Channel Weber fractions, ordered per Cleveland & McGill (1984) as
# replicated by Heer & Bostock (2010): position < length < slope < area.
CHANNEL_WEBER = {"position": 0.03, "length": 0.06, "slope": 0.10, "area": 0.14}
MAGNITUDE_FLOOR = 0.05     # min |magnitude| as fraction of axis span
STEVENS_AREA = 0.8         # Stevens (1957) power-law exponent for area

J_MAX = 40.0               # total precision budget at effort=1, mult=1
SETSIZE_GAMMA = 0.7        # precision-per-read set-size exponent (Bays et al. 2024)
VP_SIGMA = 0.35            # lognormal sd of per-reader precision multiplier
                           # (variable-precision model, Bays et al. 2024 Fig 3d)

SWAP_BASE = 0.03           # legend swap prob per competing series (VWM swap lit.)
SWAP_SIMILARITY_BOOST = 2.0  # multiplier when cue features are similar
SWAP_CAP = 0.4
HOLD_DECAY = 0.9           # held-estimate precision multiplier per later op

# Operator costs (budget units).
COSTS = {"read": 1.0, "feature": 1.0, "crossing": 2.0, "gist": 0.5,
         "hold": 0.5, "transform": 0.5}

# Monte-Carlo cells.
EFFORT_GRID = [0.1, 0.3, 0.5, 0.7, 0.9]
N_READERS_PER_CELL = 60

# Zero-fit ("literature-prior") response defaults; the fitted tier learns
# these plus effort alpha/beta and per-category prior strengths.
DEFAULT_EFFORT_ALPHA = 2.0
DEFAULT_EFFORT_BETA = 2.0
RESP_TAU = 1.0             # response softmax scale (multiplies estimate sigma)
SKIP_LOG_SIGMA = 0.0       # opt-out criterion on log normalized sigma
SKIP_KAPPA = 1.0           # opt-out sigmoid width
ZERO_FIT_LAPSE = 0.02

# New outputs.
CELL_RECORDS_JSONL = OUT_DIR / "cell_records.jsonl"
LIBRARY_JSON = OUT_DIR / "library_source.json"
FIT_POSTERIOR_JSON = OUT_DIR / "fit_posterior.json"
