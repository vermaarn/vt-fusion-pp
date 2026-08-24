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
