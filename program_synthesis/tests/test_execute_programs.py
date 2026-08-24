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
