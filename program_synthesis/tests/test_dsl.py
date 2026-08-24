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
