import sensitivity
from tests.helpers import line_chart_spec, crossing_item, CROSSING_PROGRAM


def test_scaled_execution_changes_distribution_smoothly():
    dists = sensitivity.sweep_one_item(
        CROSSING_PROGRAM, line_chart_spec(), crossing_item(),
        "J_MAX", factors=(0.5, 1.0, 2.0), n=25, seed=2)
    assert set(dists) == {0.5, 1.0, 2.0}
    # more budget -> more mass on the correct answer, monotone-ish
    assert dists[2.0]["7"] >= dists[0.5]["7"] - 0.05
