# Misconception modeling for visualization literacy items

Adapts the MISTAKE framework (Ross & Andreas, 2025, arXiv:2510.11502 —
misconception inference + student simulation + cycle-consistency) to the
behavioral data collected for *Measuring and predicting variation in the
difficulty of questions about data visualizations* (Verma & Fan, 2025,
arXiv:2505.08031).

Instead of sampling synthetic wrong answers (the paper's `Sample_Answers`
step), we use the **empirical error distributions** from ~80 responses per
item across all five tests (WAN/Wainer, GGR, BRBF, VLAT, CALVI). CALVI's
designed misleader labels serve as ground truth for validating misconception
inference — the analog of the EEDI expert annotations in the paper. Everything
else (inference, simulation, taxonomy, difficulty features) runs on **all five
tests**.

## Pipeline

| Stage | Script | API? | Output |
|---|---|---|---|
| 0 | `prepare_data.py` | no | `outputs/items.json`, `outputs/error_distributions.csv` |
| 1 | `infer_misconceptions.py` | yes | `outputs/misconception_inferences.jsonl` — for each (item, popular wrong answer), the misconception a VLM infers from the chart image + question |
| 2 | `simulate_students.py` | yes | `outputs/student_simulations.jsonl` — simulate a student holding each misconception (without seeing the target answer); flags strong (`cycle_consistent`) and weak (`not_correct`) consistency, mirroring MISTAKE-CYCLE+CORRECT / MISTAKE-CYCLE |
| 3 | `build_taxonomy.py` | yes | `outputs/taxonomy.json` — consolidated categories of viz misconceptions + assignments |
| 4 | `validate_calvi.py` | yes | `outputs/calvi_validation*.json(l)` — blind classification of inferred misconceptions into CALVI's 11 misleader types, scored against ground truth |
| 5 | `difficulty_features.py` | no | `outputs/item_misconception_features.csv`, `outputs/difficulty_regression_summary.txt` — misconception-affordance features per item; binomial GLMs testing whether they explain item difficulty beyond test/task/graph type |

## Running

```bash
pip install -r requirements.txt
export ANTHROPIC_API_KEY=sk-ant-...   # needed for stages 1-4

python run_pipeline.py --stages 0            # no API needed
python run_pipeline.py --limit 5             # smoke-test everything cheaply
python run_pipeline.py                       # full run
```

- Model: `claude-opus-5` (vision + structured outputs), set in `config.py`.
- All API stages cache results to `outputs/*.jsonl` keyed by
  `item_id||wrong_answer`, so they are restartable and re-runs only fill gaps.
- Scale: ~600–700 inference targets (wrong answers with ≥3 choosers), one
  simulation each, one taxonomy call, ~40–50 CALVI validation calls.
- Chart images are fetched by the API from their public S3 URLs
  (`image_link` in the stimulus metadata) — nothing to download locally.

## Data (copied from elsewhere in the repo)

- `data/participant_responses.csv` — trial-level responses (19,527 trials,
  426 participants, 230 items), from
  `https://data-visualization-benchmark.s3.us-west-2.amazonaws.com/vt-fusion/participant_responses.csv`
- `data/experiments.csv` — stimulus metadata, copied from `../stimuli/`

## Interpreting stage 5

Stage 5 is the tie-back to the CogSci paper's headline result: test/task/graph
features left most reliable difficulty variance unexplained (marginal R² ≈
0.13–0.16 vs. a 0.91 noise ceiling). If misconception-affordance features add
substantial deviance explained over the baseline GLM, that supports the claim
that item difficulty lives in *which specific errors an item's distractors
afford*. For the publication-grade analysis, feed
`outputs/item_misconception_features.csv` into the existing trial-level
`lme4` mixed-effects workflow in `../analysis/`.
