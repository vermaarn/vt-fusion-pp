# Resource-rational generative reader programs

**Date:** 2026-08-24 (rev. 2 — cognitive operator library, precision-budget
resource model, PyMC fitting)
**Scope:** `program_synthesis/` pipeline
**Status:** Approved design direction, pre-implementation

## Problem

The current pipeline synthesizes programs that are mixtures of deterministic
strategies: each simulated reader is assigned a discrete policy label from a
`POLICIES` dict, the program branches on `ctx.policy`, and the predicted
answer distribution is hand-assembled from LLM-proposed mixture weights over
branches. Stochasticity is mostly cosmetic (constant additive Gaussian
noise). This contradicts the modeling goal (MSA): the program should *be* a
cognitive model whose answer distribution is emergent — behavior as the
optimal use of limited computational resources (Lieder & Griffiths 2020)
expressed in a probabilistic language of thought (Wong et al. 2023,
arXiv:2306.12672).

Additionally (rev. 2), the perceptual model itself is wrong on five counts
identified against the visual working memory / graphical perception
literature (Bays, Schneegans, Ma & Brady 2024, *Nat. Hum. Behav.*; Cleveland
& McGill 1984; Heer & Bostock 2010; Wei & Stocker 2015; Huttenlocher et al.
2000):

1. Noise is constant additive Gaussian — should be channel-specific
   (position ≺ length ≺ slope ≺ area) and Weber (magnitude) scaled.
2. No set-size effects — precision per read should fall as a power law of
   the number of things read/held (Bays et al.).
3. No biases — estimates regress toward landmarks and category prototypes
   (gridlines, round numbers) with weight proportional to noise (category
   adjustment / efficient coding).
4. Series/legend confusion is posited as a free hypothesis — swap errors
   should *emerge* from noisy cue matching, rising with series count and
   cue similarity (Bays et al., 'Feature binding').
5. Lapse and skip-options are hacks — observers have graded access to their
   own uncertainty; opt-out should be a metacognitive decision (respond
   "cannot tell" when internal precision is below criterion), and much of
   the lapse should emerge from the tail of variable precision.

## Goal

Every simulated reader runs the **same** generative program. Misconception
mass, near-miss mass, swap errors, opt-outs, and graded uncertainty fall out
of four mechanisms:

1. **Interpretation uncertainty (PLoT layer)** — a posterior over what the
   chart encodes and what the question asks; misconceptions are shallow,
   first-available parses tied to taxonomy codes.
2. **A precision budget (resource-rational layer)** — a sampled effort level
   sets total encoding precision, divided across every perceptual read and
   working-memory hold the strategy performs. Deep strategies cost more
   reads, so each read is noisier: shallow strategies are *genuinely
   rational* at low effort.
3. **A cognitive operator library** — probabilistic kernels with
   literature-derived bias laws, noise laws, and costs (below).
4. **Probabilistic, metacognitive response** — softmax matching of the
   internal estimate to options given its precision; opt-out below a
   precision criterion.

`POLICIES`, `ctx.policy`, per-item weights, and the flat `noisy_y`/`noisy_x`
noise model are removed.

## The cognitive model

### Reader-level latents (sampled by the harness, not the program)

- **Effort** `e ~ Beta(α, β)` → total precision budget `J(e) = J_max · e`.
- **Precision variability** — a per-reader lognormal multiplier on `J`
  (variable-precision model, Bays et al. Fig. 3d). Its low tail produces
  near-uniform responding, absorbing most of what the old design called
  "lapse".

### Layer 1: interpretation (PLoT)

`ctx.sample_interpretation({name: spec, ...})` draws one hypothesis about an
aspect of the chart encoding or the question parse:

- The deliberate/veridical hypothesis carries a plain salience prior.
- Each misconception hypothesis carries `ctx.prior(taxonomy_code)` — base
  salience × the globally fitted per-category strength `s_c`. Every
  non-veridical hypothesis MUST cite a taxonomy code.

**Resource-rational coupling:** verifying the first-available parse is a
read that costs budget. A reader verifies with probability increasing in
remaining budget (implemented as `inspect(e)`; on verification they adopt
the deliberate interpretation and pay one read's cost). Hence
`p(misconception | e) ∝ prior · s_c · (1 − inspect(e))`. Misconception rates
are produced by rational satisficing, not assigned as weights.

Hypotheses that the operator library derives mechanically (legend swaps,
adjacent-tick slips, gridline snapping, opt-outs) must NOT be declared as
interpretations — validation rejects them. `sample_interpretation` is
reserved for genuinely conceptual ambiguity (what the encoding means, what
the question asks).

### Layer 2: the cognitive operator library

Each operator is a probabilistic kernel with a **noise law**, a **bias
law**, and a **cost** (in budget units). The library replaces both the flat
noise model and the ad-hoc misconception helpers. Channel Weber fractions
`w_channel` get informative priors from Heer & Bostock (2010) crowdsourced
graphical-perception replications.

**Perceptual reads** (noise σ = w_channel · magnitude · √(n_reads^γ / J);
bias = shrinkage toward nearest landmark with weight ∝ σ², per category
adjustment):

| op | channel / law | cost |
|---|---|---|
| `perceive_position(s, x)` | position on common scale — lowest `w` | 1 |
| `perceive_length(s, x)` | length without common baseline — higher `w` | 1 |
| `perceive_slope(s, x0, x1)` | angle — higher still; aspect-ratio bias | 1 |
| `perceive_area(region)` | Stevens exponent ≈ 0.8 → underestimates large areas | 1 |
| `perceive_crossing(s, thr)` | position of a feature (crossing point) | 2 |
| `find_extremum(s, "max"/"min")` | pop-out visual search — cheap, reliable | 1 |
| `gist_trend(s)` / `gist_mean(s)` / `gist_span(s)` | ensemble statistics (Ariely 2001; Whitney & Yamanashi Leib 2018) — fast, cheap, accurate for the aggregate, blind to individual points | 0.5 |
| `count_where(s, pred)` | exact ≤ 4 (subitizing); ANS Weber noise beyond | 1 per ~4 |

**Binding and working memory** (this is where Bays et al. does the most
work):

| op | behavior |
|---|---|
| `bind_legend(name)` | resolves a name to a series via noisy cue matching in a conjunctive representation: swap probability rises with the number of series and with cue similarity (color/position proximity, computed from the ChartSpec). Legend/series confusion is thereby **derived**, not declared. |
| `hold(value)` | stores an intermediate result in VWM; every concurrently held item lowers the precision of all held items (set-size power law), and precision decays per subsequent operation. Multi-step strategies (read A, hold, read B, compare) accrue hold noise. |

**Transformations** (noisy mental computation):

| op | behavior |
|---|---|
| `compare(a, b)` | signal-detection comparison: P(correct order) from d′ = |a−b| / combined σ |
| `add / subtract / ratio` | noise grows with operand magnitude (Weber); ratio worst |
| `interpolate(s, x)` / `extrapolate` | anchored on last-read value (anchoring-and-adjustment, Lieder et al. 2018) |
| `onset_of_rise(s)` etc. | retained as *cheap feature detectors* — the shallow but rational reads that low-budget readers prefer |

**Estimates carry their precision.** Every operator returns
`Estimate(value, precision)`; transformations propagate precision. This is
the paper's core point — the representation is a likelihood, not a point.

### Layer 3: response and metacognition

`ctx.respond_x / respond_value / respond_category / respond_bool` take an
`Estimate` and produce a softmax over options with temperature scaled by the
estimate's own σ (an uncertain reader spreads more; a precise one commits).
Softmax discrimination is d/(τ·σ) — dimensionless, so the global τ is
comparable across items; the median option gap enters only the opt-out
criterion below (σ relative to option spacing decides whether the options
are discriminable at all).
**Opt-out:** if the estimate's precision is below a global criterion θ_skip
and a skip-like option exists, respond with it — replacing the `_SKIPLIKE`
string hack with a metacognitive mechanism (Bays et al., 'Access to memory
uncertainty'). A small residual lapse remains, capped as today.

### Program contract (what the LLM synthesizes)

```python
def program(ctx):
    # conceptual ambiguity only — mechanical errors are derived by the ops
    q = ctx.sample_interpretation({
        "crossing":      0.75,
        "onset_of_rise": ctx.prior("threshold_judgment"),
    })
    s = ctx.bind_legend("Mandel")          # swap errors emerge here
    if q == "crossing":
        x = ctx.perceive_crossing(s, 6.9)  # cost 2, position-channel noise
    else:
        x = ctx.onset_of_rise(s)           # cost 1: the cheap shallow read
    return ctx.respond_x(x)                # precision-scaled softmax + opt-out
```

Branching on sampled interpretations is expected; branching on anything
else reader-specific is impossible (there is nothing else to branch on).

### Saved and displayed programs are self-contained

Every saved program record (`programs.jsonl`) and every program view
(dashboard, refinement feedback, paper figures) includes the **full source
of the library functions the program uses**, resolved transitively: each
`ctx` operator the program calls, plus the kernels those operators call
(noise laws, bias laws, budget accounting, `Estimate`, response/opt-out
machinery). The record is therefore a complete, runnable probabilistic
program — the actual language-of-thought artifact — not calls into an
opaque library. Implementation: the operator library carries a dependency
map; a `resolve_library_source(program_source)` helper in `dsl.py` walks
the calls in the program AST and emits the ordered source block, stored
under a `library_source` field alongside `program_source` (deduplicated:
identical library versions across items stored once via a content hash,
with per-item fields referencing it).

## Execution: decomposable Monte Carlo (unchanged in spirit)

Interpretation draws are discrete and enumerable. The executor:

1. Discovers the interpretation lattice by driving every
   `sample_interpretation` through each combination.
2. Crosses combos with a small effort grid (~5 quadrature points) ×
   precision-multiplier quadrature.
3. Runs N readers per cell with common random numbers, recording each
   reader's typed internal `Estimate` (value **and** precision) plus which
   derived events fired (swap, opt-out), not the chosen option.

Predicted distribution = analytic mixture over cells: quadrature over
effort/precision × interpretation probabilities (functions of priors, s_c,
inspect) × precision-scaled softmax response. All global-parameter
dependence stays analytic given recorded estimates; fitting never
re-executes programs.

## Fitting: PyMC, multinomial likelihood, literature priors

Replaces the scipy L-BFGS JSD minimization. Parameters split into two
tiers, because recorded noise draws (and control flow that branches on
noisy values) depend on the perception kernels — those cannot be
differentiated through without re-execution:

**Execution tier (fixed at literature values, never fitted):** channel
Weber fractions `w_position, w_length, w_slope, w_area` (Heer & Bostock
2010), swap-error base rate and similarity boost (VWM swap literature),
landmark-shrinkage law, hold decay, set-size exponent γ, budget scale
`J_max`, precision-variability spread. These live in `config.py` with
citations; a sensitivity sweep (re-execute at ±50% on each) replaces
fitting them.

**Fitted tier (analytic given recorded estimates):** the recorded per-cell
estimates make `P(option | θ)` a deterministic, differentiable transform of
θ, wrapped in a PyMC model with a **Multinomial likelihood over the
observed human answer counts** on train items (weights items by sample
size, unlike JSD). NUTS gives posteriors over:

- effort distribution α, β (quadrature weights over the effort grid)
- response scale τ, smooth opt-out criterion θ_skip
- residual lapse (capped)
- per-taxonomy-category prior strengths `s_c` (log-normal, centered at 1)

Zero-fit mode = **literature-prior mode**: all parameters at their prior
means, `s_c = 1`. No per-item free parameters in either mode. Train/test
split and leakage rules unchanged. Posterior predictive distributions (not
just point predictions) become available to `evaluate.py`.

`pymc` joins `requirements.txt`; the execution layer has no PyMC dependency
(it is a Church/WebPPL-style forward-sampling interpreter — the right tool
for arbitrary-control-flow generative programs, which PyMC is not).

## Validation (`executor.py`)

- Source defines exactly `program(ctx)`; `POLICIES` / `ctx.policy` are lint
  errors.
- Every hypothesis in every `sample_interpretation` must be reachable and
  must shift the answer distribution vs. the all-deliberate combo
  (dead-hypothesis check, exact under common random numbers).
- Every non-veridical hypothesis must obtain its prior via
  `ctx.prior(code)` with a valid taxonomy code.
- **Redundant-hypothesis check:** interpretations that duplicate
  operator-derived error modes (declaring a "wrong series" or
  "adjacent tick" hypothesis) are rejected with feedback naming the
  operator that already produces the behavior.
- Unused-variable / never-executed-line lints unchanged (coverage measured
  across the lattice).
- All-deliberate combo must execute for ≥ 50% of readers.

## Synthesizer (`synthesize_programs.py`)

Same structure (≤3 calls/item, structured output, repair loop,
residual-directed refinement on worst train items). Rewritten prompt +
exemplars teach: three-layer generative style; `sample_interpretation` only
for conceptual ambiguity; lean on the operator library for mechanical error
modes; choose cheap ops where a shallow reader plausibly would. Leakage
rules unchanged.

## Unchanged

`perceive_chart.py` / ChartSpec (extended with series visual-cue features —
color, proximity — needed by `bind_legend` similarity), `common.py` splits,
`evaluate.py` metrics and baselines, `run_pipeline.py` staging,
`baseline_llm_direct.py`.

## Files touched

| file | change |
|---|---|
| `dsl.py` | `Estimate(value, precision)` type; operator library with noise/bias/cost laws; budget accounting; `sample_interpretation`, `prior`, `respond_*` with metacognitive opt-out; `resolve_library_source` (AST walk → transitive operator/kernel source); remove policy plumbing, `noisy_y/x`, `choose_*` hard snaps, `_SKIPLIKE` hack |
| `executor.py` | lattice discovery, effort × precision quadrature, `Estimate` + event recording, translated validation incl. redundant-hypothesis check |
| `execute_programs.py` | per-cell estimate/event output format |
| `fit_weights.py` | PyMC model, multinomial likelihood, literature priors, posterior output |
| `perceive_chart.py` | add per-series visual cue features to ChartSpec |
| `synthesize_programs.py` | new prompt, contract, exemplars; store `library_source` (content-hash-deduplicated) alongside each program |
| `dashboard.py` | program view renders `program_source` + resolved `library_source` |
| `config.py` | literature prior means: Weber fractions, swap rates, γ, J_max, quadrature sizes, cost table |
| `requirements.txt` | + pymc |
| `README.md` | rewrite |

## Success criteria

- Full pipeline runs end-to-end on `--limit 3` and the full set.
- Programs validate under the new contract; refinement loop functions.
- Zero-fit (literature-prior) and fitted JSD/TVD on **test** items at least
  match the current policy-mixture pipeline, with zero per-item degrees of
  freedom.
- Qualitative signatures from the literature reproduce without being coded
  per-item: near-miss gradients around the correct option; swap-error mass
  on wrong-series answers growing with series count/similarity; opt-out
  mass on low-precision items; more misconception mass on items whose
  deliberate strategy is expensive (many reads/holds).
- Sensitivity sweep: test JSD degrades smoothly (no cliff) when each
  execution-tier perception parameter is perturbed ±50% from its
  literature value — evidence the fit is not riding a knife-edge kernel
  setting.
