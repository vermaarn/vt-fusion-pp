# Resource-rational generative reader programs

**Date:** 2026-08-24
**Scope:** `program_synthesis/` pipeline
**Status:** Approved design, pre-implementation

## Problem

The current pipeline synthesizes programs that are mixtures of deterministic
strategies: each simulated reader is assigned a discrete policy label from a
`POLICIES` dict, the program branches on `ctx.policy`, and the predicted
answer distribution is hand-assembled from LLM-proposed mixture weights over
branches. Stochasticity is mostly cosmetic Gaussian noise. This contradicts
the modeling goal (MSA): the program should *be* a cognitive model whose
answer distribution is emergent — behavior as the optimal use of limited
computational resources (Lieder & Griffiths 2020) expressed in a
probabilistic language of thought (Wong et al. 2023, arXiv:2306.12672).

## Goal

Every simulated reader runs the **same** generative program. Misconception
mass, near-miss mass, and graded uncertainty fall out of three mechanisms:

1. **Interpretation uncertainty (PLoT layer)** — a posterior over what the
   chart encodes and what the question asks.
2. **Resource-rational computation (effort layer)** — a sampled compute
   budget that determines how much parsing verification and evidence
   integration a reader performs.
3. **Probabilistic response** — softmax matching of an internal estimate to
   the options, replacing hard nearest-option snapping.

`POLICIES`, `ctx.policy`, and per-item policy weights are removed entirely.

## The cognitive model

### Reader-level latents (sampled by the harness, not the program)

- **Effort** `e ~ Beta(α, β)` — the reader's compute budget for this item.
  α, β are global parameters (config defaults for zero-fit; fit on train in
  fitted mode).
- **Perceptual noise scale** — lognormal per-reader multiplier, unchanged
  from the current harness.

### Layer 1: interpretation (PLoT)

`ctx.sample_interpretation({name: spec, ...})` draws one hypothesis about an
aspect of the chart encoding or the question parse. Hypothesis specs:

- The deliberate/veridical hypothesis carries a plain salience prior
  (a float).
- Each misconception hypothesis carries `ctx.prior(taxonomy_code)` — its
  base salience prior scaled by the global per-category strength `s_c`
  (see Fitting). Every non-veridical hypothesis MUST be tied to one of the
  22 taxonomy codes this way.

**Resource-rational coupling:** the misconception is the shallow,
first-available parse. A reader verifies their first parse with probability
`inspect(e)` (monotone increasing in effort, e.g. `inspect(e) = e`); on
inspection they recover the deliberate interpretation. Hence

```
p(misconception h | e) = prior(h) · s_c(h) · (1 − inspect(e))   (renormalized)
```

Misconception rates are *produced* by rational satisficing under a compute
budget, not assigned as weights.

### Layer 2: estimation

`ctx.estimate(op, *args)` runs a noisy decoding operator with `k(e)`
internal evidence samples and averages them (`k` ranges ~1–5 across the
effort grid). Low-effort readers take one glance (high variance → near-miss
answer mass); high-effort readers integrate more. Operator-level noise stays
scaled by axis span and gridline gap (Visual Decoding Operators),
implemented by the existing operator library.

### Layer 3: response

`ctx.respond_x(v)`, `ctx.respond_value(v)`, `ctx.respond_category(name)`,
`ctx.respond_bool(b)` replace the hard `choose_*` snap. Numeric/positional
responses are a **softmax over options** by (scaled) distance between the
internal estimate and each option's parsed value, with global temperature τ;
categorical/boolean responses use the same match machinery with string
matching intact but admit lapse. A global lapse rate mixes in uniform.
Distance scaling reuses the existing parsing helpers (`parse_scalar`,
`year_frac`, `year_distance`).

**Trade-off (accepted):** softmax makes τ load-bearing — an over-fit τ
smears everything toward uniform. Mitigation: bound τ in the optimizer and
keep the lapse cap (`config.LAPSE_MAX`), as today.

### Program contract (what the LLM synthesizes)

```python
def program(ctx):
    # -- interpret the chart (PLoT layer) --
    enc = ctx.sample_interpretation({
        "segment": 0.7,                              # deliberate parse
        "cumulative_top": ctx.prior("stacked_bar_cumulative"),
    })
    # -- parse the question --
    q = ctx.sample_interpretation({
        "crossing": 0.8,
        "onset_of_rise": ctx.prior("threshold_judgment"),
    })
    # -- resource-rational estimation --
    s = ctx.series("Mandel")
    if q == "crossing":
        x = ctx.estimate(ctx.x_where_crosses, s, 6.9)
    else:
        x = ctx.estimate(ctx.onset_of_rise, s, 6.9)
    return ctx.respond_x(x)
```

Branching on the *sampled interpretation* is expected and encouraged; the
distinction from the old design is that the branch condition is a draw from
a declared hypothesis space with priors, tempered by effort — not an
externally assigned policy label.

## Execution: decomposable Monte Carlo

Interpretation draws are discrete and enumerable. The executor:

1. **Discovers the interpretation lattice** by driving every
   `sample_interpretation` call through each hypothesis combination
   (analogous to the current per-policy loop). Combos = product of
   hypothesis-dict sizes; expected small (≤ ~a dozen).
2. Crosses combos with a small **effort grid** (~5 quadrature points over
   the Beta).
3. For each (combo, effort) cell, runs N readers with **common random
   numbers** across cells and records each reader's **typed internal
   estimate** (the pre-response value plus its response type), not the
   chosen option.

`execute_programs.py` writes per-cell estimate samples to the outputs file
(replacing per-policy option distributions).

**Predicted distribution** for an item:

```
P(option) = Σ_e w_quad(e | α, β) Σ_combo p(combo | priors, s, e)
            · softmax_response(estimates[combo, e] | τ, lapse)(option)
```

All parameter dependence (α, β, s_c, τ, lapse) is analytic given the
recorded estimates, so fitting never re-executes programs. The response
module lives in `dsl.py` and is called at execute time (zero-fit defaults)
and at fit time (candidate parameters).

## Fitting (`fit_weights.py`)

Global parameters, fit on train items only by minimizing mean JSD, exactly
mirroring the current leakage discipline:

- effort distribution: α, β
- response temperature: τ (bounded)
- lapse (sigmoid-capped by `config.LAPSE_MAX`)
- per-taxonomy-category prior strengths `s_c` (log-parameterized;
  veridical side has no multiplier — identifiability as today)

Zero-fit mode: `s_c = 1`, config-default α, β, τ, lapse. No per-item free
parameters in either mode.

## Validation (`executor.py`)

Translated no-useless-code contract:

- Source defines exactly `program(ctx)`; defining `POLICIES` or reading
  `ctx.policy` is a lint error.
- Every hypothesis in every `sample_interpretation` dict must be
  **reachable** and must **shift the answer distribution** vs. the
  all-deliberate combo (dead-hypothesis check, replacing the
  useless-policy check; exact under common random numbers).
- Every non-veridical hypothesis must obtain its prior via
  `ctx.prior(code)` with a valid taxonomy code.
- Unused-variable and never-executed-line lints unchanged (coverage now
  measured across the interpretation lattice).
- All-deliberate combo must execute successfully for ≥ 50% of readers
  (unchanged threshold).
- Validation failures return actionable feedback for the repair loop,
  as today.

## Synthesizer (`synthesize_programs.py`)

Same structure (≤3 calls/item, structured output, repair on validation
feedback, residual-directed refinement on worst train items). Rewritten
prompt and few-shot exemplars teach the three-layer generative style:
misconceptions as plausible-but-shallow parses with taxonomy-linked priors;
no weights; no policies. Refinement feedback is rephrased as "your
interpretation space / priors miss this residual." Leakage rules unchanged:
the synthesizer never sees empirical distributions or item-specific
misconception inferences.

## Unchanged

`perceive_chart.py` and ChartSpec; the decoding operator library (now the
noisy primitives inside `estimate`); `common.py` split logic and leakage
rules; `evaluate.py` metrics and baselines; `run_pipeline.py` staging;
`baseline_llm_direct.py`.

## Files touched

| file | change |
|---|---|
| `dsl.py` | add `sample_interpretation`, `prior`, `estimate`, `respond_*`, response module; remove policy plumbing and hard `choose_*` (or keep `choose_*` as deprecated aliases during migration) |
| `executor.py` | lattice discovery, effort grid, estimate recording, translated validation |
| `execute_programs.py` | per-cell estimate output format |
| `fit_weights.py` | new parameter vector, quadrature mixing, same optimizer/splits |
| `synthesize_programs.py` | new prompt, contract description, exemplars |
| `config.py` | defaults: α, β, τ, lapse, effort grid, k(e) schedule |
| `README.md` | rewrite contract and pipeline description |

## Success criteria

- Full pipeline runs end-to-end on the smoke test (`--limit 3`) and full set.
- Programs validate under the new contract; refinement loop functions.
- Zero-fit and fitted JSD/TVD on **test** items at least match the current
  policy-mixture pipeline (evaluate.py comparison), with the fitted mode
  using strictly fewer per-item degrees of freedom (zero — all parameters
  global).
- Qualitative: per-item predicted distributions show graded near-miss mass
  (not point masses per branch), and misconception mass responds to the
  effort distribution as the RR account predicts.
