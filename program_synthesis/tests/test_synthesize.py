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
    assert "POLICIES" not in sp.SynthesisOut.model_fields["program_source"].description
