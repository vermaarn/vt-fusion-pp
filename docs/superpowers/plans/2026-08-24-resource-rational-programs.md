# Resource-Rational Generative Reader Programs Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the policy-mixture chart-reading programs with resource-rational generative programs: one program per item, run identically by every simulated reader, whose answer distribution emerges from interpretation uncertainty, a precision budget, literature-grounded perceptual kernels, and probabilistic response.

**Architecture:** A forward-sampling interpreter (Church/WebPPL style) executes programs over an enumerated interpretation lattice × effort grid, recording each reader's typed internal `Estimate` (value + precision). Prediction = analytic mixture over cells; a PyMC model fits the global mixing parameters (effort Beta, category prior strengths, response scale, opt-out criterion, lapse) against multinomial human counts. Perception-kernel parameters are fixed at literature values (execution tier).

**Tech Stack:** Python 3.13, numpy, scipy, pymc (new), pytensor (comes with pymc), pytest (new dev dep), streamlit/altair (dashboard, existing), Anthropic API via existing `claude_utils`.

**Spec:** `docs/superpowers/specs/2026-08-24-resource-rational-programs-design.md`

## Global Constraints

- All work happens in `program_synthesis/`; the upstream `misconception_modeling/` outputs are read-only inputs.
- Leakage rules (spec): the synthesizer never sees empirical distributions or item-specific misconception inferences; fitting uses train items only; `common.train_test_split` untouched.
- Taxonomy codes come from `misconception_modeling/outputs/taxonomy.json` via `common.taxonomy_categories()`; `no_systematic` is excluded.
- `predictions.json` schema stays: `{item_id: {"split", "zero_fit": {"dist","jsd","tvd"}, "fitted": {...}}}` so `evaluate.py` and the refinement loop keep working unmodified.
- Execution-tier constants (Weber fractions, swap rates, γ, J_max, …) live in `config.py` with literature citations and are never fitted.
- Every non-veridical interpretation hypothesis must carry a valid taxonomy code via `ctx.prior(code)`.
- Programs define exactly `program(ctx)`; `POLICIES` and `ctx.policy` are validation errors.
- Tests live in `program_synthesis/tests/`; run with `python -m pytest program_synthesis/tests -v` from the repo root (a `conftest.py` puts `program_synthesis/` on `sys.path`).
- Commit after every task with a conventional-commit message.

## File Structure

| file | responsibility |
|---|---|
| `program_synthesis/kernels.py` (new) | `Estimate`, `Prior`, `Budget`, noise law (`read_sigma`), bias law (`shrink_to_landmark`), interpretation mixing (`interp_probs`), effort-grid weights |
| `program_synthesis/response.py` (new) | option metadata (`build_options_meta`), per-reader response distribution (`option_probs`), item-level prediction (`predict_item`) — pure numpy, shared by executor (zero-fit) and fit stage |
| `program_synthesis/dsl.py` (rewrite) | parse helpers + `Series`/`ChartSpec` (kept), `Ctx` with the cognitive operator library, `resolve_library_source` |
| `program_synthesis/executor.py` (rewrite) | lattice enumeration, cost metering, cell execution + recording, validation |
| `program_synthesis/execute_programs.py` (modify) | write `cell_records.jsonl` (estimates) + zero-fit combo summaries |
| `program_synthesis/fit_weights.py` (rewrite) | PyMC model, multinomial likelihood, posterior predictions |
| `program_synthesis/synthesize_programs.py` (modify) | new contract prompt/exemplar, `library_hash` + dedup store |
| `program_synthesis/perceive_chart.py` (modify) | per-series `color` cue field |
| `program_synthesis/config.py` (modify) | execution-tier constants, new output paths, zero-fit response defaults |
| `program_synthesis/common.py` (modify) | `load_empirical_counts()` |
| `program_synthesis/dashboard.py` (modify) | interpretation-site table, library source expander, cell summaries |
| `program_synthesis/tests/` (new) | `conftest.py`, `helpers.py`, one test file per module |

---

### Task 1: Kernels — Estimate, Budget, noise/bias laws, interpretation mixing

**Files:**
- Create: `program_synthesis/kernels.py`
- Create: `program_synthesis/tests/conftest.py`
- Create: `program_synthesis/tests/test_kernels.py`
- Modify: `program_synthesis/config.py` (append constants)
- Modify: `program_synthesis/requirements.txt`

**Interfaces:**
- Consumes: `config` constants only.
- Produces (used by every later task):
  - `Estimate(value, sigma, kind, probs=None)` — mutable dataclass; `kind` in `{"value","x","category","bool","count","error"}`; `probs` is `{label: prob}` for categorical kinds; `sample(rng)` draws a concrete value; `to_record()` → JSON-able dict.
  - `Prior(code, base=None)` — marker for taxonomy-linked hypotheses.
  - `Budget(effort, mult, total_cost)` — `j_eff` attribute; `debit(cost)`; `register_hold(est)`; holds decay on each debit.
  - `read_sigma(channel, magnitude, span, j_eff)` → float.
  - `shrink_to_landmark(v, sigma, landmarks)` → float.
  - `interp_probs(site_spec, effort, cat_strength)` → `{name: prob}` where `site_spec = {name: float | {"code": str, "base": float|None}}`.
  - `effort_weights(alpha, beta, grid)` → normalized numpy array (midpoint-rule Beta pdf).

- [ ] **Step 1: Append execution-tier constants to `config.py`**

Append to `program_synthesis/config.py` (after the refinement block):

```python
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
```

Also update `program_synthesis/requirements.txt` to:

```
anthropic
pydantic
pandas
numpy
scipy
pymc
pytest
```

- [ ] **Step 2: Create test scaffolding**

`program_synthesis/tests/conftest.py`:

```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
```

- [ ] **Step 3: Write the failing tests**

`program_synthesis/tests/test_kernels.py`:

```python
import math
import random

import numpy as np
import pytest

import config
from kernels import (Estimate, Prior, Budget, read_sigma, shrink_to_landmark,
                     interp_probs, effort_weights)


def test_estimate_record_roundtrip():
    e = Estimate(3.2, 0.4, "value")
    rec = e.to_record()
    assert rec == {"kind": "value", "value": 3.2, "sigma": 0.4, "probs": None}


def test_estimate_sample_categorical_uses_probs():
    e = Estimate("increasing", 0.0, "category",
                 probs={"increasing": 1.0, "decreasing": 0.0})
    assert e.sample(random.Random(0)) == "increasing"


def test_estimate_sample_numeric_adds_noise():
    e = Estimate(10.0, 2.0, "value")
    rng = random.Random(0)
    draws = [e.sample(rng) for _ in range(500)]
    assert 9.5 < np.mean(draws) < 10.5
    assert 1.5 < np.std(draws) < 2.5


def test_budget_j_eff_setsize_penalty():
    b1 = Budget(effort=0.5, mult=1.0, total_cost=1.0)
    b4 = Budget(effort=0.5, mult=1.0, total_cost=4.0)
    assert b1.j_eff > b4.j_eff
    assert b4.j_eff == pytest.approx(
        config.J_MAX * 0.5 / 4.0 ** config.SETSIZE_GAMMA)


def test_budget_hold_decays_on_debit():
    b = Budget(0.5, 1.0, 3.0)
    held = Estimate(5.0, 1.0, "value")
    b.register_hold(held)
    b.debit(1.0)
    assert held.sigma == pytest.approx(1.0 / math.sqrt(config.HOLD_DECAY))


def test_read_sigma_channel_ordering_and_floor():
    args = dict(magnitude=10.0, span=100.0, j_eff=9.0)
    assert (read_sigma("position", **args) < read_sigma("length", **args)
            < read_sigma("slope", **args) < read_sigma("area", **args))
    # tiny magnitudes are floored at MAGNITUDE_FLOOR * span
    assert read_sigma("position", 0.001, 100.0, 9.0) == pytest.approx(
        config.CHANNEL_WEBER["position"] * 5.0 / 3.0)


def test_shrink_to_landmark_pulls_toward_nearest_tick():
    # high noise -> strong shrinkage toward tick at 10
    v = shrink_to_landmark(9.0, sigma=5.0, landmarks=[0.0, 10.0, 20.0])
    assert 9.0 < v <= 10.0
    # negligible noise -> negligible shrinkage
    assert shrink_to_landmark(9.0, 0.01, [0.0, 10.0, 20.0]) == pytest.approx(
        9.0, abs=0.01)
    assert shrink_to_landmark(9.0, 5.0, []) == 9.0


def test_interp_probs_effort_suppresses_misconception():
    spec = {"crossing": 0.75, "onset": {"code": "threshold_judgment", "base": None}}
    low = interp_probs(spec, effort=0.1, cat_strength={})
    high = interp_probs(spec, effort=0.9, cat_strength={})
    assert low["onset"] > high["onset"]
    assert abs(sum(low.values()) - 1.0) < 1e-9
    # base=None -> remaining mass (0.25) before effort/strength scaling
    expected_low = 0.25 * (1 - 0.1) / (0.75 + 0.25 * (1 - 0.1))
    assert low["onset"] == pytest.approx(expected_low)


def test_interp_probs_category_strength_scales():
    spec = {"crossing": 0.75, "onset": {"code": "threshold_judgment", "base": 0.25}}
    weak = interp_probs(spec, 0.5, {"threshold_judgment": 0.5})
    strong = interp_probs(spec, 0.5, {"threshold_judgment": 2.0})
    assert strong["onset"] > weak["onset"]


def test_effort_weights_beta_shape():
    w = effort_weights(2.0, 2.0, config.EFFORT_GRID)
    assert w.sum() == pytest.approx(1.0)
    assert w[2] > w[0] and w[2] > w[4]     # Beta(2,2) peaks at 0.5
    w_low = effort_weights(1.0, 4.0, config.EFFORT_GRID)
    assert w_low[0] > w_low[4]             # Beta(1,4) favors low effort
```

- [ ] **Step 4: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_kernels.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'kernels'`

- [ ] **Step 5: Implement `kernels.py`**

```python
"""Cognitive kernels: the noise, bias, budget, and mixing laws every DSL
operator is built from.

Execution-tier parameters (Weber fractions, set-size exponent, swap rates,
hold decay, ...) are literature-derived constants in config.py — see the
citations there. The fitted tier (effort Beta, category prior strengths,
response scale, opt-out, lapse) enters only through `interp_probs` /
`effort_weights` and response.py, all analytic given recorded estimates.
"""

import math
from dataclasses import dataclass

import numpy as np

import config


@dataclass
class Estimate:
    """A noisy internal quantity: a likelihood, not a point (Bays et al. 2024).

    kind: "value" (y-space), "x" (x-space), "category", "bool", "count",
    or "error" (reader failed; responds uniformly).
    Numeric kinds use (value, sigma); categorical kinds use probs.
    """
    value: object
    sigma: float
    kind: str
    probs: dict = None

    def sample(self, rng):
        """Draw a concrete realization (for control flow inside programs)."""
        if self.probs is not None:
            r, acc = rng.random(), 0.0
            for label, p in self.probs.items():
                acc += p
                if r <= acc:
                    return label
            return label
        if isinstance(self.value, (int, float)) and self.sigma > 0:
            return self.value + rng.gauss(0.0, self.sigma)
        return self.value

    def to_record(self):
        return {"kind": self.kind, "value": self.value,
                "sigma": float(self.sigma), "probs": self.probs}


class Prior:
    """Marks a hypothesis as a taxonomy-linked misconception prior."""

    def __init__(self, code, base=None):
        self.code = code
        self.base = base

    def to_spec(self):
        return {"code": self.code, "base": self.base}


class Budget:
    """A reader's precision budget, divided over the strategy's reads.

    j_eff = J_MAX * effort * mult / total_cost ** SETSIZE_GAMMA — precision
    per unit-cost read falls as a power law of the strategy's total cost
    (set-size effect, Bays et al. 2024). Holding estimates in working
    memory degrades them on every subsequent operation.
    """

    def __init__(self, effort, mult, total_cost):
        self.effort = effort
        self.j_eff = (config.J_MAX * effort * mult
                      / max(total_cost, 1.0) ** config.SETSIZE_GAMMA)
        self.spent = 0.0
        self._held = []

    def debit(self, cost):
        self.spent += cost
        for est in self._held:
            if isinstance(est.value, (int, float)):
                est.sigma /= math.sqrt(config.HOLD_DECAY)

    def register_hold(self, est):
        self._held.append(est)


def read_sigma(channel, magnitude, span, j_eff):
    """Weber-scaled channel noise: sigma grows with magnitude, shrinks with
    the effective precision allocated to the read."""
    base = config.CHANNEL_WEBER[channel] * max(
        abs(magnitude), config.MAGNITUDE_FLOOR * max(span, 1e-9))
    return base / math.sqrt(max(j_eff, 1e-6))


def shrink_to_landmark(v, sigma, landmarks):
    """Category adjustment (Huttenlocher et al. 2000): noisy estimates are
    Bayesian-combined with the nearest landmark (gridline/tick), with weight
    growing with the estimate's own variance."""
    if not landmarks:
        return v
    lm = min(landmarks, key=lambda t: abs(t - v))
    gaps = sorted(b - a for a, b in zip(sorted(landmarks), sorted(landmarks)[1:])
                  if b > a)
    lam = (gaps[0] / 2.0) if gaps else max(abs(lm) or 1.0, 1.0)
    w = sigma ** 2 / (sigma ** 2 + lam ** 2)
    return (1.0 - w) * v + w * lm


def interp_probs(site_spec, effort, cat_strength):
    """Posterior over one interpretation site's hypotheses.

    site_spec: {name: float | {"code","base"}}. Explicit floats are the
    deliberate parses' saliences; dict entries are misconception priors:
    base (or an equal share of the remaining mass) x category strength x
    (1 - effort) — a low-effort reader accepts the first-available parse,
    a high-effort reader verifies and recovers the deliberate one
    (rational satisficing, Lieder & Griffiths 2020).
    """
    explicit = {n: float(v) for n, v in site_spec.items()
                if isinstance(v, (int, float))}
    marked = {n: v for n, v in site_spec.items() if isinstance(v, dict)}
    remaining = max(1.0 - sum(explicit.values()), 0.0)
    share = remaining / max(len(marked), 1)
    w = dict(explicit)
    for n, v in marked.items():
        base = v["base"] if v.get("base") is not None else share
        w[n] = base * cat_strength.get(v["code"], 1.0) * (1.0 - effort)
    total = sum(w.values()) or 1.0
    return {n: x / total for n, x in w.items()}


def effort_weights(alpha, beta, grid):
    """Midpoint-rule quadrature weights: Beta(alpha, beta) pdf on the grid."""
    e = np.asarray(grid, float)
    logw = (alpha - 1) * np.log(e) + (beta - 1) * np.log1p(-e)
    w = np.exp(logw - logw.max())
    return w / w.sum()
```

- [ ] **Step 6: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_kernels.py -v`
Expected: all PASS

- [ ] **Step 7: Commit**

```bash
git add program_synthesis/kernels.py program_synthesis/tests program_synthesis/config.py program_synthesis/requirements.txt
git commit -m "feat(ps): cognitive kernels — Estimate, Budget, noise/bias laws, interpretation mixing"
```

---

### Task 2: Response module — option metadata, per-reader response, item prediction

**Files:**
- Create: `program_synthesis/response.py`
- Create: `program_synthesis/tests/test_response.py`

**Interfaces:**
- Consumes: `kernels.effort_weights`, `kernels.interp_probs`; `dsl.parse_scalar`, `dsl.year_frac`, `dsl.year_distance`, `dsl.is_datelike` (these survive Task 3's rewrite unchanged — they exist today at `dsl.py:47-112`).
- Produces:
  - `build_options_meta(options, x_categories)` → dict with keys `labels` (list[str]), `values` (list[float|None] via parse_scalar), `x_values` (list[float|None]: category index if the label matches an x category, else year_frac, else parse_scalar), `datelike` (list[bool]), `skip_idx` (int|None), `scale_value`, `scale_x` (median gap of the sorted non-None values, min 1e-9).
  - `option_probs(record, meta, tau, skip_log_sigma, skip_kappa)` → numpy array over options for ONE reader record (`Estimate.to_record()` dict).
  - `predict_item(rec, params)` → `{option: prob}` for one item's cell record (format defined in Task 5), `params = {"alpha","beta","cat_strength","tau","skip_log_sigma","skip_kappa","lapse"}`.
  - `default_params()` → the zero-fit params from config.
  - `SKIPLIKE_MARKERS` — tuple of lowercase substrings identifying skip-style options (moved here from the old dsl `_SKIPLIKE`).

- [ ] **Step 1: Write the failing tests**

`program_synthesis/tests/test_response.py`:

```python
import numpy as np
import pytest

import config
from response import (build_options_meta, option_probs, predict_item,
                      default_params)


OPTS = ["10", "20", "30", "Skip / Don't know"]


def meta():
    return build_options_meta(OPTS, x_categories=[])


def test_options_meta_parses_and_finds_skip():
    m = meta()
    assert m["values"][:3] == [10.0, 20.0, 30.0]
    assert m["values"][3] is None
    assert m["skip_idx"] == 3
    assert m["scale_value"] == pytest.approx(10.0)


def test_option_probs_precise_estimate_concentrates():
    p = option_probs({"kind": "value", "value": 20.0, "sigma": 0.5,
                      "probs": None}, meta(),
                     tau=1.0, skip_log_sigma=0.0, skip_kappa=1.0)
    assert p[1] > 0.95


def test_option_probs_fuzzy_estimate_spreads_and_opts_out():
    precise = option_probs({"kind": "value", "value": 20.0, "sigma": 0.5,
                            "probs": None}, meta(), 1.0, 0.0, 1.0)
    fuzzy = option_probs({"kind": "value", "value": 20.0, "sigma": 15.0,
                          "probs": None}, meta(), 1.0, 0.0, 1.0)
    assert fuzzy[1] < precise[1]
    assert fuzzy[3] > precise[3]          # metacognitive opt-out mass
    assert fuzzy[0] > precise[0]          # near-miss spread


def test_option_probs_categorical_fuzzy_match():
    m = build_options_meta(["Increasing", "Decreasing", "Constant"], [])
    p = option_probs({"kind": "category", "value": "increasing", "sigma": 0.0,
                      "probs": {"increasing": 0.8, "decreasing": 0.2}},
                     m, 1.0, 0.0, 1.0)
    assert p[0] == pytest.approx(0.8)
    assert p[1] == pytest.approx(0.2)


def test_option_probs_error_record_is_uniform():
    p = option_probs({"kind": "error", "value": None, "sigma": 0.0,
                      "probs": None}, meta(), 1.0, 0.0, 1.0)
    assert np.allclose(p, 0.25)


def make_item_record():
    """Two sites x one hypothesis each = deliberate-only combo, plus one
    misconception combo; single effort cell for simplicity of assertions."""
    return {
        "options": OPTS,
        "x_categories": [],
        "sites": [{"names": ["crossing", "onset"],
                   "spec": {"crossing": 0.75,
                            "onset": {"code": "threshold_judgment",
                                      "base": None}}}],
        "combos": [
            {"choices": ["crossing"], "cost": 2.0, "cells": {
                str(e): {"estimates": [{"kind": "value", "value": 20.0,
                                        "sigma": 1.0, "probs": None}] * 4,
                         "error_rate": 0.0}
                for e in config.EFFORT_GRID}},
            {"choices": ["onset"], "cost": 1.0, "cells": {
                str(e): {"estimates": [{"kind": "value", "value": 10.0,
                                        "sigma": 1.0, "probs": None}] * 4,
                         "error_rate": 0.0}
                for e in config.EFFORT_GRID}},
        ],
    }


def test_predict_item_mixes_combos_by_interp_probs():
    pred = predict_item(make_item_record(), default_params())
    assert set(pred) == set(OPTS)
    assert abs(sum(pred.values()) - 1.0) < 1e-9
    assert pred["20"] > pred["10"] > 0.05  # deliberate dominates, misconception present


def test_predict_item_low_effort_population_more_misconception():
    low = dict(default_params(), alpha=1.0, beta=6.0)
    high = dict(default_params(), alpha=6.0, beta=1.0)
    rec = make_item_record()
    assert predict_item(rec, low)["10"] > predict_item(rec, high)["10"]
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_response.py -v`
Expected: FAIL with `ModuleNotFoundError: No module named 'response'`

- [ ] **Step 3: Implement `response.py`**

```python
"""Response layer: map recorded internal Estimates to option probabilities.

Pure numpy, no Ctx dependency — shared verbatim by executor (zero-fit
distributions), fit_weights (candidate parameters; mirrored in pytensor),
and validation. The response is metacognitive: softmax over options scaled
by the estimate's own sigma, opt-out onto a skip-style option when
normalized sigma exceeds a criterion (Bays et al. 2024, 'Access to memory
uncertainty'), plus a small capped lapse.
"""

import math

import numpy as np

import config
from dsl import parse_scalar, year_frac, year_distance, is_datelike
from kernels import effort_weights, interp_probs

SKIPLIKE_MARKERS = ("skip", "don't know", "dont know", "cannot", "can't",
                    "not enough", "unanswerable", "none of")

_TRUE = {"true", "yes"}
_FALSE = {"false", "no"}


def _median_gap(vals):
    vs = sorted(v for v in vals if v is not None)
    gaps = [b - a for a, b in zip(vs, vs[1:]) if b > a]
    return float(np.median(gaps)) if gaps else 1.0


def build_options_meta(options, x_categories):
    labels = [str(o) for o in options]
    lower = [l.strip().lower() for l in labels]
    values = [parse_scalar(l) for l in labels]
    cat_lower = [str(c).strip().lower() for c in x_categories]
    x_values, datelike = [], []
    for l, ll in zip(labels, lower):
        if ll in cat_lower:
            x_values.append(float(cat_lower.index(ll)))
        elif is_datelike(l):
            x_values.append(year_frac(l))
        else:
            x_values.append(parse_scalar(l))
        datelike.append(is_datelike(l))
    skip_idx = next((i for i, ll in enumerate(lower)
                     if any(k in ll for k in SKIPLIKE_MARKERS)), None)
    return {"labels": labels, "values": values, "x_values": x_values,
            "datelike": datelike, "skip_idx": skip_idx,
            "scale_value": max(_median_gap(values), 1e-9),
            "scale_x": max(_median_gap(x_values), 1e-9)}


def _match_label(label, labels):
    """Fuzzy label -> option index (exact, then substring)."""
    key = str(label).strip().lower()
    lower = [l.strip().lower() for l in labels]
    if key in lower:
        return lower.index(key)
    for i, ll in enumerate(lower):
        if key in ll or ll in key:
            return i
    head = key.split(",")[0].split(".")[0]
    if head in _TRUE or any(head.startswith(w) for w in _TRUE):
        for i, ll in enumerate(lower):
            h = ll.split(",")[0].split(".")[0]
            if h in _TRUE or any(h.startswith(w) for w in _TRUE):
                return i
    if head in _FALSE or any(head.startswith(w) for w in _FALSE):
        for i, ll in enumerate(lower):
            h = ll.split(",")[0].split(".")[0]
            if h in _FALSE or any(h.startswith(w) for w in _FALSE):
                return i
    return None


def option_probs(record, meta, tau, skip_log_sigma, skip_kappa):
    """One reader record -> probability vector over the item's options."""
    k = len(meta["labels"])
    uniform = np.full(k, 1.0 / k)
    kind = record["kind"]
    if kind == "error":
        return uniform

    if record.get("probs") is not None:               # categorical / bool
        p = np.zeros(k)
        unmatched = 0.0
        for label, mass in record["probs"].items():
            idx = _match_label(label, meta["labels"])
            if idx is None:
                unmatched += mass
            else:
                p[idx] += mass
        p += unmatched * uniform
        tot = p.sum()
        return p / tot if tot > 0 else uniform

    vals = meta["x_values"] if kind == "x" else meta["values"]
    scale = meta["scale_x"] if kind == "x" else meta["scale_value"]
    v, sigma = float(record["value"]), max(float(record["sigma"]), 1e-9)
    d = np.array([
        (year_distance(ov, year_frac(v)) if kind == "x" and meta["datelike"][i]
         and ov is not None else
         abs(v - ov) if ov is not None else np.inf)
        for i, ov in enumerate(vals)])
    s = max(tau * sigma / scale, 1e-9)
    logits = -0.5 * (d / scale / s) ** 2
    finite = np.isfinite(logits)
    if not finite.any():
        return uniform
    p = np.where(finite, np.exp(logits - logits[finite].max()), 0.0)
    p = p / p.sum()

    if meta["skip_idx"] is not None:
        z = (math.log(sigma / scale) - skip_log_sigma) / skip_kappa
        p_skip = 1.0 / (1.0 + math.exp(-z))
        p = (1.0 - p_skip) * p
        p[meta["skip_idx"]] += p_skip
    return p


def default_params():
    return {"alpha": config.DEFAULT_EFFORT_ALPHA,
            "beta": config.DEFAULT_EFFORT_BETA,
            "cat_strength": {},
            "tau": config.RESP_TAU,
            "skip_log_sigma": config.SKIP_LOG_SIGMA,
            "skip_kappa": config.SKIP_KAPPA,
            "lapse": config.ZERO_FIT_LAPSE}


def combo_prob(sites, choices, effort, cat_strength):
    """P(this interpretation combo | effort) = product over sites."""
    p = 1.0
    for site, choice in zip(sites, choices):
        p *= interp_probs(site["spec"], effort, cat_strength)[choice]
    return p


def predict_item(rec, params):
    """Analytic mixture over (combo x effort) cells of recorded estimates."""
    meta = build_options_meta(rec["options"], rec.get("x_categories", []))
    k = len(meta["labels"])
    w_e = effort_weights(params["alpha"], params["beta"], config.EFFORT_GRID)
    total = np.zeros(k)
    for qi, e in enumerate(config.EFFORT_GRID):
        cell_key = str(e)
        combo_ps = [combo_prob(rec["sites"], c["choices"], e,
                               params["cat_strength"]) for c in rec["combos"]]
        z = sum(combo_ps) or 1.0
        for c, cp in zip(rec["combos"], combo_ps):
            cell = c["cells"].get(cell_key)
            if cell is None or not cell["estimates"]:
                continue
            mean_p = np.mean([option_probs(est, meta, params["tau"],
                                           params["skip_log_sigma"],
                                           params["skip_kappa"])
                              for est in cell["estimates"]], axis=0)
            total += w_e[qi] * (cp / z) * mean_p
    total = (1.0 - params["lapse"]) * total + params["lapse"] / k
    total = total / total.sum()
    return {l: float(p) for l, p in zip(meta["labels"], total)}
```

Note: `response.py` imports `parse_scalar`/`year_frac`/`year_distance`/`is_datelike` from `dsl`. Those functions exist unchanged in the current `dsl.py` (lines 47–112), so this task runs green against today's dsl and stays green after Task 3's rewrite (which keeps them).

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_response.py -v`
Expected: all PASS

- [ ] **Step 5: Commit**

```bash
git add program_synthesis/response.py program_synthesis/tests/test_response.py
git commit -m "feat(ps): response layer — precision-scaled softmax, metacognitive opt-out, item prediction"
```

---

### Task 3: DSL rewrite — Ctx with the cognitive operator library

**Files:**
- Modify: `program_synthesis/dsl.py` (keep lines 1–207 essentially: module docstring replaced, parse helpers `parse_scalar`/`is_datelike`/`year_frac`/`year_distance`, `Series`, `ChartSpec`, `ProgramError` all kept; the entire `Ctx` class from line 209 down is replaced)
- Create: `program_synthesis/tests/helpers.py`
- Create: `program_synthesis/tests/test_dsl.py`

**Interfaces:**
- Consumes: `kernels` (Task 1).
- Produces — `Ctx(chart, options, rng, forced=(), effort=0.5, mult=1.0, total_cost=3.0, meter=False, noise=True)` with:
  - lattice plumbing: `ctx.interp_calls` (list of `{"names", "spec"}` in call order), `ctx.sample_interpretation(hyps)`, `ctx.prior(code, base=None)` → `kernels.Prior`, `ctx.needs_choice` (int index when an unforced site was hit in meter mode), `ctx.budget` (`kernels.Budget`), `ctx.recorded` (the `Estimate` passed to a `respond_*`), `ctx.responded` (bool).
  - scene access (exact, cost 0): `series(name)` (exact/legend lookup only — NO fuzzy fallback; fuzzy binding is `bind_legend`), `series_names()`, `categories()`, `x_of(label)`, `x_label(xnum)`.
  - perceptual ops (all return `Estimate`, debit costs, apply channel noise + landmark shrinkage; `noise=False` → sigma computed but no random offset, used for metering): `perceive_value(s, x)`, `perceive_length(s, x)`, `perceive_slope(s, x0, x1)`, `perceive_area(s)`, `perceive_crossing(s, thr, direction="above", which="first")`, `find_extremum(s, mode="max")`, `gist_trend(s)`, `gist_mean(s)`, `gist_span(s)`, `count_where(s, pred)`, `perceive_cell(row, col)`, `onset_of_rise(s, threshold=None)`, `axis_fraction(s, x)`, `stacked_top(s, below=None)` (returns a `Series`, cost `read`).
  - binding/memory: `bind_legend(name)` → `Series` (swap error per kernels/config), `hold(est)` → same `Estimate`, registered for decay.
  - transforms: `compare(a, b)` → bool-kind `Estimate` with `probs={"greater": p, "less": 1-p}`; `add(a, b)`, `subtract(a, b)`, `ratio(a, b)` → value-kind `Estimate`s with propagated sigma.
  - response: `respond_value(est)`, `respond_x(est)`, `respond_category(est_or_label)`, `respond_bool(est_or_bool)` — each stores the estimate on `ctx.recorded`, sets `ctx.responded`, and returns it.
  - `resolve_library_source(program_source)` is Task 4 (do NOT implement here).
  - `SeriesSpec.color` passthrough: `Series.__init__` reads `d.get("color") or ""` into `self.color`.

- [ ] **Step 1: Write shared test helpers**

`program_synthesis/tests/helpers.py`:

```python
"""Synthetic charts/items used across executor/dsl/fit tests."""


def line_chart_spec():
    """Two-series line chart. Mandel is flat, jumps steeply at x=4 (the
    onset_of_rise), and crosses 6.9 near x=7.1 — so the onset misconception
    lands on option "4" while the deliberate crossing lands on "7".
    Ticks every 2."""
    return {
        "chart_type": "line",
        "x_axis": {"kind": "linear", "min": "0", "max": "10",
                   "ticks": ["0", "2", "4", "6", "8", "10"]},
        "y_axis": {"kind": "linear", "min": "0", "max": "10",
                   "ticks": ["0", "2", "4", "6", "8", "10"]},
        "legend": {},
        "series": [
            {"name": "Mandel", "mark": "line", "color": "blue",
             "points": [{"x": "0", "y": "4"}, {"x": "2", "y": "4"},
                        {"x": "4", "y": "4"}, {"x": "5", "y": "6"},
                        {"x": "6", "y": "6.5"}, {"x": "7", "y": "6.8"},
                        {"x": "8", "y": "7.5"}, {"x": "10", "y": "8"}]},
            {"name": "Rowan", "mark": "line", "color": "light blue",
             "points": [{"x": "0", "y": "6"}, {"x": "2", "y": "6.5"},
                        {"x": "4", "y": "8"}, {"x": "6", "y": "8.5"},
                        {"x": "8", "y": "8.8"}, {"x": "10", "y": "9"}]},
        ],
        "annotations": [], "misleaders": [], "table": [],
    }


def crossing_item():
    return {"item_id": "test-item-1",
            "question": "When does Mandel first exceed 6.9?",
            "options": ["4", "7", "9", "Cannot tell"],
            "correct_answer": "7"}


CROSSING_PROGRAM = '''
def program(ctx):
    q = ctx.sample_interpretation({
        "crossing": 0.75,
        "onset_of_rise": ctx.prior("threshold_judgment"),
    })
    s = ctx.bind_legend("Mandel")
    if q == "crossing":
        x = ctx.perceive_crossing(s, 6.9)
    else:
        x = ctx.onset_of_rise(s)
    return ctx.respond_x(x)
'''
```

- [ ] **Step 2: Write the failing tests**

`program_synthesis/tests/test_dsl.py`:

```python
import random

import pytest

import config
from dsl import ChartSpec, Ctx, ProgramError
from kernels import Estimate
from tests.helpers import line_chart_spec, crossing_item


def make_ctx(**kw):
    chart = ChartSpec(line_chart_spec())
    defaults = dict(forced=(), effort=0.5, mult=1.0, total_cost=3.0)
    defaults.update(kw)
    return Ctx(chart, crossing_item()["options"], random.Random(0), **defaults)


def test_series_color_passthrough():
    chart = ChartSpec(line_chart_spec())
    assert chart.series_list[0].color == "blue"


def test_sample_interpretation_forced_and_recorded():
    ctx = make_ctx(forced=("onset_of_rise",))
    choice = ctx.sample_interpretation(
        {"crossing": 0.75, "onset_of_rise": ctx.prior("threshold_judgment")})
    assert choice == "onset_of_rise"
    assert ctx.interp_calls[0]["names"] == ["crossing", "onset_of_rise"]
    assert ctx.interp_calls[0]["spec"]["onset_of_rise"]["code"] == \
        "threshold_judgment"


def test_sample_interpretation_unforced_meter_mode_flags_site():
    ctx = make_ctx(meter=True)
    choice = ctx.sample_interpretation({"a": 0.8, "b": ctx.prior("wrong_target")})
    assert choice == "a"                  # meter mode defaults to first name
    assert ctx.needs_choice == 0


def test_perceive_value_returns_estimate_and_debits():
    ctx = make_ctx()
    est = ctx.perceive_value(ctx.series("Mandel"), 8)
    assert isinstance(est, Estimate)
    assert est.kind == "value"
    assert est.sigma > 0
    assert ctx.budget.spent == config.COSTS["read"]
    assert 6.0 < est.value < 9.0          # around true 7.5, noisy + shrunk


def test_noise_off_is_deterministic_but_sigma_reported():
    ctx = make_ctx(noise=False)
    est = ctx.perceive_value(ctx.series("Mandel"), 8)
    assert est.value == pytest.approx(7.5, abs=0.6)  # shrinkage only
    assert est.sigma > 0


def test_low_effort_noisier_than_high_effort():
    lo = make_ctx(effort=0.1, noise=False)
    hi = make_ctx(effort=0.9, noise=False)
    s_lo = lo.perceive_value(lo.series("Mandel"), 8).sigma
    s_hi = hi.perceive_value(hi.series("Mandel"), 8).sigma
    assert s_lo > s_hi


def test_costlier_strategy_noisier_per_read():
    cheap = make_ctx(total_cost=1.0, noise=False)
    dear = make_ctx(total_cost=6.0, noise=False)
    assert dear.perceive_value(dear.series("Mandel"), 8).sigma > \
        cheap.perceive_value(cheap.series("Mandel"), 8).sigma


def test_perceive_crossing_costs_more_than_onset():
    ctx = make_ctx(noise=False)
    ctx.perceive_crossing(ctx.series("Mandel"), 6.9)
    crossing_cost = ctx.budget.spent
    ctx2 = make_ctx(noise=False)
    ctx2.onset_of_rise(ctx2.series("Mandel"))
    assert crossing_cost > ctx2.budget.spent


def test_perceive_crossing_and_onset_disagree():
    ctx = make_ctx(noise=False)
    x_cross = ctx.perceive_crossing(ctx.series("Mandel"), 6.9).value
    x_onset = ctx.onset_of_rise(ctx.series("Mandel")).value
    assert x_onset < x_cross              # steep climb starts before crossing


def test_bind_legend_swaps_more_with_similar_colors():
    n_trials = 3000
    swaps = 0
    for i in range(n_trials):
        ctx = make_ctx()
        ctx.rng = random.Random(i)
        if ctx.bind_legend("Mandel").name != "Mandel":
            swaps += 1
    rate = swaps / n_trials
    assert 0.0 < rate < config.SWAP_CAP + 0.05
    # "blue" vs "light blue" are cue-similar (substring) -> boosted rate
    assert rate > config.SWAP_BASE * 1.2


def test_bind_legend_single_series_never_swaps():
    spec = line_chart_spec()
    spec["series"] = spec["series"][:1]
    ctx = Ctx(ChartSpec(spec), ["4", "7"], random.Random(0))
    assert ctx.bind_legend("Mandel").name == "Mandel"


def test_hold_decays_with_subsequent_ops():
    ctx = make_ctx(noise=False)
    a = ctx.hold(ctx.perceive_value(ctx.series("Mandel"), 2))
    s0 = a.sigma
    ctx.perceive_value(ctx.series("Rowan"), 8)
    assert a.sigma > s0


def test_compare_confidence_tracks_separation():
    ctx = make_ctx(noise=False)
    near = ctx.compare(Estimate(5.0, 1.0, "value"), Estimate(5.5, 1.0, "value"))
    far = ctx.compare(Estimate(2.0, 1.0, "value"), Estimate(9.0, 1.0, "value"))
    assert near.probs["greater"] < far.probs["less"] or \
        near.probs["less"] < far.probs["less"]
    assert far.probs["less"] > 0.99


def test_subtract_propagates_sigma():
    ctx = make_ctx()
    d = ctx.subtract(Estimate(9.0, 0.3, "value"), Estimate(5.0, 0.4, "value"))
    assert d.value == pytest.approx(4.0)
    assert d.sigma == pytest.approx((0.3 ** 2 + 0.4 ** 2) ** 0.5, rel=0.2)


def test_gist_trend_cheap_and_categorical():
    ctx = make_ctx(noise=False)
    est = ctx.gist_trend(ctx.series("Rowan"))
    assert est.kind == "category"
    assert max(est.probs, key=est.probs.get) == "increasing"
    assert ctx.budget.spent == config.COSTS["gist"]


def test_respond_records_estimate():
    ctx = make_ctx(noise=False)
    est = ctx.perceive_crossing(ctx.series("Mandel"), 6.9)
    out = ctx.respond_x(est)
    assert out is est
    assert ctx.responded and ctx.recorded is est
    assert est.kind == "x"


def test_respond_value_rejects_raw_numbers():
    ctx = make_ctx()
    with pytest.raises(ProgramError, match="Estimate"):
        ctx.respond_value(7.0)


def test_no_policy_attribute():
    ctx = make_ctx()
    assert not hasattr(ctx, "policy")
    assert not hasattr(ctx, "choose_value")
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_dsl.py -v`
Expected: FAIL (Ctx has no `forced` kwarg, no `sample_interpretation`, etc.)

- [ ] **Step 4: Rewrite `dsl.py`'s Ctx**

Replace the module docstring (lines 1–33) with:

```python
"""The chart-reading DSL: a probabilistic language-of-thought operator
library.

A synthesized program is Python source with ONE top-level definition:

    def program(ctx):
        q = ctx.sample_interpretation({
            "crossing": 0.75,                               # deliberate parse
            "onset_of_rise": ctx.prior("threshold_judgment"),  # misconception
        })
        s = ctx.bind_legend("Mandel")       # swap errors emerge here
        if q == "crossing":
            x = ctx.perceive_crossing(s, 6.9)
        else:
            x = ctx.onset_of_rise(s)
        return ctx.respond_x(x)

Every simulated reader runs the SAME program. Misconception mass comes from
sample_interpretation (shallow parses tied to taxonomy codes, suppressed by
effort); near-miss mass from channel/Weber perceptual noise under a
precision budget (kernels.py); swap errors from bind_legend; opt-outs and
graded spreading from the response layer (response.py). There are no
policies and no per-reader branching except on sampled interpretations and
on Estimate.sample() draws.
"""
```

Keep `parse_scalar`, `is_datelike`, `year_frac`, `year_distance`, `_TRUE`/`_FALSE` (drop `_SKIPLIKE` — moved to response.py), `Series` (add `self.color = d.get("color") or ""` in `__init__`), `ChartSpec`, `ProgramError` unchanged. Replace the whole `Ctx` class with:

```python
class Ctx:
    """Operator library bound to (chart, item, one simulated reader).

    forced: interpretation choices by call order (from the lattice
    enumerator). effort/mult/total_cost parameterize the precision budget.
    meter=True runs for lattice discovery / cost metering: unforced
    interpretation sites default to their first hypothesis and set
    needs_choice. noise=False computes sigmas but adds no random offsets.
    """

    def __init__(self, chart, options, rng, forced=(), effort=0.5, mult=1.0,
                 total_cost=3.0, meter=False, noise=True):
        self.chart = chart
        self.options = [str(o) for o in options]
        self.rng = rng
        self.forced = list(forced)
        self.meter = meter
        self.noise = noise
        self.budget = Budget(effort, mult, total_cost)
        self.interp_calls = []
        self.needs_choice = None
        self.recorded = None
        self.responded = False
        self._ylm = [t for t in (parse_scalar(t)
                                 for t in chart.y_axis.get("ticks", []))
                     if t is not None]
        self._xlm = [t for t in (parse_scalar(t)
                                 for t in chart.x_axis.get("ticks", []))
                     if t is not None]

    # -- interpretation (PLoT layer) ---------------------------------------
    def prior(self, code, base=None):
        return Prior(code, base)

    def sample_interpretation(self, hypotheses):
        idx = len(self.interp_calls)
        names = list(hypotheses)
        spec = {n: (h.to_spec() if isinstance(h, Prior) else float(h))
                for n, h in hypotheses.items()}
        self.interp_calls.append({"names": names, "spec": spec})
        if idx < len(self.forced):
            choice = self.forced[idx]
            if choice not in names:
                raise ProgramError(
                    f"interpretation site {idx} has no hypothesis {choice!r}")
            return choice
        if self.meter:
            if self.needs_choice is None:
                self.needs_choice = idx
            return names[0]
        raise ProgramError(f"unforced interpretation site {idx}")

    # -- internal noise plumbing -------------------------------------------
    def _estimate(self, value, sigma, kind, landmarks=None):
        v = float(value)
        if self.noise and sigma > 0:
            v += self.rng.gauss(0.0, sigma)
        if landmarks:
            v = shrink_to_landmark(v, sigma, landmarks)
        return Estimate(v, sigma, kind)

    def _y_read(self, value, cost=None, channel="position"):
        self.budget.debit(config.COSTS["read"] if cost is None else cost)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        sigma = read_sigma(channel, value, yhi - ylo, self.budget.j_eff)
        return self._estimate(value, sigma, "value", self._ylm)

    def _x_read(self, value, cost=None):
        self.budget.debit(config.COSTS["feature"] if cost is None else cost)
        gap = self.chart.tick_gap(self.chart.x_axis)
        sigma = read_sigma("position", gap, gap, self.budget.j_eff)
        return self._estimate(value, sigma, "x", self._xlm or None)

    # -- exact scene access (cost 0) ---------------------------------------
    def series(self, name=None):
        sl = self.chart.series_list
        if not sl:
            raise ProgramError("chart has no series")
        if name is None:
            if len(sl) > 1:
                raise ProgramError("multiple series; use bind_legend(name)")
            return sl[0]
        key = str(name).strip().lower()
        for s in sl:
            if s.name.strip().lower() == key:
                return s
        for label, target in self.chart.legend.items():
            if str(label).strip().lower() == key:
                return self.series(target)
        raise ProgramError(f"series {name!r} not found (use bind_legend for "
                           "fuzzy binding)")

    def series_names(self):
        return [s.name for s in self.chart.series_list]

    def categories(self):
        return list(self.chart.x_categories)

    def x_of(self, label):
        v = parse_scalar(label)
        if v is not None and not self.chart.x_categories:
            return v
        key = str(label).strip().lower()
        for i, c in enumerate(self.chart.x_categories):
            if c.strip().lower() == key or key in c.strip().lower():
                return float(i)
        if v is not None:
            return v
        raise ProgramError(f"x label {label!r} not found")

    def x_label(self, xnum):
        if self.chart.x_categories:
            i = int(round(xnum))
            i = max(0, min(len(self.chart.x_categories) - 1, i))
            return self.chart.x_categories[i]
        return xnum

    def _value_at_raw(self, s, x):
        x = self.x_of(x) if not isinstance(x, (int, float)) else float(x)
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if not pts:
            raise ProgramError(f"series {s.name!r} has no positioned points")
        if x <= pts[0][0]:
            return pts[0][1]
        if x >= pts[-1][0]:
            return pts[-1][1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                t = 0.0 if x1 == x0 else (x - x0) / (x1 - x0)
                return y0 + t * (y1 - y0)
        return pts[-1][1]

    # -- perceptual reads ----------------------------------------------------
    def perceive_value(self, s, x):
        """Read the series value at x: position on a common scale — the most
        accurate encoding channel (Cleveland & McGill 1984)."""
        return self._y_read(self._value_at_raw(s, x))

    def perceive_length(self, s, x):
        """Read a bar/segment length without a common baseline — noisier
        channel than position."""
        return self._y_read(self._value_at_raw(s, x), channel="length")

    def perceive_slope(self, s, x0, x1):
        """Judge the rendered slope between x0 and x1 (angle channel) at the
        DRAWN axis scale — inherits inappropriate-scale distortion."""
        self.budget.debit(config.COSTS["feature"])
        x0n, x1n = self.x_of(x0), self.x_of(x1)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        xlo, xhi = self.chart.axis_span(self.chart.x_axis)
        rise = (self._value_at_raw(s, x1n) - self._value_at_raw(s, x0n)) \
            / max(yhi - ylo, 1e-9)
        run = (x1n - x0n) / max(xhi - xlo, 1e-9)
        slope = rise / max(abs(run), 1e-9)
        sigma = read_sigma("slope", slope, 2.0, self.budget.j_eff)
        return self._estimate(slope, sigma, "value")

    def perceive_area(self, s):
        """Judge total area (sum of values): area channel with Stevens
        compression — large areas are underestimated."""
        self.budget.debit(config.COSTS["read"])
        total = sum(s.ys)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max((yhi - ylo) * max(len(s.ys), 1), 1e-9)
        compressed = span * (max(total, 0.0) / span) ** config.STEVENS_AREA
        sigma = read_sigma("area", total, span, self.budget.j_eff)
        return self._estimate(compressed, sigma, "value")

    def perceive_crossing(self, s, threshold, direction="above", which="first"):
        """x where the series first/last crosses a threshold — the deliberate,
        expensive read (locate threshold, scan, interpolate)."""
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if not pts:
            raise ProgramError("no positioned points")
        above = (lambda y: y > threshold) if direction == "above" \
            else (lambda y: y < threshold)
        hits = []
        prev = pts[0]
        if above(prev[1]):
            hits.append(prev[0])
        for cur in pts[1:]:
            if above(cur[1]) and not above(prev[1]):
                y0, y1 = prev[1], cur[1]
                t = 0.5 if y1 == y0 else (threshold - y0) / (y1 - y0)
                hits.append(prev[0] + t * (cur[0] - prev[0]))
            prev = cur
        if not hits:
            raise ProgramError("series never crosses threshold")
        x = hits[0] if which == "first" else hits[-1]
        return self._x_read(x, cost=config.COSTS["crossing"])

    def find_extremum(self, s, mode="max"):
        """x of the max/min — visual pop-out search: cheap and reliable."""
        pick = max if mode == "max" else min
        x = pick(s.points, key=lambda p: p[1])[0] or 0.0
        return self._x_read(x, cost=config.COSTS["feature"])

    def onset_of_rise(self, s, threshold=None, steep_frac=0.15):
        """x where the steep climb begins — the cheap, shallow feature a
        satisficing reader takes instead of the true crossing."""
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if len(pts) < 2:
            raise ProgramError("need 2+ points")
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max(yhi - ylo, 1e-9)
        gaps = [(x1 - x0) or 1e-9 for (x0, _), (x1, _) in zip(pts, pts[1:])]
        med_gap = sorted(gaps)[len(gaps) // 2]
        x = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            slope = (y1 - y0) / span / max((x1 - x0) / med_gap, 1e-9)
            if slope > steep_frac and (threshold is None or y1 >= threshold):
                x = x0
                break
        if x is None:
            x = max(pts, key=lambda p: p[1])[0]
        return self._x_read(x, cost=config.COSTS["feature"])

    def gist_trend(self, s):
        """Ensemble read of the overall trend — fast, cheap, accurate for
        the aggregate (Ariely 2001), blind to individual points."""
        self.budget.debit(config.COSTS["gist"])
        ys = s.ys
        if len(ys) < 2:
            raise ProgramError("trend needs 2+ points")
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max(yhi - ylo, 1e-9)
        net = (ys[-1] - ys[0]) / span
        sigma = read_sigma("position", span * 0.1, span, self.budget.j_eff) / span
        import math as _m
        z_up = (net - 0.03) / max(sigma, 1e-9)
        z_dn = (-net - 0.03) / max(sigma, 1e-9)
        p_up = 0.5 * (1 + _m.erf(z_up / _m.sqrt(2)))
        p_dn = 0.5 * (1 + _m.erf(z_dn / _m.sqrt(2)))
        p_flat = max(1.0 - p_up - p_dn, 0.0)
        tot = p_up + p_dn + p_flat
        return Estimate(
            max((("increasing", p_up), ("decreasing", p_dn),
                 ("constant", p_flat)), key=lambda kv: kv[1])[0],
            0.0, "category",
            probs={"increasing": p_up / tot, "decreasing": p_dn / tot,
                   "constant": p_flat / tot})

    def gist_mean(self, s):
        """Ensemble mean — cheap and surprisingly accurate."""
        ys = s.ys
        if not ys:
            raise ProgramError("empty series")
        return self._y_read(sum(ys) / len(ys), cost=config.COSTS["gist"])

    def gist_span(self, s):
        """Ensemble range (max - min)."""
        ys = s.ys
        if not ys:
            raise ProgramError("empty series")
        return self._y_read(max(ys) - min(ys), cost=config.COSTS["gist"])

    def count_where(self, s, pred):
        """Count points where pred(x, y_estimate) holds: exact by
        subitizing up to 4, ANS-noisy beyond (Weber ~0.2)."""
        self.budget.debit(config.COSTS["read"]
                          * max(len(s.points) / 4.0, 1.0))
        n = 0
        for p in s.points:
            y = p[1]
            if self.noise:
                ylo, yhi = self.chart.axis_span(self.chart.y_axis)
                y += self.rng.gauss(0.0, read_sigma("position", y, yhi - ylo,
                                                    self.budget.j_eff))
            if pred(p[0], y):
                n += 1
        sigma = 0.0 if n <= 4 else 0.2 * n
        return self._estimate(n, sigma, "count")

    def perceive_cell(self, row_key, col_key):
        """Table/map cell lookup with position-channel noise."""
        rk = str(row_key).strip().lower()
        ck = str(col_key).strip().lower()
        for row in self.chart.table:
            label = str(row.get("row") or row.get("label")
                        or next(iter(row.values()), "")).strip().lower()
            if rk in label or label in rk:
                for k, v in row.items():
                    if ck in str(k).strip().lower():
                        num = parse_scalar(v)
                        if num is None:
                            self.budget.debit(config.COSTS["read"])
                            return Estimate(str(v), 0.0, "category",
                                            probs={str(v): 1.0})
                        return self._y_read(num)
        raise ProgramError(f"table cell ({row_key!r}, {col_key!r}) not found")

    def axis_fraction(self, s, x):
        """Truncated-axis misreading: the value's drawn height taken as a
        fraction of a zero-based axis."""
        est = self.perceive_value(s, x)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        frac = (est.value - ylo) / max(yhi - ylo, 1e-9) * yhi
        return Estimate(frac, est.sigma, "value")

    def stacked_top(self, s, below=None):
        """The cumulative top boundary of a stacked segment as a Series —
        used by 'cumulative_top' encoding interpretations."""
        self.budget.debit(config.COSTS["read"])
        below = below or []
        sub = Series({"name": s.name, "mark": s.mark})
        for p in s.points:
            total = p[1] or 0.0
            for b in below:
                try:
                    total += b.points[[q[2] for q in b.points].index(p[2])][1]
                except (ValueError, IndexError):
                    pass
            sub.points.append([p[0], total, p[2], total])
        return sub

    # -- binding and working memory ------------------------------------------
    def bind_legend(self, name):
        """Resolve a name to a series by noisy cue matching: swap
        probability rises with the number of competing series and their cue
        similarity (Bays et al. 2024, feature binding)."""
        target = self.series(name)
        others = [s for s in self.chart.series_list if s.name != target.name]
        if not others or not self.noise:
            return target
        def similar(a, b):
            ca, cb = a.color.strip().lower(), b.color.strip().lower()
            return bool(ca and cb and (ca in cb or cb in ca))
        p_swap = min(sum(config.SWAP_BASE
                         * (config.SWAP_SIMILARITY_BOOST
                            if similar(target, o) else 1.0)
                         for o in others), config.SWAP_CAP)
        if self.rng.random() < p_swap:
            weights = [config.SWAP_SIMILARITY_BOOST
                       if similar(target, o) else 1.0 for o in others]
            r = self.rng.random() * sum(weights)
            acc = 0.0
            for o, w in zip(others, weights):
                acc += w
                if r <= acc:
                    return o
        return target

    def hold(self, est):
        """Keep an intermediate Estimate in working memory: it degrades on
        every subsequent operation."""
        self.budget.debit(config.COSTS["hold"])
        self.budget.register_hold(est)
        return est

    # -- transformations -------------------------------------------------------
    def _as_est(self, v, ctxname):
        if not isinstance(v, Estimate):
            raise ProgramError(f"{ctxname} needs an Estimate from a "
                               "perceive_*/gist_*/transform operator")
        return v

    def compare(self, a, b):
        """Signal-detection comparison of two Estimates."""
        import math as _m
        a, b = self._as_est(a, "compare"), self._as_est(b, "compare")
        self.budget.debit(config.COSTS["transform"])
        sd = max((a.sigma ** 2 + b.sigma ** 2) ** 0.5, 1e-9)
        z = (float(a.value) - float(b.value)) / sd
        p_greater = 0.5 * (1 + _m.erf(z / _m.sqrt(2)))
        label = "greater" if p_greater >= 0.5 else "less"
        return Estimate(label, 0.0, "bool",
                        probs={"greater": p_greater, "less": 1 - p_greater})

    def _arith(self, a, b, fn, extra_rel=0.0):
        a, b = self._as_est(a, "arithmetic"), self._as_est(b, "arithmetic")
        self.budget.debit(config.COSTS["transform"])
        v = fn(float(a.value), float(b.value))
        sigma = (a.sigma ** 2 + b.sigma ** 2) ** 0.5 + extra_rel * abs(v)
        return Estimate(v, sigma, "value")

    def add(self, a, b):
        return self._arith(a, b, lambda x, y: x + y)

    def subtract(self, a, b):
        return self._arith(a, b, lambda x, y: x - y)

    def ratio(self, a, b):
        """Mental division — hardest arithmetic, extra multiplicative noise."""
        return self._arith(a, b, lambda x, y: x / y if y else float("inf"),
                           extra_rel=0.05)

    # -- response ---------------------------------------------------------------
    def _respond(self, est, kind):
        est = self._as_est(est, f"respond_{kind}") \
            if not isinstance(est, Estimate) else est
        if kind in ("x", "value") and est.probs is None:
            est.kind = kind
        self.recorded = est
        self.responded = True
        return est

    def respond_value(self, est):
        return self._respond(est, "value")

    def respond_x(self, est):
        return self._respond(est, "x")

    def respond_category(self, est):
        if not isinstance(est, Estimate):
            est = Estimate(str(est), 0.0, "category", probs={str(est): 1.0})
        est.kind = "category"
        return self._respond(est, "category")

    def respond_bool(self, est, true_if=None):
        """Answer a yes/no question. `true_if` maps a compare() estimate's
        labels to truth: respond_bool(ctx.compare(a, b), true_if="greater")
        means 'yes iff a > b'."""
        if not isinstance(est, Estimate):
            label = "true" if est else "false"
            est = Estimate(label, 0.0, "bool", probs={label: 1.0})
        elif true_if is not None and est.probs is not None:
            p_true = est.probs.get(true_if, 0.0)
            est = Estimate("true" if p_true >= 0.5 else "false", 0.0, "bool",
                           probs={"true": p_true, "false": 1.0 - p_true})
        est.kind = "bool"
        return self._respond(est, "bool")
```

Add at the top of dsl.py, after the parse helpers' imports:

```python
import config
from kernels import Estimate, Prior, Budget, read_sigma, shrink_to_landmark
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_dsl.py program_synthesis/tests/test_response.py -v`
Expected: all PASS (response tests still green — parse helpers untouched)

- [ ] **Step 6: Commit**

```bash
git add program_synthesis/dsl.py program_synthesis/tests/helpers.py program_synthesis/tests/test_dsl.py
git commit -m "feat(ps): rewrite DSL as cognitive operator library (interpretation sampling, precision budget, derived binding errors)"
```

---

### Task 4: `resolve_library_source` — self-contained program records

**Files:**
- Modify: `program_synthesis/dsl.py` (append)
- Create: `program_synthesis/tests/test_library_source.py`

**Interfaces:**
- Consumes: `Ctx` methods and `kernels` functions (Task 1/3).
- Produces:
  - `resolve_library_source(program_source)` → str: ordered, deduplicated source of every `ctx.<op>` the program calls plus their transitive kernel dependencies (via the `LIB_DEPENDS` map), headed by a comment line `# --- resolved operator library (auto-generated) ---`.
  - `library_hash(source)` → 12-char sha1 hex of the resolved source.

- [ ] **Step 1: Write the failing tests**

`program_synthesis/tests/test_library_source.py`:

```python
from dsl import resolve_library_source, library_hash
from tests.helpers import CROSSING_PROGRAM


def test_includes_called_ops_and_kernels():
    src = resolve_library_source(CROSSING_PROGRAM)
    for needle in ["def perceive_crossing", "def onset_of_rise",
                   "def bind_legend", "def respond_x",
                   "def sample_interpretation",
                   "def read_sigma", "def shrink_to_landmark",
                   "class Estimate", "class Budget", "class Prior"]:
        assert needle in src, needle


def test_excludes_uncalled_ops():
    src = resolve_library_source(CROSSING_PROGRAM)
    assert "def gist_mean" not in src
    assert "def perceive_area" not in src


def test_hash_stable_and_short():
    a = library_hash(resolve_library_source(CROSSING_PROGRAM))
    b = library_hash(resolve_library_source(CROSSING_PROGRAM))
    assert a == b and len(a) == 12


def test_unknown_ops_ignored():
    src = resolve_library_source("def program(ctx):\n    return ctx.frobnicate()")
    assert "frobnicate" not in src
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_library_source.py -v`
Expected: FAIL with ImportError (`resolve_library_source` not defined)

- [ ] **Step 3: Implement (append to `dsl.py`)**

```python
# ---------------------------------------------------------------------------
# Self-contained program records: resolve the library source a program uses
# ---------------------------------------------------------------------------

import ast as _ast
import hashlib as _hashlib
import inspect as _inspect

import kernels as _kernels

# Kernel-level dependencies of each Ctx operator (beyond other Ctx methods).
_KERNEL_DEPS = {
    "sample_interpretation": [_kernels.Prior],
    "prior": [_kernels.Prior],
    "_estimate": [_kernels.Estimate, _kernels.shrink_to_landmark],
    "_y_read": [_kernels.read_sigma, _kernels.Budget],
    "_x_read": [_kernels.read_sigma, _kernels.Budget],
    "hold": [_kernels.Budget],
    "bind_legend": [],
    "compare": [_kernels.Estimate],
}

# Ctx-internal helpers each public operator relies on.
_CTX_DEPS = {
    "perceive_value": ["_y_read", "_value_at_raw", "_estimate"],
    "perceive_length": ["_y_read", "_value_at_raw", "_estimate"],
    "perceive_slope": ["_value_at_raw", "_estimate"],
    "perceive_area": ["_estimate"],
    "perceive_crossing": ["_x_read", "_estimate"],
    "find_extremum": ["_x_read", "_estimate"],
    "onset_of_rise": ["_x_read", "_estimate"],
    "gist_mean": ["_y_read", "_estimate"],
    "gist_span": ["_y_read", "_estimate"],
    "gist_trend": [],
    "count_where": ["_estimate"],
    "perceive_cell": ["_y_read", "_estimate"],
    "axis_fraction": ["perceive_value"],
    "stacked_top": [],
    "add": ["_arith", "_as_est"],
    "subtract": ["_arith", "_as_est"],
    "ratio": ["_arith", "_as_est"],
    "compare": ["_as_est"],
    "respond_value": ["_respond"],
    "respond_x": ["_respond"],
    "respond_category": ["_respond"],
    "respond_bool": ["_respond"],
    "hold": [],
    "sample_interpretation": [],
    "prior": [],
    "series": [], "series_names": [], "categories": [],
    "x_of": [], "x_label": [],
}


def _called_ops(program_source):
    ops = set()
    try:
        tree = _ast.parse(program_source)
    except SyntaxError:
        return ops
    for node in _ast.walk(tree):
        if (isinstance(node, _ast.Attribute)
                and isinstance(node.value, _ast.Name)
                and node.value.id == "ctx"):
            ops.add(node.attr)
    return ops


def resolve_library_source(program_source):
    """Ordered source of every operator the program calls, transitively
    including Ctx helpers and kernel functions — the program plus this block
    is a complete, runnable probabilistic model."""
    frontier = sorted(op for op in _called_ops(program_source)
                      if op in _CTX_DEPS)
    ctx_ops, seen = [], set()
    while frontier:
        op = frontier.pop(0)
        if op in seen:
            continue
        seen.add(op)
        ctx_ops.append(op)
        frontier.extend(d for d in _CTX_DEPS.get(op, ()) if d not in seen)

    kernel_objs, kseen = [], set()
    for op in ctx_ops:
        for obj in _KERNEL_DEPS.get(op, ()):
            if obj.__name__ not in kseen:
                kseen.add(obj.__name__)
                kernel_objs.append(obj)
    # Estimate/Budget are load-bearing for any program; always include them.
    for obj in (_kernels.Estimate, _kernels.Budget, _kernels.Prior):
        if obj.__name__ not in kseen:
            kseen.add(obj.__name__)
            kernel_objs.append(obj)

    parts = ["# --- resolved operator library (auto-generated) ---"]
    for obj in kernel_objs:
        parts.append(_inspect.getsource(obj))
    for op in ctx_ops:
        fn = getattr(Ctx, op, None)
        if fn is not None:
            parts.append(_inspect.getsource(fn))
    return "\n".join(parts)


def library_hash(resolved_source):
    return _hashlib.sha1(resolved_source.encode()).hexdigest()[:12]
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_library_source.py -v`
Expected: all PASS

- [ ] **Step 5: Commit**

```bash
git add program_synthesis/dsl.py program_synthesis/tests/test_library_source.py
git commit -m "feat(ps): resolve_library_source — self-contained program records"
```

---

### Task 5: Executor rewrite — lattice enumeration, cell execution, validation

**Files:**
- Modify: `program_synthesis/executor.py` (full rewrite; keep `SAFE_BUILTINS`, `tvd`)
- Create: `program_synthesis/tests/test_executor.py`

**Interfaces:**
- Consumes: `dsl.Ctx/ChartSpec/ProgramError`, `response.predict_item/default_params/build_options_meta`, config constants.
- Produces:
  - `load_program(source)` → callable `program`; raises `ValueError` if `POLICIES` defined or `program` missing.
  - `enumerate_lattice(fn, chart, item)` → `(sites, combos)`: `sites = [{"names", "spec"}]` per call site (discovered with `meter=True, noise=False`); `combos = [tuple(choices)]`, full cross-product in discovery order. Raises `ValueError` if a site's hypothesis set is unstable across forced prefixes or > `MAX_COMBOS` (64).
  - `meter_cost(fn, chart, item, combo)` → float (noise=False run; readers' failures → cost 1.0).
  - `run_cells(source, chart_dict, item, n=config.N_READERS_PER_CELL, seed=config.EXEC_SEED)` → item record: `{"options", "x_categories", "sites", "combos": [{"choices", "cost", "cells": {effort_str: {"estimates": [...], "error_rate": f}}}]}`. Common random numbers: reader i uses `random.Random(f"{seed}|{i}")` in every cell. Reader failure or missing `ctx.responded` records `{"kind": "error", ...}`.
  - `validate_program(source, chart_dict, item, taxonomy_codes, n=40, seed=0)` → `(ok, problems, record_or_None)` implementing the spec's checks (see steps).
  - `zero_fit_dist(record)` → `{option: prob}` via `response.predict_item(record, response.default_params())`.

- [ ] **Step 1: Write the failing tests**

`program_synthesis/tests/test_executor.py`:

```python
import pytest

import config
import executor
from dsl import ChartSpec
from tests.helpers import line_chart_spec, crossing_item, CROSSING_PROGRAM

TAX = {"threshold_judgment", "wrong_target", "perceptual_precision"}


def test_load_program_rejects_policies():
    with pytest.raises(ValueError, match="POLICIES"):
        executor.load_program("POLICIES = {}\ndef program(ctx):\n    pass")


def test_enumerate_lattice_finds_sites_and_combos():
    fn = executor.load_program(CROSSING_PROGRAM)
    sites, combos = executor.enumerate_lattice(
        fn, ChartSpec(line_chart_spec()), crossing_item())
    assert len(sites) == 1
    assert sites[0]["names"] == ["crossing", "onset_of_rise"]
    assert sorted(combos) == [("crossing",), ("onset_of_rise",)]


def test_nested_sites_enumerate_cross_product():
    src = '''
def program(ctx):
    a = ctx.sample_interpretation({"a1": 0.6, "a2": ctx.prior("wrong_target")})
    b = ctx.sample_interpretation({"b1": 0.7, "b2": ctx.prior("perceptual_precision")})
    s = ctx.series("Mandel")
    x = ctx.perceive_crossing(s, 6.9) if a == "a1" else ctx.onset_of_rise(s)
    if b == "b2":
        x = ctx.find_extremum(s)
    return ctx.respond_x(x)
'''
    fn = executor.load_program(src)
    _, combos = executor.enumerate_lattice(
        fn, ChartSpec(line_chart_spec()), crossing_item())
    assert len(combos) == 4


def test_run_cells_record_shape():
    rec = executor.run_cells(CROSSING_PROGRAM, line_chart_spec(),
                             crossing_item(), n=20, seed=1)
    assert rec["options"] == crossing_item()["options"]
    assert len(rec["combos"]) == 2
    combo = rec["combos"][0]
    assert combo["cost"] > 0
    for e in config.EFFORT_GRID:
        cell = combo["cells"][str(e)]
        assert len(cell["estimates"]) == 20
        assert all(est["kind"] in ("x", "error") for est in cell["estimates"])


def test_zero_fit_dist_correct_answer_leads():
    rec = executor.run_cells(CROSSING_PROGRAM, line_chart_spec(),
                             crossing_item(), n=40, seed=1)
    dist = executor.zero_fit_dist(rec)
    assert abs(sum(dist.values()) - 1.0) < 1e-6
    assert dist["7"] == max(dist.values())
    assert dist["4"] > 0.02      # onset-of-rise misconception mass


def test_validate_accepts_good_program():
    ok, problems, rec = executor.validate_program(
        CROSSING_PROGRAM, line_chart_spec(), crossing_item(), TAX, n=30)
    assert ok, problems


def test_validate_rejects_missing_taxonomy_code():
    src = CROSSING_PROGRAM.replace("threshold_judgment", "not_a_code")
    ok, problems, _ = executor.validate_program(
        src, line_chart_spec(), crossing_item(), TAX, n=30)
    assert not ok
    assert any("taxonomy" in p for p in problems)


def test_validate_rejects_dead_hypothesis():
    src = '''
def program(ctx):
    q = ctx.sample_interpretation({
        "crossing": 0.75,
        "same_thing": ctx.prior("threshold_judgment"),
    })
    s = ctx.series("Mandel")
    x = ctx.perceive_crossing(s, 6.9)
    return ctx.respond_x(x)
'''
    ok, problems, _ = executor.validate_program(
        src, line_chart_spec(), crossing_item(), TAX, n=30)
    assert not ok
    assert any("same answer distribution" in p for p in problems)


def test_validate_rejects_redundant_hypothesis_names():
    src = CROSSING_PROGRAM.replace("onset_of_rise", "wrong_series_read")
    ok, problems, _ = executor.validate_program(
        src, line_chart_spec(), crossing_item(), TAX, n=30)
    assert not ok
    assert any("bind_legend" in p for p in problems)


def test_validate_rejects_ctx_policy():
    src = '''
def program(ctx):
    if ctx.policy == "x":
        pass
    s = ctx.series("Mandel")
    return ctx.respond_x(ctx.perceive_crossing(s, 6.9))
'''
    ok, problems, _ = executor.validate_program(
        src, line_chart_spec(), crossing_item(), TAX, n=30)
    assert not ok
    assert any("ctx.policy" in p for p in problems)


def test_validate_rejects_unused_variable():
    src = '''
def program(ctx):
    s = ctx.series("Mandel")
    unused = ctx.gist_mean(s)
    return ctx.respond_x(ctx.perceive_crossing(s, 6.9))
'''
    ok, problems, _ = executor.validate_program(
        src, line_chart_spec(), crossing_item(), TAX, n=30)
    assert not ok
    assert any("unused" in p.lower() for p in problems)


def test_validate_rejects_program_without_respond():
    src = '''
def program(ctx):
    s = ctx.series("Mandel")
    return ctx.perceive_crossing(s, 6.9)
'''
    ok, problems, _ = executor.validate_program(
        src, line_chart_spec(), crossing_item(), TAX, n=30)
    assert not ok
    assert any("respond_" in p for p in problems)
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_executor.py -v`
Expected: FAIL (old executor API)

- [ ] **Step 3: Rewrite `executor.py`**

```python
"""Load, validate, and Monte-Carlo-execute synthesized reader programs.

Execution is decomposable: interpretation draws are discrete, so the
enumerator drives every sample_interpretation call through each hypothesis
(the lattice), crossed with the effort quadrature grid. Each (combo,
effort) cell records readers' typed internal Estimates; prediction is an
analytic mixture (response.predict_item), so fitting never re-executes.

Validation enforces the translated no-useless-code contract: no POLICIES /
ctx.policy, no unused variables, no dead lines, every hypothesis reachable
and consequential, taxonomy codes valid, no hypotheses duplicating
operator-derived error modes, the all-deliberate combo mostly succeeding,
and the program answering through a respond_* operator.
"""

import ast
import random
import re
import sys

import config
import response
from dsl import ChartSpec, Ctx, ProgramError
from kernels import Estimate

SAFE_BUILTINS = {k: __builtins__[k] if isinstance(__builtins__, dict)
                 else getattr(__builtins__, k)
                 for k in ["abs", "min", "max", "sum", "len", "round", "sorted",
                           "range", "enumerate", "zip", "float", "int", "str",
                           "bool", "list", "dict", "tuple", "set", "any", "all",
                           "map", "filter", "reversed", "isinstance",
                           "ValueError", "KeyError", "IndexError", "Exception"]}

MAX_COMBOS = 64

# Hypothesis names that duplicate operator-derived error modes -> the
# operator that already produces the behavior.
REDUNDANT_NAME_PATTERNS = [
    (r"wrong[_ ]?series|other[_ ]?series|swap|legend", "bind_legend"),
    (r"adjacent|neighbor|next[_ ]?tick|off[_ ]?by[_ ]?one", "perceptual noise + response softmax"),
    (r"gridline|round[_ ]?number|snap", "landmark shrinkage (automatic on every read)"),
    (r"skip|opt[_ ]?out|dont[_ ]?know|cannot", "metacognitive opt-out (automatic in respond_*)"),
    (r"lapse|guess|random", "the lapse parameter"),
    (r"imprecis|noise|sloppy", "the precision budget"),
]


def load_program(source):
    ns = {"__builtins__": SAFE_BUILTINS, "ProgramError": ProgramError}
    code = compile(source, "<program>", "exec")
    exec(code, ns)
    if "POLICIES" in ns:
        raise ValueError("POLICIES is no longer part of the contract; "
                         "declare hypotheses inside sample_interpretation")
    fn = ns.get("program")
    if not callable(fn):
        raise ValueError("program(ctx) not defined")
    return fn


def _make_ctx(chart, item, rng, **kw):
    return Ctx(chart, item["options"], rng, **kw)


def enumerate_lattice(fn, chart, item):
    """Discover interpretation sites and the combo cross-product.

    Runs with meter=True, noise=False (sites must not depend on noisy
    draws) and a fixed rng, forcing prefixes depth-first until every run
    completes with no unforced site.
    """
    sites, combos, frontier = [], [], [()]
    while frontier:
        prefix = frontier.pop()
        ctx = _make_ctx(chart, item, random.Random(0), forced=prefix,
                        meter=True, noise=False)
        try:
            fn(ctx)
        except ProgramError:
            pass
        except Exception:
            pass
        calls = ctx.interp_calls
        # register / check site specs
        for i, call in enumerate(calls):
            if i < len(sites):
                if sites[i]["names"] != call["names"]:
                    raise ValueError(
                        f"interpretation site {i} is unstable across runs "
                        f"({sites[i]['names']} vs {call['names']}); sites "
                        "must not depend on noisy draws")
            else:
                sites.append({"names": call["names"], "spec": call["spec"]})
        if len(calls) > len(prefix):
            names = calls[len(prefix)]["names"]
            for nm in reversed(names):
                frontier.append(tuple(prefix) + (nm,))
        else:
            combos.append(tuple(prefix))
        if len(combos) + len(frontier) > MAX_COMBOS:
            raise ValueError(f"interpretation lattice exceeds {MAX_COMBOS} "
                             "combinations")
    return sites, sorted(set(combos))


def meter_cost(fn, chart, item, combo):
    ctx = _make_ctx(chart, item, random.Random(0), forced=combo,
                    noise=False)
    try:
        fn(ctx)
    except (ProgramError, Exception):
        pass
    return max(ctx.budget.spent, 1.0)


def _run_reader(fn, chart, item, combo, effort, cost, rng):
    mult = rng.lognormvariate(0.0, config.VP_SIGMA)
    ctx = _make_ctx(chart, item, rng, forced=combo, effort=effort,
                    mult=mult, total_cost=cost)
    try:
        fn(ctx)
    except (ProgramError, Exception):
        return {"kind": "error", "value": None, "sigma": 0.0, "probs": None}, True
    if not ctx.responded or not isinstance(ctx.recorded, Estimate):
        return {"kind": "error", "value": None, "sigma": 0.0, "probs": None}, True
    return ctx.recorded.to_record(), False


def run_cells(source, chart_dict, item, n=None, seed=None,
              trace_lines=None):
    n = n or config.N_READERS_PER_CELL
    seed = config.EXEC_SEED if seed is None else seed
    fn = load_program(source)
    chart = ChartSpec(chart_dict)
    sites, combos = enumerate_lattice(fn, chart, item)
    out_combos = []
    for combo in combos:
        cost = meter_cost(fn, chart, item, combo)
        cells = {}
        for e in config.EFFORT_GRID:
            estimates, errors = [], 0
            for i in range(n):
                # Common random numbers: reader i draws identically in
                # every cell, so cells differ only through the strategy.
                rng = random.Random(f"{seed}|{i}")
                tracing = trace_lines is not None and i < 3
                if tracing:
                    def tracer(frame, event, arg):
                        if frame.f_code.co_filename == "<program>" \
                                and event == "line":
                            trace_lines.add(frame.f_lineno)
                        return tracer
                    sys.settrace(tracer)
                try:
                    rec, err = _run_reader(fn, chart, item, combo, e, cost, rng)
                finally:
                    if tracing:
                        sys.settrace(None)
                estimates.append(rec)
                errors += err
            cells[str(e)] = {"estimates": estimates, "error_rate": errors / n}
        out_combos.append({"choices": list(combo), "cost": cost,
                           "cells": cells})
    return {"options": [str(o) for o in item["options"]],
            "x_categories": [str(c) for c in chart.x_categories],
            "sites": sites, "combos": out_combos}


def zero_fit_dist(record):
    return response.predict_item(record, response.default_params())


def _deliberate_combo(sites, combos):
    """The all-deliberate combo: at each site, the first explicitly-weighted
    (non-Prior) hypothesis."""
    target = tuple(next((n for n in s["names"]
                         if not isinstance(s["spec"][n], dict)),
                        s["names"][0]) for s in sites)
    return target if target in combos else (combos[0] if combos else ())


def _single_dist(record, combo_choices):
    sub = dict(record)
    sub["combos"] = [c for c in record["combos"]
                     if tuple(c["choices"]) == tuple(combo_choices)]
    sub["sites"] = []   # with sites empty, combo_prob == 1 for the single combo
    return response.predict_item(sub, response.default_params())


def tvd(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


# ---------------------------------------------------------------------------
# Static lint
# ---------------------------------------------------------------------------

def _lint_source(source):
    problems = []
    tree = ast.parse(source)
    top_names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    if "program" not in top_names:
        return ["no program() function"]
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if getattr(t, "id", None) == "POLICIES":
                    problems.append("POLICIES is banned: declare hypotheses "
                                    "inside ctx.sample_interpretation")
    prog = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "program")

    stored, loaded = {}, set()
    for node in ast.walk(prog):
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Store):
                stored.setdefault(node.id, node.lineno)
            else:
                loaded.add(node.id)
        if (isinstance(node, ast.Attribute) and node.attr == "policy"
                and isinstance(node.value, ast.Name)
                and node.value.id == "ctx"):
            problems.append(f"line {node.lineno}: ctx.policy no longer "
                            "exists; branch on sample_interpretation draws")
    for name, lineno in stored.items():
        if name not in loaded and not name.startswith("_"):
            problems.append(f"line {lineno}: variable '{name}' assigned but "
                            "never used (unused)")
    return problems


def _executable_lines(source):
    tree = ast.parse(source)
    prog = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "program")
    lines = set()
    for node in ast.walk(prog):
        if isinstance(node, ast.stmt) and not isinstance(node, ast.FunctionDef):
            lines.add(node.lineno)
    lines.discard(prog.lineno)
    return lines


def _redundant_hypotheses(sites):
    problems = []
    for si, site in enumerate(sites):
        for name in site["names"]:
            for pat, op in REDUNDANT_NAME_PATTERNS:
                if re.search(pat, name.lower()):
                    problems.append(
                        f"site {si} hypothesis {name!r} duplicates an "
                        f"operator-derived error mode — {op} already "
                        "produces this behavior; remove the hypothesis")
    return problems


def validate_program(source, chart_dict, item, taxonomy_codes, n=40, seed=0):
    """Full validation. Returns (ok, problems, record) — record is the cell
    record when execution succeeded (reusable for zero-fit)."""
    problems = []
    try:
        problems += _lint_source(source)
        load_program(source)
    except (SyntaxError, ValueError) as e:
        return False, problems + [f"load error: {e}"], None
    if problems and any("POLICIES" in p or "no program()" in p
                        for p in problems):
        return False, problems, None

    trace_lines = set()
    try:
        record = run_cells(source, chart_dict, item, n=n, seed=seed,
                           trace_lines=trace_lines)
    except Exception as e:
        return False, problems + [f"execution error: {e}"], None

    sites, combos = record["sites"], [tuple(c["choices"])
                                      for c in record["combos"]]
    for si, site in enumerate(sites):
        for name, spec in site["spec"].items():
            if isinstance(spec, dict) and spec["code"] not in taxonomy_codes:
                problems.append(f"site {si} hypothesis {name!r}: category "
                                f"{spec['code']!r} is not a taxonomy code")
    problems += _redundant_hypotheses(sites)

    delib = _deliberate_combo(sites, combos)
    delib_rec = next(c for c in record["combos"]
                     if tuple(c["choices"]) == delib)
    mid = str(config.EFFORT_GRID[len(config.EFFORT_GRID) // 2])
    if delib_rec["cells"][mid]["error_rate"] > 0.5:
        problems.append(
            f"deliberate strategy fails for "
            f"{delib_rec['cells'][mid]['error_rate']:.0%} of readers")
    if all(est["kind"] == "error"
           for est in delib_rec["cells"][mid]["estimates"]):
        problems.append("program never reaches a respond_* operator; return "
                        "ctx.respond_x/value/category/bool(estimate)")

    uncovered = _executable_lines(source) - trace_lines
    if uncovered:
        problems.append("lines never executed under any combo (dead code): "
                        + ", ".join(str(l) for l in sorted(uncovered)))

    base = _single_dist(record, delib)
    for combo in combos:
        if combo == delib:
            continue
        if tvd(_single_dist(record, combo), base) < 0.02:
            diff = [c for c, d in zip(combo, delib) if c != d]
            problems.append(
                f"hypothesis {diff or list(combo)} produces the same answer "
                "distribution as the deliberate parse (useless hypothesis)")

    return not problems, problems, record
```

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_executor.py -v`
Expected: all PASS. Debug notes: `test_zero_fit_dist_correct_answer_leads` is the end-to-end sanity check — if `dist["7"]` doesn't lead, inspect per-combo `_single_dist` outputs before touching constants.

- [ ] **Step 5: Run the full suite**

Run: `python -m pytest program_synthesis/tests -v`
Expected: all PASS

- [ ] **Step 6: Commit**

```bash
git add program_synthesis/executor.py program_synthesis/tests/test_executor.py
git commit -m "feat(ps): executor — lattice enumeration, cell execution, translated validation contract"
```

---

### Task 6: execute_programs.py — cell records output

**Files:**
- Modify: `program_synthesis/execute_programs.py`
- Create: `program_synthesis/tests/test_execute_programs.py`

**Interfaces:**
- Consumes: `executor.run_cells`, `executor.zero_fit_dist`, `synthesize_programs.load_chart_specs`, `execute_programs.latest_programs` (unchanged).
- Produces: `outputs/cell_records.jsonl` — one line per item: `{"item_id", "round", **run_cells_record, "zero_fit_dist", "combo_dists": {"|".join(choices): dist}}`. `combo_dists` feeds the dashboard.

- [ ] **Step 1: Write the failing test**

`program_synthesis/tests/test_execute_programs.py`:

```python
import execute_programs
from tests.helpers import line_chart_spec, crossing_item, CROSSING_PROGRAM


def test_build_record():
    rec = execute_programs.build_record(
        {"item_id": "test-item-1", "round": 0, "source": CROSSING_PROGRAM},
        line_chart_spec(), crossing_item(), n=15, seed=3)
    assert rec["item_id"] == "test-item-1"
    assert set(rec["zero_fit_dist"]) == set(crossing_item()["options"])
    assert set(rec["combo_dists"]) == {"crossing", "onset_of_rise"}
    assert len(rec["combos"]) == 2
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest program_synthesis/tests/test_execute_programs.py -v`
Expected: FAIL (`build_record` not defined)

- [ ] **Step 3: Rewrite `execute_programs.py`**

```python
"""Stage 3: Monte-Carlo execute every valid program over the interpretation
lattice x effort grid, recording typed internal Estimates per cell.

Fitting (stage 4) only re-mixes these cached records analytically — no
re-execution per candidate parameter vector. Pure local computation.
When an item has several program rounds (refinement), the latest wins.
"""

import json

import common
import config
import executor
import synthesize_programs


def latest_programs():
    """item_id -> newest valid program record (highest refinement round)."""
    best = {}
    recs = common.claude_utils.load_jsonl(config.PROGRAMS_JSONL)
    for rec in recs.values():
        if not rec.get("valid"):
            continue
        cur = best.get(rec["item_id"])
        if cur is None or rec.get("round", 0) > cur.get("round", 0):
            best[rec["item_id"]] = rec
    return best


def build_record(prog, chart_dict, item, n=None, seed=None):
    record = executor.run_cells(prog["source"], chart_dict, item,
                                n=n, seed=seed)
    combo_dists = {}
    for c in record["combos"]:
        key = "|".join(c["choices"]) or "(no sites)"
        combo_dists[key] = executor._single_dist(record, tuple(c["choices"]))
    return {"item_id": prog["item_id"], "round": prog.get("round", 0),
            **record,
            "zero_fit_dist": executor.zero_fit_dist(record),
            "combo_dists": combo_dists}


def main():
    items = common.load_items()
    specs = synthesize_programs.load_chart_specs()
    programs = latest_programs()
    print(f"{len(programs)} items with valid programs")

    results, failures = {}, 0
    for item_id, prog in sorted(programs.items()):
        item = items[item_id]
        spec = specs[item["image_link"]]
        try:
            results[item_id] = build_record(prog, spec, item,
                                            n=config.N_READERS_PER_CELL,
                                            seed=config.EXEC_SEED)
        except Exception as e:
            print(f"  FAILED {item_id}: {e}")
            failures += 1
    with open(config.CELL_RECORDS_JSONL, "w") as f:
        for rec in results.values():
            f.write(json.dumps(rec) + "\n")
    print(f"wrote {len(results)} ({failures} failures) -> "
          f"{config.CELL_RECORDS_JSONL.name}")


if __name__ == "__main__":
    main()
```

Note: `latest_programs` reads records keyed by `item_id` — synthesize (Task 8) keeps writing those fields.

- [ ] **Step 4: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests -v`
Expected: all PASS

- [ ] **Step 5: Commit**

```bash
git add program_synthesis/execute_programs.py program_synthesis/tests/test_execute_programs.py
git commit -m "feat(ps): execute stage writes lattice cell records + zero-fit dists"
```

---

### Task 7: fit_weights.py — PyMC multinomial fit

**Files:**
- Rewrite: `program_synthesis/fit_weights.py`
- Modify: `program_synthesis/common.py` (add `load_empirical_counts`)
- Create: `program_synthesis/tests/test_fit_weights.py`

**Interfaces:**
- Consumes: `cell_records.jsonl`, `common.load_empirical_counts()`, `response.predict_item`, `kernels.effort_weights/interp_probs`.
- Produces:
  - `common.load_empirical_counts()` → `{item_id: {option: int_count}}` (renormalized over listed options like `load_empirical_distributions`, but raw counts).
  - `fit_weights.precompute(rec)` → `PrecomputedItem` with numpy arrays: `R[n_combo, n_effort, n_reader, n_option]` reader response-prob tensors are NOT precomputable (they depend on τ/skip), so instead: `D[n_combo, n_effort, n_reader, n_option]` normalized distances (inf where option unparseable), `S[n_combo, n_effort, n_reader]` normalized sigmas, `CAT[n_combo, n_effort, n_reader, n_option]` fixed response rows for categorical/error readers (nan-marked numeric readers), `is_cat` mask, `skip_idx`, site metadata (`explicit` array, `marked_base`, `marked_cat_index`, per site), combo→site-choice index arrays, option labels.
  - `fit_weights.item_logp(pre, params_pt)` → pytensor vector of option probs (mirrors `response.predict_item` semantics; parity-tested against it).
  - `fit_weights.fit(train_pre, counts)` → `(idata, point)` where `point` = posterior means `{"alpha","beta","cat_strength",...}`.
  - `fit_weights.main()` writes `fitted_weights.json` (posterior means + sds), `fit_posterior.json` (draw summary), `predictions.json` in the UNCHANGED schema (`zero_fit`/`fitted` with `dist`/`jsd`/`tvd`, `split`).
  - `jsd(p, q)`, `tvd(p, q)` kept as-is (current `fit_weights.py:29-43`).

- [ ] **Step 1: Add the counts loader to `common.py`**

Append after `load_empirical_distributions` (`common.py:64`):

```python
def load_empirical_counts():
    """item_id -> {option: integer count} over the item's listed options."""
    items = load_items()
    err = pd.read_csv(config.ERROR_DIST_CSV)
    counts = {}
    for item_id, grp in err.groupby("item_id"):
        item = items.get(item_id)
        if item is None or not item["options"]:
            continue
        c = {str(o): 0 for o in item["options"]}
        for _, row in grp.iterrows():
            a = str(row["answer"])
            if a in c:
                c[a] += int(row["count"])
        if sum(c.values()) > 0:
            counts[item_id] = c
    return counts
```

- [ ] **Step 2: Write the failing tests**

`program_synthesis/tests/test_fit_weights.py`:

```python
import numpy as np
import pytest

import config
import executor
import fit_weights
import response
from tests.helpers import line_chart_spec, crossing_item, CROSSING_PROGRAM


@pytest.fixture(scope="module")
def rec():
    r = executor.run_cells(CROSSING_PROGRAM, line_chart_spec(),
                           crossing_item(), n=15, seed=3)
    return {"item_id": "test-item-1", **r}


def test_numpy_pytensor_parity(rec):
    """fit_weights' tensor pipeline must reproduce response.predict_item."""
    pre = fit_weights.precompute(rec)
    params = response.default_params()
    params["cat_strength"] = {"threshold_judgment": 1.4}
    want = response.predict_item(rec, params)
    got = fit_weights.item_probs_numpy(pre, params)
    for i, label in enumerate(pre.labels):
        assert got[i] == pytest.approx(want[label], abs=1e-6)


def test_fit_recovers_direction_on_synthetic_counts(rec):
    """Counts generated with a strong misconception should pull s_c up."""
    pre = fit_weights.precompute(rec)
    strong = dict(response.default_params(),
                  cat_strength={"threshold_judgment": 3.0})
    p = np.array([response.predict_item(rec, strong)[l] for l in pre.labels])
    counts = np.round(p * 400).astype(int)
    idata, point = fit_weights.fit(
        [pre], {"test-item-1": dict(zip(pre.labels, counts))},
        draws=150, tune=150, chains=1)
    assert point["cat_strength"]["threshold_judgment"] > 1.0
    assert 0 < point["lapse"] <= config.LAPSE_MAX
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_fit_weights.py -v`
Expected: FAIL (`precompute` not defined)

- [ ] **Step 4: Rewrite `fit_weights.py`**

```python
"""Stage 4: fit the global cognitive parameters and write predictions.

zero_fit: literature-prior mode — config defaults, cat_strength = 1.
fitted: PyMC posterior over the FITTED TIER only (effort Beta alpha/beta,
    per-taxonomy-category prior strengths, response scale tau, opt-out
    criterion, lapse), Multinomial likelihood over observed human counts on
    TRAIN items. Execution-tier perception constants stay at their
    literature values (see config.py); recorded estimates make P(option)
    analytic in the fitted parameters, so no program re-executes.

Writes fitted_weights.json (posterior mean + sd), fit_posterior.json, and
predictions.json in the schema evaluate.py already reads.
"""

import json
from dataclasses import dataclass

import numpy as np

import common
import config
import response


def jsd(p, q):
    """Jensen-Shannon divergence, base 2 (in [0, 1])."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    p, q = p / p.sum(), q / q.sum()
    m = 0.5 * (p + q)

    def kl(a, b):
        mask = a > 0
        return float(np.sum(a[mask] * np.log2(a[mask] / b[mask])))
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def tvd(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return 0.5 * float(np.abs(p / p.sum() - q / q.sum()).sum())


# ---------------------------------------------------------------------------
# Precompute: everything about an item that does not depend on fitted params
# ---------------------------------------------------------------------------

@dataclass
class PrecomputedItem:
    item_id: str
    labels: list
    # numeric-reader tensors  [combo, effort, reader, option] / [c,e,r]
    D: np.ndarray            # normalized distances (np.inf = unmatchable)
    S: np.ndarray            # normalized sigmas (>0); 0 marks non-numeric
    FIXED: np.ndarray        # [c,e,r,o] response rows for categorical/error
    is_numeric: np.ndarray   # [c,e,r] bool
    skip_idx: int            # -1 if none
    sites: list              # from the record
    combo_choices: list      # list of tuples
    cat_codes: list          # sorted category codes appearing in sites


def precompute(rec):
    meta = response.build_options_meta(rec["options"],
                                       rec.get("x_categories", []))
    labels = meta["labels"]
    k = len(labels)
    n_c = len(rec["combos"])
    n_e = len(config.EFFORT_GRID)
    n_r = max(len(c["cells"][str(config.EFFORT_GRID[0])]["estimates"])
              for c in rec["combos"])
    D = np.full((n_c, n_e, n_r, k), np.inf)
    S = np.zeros((n_c, n_e, n_r))
    FIXED = np.zeros((n_c, n_e, n_r, k))
    is_num = np.zeros((n_c, n_e, n_r), bool)
    from dsl import year_frac, year_distance
    for ci, combo in enumerate(rec["combos"]):
        for ei, e in enumerate(config.EFFORT_GRID):
            ests = combo["cells"][str(e)]["estimates"]
            for ri, est in enumerate(ests):
                if est["kind"] in ("value", "x", "count") \
                        and est.get("probs") is None:
                    kind = est["kind"]
                    vals = meta["x_values"] if kind == "x" else meta["values"]
                    scale = meta["scale_x"] if kind == "x" \
                        else meta["scale_value"]
                    v = float(est["value"])
                    for oi, ov in enumerate(vals):
                        if ov is None:
                            continue
                        if kind == "x" and meta["datelike"][oi]:
                            D[ci, ei, ri, oi] = year_distance(
                                ov, year_frac(v)) / scale
                        else:
                            D[ci, ei, ri, oi] = abs(v - ov) / scale
                    S[ci, ei, ri] = max(float(est["sigma"]), 1e-9) / scale
                    is_num[ci, ei, ri] = True
                else:
                    FIXED[ci, ei, ri] = response.option_probs(
                        est, meta, 1.0, 0.0, 1.0)
    codes = sorted({spec["code"] for s in rec["sites"]
                    for spec in s["spec"].values() if isinstance(spec, dict)})
    return PrecomputedItem(
        item_id=rec.get("item_id", "?"), labels=labels, D=D, S=S,
        FIXED=FIXED, is_numeric=is_num,
        skip_idx=-1 if meta["skip_idx"] is None else meta["skip_idx"],
        sites=rec["sites"],
        combo_choices=[tuple(c["choices"]) for c in rec["combos"]],
        cat_codes=codes)


def _combo_weight_np(pre, ci, effort, cat_strength):
    from kernels import interp_probs
    p = 1.0
    for site, choice in zip(pre.sites, pre.combo_choices[ci]):
        p *= interp_probs(site["spec"], effort, cat_strength)[choice]
    return p


def item_probs_numpy(pre, params):
    """Numpy mirror of the pytensor graph; parity-tested vs response.py."""
    from kernels import effort_weights
    k = len(pre.labels)
    w_e = effort_weights(params["alpha"], params["beta"], config.EFFORT_GRID)
    total = np.zeros(k)
    for ei, e in enumerate(config.EFFORT_GRID):
        cw = np.array([_combo_weight_np(pre, ci, e, params["cat_strength"])
                       for ci in range(len(pre.combo_choices))])
        cw = cw / (cw.sum() or 1.0)
        for ci in range(len(pre.combo_choices)):
            probs = _reader_probs_numpy(pre, ci, ei, params)
            total += w_e[ei] * cw[ci] * probs.mean(axis=0)
    total = (1 - params["lapse"]) * total + params["lapse"] / k
    return total / total.sum()


def _reader_probs_numpy(pre, ci, ei, params):
    k = len(pre.labels)
    out = pre.FIXED[ci, ei].copy()
    num = pre.is_numeric[ci, ei]
    if num.any():
        D, S = pre.D[ci, ei][num], pre.S[ci, ei][num][:, None]
        s = np.maximum(params["tau"] * S, 1e-9)
        logits = -0.5 * (D / s) ** 2
        finite = np.isfinite(logits)
        mx = np.where(finite, logits, -np.inf).max(axis=1, keepdims=True)
        p = np.where(finite, np.exp(logits - mx), 0.0)
        p = p / p.sum(axis=1, keepdims=True)
        if pre.skip_idx >= 0:
            z = (np.log(pre.S[ci, ei][num]) - params["skip_log_sigma"]) \
                / params["skip_kappa"]
            p_skip = 1.0 / (1.0 + np.exp(-z))
            p = p * (1 - p_skip[:, None])
            p[:, pre.skip_idx] += p_skip
        out[num] = p
    return out


# ---------------------------------------------------------------------------
# PyMC fit
# ---------------------------------------------------------------------------

def fit(train_pre, counts_by_item, draws=800, tune=800, chains=2):
    import pymc as pm
    import pytensor.tensor as pt

    all_codes = sorted({c for pre in train_pre for c in pre.cat_codes})
    code_ix = {c: i for i, c in enumerate(all_codes)}
    grid = np.asarray(config.EFFORT_GRID)

    with pm.Model() as model:
        alpha = pm.Gamma("alpha", 4.0, 2.0)
        beta_ = pm.Gamma("beta", 4.0, 2.0)
        log_s = pm.Normal("log_s", 0.0, 0.5,
                          shape=max(len(all_codes), 1))
        tau = pm.LogNormal("tau", 0.0, 0.3)
        skip = pm.Normal("skip_log_sigma", 0.0, 1.0)
        lapse = pm.Deterministic(
            "lapse", config.LAPSE_MAX * pm.Beta("lapse_raw", 1.0, 9.0))

        logw = (alpha - 1) * pt.log(grid) + (beta_ - 1) * pt.log(1 - grid)
        w_e = pt.exp(logw - pt.logsumexp(logw))

        for pre in train_pre:
            counts = np.array([counts_by_item[pre.item_id].get(l, 0)
                               for l in pre.labels])
            p = _item_probs_pt(pre, pt, w_e, log_s, code_ix, tau, skip,
                               lapse)
            pm.Multinomial(f"obs_{pre.item_id}", n=int(counts.sum()),
                           p=p, observed=counts)

        idata = pm.sample(draws=draws, tune=tune, chains=chains,
                          progressbar=False, random_seed=7,
                          target_accept=0.9)

    post = idata.posterior
    point = {
        "alpha": float(post["alpha"].mean()),
        "beta": float(post["beta"].mean()),
        "tau": float(post["tau"].mean()),
        "skip_log_sigma": float(post["skip_log_sigma"].mean()),
        "skip_kappa": config.SKIP_KAPPA,
        "lapse": float(post["lapse"].mean()),
        "cat_strength": {c: float(np.exp(post["log_s"][:, :, i].mean()))
                         for c, i in code_ix.items()},
    }
    return idata, point


def _item_probs_pt(pre, pt, w_e, log_s, code_ix, tau, skip, lapse):
    """pytensor mirror of item_probs_numpy."""
    k = len(pre.labels)
    total = pt.zeros(k)
    for ei, e in enumerate(config.EFFORT_GRID):
        cw = []
        for ci in range(len(pre.combo_choices)):
            p = pt.constant(1.0)
            for site, choice in zip(pre.sites, pre.combo_choices[ci]):
                spec = site["spec"]
                terms = {}
                for n, v in spec.items():
                    if isinstance(v, dict):
                        base = v["base"]
                        if base is None:
                            explicit = sum(x for x in spec.values()
                                           if not isinstance(x, dict))
                            n_marked = sum(isinstance(x, dict)
                                           for x in spec.values())
                            base = max(1 - explicit, 0.0) / max(n_marked, 1)
                        terms[n] = base * pt.exp(log_s[code_ix[v["code"]]]) \
                            * (1 - e)
                    else:
                        terms[n] = pt.constant(float(v))
                z = sum(terms.values())
                p = p * terms[choice] / z
            cw.append(p)
        cws = pt.stack(cw)
        cwn = cws / pt.sum(cws)
        for ci in range(len(pre.combo_choices)):
            num = pre.is_numeric[ci, ei]
            fixed_mean = pre.FIXED[ci, ei][~num].sum(axis=0)
            n_readers = pre.is_numeric[ci, ei].shape[0]
            if num.any():
                D = pt.constant(np.where(np.isfinite(pre.D[ci, ei][num]),
                                         pre.D[ci, ei][num], 1e9))
                fin = pt.constant(
                    np.isfinite(pre.D[ci, ei][num]).astype(float))
                S = pt.constant(pre.S[ci, ei][num][:, None])
                s = tau * S + 1e-9
                logits = -0.5 * (D / s) ** 2
                ex = pt.exp(logits - pt.max(logits, axis=1, keepdims=True)) \
                    * fin
                pnum = ex / pt.sum(ex, axis=1, keepdims=True)
                if pre.skip_idx >= 0:
                    z = (pt.log(pt.constant(pre.S[ci, ei][num])) - skip) \
                        / config.SKIP_KAPPA
                    ps = 1.0 / (1.0 + pt.exp(-z))
                    pnum = pnum * (1 - ps[:, None])
                    pnum = pt.set_subtensor(
                        pnum[:, pre.skip_idx],
                        pnum[:, pre.skip_idx] + ps)
                cell_mean = (pt.sum(pnum, axis=0) + fixed_mean) / n_readers
            else:
                cell_mean = pt.constant(fixed_mean / max(n_readers, 1))
            total = total + w_e[ei] * cwn[ci] * cell_mean
    total = (1 - lapse) * total + lapse / k
    return total / pt.sum(total)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def load_cell_records():
    recs = {}
    with open(config.CELL_RECORDS_JSONL) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                recs[r["item_id"]] = r
    return recs


def main():
    items = common.load_items()
    emp = common.load_empirical_distributions()
    counts = common.load_empirical_counts()
    recs = load_cell_records()
    train_ids, test_ids = common.train_test_split(items)
    split = {**{i: "train" for i in train_ids},
             **{i: "test" for i in test_ids}}

    pres = {iid: precompute(r) for iid, r in recs.items()
            if iid in items and iid in emp}
    train_pre = [p for iid, p in pres.items()
                 if split.get(iid) == "train" and iid in counts]
    print(f"{len(pres)} items ({len(train_pre)} train) — fitting")

    idata, point = fit(train_pre, counts)
    zero = response.default_params()
    with open(config.FITTED_WEIGHTS_JSON, "w") as f:
        json.dump(point, f, indent=1)
    sd = {v: float(idata.posterior[v].std())
          for v in ("alpha", "beta", "tau", "skip_log_sigma", "lapse")}
    with open(config.FIT_POSTERIOR_JSON, "w") as f:
        json.dump({"posterior_sd": sd}, f, indent=1)

    preds = {}
    for iid, pre in pres.items():
        entry = {"split": split.get(iid, "train")}
        empv = np.array([emp[iid][l] for l in pre.labels])
        for mode, params in (("zero_fit", zero), ("fitted", point)):
            p = item_probs_numpy(pre, params)
            entry[mode] = {"dist": {l: float(v)
                                    for l, v in zip(pre.labels, p)},
                           "jsd": jsd(p, empv), "tvd": tvd(p, empv)}
        preds[iid] = entry
    with open(config.PREDICTIONS_JSON, "w") as f:
        json.dump(preds, f, indent=1)
    print(f"wrote predictions for {len(preds)} items")


if __name__ == "__main__":
    main()
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_fit_weights.py -v` (installs may be needed first: `pip install pymc pytest`)
Expected: both PASS. The parity test is the load-bearing one — if it fails, diff `item_probs_numpy` against `response.predict_item` cell by cell before touching the pytensor graph.

- [ ] **Step 6: Run the full suite and commit**

Run: `python -m pytest program_synthesis/tests -v`
Expected: all PASS

```bash
git add program_synthesis/fit_weights.py program_synthesis/common.py program_synthesis/tests/test_fit_weights.py
git commit -m "feat(ps): PyMC multinomial fit over fitted-tier cognitive parameters"
```

---

### Task 8: Synthesizer — new contract prompt, library dedup; perceive_chart color cue

**Files:**
- Modify: `program_synthesis/synthesize_programs.py` (replace `DSL_API`, `EXAMPLE`, `SYSTEM`; extend `synthesize_item` return + `worker`; add `save_library`)
- Modify: `program_synthesis/perceive_chart.py` (add `color` to `SeriesSpec`)
- Create: `program_synthesis/tests/test_synthesize.py`

**Interfaces:**
- Consumes: `executor.validate_program` (Task 5 signature, unchanged call), `dsl.resolve_library_source/library_hash` (Task 4).
- Produces: `programs.jsonl` records gain `"library_hash"`; `outputs/library_source.json` maps hash → resolved source (`save_library(source)` → hash, upserting the JSON). `SeriesSpec` gains `color: str = ""`.

- [ ] **Step 1: Write the failing tests**

`program_synthesis/tests/test_synthesize.py`:

```python
import json

import config
import synthesize_programs as sp
from perceive_chart import SeriesSpec
from tests.helpers import CROSSING_PROGRAM


def test_series_spec_has_color():
    s = SeriesSpec(name="A", mark="line", points=[])
    assert s.color == ""


def test_save_library_dedups(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "LIBRARY_JSON", tmp_path / "lib.json")
    h1 = sp.save_library(CROSSING_PROGRAM)
    h2 = sp.save_library(CROSSING_PROGRAM)
    assert h1 == h2
    store = json.loads((tmp_path / "lib.json").read_text())
    assert list(store) == [h1]
    assert "def perceive_crossing" in store[h1]


def test_prompt_mentions_new_contract():
    text = sp.SYSTEM + sp.DSL_API + sp.EXAMPLE
    assert "sample_interpretation" in text
    assert "ctx.prior(" in text
    assert "POLICIES" not in sp.DSL_API
    assert "respond_x" in text
    assert "bind_legend" in text
```

- [ ] **Step 2: Run tests to verify they fail**

Run: `python -m pytest program_synthesis/tests/test_synthesize.py -v`
Expected: FAIL (`color` missing, `save_library` missing, old prompt)

- [ ] **Step 3: Add `color` to `perceive_chart.SeriesSpec`**

In `perceive_chart.py`, add to `SeriesSpec` after `mark`:

```python
    color: str = Field(default="", description=(
        "Rendered color of this series' marks, as a simple color word "
        "('blue', 'light green'). Used to model legend-confusion errors "
        "between similar-looking series."))
```

(Existing cached `chart_specs.jsonl` lacks the field; `Series.color` defaults to `""` and `bind_legend` treats empty colors as dissimilar, so old caches keep working. Re-run `perceive_chart.py` after deleting the cache to populate colors when API budget allows.)

- [ ] **Step 4: Replace the synthesis prompt and add library dedup**

In `synthesize_programs.py`, replace `DSL_API`, `EXAMPLE`, `SYSTEM` with:

```python
DSL_API = '''
# INTERPRETATION (probabilistic language of thought) — for CONCEPTUAL
# ambiguity only: what the encoding means, what the question asks.
ctx.sample_interpretation({name: salience_or_prior, ...})  # -> chosen name
ctx.prior(taxonomy_code, base=None)  # marks a misconception hypothesis;
    # base None = the remaining probability mass split among marked ones.
    # Low-effort readers accept these shallow parses; high-effort readers
    # verify and recover the deliberate one. The harness handles all of it.

# SCENE ACCESS (exact, free)
ctx.series(name)          # exact/legend name lookup (single series: no arg)
ctx.series_names(); ctx.categories(); ctx.x_of(label); ctx.x_label(xnum)

# PERCEPTUAL READS — all return an Estimate (value + its own precision);
# noise is channel- and magnitude-scaled and shrinks toward gridlines; a
# strategy with more/costlier reads gets LESS precision per read.
ctx.perceive_value(s, x)          # value at x (position channel, cost 1)
ctx.perceive_length(s, x)         # bar length, no common baseline (noisier)
ctx.perceive_slope(s, x0, x1)     # rendered slope at the DRAWN scale
ctx.perceive_area(s)              # area judgment (Stevens-compressed)
ctx.perceive_crossing(s, thr, direction="above", which="first")  # cost 2
ctx.find_extremum(s, mode="max")  # pop-out search: cheap, reliable
ctx.onset_of_rise(s, threshold=None)  # cheap shallow feature: the climb start
ctx.gist_trend(s); ctx.gist_mean(s); ctx.gist_span(s)  # ensemble reads, cost 0.5
ctx.count_where(s, lambda x, y: ...)  # exact <=4, noisy beyond
ctx.perceive_cell(row, col)       # table/map lookup
ctx.axis_fraction(s, x)           # truncated axis taken at face value
ctx.stacked_top(s, below=[...])   # cumulative boundary as a Series

# BINDING & WORKING MEMORY (errors emerge here — do NOT declare them)
ctx.bind_legend(name)   # fuzzy binding; swap errors grow with series
                        # count/similarity automatically
ctx.hold(est)           # keep an Estimate across later reads; it decays

# TRANSFORMS (noisy mental computation on Estimates)
ctx.compare(a, b)       # -> bool Estimate {"greater","less"} by separation
ctx.add(a, b); ctx.subtract(a, b); ctx.ratio(a, b)
est.sample(ctx.rng)     # concrete draw, for control flow on a noisy value

# RESPONSE (return the result of exactly one of these)
ctx.respond_x(est); ctx.respond_value(est)
ctx.respond_category(est_or_label)
ctx.respond_bool(est_or_bool, true_if=None)
    # yes/no via a comparison: ctx.respond_bool(ctx.compare(a, b),
    # true_if="greater") means "yes iff a > b"
# The response is a softmax over options scaled by the estimate's own
# precision, opts out onto Skip-style options when too uncertain, and
# includes lapse — never model those yourself.
'''.strip()

EXAMPLE = '''
Example (line chart; "When did unemployment first go above 6.9 on planet
Mandel?", options are dates; two similar-colored lines; the Mandel line is
flat then climbs steeply through the threshold):

def program(ctx):
    # Conceptual ambiguity: what does "first go above 6.9" pick out?
    # The deliberate parse is the threshold crossing; the shallow parse
    # pattern-matches to the visually salient steep climb.
    q = ctx.sample_interpretation({
        "crossing": 0.75,
        "onset_of_rise": ctx.prior("threshold_judgment"),
    })
    s = ctx.bind_legend("Mandel")     # legend swaps emerge automatically
    if q == "crossing":
        x = ctx.perceive_crossing(s, 6.9)   # expensive deliberate read
    else:
        x = ctx.onset_of_rise(s)            # cheap shallow feature
    return ctx.respond_x(x)
'''.strip()

SYSTEM = (
    "You are a cognitive modeler. For each visualization question you write "
    "a small GENERATIVE program in a chart-reading language of thought: one "
    "program that EVERY simulated reader runs. Readers differ only in their "
    "effort budget and their draws — interpretation draws, perceptual "
    "noise, binding errors. Pooled over readers, the program's answers "
    "should reproduce the real human answer distribution.\n\n"
    "Where the wrong-answer mass comes from (use the right mechanism):\n"
    "- CONCEPTUAL misreadings (what the encoding means, what the question "
    "asks) -> sample_interpretation hypotheses. The deliberate parse gets "
    "an explicit salience; each shallow/misconception parse gets "
    "ctx.prior(taxonomy_code). Only include hypotheses THIS chart+question "
    "genuinely invites (misleaders and the option set are evidence).\n"
    "- PERCEPTUAL imprecision, near-miss answers, gridline snapping, "
    "legend swaps, opt-outs, guessing -> already produced by the operators "
    "and the response layer. Declaring hypotheses for these is REJECTED.\n"
    "- COST: prefer the operators a real reader would use. Cheap shallow "
    "features (onset_of_rise, gist_*, find_extremum) vs. expensive "
    "deliberate reads (perceive_crossing, multi-read arithmetic with "
    "hold) — the harness makes low-effort readers favor shallow parses "
    "and makes expensive strategies noisier per read.\n\n"
    "Rules:\n"
    "- Define exactly one top-level function program(ctx). No POLICIES "
    "dict, no ctx.policy — those are rejected.\n"
    "- Every non-deliberate hypothesis must use ctx.prior with one of the "
    "given taxonomy codes.\n"
    "- Every hypothesis must change the answer distribution (dead "
    "hypotheses are rejected); every line must execute under some "
    "interpretation combo (dead code is rejected); no unused variables.\n"
    "- Branch only on sample_interpretation results or est.sample(ctx.rng) "
    "draws. End with exactly one ctx.respond_* call and return its result.\n"
    "- Do not add noise, lapse, or option-matching yourself — perception, "
    "response, and metacognition are the harness's job. Model only the "
    "STRATEGY and its conceptual ambiguity."
)
```

Then add the library store and wire it into `synthesize_item`'s success path:

```python
def save_library(program_source):
    """Resolve the program's operator library, upsert it into the dedup
    store, and return its content hash."""
    from dsl import resolve_library_source, library_hash
    resolved = resolve_library_source(program_source)
    h = library_hash(resolved)
    store = {}
    if config.LIBRARY_JSON.exists():
        store = json.loads(config.LIBRARY_JSON.read_text())
    if h not in store:
        store[h] = resolved
        config.LIBRARY_JSON.write_text(json.dumps(store, indent=1))
    return h
```

In `synthesize_item` (currently `synthesize_programs.py:168-186`), change the success return to:

```python
        if ok:
            return {"source": source, "analysis": out.analysis,
                    "attempts": attempt + 1,
                    "library_hash": save_library(source)}, True
```

Everything else in the file (structured output model, caching, refinement flow, `residual_feedback_targets`) stays; only reword the refinement feedback tail (`synthesize_programs.py:244-250`) to:

```python
            + "\nPropose a STRUCTURALLY DIFFERENT account: change the "
            "interpretation hypotheses/priors that produce the over- or "
            "under-predicted options, switch to cheaper/costlier operators "
            "where the effort story is wrong, or fix the deliberate "
            "strategy. Do not just tweak salience numbers.")}
```

- [ ] **Step 5: Run tests to verify they pass**

Run: `python -m pytest program_synthesis/tests/test_synthesize.py -v`
Expected: all PASS

- [ ] **Step 6: Run full suite and commit**

Run: `python -m pytest program_synthesis/tests -v`
Expected: all PASS

```bash
git add program_synthesis/synthesize_programs.py program_synthesis/perceive_chart.py program_synthesis/tests/test_synthesize.py
git commit -m "feat(ps): generative-contract synthesis prompt, library dedup store, series color cue"
```

---

### Task 9: Dashboard — interpretation sites, cell summaries, library source

**Files:**
- Modify: `program_synthesis/dashboard.py`

No unit tests (Streamlit UI); verification is a manual smoke run.

- [ ] **Step 1: Replace the policies section and add library rendering**

In `dashboard.py`:

1. In `load_data()` (line 57), replace the `policies` loading block (lines 70–72) with:

```python
    cells = defaultdict(dict)      # item_id -> round -> record
    for rec in read_jsonl(PS_OUT / "cell_records.jsonl"):
        cells[rec["item_id"]][rec.get("round", 0)] = rec

    library = {}
    lib_path = PS_OUT / "library_source.json"
    if lib_path.exists():
        library = json.loads(lib_path.read_text())
```

and return `cells`/`library` in place of `policies` (update the unpacking at line 88 accordingly: `items, human, programs, cells, predictions, llm, specs, summary, library = load_data()` — adjust the return tuple).

2. Delete `parse_policies_block` (lines 45–54) and the whole "Mislead policies" section (lines 142–181). Replace with:

```python
st.subheader("Interpretation sites")
rec = cells.get(item_id, {}).get(rnd, {})
rows = []
for si, site in enumerate(rec.get("sites", [])):
    for name in site["names"]:
        spec = site["spec"][name]
        if isinstance(spec, dict):
            rows.append({"site": si, "hypothesis": name,
                         "kind": "misconception", "category": spec["code"],
                         "base": spec["base"] if spec["base"] is not None
                         else "(remaining mass)"})
        else:
            rows.append({"site": si, "hypothesis": name,
                         "kind": "deliberate", "category": "—",
                         "base": spec})
if rows:
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
else:
    st.info("No cell record for this item/round.")

dists = rec.get("combo_dists", {})
if dists:
    options = [str(o) for o in item.get("options", [])] or sorted(
        {o for d in dists.values() for o in d})
    pdf = pd.DataFrame([
        {"combo": c, "answer": o, "probability": d.get(o, 0.0)}
        for c, d in dists.items() for o in options
    ])
    chart = (
        alt.Chart(pdf)
        .mark_bar(color=POLICY_BAR, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("answer:N", sort=options, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("probability:Q", scale=alt.Scale(domain=[0, 1]), title="P(answer)"),
            column=alt.Column("combo:N", sort=list(dists), title=None),
            tooltip=["combo", "answer", alt.Tooltip("probability", format=".3f")],
        )
        .properties(width=max(90, 40 * len(options)), height=160)
    )
    st.altair_chart(chart)
```

3. In the "Synthesized program" section (after `st.code(prog.get("source", ...))` at line 189), add:

```python
lib_src = library.get(prog.get("library_hash", ""), "")
with st.expander("Resolved operator library (the full probabilistic model)"):
    st.code(lib_src or "# no library source recorded", language="python")
```

- [ ] **Step 2: Smoke-check the dashboard imports**

Run: `python -c "import ast; ast.parse(open('program_synthesis/dashboard.py').read())" && echo OK`
Expected: `OK` (a full `streamlit run program_synthesis/dashboard.py` needs regenerated outputs; do it after the first pipeline run).

- [ ] **Step 3: Commit**

```bash
git add program_synthesis/dashboard.py
git commit -m "feat(ps): dashboard shows interpretation sites, combo dists, resolved library source"
```

---

### Task 10: README, sensitivity sweep, end-to-end verification

**Files:**
- Modify: `program_synthesis/README.md` (rewrite Program contract + pipeline table rows 3–4)
- Create: `program_synthesis/sensitivity.py`
- Create: `program_synthesis/tests/test_sensitivity.py`

**Interfaces:**
- Consumes: everything.
- Produces: `sensitivity.py sweep(param_name, factors=(0.5, 1.0, 1.5), limit=None)` — re-executes cached programs with one execution-tier config constant scaled, reports mean zero-fit JSD per factor (spec's sensitivity success criterion). Sweepable names: `J_MAX`, `SETSIZE_GAMMA`, `SWAP_BASE`, `HOLD_DECAY`, and every key of `CHANNEL_WEBER`.

- [ ] **Step 1: Write the failing test**

`program_synthesis/tests/test_sensitivity.py`:

```python
import sensitivity
from tests.helpers import line_chart_spec, crossing_item, CROSSING_PROGRAM


def test_scaled_execution_changes_distribution_smoothly():
    dists = sensitivity.sweep_one_item(
        CROSSING_PROGRAM, line_chart_spec(), crossing_item(),
        "J_MAX", factors=(0.5, 1.0, 2.0), n=25, seed=2)
    assert set(dists) == {0.5, 1.0, 2.0}
    # more budget -> more mass on the correct answer, monotone-ish
    assert dists[2.0]["7"] >= dists[0.5]["7"] - 0.05
```

- [ ] **Step 2: Run test to verify it fails**

Run: `python -m pytest program_synthesis/tests/test_sensitivity.py -v`
Expected: FAIL (no module `sensitivity`)

- [ ] **Step 3: Implement `sensitivity.py`**

```python
"""Sensitivity sweep over execution-tier perception constants.

The execution tier is fixed at literature values, not fitted; this sweep
(spec success criterion) shows test JSD degrades smoothly, not cliff-like,
under +/-50% perturbations of each constant.

    python sensitivity.py --param J_MAX
    python sensitivity.py --all
"""

import argparse
import contextlib
import json

import numpy as np

import common
import config
import executor

SWEEPABLE = ["J_MAX", "SETSIZE_GAMMA", "SWAP_BASE", "HOLD_DECAY"] + \
    [f"CHANNEL_WEBER.{k}" for k in config.CHANNEL_WEBER]


@contextlib.contextmanager
def scaled(param, factor):
    if param.startswith("CHANNEL_WEBER."):
        key = param.split(".", 1)[1]
        old = config.CHANNEL_WEBER[key]
        config.CHANNEL_WEBER[key] = old * factor
        try:
            yield
        finally:
            config.CHANNEL_WEBER[key] = old
    else:
        old = getattr(config, param)
        setattr(config, param, old * factor)
        try:
            yield
        finally:
            setattr(config, param, old)


def sweep_one_item(source, chart_dict, item, param, factors=(0.5, 1.0, 1.5),
                   n=None, seed=None):
    out = {}
    for f in factors:
        with scaled(param, f):
            rec = executor.run_cells(source, chart_dict, item, n=n, seed=seed)
            out[f] = executor.zero_fit_dist(rec)
    return out


def sweep(param, factors=(0.5, 1.0, 1.5), limit=None):
    import execute_programs
    import fit_weights
    import synthesize_programs
    items = common.load_items()
    emp = common.load_empirical_distributions()
    specs = synthesize_programs.load_chart_specs()
    programs = execute_programs.latest_programs()
    _, test_ids = common.train_test_split(items)
    targets = [i for i in sorted(programs) if i in emp and i in test_ids]
    if limit:
        targets = targets[:limit]
    results = {}
    for f in factors:
        jsds = []
        with scaled(param, f):
            for iid in targets:
                item = items[iid]
                try:
                    rec = executor.run_cells(
                        programs[iid]["source"], specs[item["image_link"]],
                        item, n=config.N_READERS_PER_CELL,
                        seed=config.EXEC_SEED)
                    d = executor.zero_fit_dist(rec)
                    labels = list(d)
                    jsds.append(fit_weights.jsd(
                        [d[l] for l in labels], [emp[iid][l] for l in labels]))
                except Exception:
                    continue
        results[f] = float(np.mean(jsds)) if jsds else None
        print(f"{param} x{f}: mean test JSD = {results[f]}")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--param", choices=SWEEPABLE)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    params = SWEEPABLE if args.all else [args.param]
    out = {p: sweep(p, limit=args.limit) for p in params if p}
    print(json.dumps(out, indent=1))
```

- [ ] **Step 4: Run test to verify it passes**

Run: `python -m pytest program_synthesis/tests/test_sensitivity.py -v`
Expected: PASS

- [ ] **Step 5: Rewrite README sections**

Replace `program_synthesis/README.md` "Program contract" section (lines 39–68) with:

```markdown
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
```

and update the pipeline table rows 3–4 (lines 34–35) to:

```markdown
| 3 Execute | `execute_programs.py` | – | `cell_records.jsonl` — per (interpretation-combo × effort) cell: readers' internal estimates (value + precision), costs, zero-fit distributions |
| 4 Fit | `fit_weights.py` | – | `predictions.json` (zero-fit + fitted), `fitted_weights.json` (posterior means: effort α/β, per-category prior strengths, τ, opt-out, lapse), `fit_posterior.json` |
```

Also update the method summary's first paragraph (lines 1–7) to say "whose Monte-Carlo execution over an interpretation lattice × effort grid reproduces the *distribution*…" (one-line touch), and add `pymc` to the install hint if one exists.

- [ ] **Step 6: Full-suite + pipeline smoke test**

Run: `python -m pytest program_synthesis/tests -v`
Expected: all PASS.

Then check `run_pipeline.py` still chains the stages (read it; stage module names unchanged — only outputs differ). If it imports removed symbols (e.g., `POLICY_DISTS_JSONL`), update those references to `CELL_RECORDS_JSONL`.

Optional (needs `ANTHROPIC_API_KEY`, costs API budget — ask the user before running): delete `outputs/programs.jsonl`, `outputs/chart_specs.jsonl` and run `python program_synthesis/run_pipeline.py --limit 3`, then `streamlit run program_synthesis/dashboard.py` and eyeball one item: interpretation table, combo distributions, library source expander, graded (non-point-mass) predicted distributions.

- [ ] **Step 7: Commit**

```bash
git add program_synthesis/README.md program_synthesis/sensitivity.py program_synthesis/tests/test_sensitivity.py
git commit -m "feat(ps): sensitivity sweep, README rewrite for the generative contract"
```
