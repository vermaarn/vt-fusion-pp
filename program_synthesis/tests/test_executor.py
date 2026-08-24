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
