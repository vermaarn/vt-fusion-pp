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
