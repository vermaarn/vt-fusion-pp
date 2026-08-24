"""The chart-reading DSL.

A synthesized program is Python source with two top-level definitions:

    POLICIES = {
        "veridical": {"weight": 0.55},
        "rise_onset_as_crossing": {
            "category": "threshold_judgment",   # taxonomy code
            "weight": 0.25,
            "note": "reports onset of the steep rise as the crossing",
        },
        ...
    }

    def program(ctx):
        s = ctx.series("Mandel")
        if ctx.policy == "rise_onset_as_crossing":
            x = ctx.onset_of_rise(s, threshold=6.9)
        else:
            x = ctx.x_where_crosses(s, 6.9)
        return ctx.choose_x(x)

The harness executes `program` once per simulated reader. Each reader has one
active policy (`ctx.policy`) — either "veridical" or one misconception — plus
always-on perceptual noise whose magnitude scales with axis span and gridline
spacing (per Visual Decoding Operators). Pooling readers gives a distribution
over the item's multiple-choice options; the POLICIES weights (LLM-proposed,
optionally refit globally at the taxonomy-category level) mix the per-policy
distributions.

Programs run against a ChartSpec extracted once per image, so all questions on
the same image share one scene representation.
"""

import math
import re
from datetime import datetime

# ---------------------------------------------------------------------------
# Value parsing (chart labels and answer options)
# ---------------------------------------------------------------------------

_DATE_FORMATS = ["%m/%d/%y", "%m/%d/%Y", "%Y-%m-%d", "%b %Y", "%B %Y",
                 "%b %d, %Y", "%B %d, %Y", "%Y", "%b", "%B"]


def parse_scalar(v):
    """Parse a label/option into a comparable number, or None.

    Handles plain numbers, $/%/unit suffixes, comma separators, dates
    (mapped to day ordinals), and 'a - b' ranges (midpoint).
    """
    if v is None:
        return None
    if isinstance(v, (int, float)):
        return float(v)
    s = str(v).strip()
    m = re.fullmatch(r"(-?[\d.,]+)\s*[-–]\s*(-?[\d.,]+)\s*([a-zA-Z%$]*)", s)
    if m:
        a, b = parse_scalar(m.group(1)), parse_scalar(m.group(2))
        if a is not None and b is not None:
            return (a + b) / 2
    cleaned = re.sub(r"[$,%]", "", s)
    m = re.match(r"^(-?\d+(?:\.\d+)?)(?:\s*[a-zA-Z]{0,12})?$", cleaned.strip())
    if m:
        return float(m.group(1))
    for fmt in _DATE_FORMATS:
        try:
            return float(datetime.strptime(s, fmt).toordinal())
        except ValueError:
            continue
    return None


def is_datelike(v):
    s = str(v).strip()
    if re.match(r"^\d{1,2}/\d{1,2}/\d{2,4}$", s):
        return True
    for fmt in ("%b %Y", "%B %Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            datetime.strptime(s, fmt)
            return True
        except ValueError:
            continue
    return False


def year_frac(v):
    """Map a date-like value to (year + fraction-of-year), for comparing
    positions on a time axis. Accepts mm/dd/yy strings, month-year strings,
    day ordinals (from parse_scalar), or plain year numbers (incl. fictional
    years like 2809.3, which stay as-is)."""
    if isinstance(v, (int, float)):
        if v > 300000:  # a day ordinal from parse_scalar
            d = datetime.fromordinal(int(v))
            return d.year + (d.month - 1) / 12 + (d.day - 1) / 365
        return float(v)
    s = str(v).strip()
    m = re.match(r"^(\d{1,2})/(\d{1,2})/(\d{2,4})$", s)
    if m:
        mo, dd, yy = int(m.group(1)), int(m.group(2)), int(m.group(3))
        return yy + (mo - 1) / 12 + (dd - 1) / 365
    n = parse_scalar(s)
    return year_frac(n) if n is not None else None


def year_distance(a, b, mod=100.0):
    """Distance between two year positions, tolerant of century mismatch
    (charts with fictional years like 2809 vs. options like '07/01/09')."""
    d = abs((a % mod) - (b % mod))
    return min(d, mod - d)


_TRUE = {"true", "yes"}
_FALSE = {"false", "no"}
_SKIPLIKE = ("skip", "don't know", "dont know", "cannot", "can't",
             "not enough", "unanswerable", "none of")


# ---------------------------------------------------------------------------
# Chart scene representation
# ---------------------------------------------------------------------------

class Series:
    def __init__(self, d):
        self.name = d.get("name") or ""
        self.mark = d.get("mark") or "line"
        self.stack = d.get("stack")
        self.notes = d.get("notes") or ""
        self.points = []          # [(xnum, ynum, xlabel, yraw)]
        for p in d.get("points", []):
            xl, yr = p.get("x"), p.get("y")
            self.points.append([parse_scalar(xl), parse_scalar(yr), xl, yr])

    def finalize_categorical(self, order):
        """Give categorical x-values ordinal positions from the axis order."""
        for p in self.points:
            if p[0] is None and p[2] is not None:
                key = str(p[2]).strip().lower()
                if key in order:
                    p[0] = float(order[key])
        self.points = [p for p in self.points if p[1] is not None]
        self.points.sort(key=lambda p: (p[0] is None, p[0]))

    @property
    def xs(self):
        return [p[0] for p in self.points if p[0] is not None]

    @property
    def ys(self):
        return [p[1] for p in self.points]


class ChartSpec:
    def __init__(self, d):
        self.chart_type = d.get("chart_type", "unknown")
        self.x_axis = d.get("x_axis") or {}
        self.y_axis = d.get("y_axis") or {}
        self.legend = d.get("legend") or {}
        self.annotations = d.get("annotations") or []
        self.misleaders = d.get("misleaders") or []
        self.table = d.get("table") or []   # rows of {column: value} for tables
        self.series_list = [Series(s) for s in d.get("series", [])]

        order = {}
        cats = self.x_axis.get("categories") or []
        if not cats:
            seen = []
            for s in self.series_list:
                for p in s.points:
                    if p[0] is None and p[2] is not None and p[2] not in seen:
                        seen.append(p[2])
            cats = seen
        self.x_categories = [str(c) for c in cats]
        for i, c in enumerate(self.x_categories):
            order[c.strip().lower()] = i
        for s in self.series_list:
            s.finalize_categorical(order)

    def axis_span(self, axis):
        lo, hi = parse_scalar(axis.get("min")), parse_scalar(axis.get("max"))
        if lo is not None and hi is not None and hi > lo:
            return lo, hi
        ys = [y for s in self.series_list for y in s.ys]
        xs = [x for s in self.series_list for x in s.xs]
        vals = ys if axis is self.y_axis else xs
        if not vals:
            return 0.0, 1.0
        lo, hi = min(vals), max(vals)
        return lo, (hi if hi > lo else lo + 1.0)

    def tick_gap(self, axis):
        ticks = sorted(t for t in (parse_scalar(t) for t in axis.get("ticks", []))
                       if t is not None)
        if len(ticks) >= 2:
            return min(b - a for a, b in zip(ticks, ticks[1:]) if b > a)
        lo, hi = self.axis_span(axis)
        return (hi - lo) / 10.0


class ProgramError(Exception):
    """Raised when an operator cannot proceed (missing series, empty data)."""


# ---------------------------------------------------------------------------
# The execution context: one simulated reader on one item
# ---------------------------------------------------------------------------

class Ctx:
    """Operator library bound to (chart, item, one simulated reader).

    `policy` is "veridical" or one misconception policy name from the
    program's POLICIES dict. `rng` is a random.Random; `noise_scale`
    multiplies all perceptual noise (sampled per reader by the harness).
    """

    def __init__(self, chart: ChartSpec, options, rng, policy="veridical",
                 noise_scale=1.0, correct_answer=None):
        self.chart = chart
        self.options = [str(o) for o in options]
        self.rng = rng
        self.policy = policy
        self.noise_scale = noise_scale
        self.correct_answer = correct_answer
        ylo, yhi = chart.axis_span(chart.y_axis)
        xlo, xhi = chart.axis_span(chart.x_axis)
        self._y_sigma = 0.02 * (yhi - ylo) * noise_scale
        self._x_sigma = 0.18 * chart.tick_gap(chart.x_axis) * noise_scale

    # -- noise ------------------------------------------------------------
    def _noisy(self, v, sigma):
        return v + self.rng.gauss(0.0, sigma)

    def noisy_y(self, v):
        """Apply reader-level perceptual noise to a y-space value."""
        return self._noisy(v, self._y_sigma)

    def noisy_x(self, v):
        """Apply gridline-spacing-scaled noise to an x-space position."""
        return self._noisy(v, self._x_sigma)

    # -- scene access -----------------------------------------------------
    def series(self, name=None):
        sl = self.chart.series_list
        if not sl:
            raise ProgramError("chart has no series")
        if name is None:
            return sl[0]
        key = str(name).strip().lower()
        for s in sl:
            if s.name.strip().lower() == key:
                return s
        for label, target in self.chart.legend.items():
            if str(label).strip().lower() == key:
                return self.series(target)
        for s in sl:
            if key in s.name.strip().lower() or s.name.strip().lower() in key:
                return s
        raise ProgramError(f"series {name!r} not found")

    def series_names(self):
        return [s.name for s in self.chart.series_list]

    def categories(self):
        return list(self.chart.x_categories)

    def x_of(self, label):
        v = parse_scalar(label)
        if v is not None and not self.chart.x_categories:
            return v
        key = str(label).strip().lower()
        for i, c in enumerate(self.chart.x_categories):
            if c.strip().lower() == key or key in c.strip().lower():
                return float(i)
        if v is not None:
            return v
        raise ProgramError(f"x label {label!r} not found")

    def x_label(self, xnum):
        """Nearest x label/date for a numeric x position."""
        if self.chart.x_categories:
            i = int(round(xnum))
            i = max(0, min(len(self.chart.x_categories) - 1, i))
            return self.chart.x_categories[i]
        return xnum

    # -- core decoding operators -----------------------------------------
    def value_at(self, s, x, noisy=True):
        """Read series value at x (interpolating), with perceptual noise."""
        x = self.x_of(x) if not isinstance(x, (int, float)) else float(x)
        pts = [(p[0], p[1]) for p in s.points if p[0] is not None]
        if not pts:
            raise ProgramError(f"series {s.name!r} has no positioned points")
        pts.sort()
        if x <= pts[0][0]:
            v = pts[0][1]
        elif x >= pts[-1][0]:
            v = pts[-1][1]
        else:
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                if x0 <= x <= x1:
                    t = 0.0 if x1 == x0 else (x - x0) / (x1 - x0)
                    v = y0 + t * (y1 - y0)
                    break
        return self.noisy_y(v) if noisy else v

    def x_where_crosses(self, s, threshold, direction="above", which="first"):
        """x where the series first/last crosses a threshold (veridical)."""
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if not pts:
            raise ProgramError("no positioned points")
        hits = []
        above = lambda y: y > threshold if direction == "above" else y < threshold
        prev = pts[0]
        if above(prev[1]):
            hits.append(prev[0])
        for cur in pts[1:]:
            if above(cur[1]) and not above(prev[1]):
                y0, y1 = prev[1], cur[1]
                t = 0.5 if y1 == y0 else (threshold - y0) / (y1 - y0)
                hits.append(prev[0] + t * (cur[0] - prev[0]))
            prev = cur
        if not hits:
            raise ProgramError("series never crosses threshold")
        x = hits[0] if which == "first" else hits[-1]
        return self.noisy_x(x)

    def argmax(self, s):
        return self.noisy_x(max(s.points, key=lambda p: p[1])[0] or 0.0)

    def argmin(self, s):
        return self.noisy_x(min(s.points, key=lambda p: p[1])[0] or 0.0)

    def max_value(self, s):
        return self.noisy_y(max(s.ys))

    def min_value(self, s):
        return self.noisy_y(min(s.ys))

    def window(self, s, x0, x1):
        """A sub-series restricted to x in [x0, x1] (labels or numbers)."""
        x0, x1 = self.x_of(x0), self.x_of(x1)
        if x0 > x1:
            x0, x1 = x1, x0
        sub = Series({"name": s.name, "mark": s.mark})
        sub.points = [p for p in s.points
                      if p[0] is not None and x0 - 1e-9 <= p[0] <= x1 + 1e-9]
        if not sub.points:
            raise ProgramError("empty window")
        return sub

    def change(self, s, x0, x1):
        """Signed change in value from x0 to x1 (each read with noise)."""
        return self.value_at(s, x1) - self.value_at(s, x0)

    def trend(self, s, flat_frac=0.06):
        """'increasing' / 'decreasing' / 'constant' over the series extent.

        A net change below flat_frac of the y-axis span reads as constant —
        the veridical judgment is about values, not rendered slope.
        """
        ys = s.ys
        if len(ys) < 2:
            raise ProgramError("trend needs 2+ points")
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        net = self.noisy_y(ys[-1]) - self.noisy_y(ys[0])
        if abs(net) < flat_frac * (yhi - ylo):
            return "constant"
        return "increasing" if net > 0 else "decreasing"

    def visual_trend(self, s, flat_slope=0.08):
        """Trend as judged from rendered slope at the drawn axis scale —
        an inappropriate-scale-range misconception: a real increase squashed
        by a large axis range looks constant."""
        ys, xs = s.ys, s.xs
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        xlo, xhi = self.chart.axis_span(self.chart.x_axis)
        rise = (ys[-1] - ys[0]) / max(yhi - ylo, 1e-9)
        run = (xs[-1] - xs[0]) / max(xhi - xlo, 1e-9) if xs else 1.0
        slope = rise / max(run, 1e-9)
        if abs(slope) < flat_slope:
            return "constant"
        return "increasing" if slope > 0 else "decreasing"

    def aggregate(self, s, fn="mean"):
        ys = s.ys
        if not ys:
            raise ProgramError("empty series")
        v = {"mean": lambda: sum(ys) / len(ys), "sum": lambda: sum(ys),
             "max": lambda: max(ys), "min": lambda: min(ys)}[fn]()
        return self.noisy_y(v)

    def count_where(self, s, pred):
        """Count points where pred(x, y) holds; each y is read with noise."""
        n = 0
        for p in s.points:
            if pred(p[0], self.noisy_y(p[1])):
                n += 1
        return n

    def stacked_value(self, s):
        """Veridical stacked-segment values: segment length, not boundary.

        Returns a Series of segment lengths for stacked marks (the spec's
        per-series points already hold segment values if perception extracted
        them as such; `notes` may say 'cumulative', in which case differences
        against the series below the stack are needed via stacked_top).
        """
        return s

    def stacked_top(self, s, below=None):
        """Misconception: read a stacked segment's cumulative top boundary as
        its value. `below` = list of series stacked underneath."""
        below = below or []
        sub = Series({"name": s.name, "mark": s.mark})
        for p in s.points:
            total = p[1] or 0.0
            for b in below:
                try:
                    total += b.points[[q[2] for q in b.points].index(p[2])][1]
                except (ValueError, IndexError):
                    pass
            sub.points.append([p[0], total, p[2], total])
        return sub

    def axis_fraction(self, s, x):
        """Misconception helper: a value's height as a fraction of the drawn
        axis, taking a truncated axis at face value. Returns the value the
        reader *believes* they see if the axis started at zero."""
        v = self.value_at(s, x)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        return (v - ylo) / max(yhi - ylo, 1e-9) * yhi

    def onset_of_rise(self, s, threshold=None, steep_frac=0.15):
        """Misconception helper: x where the steep climb begins (readers
        report this instead of the actual threshold crossing)."""
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if len(pts) < 2:
            raise ProgramError("need 2+ points")
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max(yhi - ylo, 1e-9)
        gaps = [(x1 - x0) or 1e-9 for (x0, _), (x1, _) in zip(pts, pts[1:])]
        med_gap = sorted(gaps)[len(gaps) // 2]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            slope = (y1 - y0) / span / max((x1 - x0) / med_gap, 1e-9)
            if slope > steep_frac and (threshold is None or y1 >= (threshold if threshold else 0)):
                return self.noisy_x(x0)
        return self.argmax(s)

    def bias_x(self, x, ticks=0.5):
        """Shift an x position by a fraction of the gridline gap (late/early
        interpolation under sparse gridlines; negative = earlier)."""
        return x + ticks * self.chart.tick_gap(self.chart.x_axis)

    def adjacent_x(self, x, step=1):
        """Misconception helper: slip to a neighboring category/tick."""
        if self.chart.x_categories:
            i = int(round(x)) + step
            return float(max(0, min(len(self.chart.x_categories) - 1, i)))
        return x + step * self.chart.tick_gap(self.chart.x_axis)

    def other_series(self, s):
        """Misconception helper: the wrong series (legend-mapping slip)."""
        others = [t for t in self.chart.series_list if t.name != s.name]
        if not others:
            return s
        return self.rng.choice(others)

    def table_value(self, row_key, col_key):
        """Look up a cell in a table chart by fuzzy row/column match."""
        rk, ck = str(row_key).strip().lower(), str(col_key).strip().lower()
        for row in self.chart.table:
            label = str(row.get("row") or row.get("label") or
                        next(iter(row.values()), "")).strip().lower()
            if rk in label or label in rk:
                for k, v in row.items():
                    if ck in str(k).strip().lower():
                        num = parse_scalar(v)
                        return self.noisy_y(num) if num is not None else v
        raise ProgramError(f"table cell ({row_key!r}, {col_key!r}) not found")

    # -- answer selection -------------------------------------------------
    def _numeric_options(self):
        out = []
        for o in self.options:
            v = parse_scalar(o)
            if v is not None:
                out.append((o, v))
        return out

    def choose_value(self, v):
        """Snap a numeric result to the nearest numeric option."""
        nums = self._numeric_options()
        if not nums:
            raise ProgramError("no numeric options to snap to")
        return min(nums, key=lambda ov: abs(ov[1] - v))[0]

    def choose_x(self, xnum):
        """Snap an x position to the option naming the nearest x label/date."""
        if self.chart.x_categories:
            label = str(self.x_label(xnum)).strip().lower()
            for o in self.options:
                if o.strip().lower() == label:
                    return o
            for o in self.options:
                if label in o.strip().lower() or o.strip().lower() in label:
                    return o
        datelike = [o for o in self.options if is_datelike(o)]
        if datelike:
            xf = year_frac(xnum)
            cands = [(o, year_frac(o)) for o in datelike]
            cands = [(o, v) for o, v in cands if v is not None]
            if cands and xf is not None:
                return min(cands, key=lambda ov: year_distance(ov[1], xf))[0]
        nums = [(o, parse_scalar(o)) for o in self.options]
        nums = [(o, v) for o, v in nums if v is not None]
        if nums:
            return min(nums, key=lambda ov: abs(ov[1] - xnum))[0]
        raise ProgramError("no option matches an x position")

    def choose_category(self, name):
        key = str(name).strip().lower()
        for o in self.options:
            if o.strip().lower() == key:
                return o
        for o in self.options:
            if key in o.strip().lower() or o.strip().lower() in key:
                return o
        raise ProgramError(f"no option matches category {name!r}")

    def choose_bool(self, b):
        want = _TRUE if b else _FALSE
        for o in self.options:
            head = o.strip().lower().split(",")[0].split(".")[0]
            if head in want or any(head.startswith(w) for w in want):
                return o
        raise ProgramError("no boolean option found")

    def choose_option(self, label):
        return self.choose_category(label)

    def unanswerable(self):
        """Pick the 'Skip'/'Don't know'/'Cannot tell' style option."""
        for o in self.options:
            if any(k in o.strip().lower() for k in _SKIPLIKE):
                return o
        return self.rng.choice(self.options)

    def guess(self):
        return self.rng.choice(self.options)
