from dsl import resolve_library_source, library_hash
from tests.helpers import CROSSING_PROGRAM


def test_includes_called_ops_and_kernels():
    src = resolve_library_source(CROSSING_PROGRAM)
    for needle in ["def perceive_crossing", "def onset_of_rise",
                   "def bind_legend", "def respond_x",
                   "def sample_interpretation",
                   "def read_sigma", "def shrink_to_landmark",
                   "class Estimate", "class Budget", "class Prior",
                   "def interp_probs", "def option_probs"]:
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


def test_complex_deps_bind_legend_and_perceive_area():
    """Stronger test: bind_legend -> series, perceive_area -> read_sigma."""
    program = '''def program(ctx):
    s = ctx.bind_legend("Mandel")
    return ctx.respond_value(ctx.perceive_area(s))
'''
    src = resolve_library_source(program)
    assert "def series(" in src, "series method not in resolved source"
    assert "def read_sigma" in src, "read_sigma function not in resolved source"
