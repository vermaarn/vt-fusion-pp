# Program synthesis: misconception-aware chart readers

Synthesizes, per (question, image) item, a small Python program in a
chart-reading DSL whose Monte-Carlo execution reproduces the *distribution*
of real participants' multiple-choice answers — the correct answer at the
rate people actually get it, and each wrong option at the rate its inviting
misconception produces it.

Method = a hybrid of three papers:

- **MSA** (Wong et al. 2025, arXiv:2507.12547): LLM-guided synthesis of small
  probabilistic programs; pooled simulated readers form the predicted
  response distribution.
- **MDA** (arXiv:2608.09696): programs proposed in a constrained DSL as
  structured output, executed and scored externally; residual-directed
  re-proposal; global (Occam) parameter tying.
- **Visual Decoding Operators** (Long et al. 2026, arXiv:2604.02220):
  stochastic perceptual primitives with bias + distance/gridline-scaled
  noise. Our DSL extends their operator set with task-parsing, reasoning,
  and misconception operators.

## Pipeline

```
python run_pipeline.py --limit 3      # smoke test (needs ANTHROPIC_API_KEY)
python run_pipeline.py                # full run
python baseline_llm_direct.py         # optional no-program baseline
```

| stage | script | API | output |
|---|---|---|---|
| 1 Perceive | `perceive_chart.py` | 1 call/image | `chart_specs.jsonl` — structured scene (axes, series points, legend, misleaders), shared by all questions on the image |
| 2 Synthesize | `synthesize_programs.py` | ≤3 calls/item | `programs.jsonl` — validated DSL program + policy weights |
| 3 Execute | `execute_programs.py` | – | `policy_distributions.jsonl` — per-policy option distributions (200 readers/policy, common random numbers) |
| 4 Fit | `fit_weights.py` | – | `predictions.json` (zero-fit + fitted), `fitted_weights.json` (global per-taxonomy-category strengths + lapse, fit on train only) |
| 5 Evaluate | `evaluate.py` | – | `evaluation.csv`, `evaluation_summary.json` — JSD/TVD vs. humans, by split, vs. uniform / all-correct / LLM-direct baselines |
| refine | `synthesize_programs.py --refine-round N` | worst train items | re-synthesis with residual feedback (MDA-style); test items never touched |

## Program contract

```python
POLICIES = {
    "veridical": {"weight": 0.35},
    "rise_onset_as_crossing": {"category": "threshold_judgment",
                               "weight": 0.3, "note": "..."},
}

def program(ctx):
    s = ctx.series("Mandel")
    if ctx.policy == "rise_onset_as_crossing":
        x = ctx.onset_of_rise(s, threshold=6.9)
    else:
        x = ctx.x_where_crosses(s, 6.9)
    return ctx.choose_x(x)
```

Each simulated reader gets one policy (sampled by weight) plus always-on
perceptual noise scaled by axis span and gridline spacing. Policy categories
must come from the 22-code taxonomy in
`../misconception_modeling/outputs/taxonomy.json`; the fitted mode learns one
global strength multiplier per category (per-item free weights would just
memorize each item's distribution).

**No-useless-code contract**, enforced by `executor.validate_program`:
programs are rejected (with feedback for repair) if any variable is assigned
but never read, any branch tests an undeclared policy, any line never
executes under any policy, or any declared policy leaves the answer
distribution identical to veridical.

## Leakage rules

The synthesizer never sees an item's empirical answer distribution or the
item-specific misconception inferences (both derive from the human data being
predicted) — only the image, ChartSpec, question/options/correct answer,
sibling questions on the same image, and the global taxonomy. Weight fitting
and residual refinement use train items only; the train/test split
(`common.train_test_split`, stratified by test battery) keeps all questions
of an image on the same side.
