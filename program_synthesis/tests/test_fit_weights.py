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
