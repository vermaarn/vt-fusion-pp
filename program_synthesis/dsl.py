"""The chart-reading DSL: a probabilistic language-of-thought operator
library.

A synthesized program is Python source with ONE top-level definition:

    def program(ctx):
        q = ctx.sample_interpretation({
            "crossing": 0.75,                               # deliberate parse
            "onset_of_rise": ctx.prior("threshold_judgment"),  # misconception
        })
        s = ctx.bind_legend("Mandel")       # swap errors emerge here
        if q == "crossing":
            x = ctx.perceive_crossing(s, 6.9)
        else:
            x = ctx.onset_of_rise(s)
        return ctx.respond_x(x)

Every simulated reader runs the SAME program. Misconception mass comes from
sample_interpretation (shallow parses tied to taxonomy codes, suppressed by
effort); near-miss mass from channel/Weber perceptual noise under a
precision budget (kernels.py); swap errors from bind_legend; opt-outs and
graded spreading from the response layer (response.py). There are no
policies and no per-reader branching except on sampled interpretations and
on Estimate.sample() draws.
"""

import math
import re
from datetime import datetime

import config
from kernels import Estimate, Prior, Budget, read_sigma, shrink_to_landmark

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


# ---------------------------------------------------------------------------
# Chart scene representation
# ---------------------------------------------------------------------------

class Series:
    def __init__(self, d):
        self.name = d.get("name") or ""
        self.mark = d.get("mark") or "line"
        self.stack = d.get("stack")
        self.notes = d.get("notes") or ""
        self.color = d.get("color") or ""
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

    forced: interpretation choices by call order (from the lattice
    enumerator). effort/mult/total_cost parameterize the precision budget.
    meter=True runs for lattice discovery / cost metering: unforced
    interpretation sites default to their first hypothesis and set
    needs_choice. noise=False computes sigmas but adds no random offsets.
    """

    def __init__(self, chart, options, rng, forced=(), effort=0.5, mult=1.0,
                 total_cost=3.0, meter=False, noise=True):
        self.chart = chart
        self.options = [str(o) for o in options]
        self.rng = rng
        self.forced = list(forced)
        self.meter = meter
        self.noise = noise
        self.budget = Budget(effort, mult, total_cost)
        self.interp_calls = []
        self.needs_choice = None
        self.recorded = None
        self.responded = False
        self._ylm = [t for t in (parse_scalar(t)
                                 for t in chart.y_axis.get("ticks", []))
                     if t is not None]
        self._xlm = [t for t in (parse_scalar(t)
                                 for t in chart.x_axis.get("ticks", []))
                     if t is not None]

    # -- interpretation (PLoT layer) ---------------------------------------
    def prior(self, code, base=None):
        return Prior(code, base)

    def sample_interpretation(self, hypotheses):
        idx = len(self.interp_calls)
        names = list(hypotheses)
        spec = {n: (h.to_spec() if isinstance(h, Prior) else float(h))
                for n, h in hypotheses.items()}
        self.interp_calls.append({"names": names, "spec": spec})
        if idx < len(self.forced):
            choice = self.forced[idx]
            if choice not in names:
                raise ProgramError(
                    f"interpretation site {idx} has no hypothesis {choice!r}")
            return choice
        if self.meter:
            if self.needs_choice is None:
                self.needs_choice = idx
            return names[0]
        raise ProgramError(f"unforced interpretation site {idx}")

    # -- internal noise plumbing -------------------------------------------
    def _estimate(self, value, sigma, kind, landmarks=None):
        v = float(value)
        if self.noise and sigma > 0:
            v += self.rng.gauss(0.0, sigma)
        if landmarks:
            v = shrink_to_landmark(v, sigma, landmarks)
        return Estimate(v, sigma, kind)

    def _y_read(self, value, cost=None, channel="position"):
        self.budget.debit(config.COSTS["read"] if cost is None else cost)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        sigma = read_sigma(channel, value, yhi - ylo, self.budget.j_eff)
        return self._estimate(value, sigma, "value", self._ylm)

    def _x_read(self, value, cost=None):
        self.budget.debit(config.COSTS["feature"] if cost is None else cost)
        gap = self.chart.tick_gap(self.chart.x_axis)
        sigma = read_sigma("position", gap, gap, self.budget.j_eff)
        return self._estimate(value, sigma, "x", self._xlm or None)

    # -- exact scene access (cost 0) ---------------------------------------
    def series(self, name=None):
        sl = self.chart.series_list
        if not sl:
            raise ProgramError("chart has no series")
        if name is None:
            if len(sl) > 1:
                raise ProgramError("multiple series; use bind_legend(name)")
            return sl[0]
        key = str(name).strip().lower()
        for s in sl:
            if s.name.strip().lower() == key:
                return s
        for label, target in self.chart.legend.items():
            if str(label).strip().lower() == key:
                return self.series(target)
        raise ProgramError(f"series {name!r} not found (use bind_legend for "
                           "fuzzy binding)")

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
        if self.chart.x_categories:
            i = int(round(xnum))
            i = max(0, min(len(self.chart.x_categories) - 1, i))
            return self.chart.x_categories[i]
        return xnum

    def _value_at_raw(self, s, x):
        x = self.x_of(x) if not isinstance(x, (int, float)) else float(x)
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if not pts:
            raise ProgramError(f"series {s.name!r} has no positioned points")
        if x <= pts[0][0]:
            return pts[0][1]
        if x >= pts[-1][0]:
            return pts[-1][1]
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            if x0 <= x <= x1:
                t = 0.0 if x1 == x0 else (x - x0) / (x1 - x0)
                return y0 + t * (y1 - y0)
        return pts[-1][1]

    # -- perceptual reads ----------------------------------------------------
    def perceive_value(self, s, x):
        """Read the series value at x: position on a common scale — the most
        accurate encoding channel (Cleveland & McGill 1984)."""
        return self._y_read(self._value_at_raw(s, x))

    def perceive_length(self, s, x):
        """Read a bar/segment length without a common baseline — noisier
        channel than position."""
        return self._y_read(self._value_at_raw(s, x), channel="length")

    def perceive_slope(self, s, x0, x1):
        """Judge the rendered slope between x0 and x1 (angle channel) at the
        DRAWN axis scale — inherits inappropriate-scale distortion."""
        self.budget.debit(config.COSTS["feature"])
        x0n, x1n = self.x_of(x0), self.x_of(x1)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        xlo, xhi = self.chart.axis_span(self.chart.x_axis)
        rise = (self._value_at_raw(s, x1n) - self._value_at_raw(s, x0n)) \
            / max(yhi - ylo, 1e-9)
        run = (x1n - x0n) / max(xhi - xlo, 1e-9)
        slope = rise / max(abs(run), 1e-9)
        sigma = read_sigma("slope", slope, 2.0, self.budget.j_eff)
        return self._estimate(slope, sigma, "value")

    def perceive_area(self, s):
        """Judge total area (sum of values): area channel with Stevens
        compression — large areas are underestimated."""
        self.budget.debit(config.COSTS["read"])
        total = sum(s.ys)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max((yhi - ylo) * max(len(s.ys), 1), 1e-9)
        compressed = span * (max(total, 0.0) / span) ** config.STEVENS_AREA
        sigma = read_sigma("area", total, span, self.budget.j_eff)
        return self._estimate(compressed, sigma, "value")

    def perceive_crossing(self, s, threshold, direction="above", which="first"):
        """x where the series first/last crosses a threshold — the deliberate,
        expensive read (locate threshold, scan, interpolate)."""
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if not pts:
            raise ProgramError("no positioned points")
        above = (lambda y: y > threshold) if direction == "above" \
            else (lambda y: y < threshold)
        hits = []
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
        return self._x_read(x, cost=config.COSTS["crossing"])

    def find_extremum(self, s, mode="max"):
        """x of the max/min — visual pop-out search: cheap and reliable."""
        pick = max if mode == "max" else min
        x = pick(s.points, key=lambda p: p[1])[0] or 0.0
        return self._x_read(x, cost=config.COSTS["feature"])

    def onset_of_rise(self, s, threshold=None, steep_frac=0.15):
        """x where the steep climb begins — the cheap, shallow feature a
        satisficing reader takes instead of the true crossing."""
        pts = sorted((p[0], p[1]) for p in s.points if p[0] is not None)
        if len(pts) < 2:
            raise ProgramError("need 2+ points")
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max(yhi - ylo, 1e-9)
        gaps = [(x1 - x0) or 1e-9 for (x0, _), (x1, _) in zip(pts, pts[1:])]
        med_gap = sorted(gaps)[len(gaps) // 2]
        x = None
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            slope = (y1 - y0) / span / max((x1 - x0) / med_gap, 1e-9)
            if slope > steep_frac and (threshold is None or y1 >= threshold):
                x = x0
                break
        if x is None:
            x = max(pts, key=lambda p: p[1])[0]
        return self._x_read(x, cost=config.COSTS["feature"])

    def gist_trend(self, s):
        """Ensemble read of the overall trend — fast, cheap, accurate for
        the aggregate (Ariely 2001), blind to individual points."""
        self.budget.debit(config.COSTS["gist"])
        ys = s.ys
        if len(ys) < 2:
            raise ProgramError("trend needs 2+ points")
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        span = max(yhi - ylo, 1e-9)
        net = (ys[-1] - ys[0]) / span
        sigma = read_sigma("position", span * 0.1, span, self.budget.j_eff) / span
        import math as _m
        z_up = (net - 0.03) / max(sigma, 1e-9)
        z_dn = (-net - 0.03) / max(sigma, 1e-9)
        p_up = 0.5 * (1 + _m.erf(z_up / _m.sqrt(2)))
        p_dn = 0.5 * (1 + _m.erf(z_dn / _m.sqrt(2)))
        p_flat = max(1.0 - p_up - p_dn, 0.0)
        tot = p_up + p_dn + p_flat
        return Estimate(
            max((("increasing", p_up), ("decreasing", p_dn),
                 ("constant", p_flat)), key=lambda kv: kv[1])[0],
            0.0, "category",
            probs={"increasing": p_up / tot, "decreasing": p_dn / tot,
                   "constant": p_flat / tot})

    def gist_mean(self, s):
        """Ensemble mean — cheap and surprisingly accurate."""
        ys = s.ys
        if not ys:
            raise ProgramError("empty series")
        return self._y_read(sum(ys) / len(ys), cost=config.COSTS["gist"])

    def gist_span(self, s):
        """Ensemble range (max - min)."""
        ys = s.ys
        if not ys:
            raise ProgramError("empty series")
        return self._y_read(max(ys) - min(ys), cost=config.COSTS["gist"])

    def count_where(self, s, pred):
        """Count points where pred(x, y_estimate) holds: exact by
        subitizing up to 4, ANS-noisy beyond (Weber ~0.2)."""
        self.budget.debit(config.COSTS["read"]
                          * max(len(s.points) / 4.0, 1.0))
        n = 0
        for p in s.points:
            y = p[1]
            if self.noise:
                ylo, yhi = self.chart.axis_span(self.chart.y_axis)
                y += self.rng.gauss(0.0, read_sigma("position", y, yhi - ylo,
                                                    self.budget.j_eff))
            if pred(p[0], y):
                n += 1
        sigma = 0.0 if n <= 4 else 0.2 * n
        return self._estimate(n, sigma, "count")

    def perceive_cell(self, row_key, col_key):
        """Table/map cell lookup with position-channel noise."""
        rk = str(row_key).strip().lower()
        ck = str(col_key).strip().lower()
        for row in self.chart.table:
            label = str(row.get("row") or row.get("label")
                        or next(iter(row.values()), "")).strip().lower()
            if rk in label or label in rk:
                for k, v in row.items():
                    if ck in str(k).strip().lower():
                        num = parse_scalar(v)
                        if num is None:
                            self.budget.debit(config.COSTS["read"])
                            return Estimate(str(v), 0.0, "category",
                                            probs={str(v): 1.0})
                        return self._y_read(num)
        raise ProgramError(f"table cell ({row_key!r}, {col_key!r}) not found")

    def axis_fraction(self, s, x):
        """Truncated-axis misreading: the value's drawn height taken as a
        fraction of a zero-based axis."""
        est = self.perceive_value(s, x)
        ylo, yhi = self.chart.axis_span(self.chart.y_axis)
        frac = (est.value - ylo) / max(yhi - ylo, 1e-9) * yhi
        return Estimate(frac, est.sigma, "value")

    def stacked_top(self, s, below=None):
        """The cumulative top boundary of a stacked segment as a Series —
        used by 'cumulative_top' encoding interpretations."""
        self.budget.debit(config.COSTS["read"])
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

    # -- binding and working memory ------------------------------------------
    def bind_legend(self, name):
        """Resolve a name to a series by noisy cue matching: swap
        probability rises with the number of competing series and their cue
        similarity (Bays et al. 2024, feature binding)."""
        target = self.series(name)
        others = [s for s in self.chart.series_list if s.name != target.name]
        if not others or not self.noise:
            return target
        def similar(a, b):
            ca, cb = a.color.strip().lower(), b.color.strip().lower()
            return bool(ca and cb and (ca in cb or cb in ca))
        p_swap = min(sum(config.SWAP_BASE
                         * (config.SWAP_SIMILARITY_BOOST
                            if similar(target, o) else 1.0)
                         for o in others), config.SWAP_CAP)
        if self.rng.random() < p_swap:
            weights = [config.SWAP_SIMILARITY_BOOST
                       if similar(target, o) else 1.0 for o in others]
            r = self.rng.random() * sum(weights)
            acc = 0.0
            for o, w in zip(others, weights):
                acc += w
                if r <= acc:
                    return o
        return target

    def hold(self, est):
        """Keep an intermediate Estimate in working memory: it degrades on
        every subsequent operation."""
        self.budget.debit(config.COSTS["hold"])
        self.budget.register_hold(est)
        return est

    # -- transformations -------------------------------------------------------
    def _as_est(self, v, ctxname):
        if not isinstance(v, Estimate):
            raise ProgramError(f"{ctxname} needs an Estimate from a "
                               "perceive_*/gist_*/transform operator")
        return v

    def compare(self, a, b):
        """Signal-detection comparison of two Estimates."""
        import math as _m
        a, b = self._as_est(a, "compare"), self._as_est(b, "compare")
        self.budget.debit(config.COSTS["transform"])
        sd = max((a.sigma ** 2 + b.sigma ** 2) ** 0.5, 1e-9)
        z = (float(a.value) - float(b.value)) / sd
        p_greater = 0.5 * (1 + _m.erf(z / _m.sqrt(2)))
        label = "greater" if p_greater >= 0.5 else "less"
        return Estimate(label, 0.0, "bool",
                        probs={"greater": p_greater, "less": 1 - p_greater})

    def _arith(self, a, b, fn, extra_rel=0.0):
        a, b = self._as_est(a, "arithmetic"), self._as_est(b, "arithmetic")
        self.budget.debit(config.COSTS["transform"])
        v = fn(float(a.value), float(b.value))
        sigma = (a.sigma ** 2 + b.sigma ** 2) ** 0.5 + extra_rel * abs(v)
        return Estimate(v, sigma, "value")

    def add(self, a, b):
        return self._arith(a, b, lambda x, y: x + y)

    def subtract(self, a, b):
        return self._arith(a, b, lambda x, y: x - y)

    def ratio(self, a, b):
        """Mental division — hardest arithmetic, extra multiplicative noise."""
        return self._arith(a, b, lambda x, y: x / y if y else float("inf"),
                           extra_rel=0.05)

    # -- response ---------------------------------------------------------------
    def _respond(self, est, kind):
        est = self._as_est(est, f"respond_{kind}") \
            if not isinstance(est, Estimate) else est
        if kind in ("x", "value") and est.probs is None:
            est.kind = kind
        self.recorded = est
        self.responded = True
        return est

    def respond_value(self, est):
        return self._respond(est, "value")

    def respond_x(self, est):
        return self._respond(est, "x")

    def respond_category(self, est):
        if not isinstance(est, Estimate):
            est = Estimate(str(est), 0.0, "category", probs={str(est): 1.0})
        est.kind = "category"
        return self._respond(est, "category")

    def respond_bool(self, est, true_if=None):
        """Answer a yes/no question. `true_if` maps a compare() estimate's
        labels to truth: respond_bool(ctx.compare(a, b), true_if="greater")
        means 'yes iff a > b'."""
        if not isinstance(est, Estimate):
            label = "true" if est else "false"
            est = Estimate(label, 0.0, "bool", probs={label: 1.0})
        elif true_if is not None and est.probs is not None:
            p_true = est.probs.get(true_if, 0.0)
            est = Estimate("true" if p_true >= 0.5 else "false", 0.0, "bool",
                           probs={"true": p_true, "false": 1.0 - p_true})
        est.kind = "bool"
        return self._respond(est, "bool")


# ---------------------------------------------------------------------------
# Self-contained program records: resolve the library source a program uses
# ---------------------------------------------------------------------------

import ast as _ast
import hashlib as _hashlib
import inspect as _inspect

import kernels as _kernels

# Kernel-level dependencies of each Ctx operator (beyond other Ctx methods).
_KERNEL_DEPS = {
    "sample_interpretation": [_kernels.Prior, _kernels.interp_probs],
    "prior": [_kernels.Prior],
    "_estimate": [_kernels.Estimate, _kernels.shrink_to_landmark],
    "_y_read": [_kernels.read_sigma, _kernels.Budget],
    "_x_read": [_kernels.read_sigma, _kernels.Budget],
    "hold": [_kernels.Budget],
    "bind_legend": [],
    "compare": [_kernels.Estimate],
    "perceive_slope": [_kernels.read_sigma],
    "perceive_area": [_kernels.read_sigma],
    "gist_trend": [_kernels.read_sigma],
    "count_where": [_kernels.read_sigma],
}

# Ctx-internal helpers each public operator relies on.
_CTX_DEPS = {
    "perceive_value": ["_y_read", "_value_at_raw", "_estimate"],
    "perceive_length": ["_y_read", "_value_at_raw", "_estimate"],
    "perceive_slope": ["_value_at_raw", "_estimate"],
    "perceive_area": ["_estimate"],
    "perceive_crossing": ["_x_read", "_estimate"],
    "find_extremum": ["_x_read", "_estimate"],
    "onset_of_rise": ["_x_read", "_estimate"],
    "gist_mean": ["_y_read", "_estimate"],
    "gist_span": ["_y_read", "_estimate"],
    "gist_trend": [],
    "count_where": ["_estimate"],
    "perceive_cell": ["_y_read", "_estimate"],
    "axis_fraction": ["perceive_value"],
    "stacked_top": [],
    "add": ["_arith", "_as_est"],
    "subtract": ["_arith", "_as_est"],
    "ratio": ["_arith", "_as_est"],
    "compare": ["_as_est"],
    "respond_value": ["_respond"],
    "respond_x": ["_respond"],
    "respond_category": ["_respond"],
    "respond_bool": ["_respond"],
    "hold": [],
    "bind_legend": ["series"],
    "sample_interpretation": [],
    "prior": [],
    "series": [], "series_names": [], "categories": [],
    "x_of": [], "x_label": [],
}


def _called_ops(program_source):
    ops = set()
    try:
        tree = _ast.parse(program_source)
    except SyntaxError:
        return ops
    for node in _ast.walk(tree):
        if (isinstance(node, _ast.Attribute)
                and isinstance(node.value, _ast.Name)
                and node.value.id == "ctx"):
            ops.add(node.attr)
    return ops


def resolve_library_source(program_source):
    """Ordered source of every operator the program calls, transitively
    including Ctx helpers and kernel functions — the program plus this block
    is a complete, runnable probabilistic model."""
    frontier = sorted(op for op in _called_ops(program_source)
                      if op in _CTX_DEPS)
    ctx_ops, seen = [], set()
    while frontier:
        op = frontier.pop(0)
        if op in seen:
            continue
        seen.add(op)
        ctx_ops.append(op)
        frontier.extend(d for d in _CTX_DEPS.get(op, ()) if d not in seen)

    kernel_objs, kseen = [], set()
    for op in ctx_ops:
        for obj in _KERNEL_DEPS.get(op, ()):
            if obj.__name__ not in kseen:
                kseen.add(obj.__name__)
                kernel_objs.append(obj)
    # Estimate/Budget are load-bearing for any program; always include them.
    for obj in (_kernels.Estimate, _kernels.Budget, _kernels.Prior):
        if obj.__name__ not in kseen:
            kseen.add(obj.__name__)
            kernel_objs.append(obj)

    parts = ["# --- resolved operator library (auto-generated) ---"]
    for obj in kernel_objs:
        parts.append(_inspect.getsource(obj))
    for op in ctx_ops:
        fn = getattr(Ctx, op, None)
        if fn is not None:
            parts.append(_inspect.getsource(fn))

    respond_ops = {"respond_x", "respond_value", "respond_category",
                   "respond_bool"}
    if respond_ops & set(ctx_ops):
        import response  # lazy: response imports dsl, avoid a module cycle
        parts.append("# response layer (applied at mix time):")
        parts.append(_inspect.getsource(response.option_probs))
    return "\n".join(parts)


def library_hash(resolved_source):
    return _hashlib.sha1(resolved_source.encode()).hexdigest()[:12]
