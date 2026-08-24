# Program synthesis: misconception-aware chart readers

Synthesizes, per (question, image) item, a small Python program in a
chart-reading DSL whose Monte-Carlo execution over an interpretation lattice
× effort grid reproduces the *distribution* of real participants'
multiple-choice answers — the correct answer at the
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
| 2 Synthesize | `synthesize_programs.py` | ≤3 calls/item | `programs.jsonl` — validated DSL program + `library_hash` (resolved operator/kernel source, in `library_source.json`) |
| 3 Execute | `execute_programs.py` | – | `cell_records.jsonl` — per (interpretation-combo × effort) cell: readers' internal estimates (value + precision), costs, zero-fit distributions |
| 4 Fit | `fit_weights.py` | – | `predictions.json` (zero-fit + fitted), `fitted_weights.json` (posterior means: effort α/β, per-category prior strengths, τ, opt-out, lapse), `fit_posterior.json` |
| 5 Evaluate | `evaluate.py` | – | `evaluation.csv`, `evaluation_summary.json` — JSD/TVD vs. humans, by split, vs. uniform / all-correct / LLM-direct baselines |
| refine | `synthesize_programs.py --refine-round N` | worst train items | re-synthesis with residual feedback (MDA-style); test items never touched |

## Program contract

One generative program per item; EVERY simulated reader runs it. Readers
differ only in effort (a precision budget) and their random draws.

    def program(ctx):
        q = ctx.sample_interpretation({
            "crossing": 0.75,                                # deliberate parse
            "onset_of_rise": ctx.prior("threshold_judgment"),  # misconception
        })
        s = ctx.bind_legend("Mandel")        # swap errors emerge here
        if q == "crossing":
            x = ctx.perceive_crossing(s, 6.9)   # expensive deliberate read
        else:
            x = ctx.onset_of_rise(s)            # cheap shallow feature
        return ctx.respond_x(x)

Misconception mass comes from `sample_interpretation` (shallow parses tied
to taxonomy codes; low-effort readers accept them — rational satisficing);
near-miss mass from channel/Weber perceptual noise under the precision
budget; legend swaps from `bind_legend`; opt-outs and lapse from the
metacognitive response layer. Declaring hypotheses for operator-derived
error modes is rejected by validation, as are `POLICIES`, `ctx.policy`,
unused variables, dead lines, dead hypotheses, and non-taxonomy codes.

Every `programs.jsonl` record carries `library_hash` referencing
`outputs/library_source.json`: the resolved source of every operator and
kernel the program uses — the record is a complete probabilistic model.

Fitting (PyMC, multinomial likelihood over human counts, train only) covers
the fitted tier: effort Beta, per-category prior strengths, response scale,
opt-out criterion, lapse. Perception constants (Weber fractions, swap
rates, set-size exponent, ...) are literature-fixed in `config.py`;
`python sensitivity.py --all` checks robustness to ±50% perturbations.

## Leakage rules

The synthesizer never sees an item's empirical answer distribution or the
item-specific misconception inferences (both derive from the human data being
predicted) — only the image, ChartSpec, question/options/correct answer,
sibling questions on the same image, and the global taxonomy. Weight fitting
and residual refinement use train items only; the train/test split
(`common.train_test_split`, stratified by test battery) keeps all questions
of an image on the same side.
