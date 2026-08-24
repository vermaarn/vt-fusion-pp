"""Synthetic charts/items used across executor/dsl/fit tests."""


def line_chart_spec():
    """Two-series line chart. Mandel is flat, jumps steeply at x=4 (the
    onset_of_rise), and crosses 6.9 near x=7.1 — so the onset misconception
    lands on option "4" while the deliberate crossing lands on "7".
    Ticks every 2."""
    return {
        "chart_type": "line",
        "x_axis": {"kind": "linear", "min": "0", "max": "10",
                   "ticks": ["0", "2", "4", "6", "8", "10"]},
        "y_axis": {"kind": "linear", "min": "0", "max": "10",
                   "ticks": ["0", "2", "4", "6", "8", "10"]},
        "legend": {},
        "series": [
            {"name": "Mandel", "mark": "line", "color": "blue",
             "points": [{"x": "0", "y": "4"}, {"x": "2", "y": "4"},
                        {"x": "4", "y": "4"}, {"x": "5", "y": "6"},
                        {"x": "6", "y": "6.5"}, {"x": "7", "y": "6.8"},
                        {"x": "8", "y": "7.5"}, {"x": "10", "y": "8"}]},
            {"name": "Rowan", "mark": "line", "color": "light blue",
             "points": [{"x": "0", "y": "6"}, {"x": "2", "y": "6.5"},
                        {"x": "4", "y": "8"}, {"x": "6", "y": "8.5"},
                        {"x": "8", "y": "8.8"}, {"x": "10", "y": "9"}]},
        ],
        "annotations": [], "misleaders": [], "table": [],
    }


def crossing_item():
    return {"item_id": "test-item-1",
            "question": "When does Mandel first exceed 6.9?",
            "options": ["4", "7", "9", "Cannot tell"],
            "correct_answer": "7"}


CROSSING_PROGRAM = '''
def program(ctx):
    q = ctx.sample_interpretation({
        "crossing": 0.75,
        "onset_of_rise": ctx.prior("threshold_judgment"),
    })
    s = ctx.bind_legend("Mandel")
    if q == "crossing":
        x = ctx.perceive_crossing(s, 6.9)
    else:
        x = ctx.onset_of_rise(s)
    return ctx.respond_x(x)
'''
