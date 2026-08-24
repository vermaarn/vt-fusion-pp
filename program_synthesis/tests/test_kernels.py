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
