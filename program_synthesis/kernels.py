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
