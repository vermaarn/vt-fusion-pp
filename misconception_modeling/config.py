"""Shared configuration for the misconception-modeling pipeline."""

from pathlib import Path

ROOT = Path(__file__).parent
DATA_DIR = ROOT / "data"
OUT_DIR = ROOT / "outputs"

RESPONSES_CSV = DATA_DIR / "participant_responses.csv"
EXPERIMENTS_CSV = DATA_DIR / "experiments.csv"

ITEMS_JSON = OUT_DIR / "items.json"
ERROR_DIST_CSV = OUT_DIR / "error_distributions.csv"
INFERENCES_JSONL = OUT_DIR / "misconception_inferences.jsonl"
SIMULATIONS_JSONL = OUT_DIR / "student_simulations.jsonl"
TAXONOMY_JSON = OUT_DIR / "taxonomy.json"
CALVI_VALIDATION_JSONL = OUT_DIR / "calvi_validation.jsonl"
CALVI_VALIDATION_SUMMARY = OUT_DIR / "calvi_validation_summary.json"
ITEM_FEATURES_CSV = OUT_DIR / "item_misconception_features.csv"
REGRESSION_SUMMARY = OUT_DIR / "difficulty_regression_summary.txt"

# Model + API
MODEL = "claude-opus-5"
MAX_TOKENS = 4000
MAX_WORKERS = 4  # concurrent API calls
MAX_RETRIES = 3

# Only infer misconceptions for wrong answers chosen by at least this many
# participants (filters one-off slips / random guessing).
MIN_ERROR_COUNT = 3

# CALVI's misleader taxonomy (ground-truth labels used for validation).
CALVI_MISLEADER_TYPES = [
    "Manipulation of Scales - Inappropriate Scale Range",
    "Manipulation of Scales - Unconventional Scale Directions",
    "Manipulation of Scales - Inappropriate Order",
    "Manipulation of Scales - Inappropriate Use of Scale Functions",
    "Missing Data",
    "Inappropriate Aggregation",
    "Overplotting",
    "Missing Normalization",
    "Cherry Picking",
    "Concealed Uncertainty",
    "Misleading Annotations",
]
