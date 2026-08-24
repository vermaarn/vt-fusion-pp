"""Load, validate, and Monte-Carlo-execute synthesized reader programs.

Execution is decomposable: interpretation draws are discrete, so the
enumerator drives every sample_interpretation call through each hypothesis
(the lattice), crossed with the effort quadrature grid. Each (combo,
effort) cell records readers' typed internal Estimates; prediction is an
analytic mixture (response.predict_item), so fitting never re-executes.

Validation enforces the translated no-useless-code contract: no POLICIES /
ctx.policy, no unused variables, no dead lines, every hypothesis reachable
and consequential, taxonomy codes valid, no hypotheses duplicating
operator-derived error modes, the all-deliberate combo mostly succeeding,
and the program answering through a respond_* operator.
"""

import ast
import random
import re
import sys

import config
import response
from dsl import ChartSpec, Ctx, ProgramError
from kernels import Estimate

SAFE_BUILTINS = {k: __builtins__[k] if isinstance(__builtins__, dict)
                 else getattr(__builtins__, k)
                 for k in ["abs", "min", "max", "sum", "len", "round", "sorted",
                           "range", "enumerate", "zip", "float", "int", "str",
                           "bool", "list", "dict", "tuple", "set", "any", "all",
                           "map", "filter", "reversed", "isinstance",
                           "ValueError", "KeyError", "IndexError", "Exception"]}

MAX_COMBOS = 64

# Hypothesis names that duplicate operator-derived error modes -> the
# operator that already produces the behavior.
REDUNDANT_NAME_PATTERNS = [
    (r"wrong[_ ]?series|other[_ ]?series|swap|legend", "bind_legend"),
    (r"adjacent|neighbor|next[_ ]?tick|off[_ ]?by[_ ]?one", "perceptual noise + response softmax"),
    (r"gridline|round[_ ]?number|snap", "landmark shrinkage (automatic on every read)"),
    (r"skip|opt[_ ]?out|dont[_ ]?know|cannot", "metacognitive opt-out (automatic in respond_*)"),
    (r"lapse|guess|random", "the lapse parameter"),
    (r"imprecis|noise|sloppy", "the precision budget"),
]


def load_program(source):
    ns = {"__builtins__": SAFE_BUILTINS, "ProgramError": ProgramError}
    code = compile(source, "<program>", "exec")
    exec(code, ns)
    if "POLICIES" in ns:
        raise ValueError("POLICIES is no longer part of the contract; "
                         "declare hypotheses inside sample_interpretation")
    fn = ns.get("program")
    if not callable(fn):
        raise ValueError("program(ctx) not defined")
    return fn


def _make_ctx(chart, item, rng, **kw):
    return Ctx(chart, item["options"], rng, **kw)


def enumerate_lattice(fn, chart, item):
    """Discover interpretation sites and the combo cross-product.

    Runs with meter=True, noise=False (sites must not depend on noisy
    draws) and a fixed rng, forcing prefixes depth-first until every run
    completes with no unforced site.
    """
    sites, combos, frontier = [], [], [()]
    while frontier:
        prefix = frontier.pop()
        ctx = _make_ctx(chart, item, random.Random(0), forced=prefix,
                        meter=True, noise=False)
        try:
            fn(ctx)
        except ProgramError:
            pass
        except Exception:
            pass
        calls = ctx.interp_calls
        # register / check site specs
        for i, call in enumerate(calls):
            if i < len(sites):
                if sites[i]["names"] != call["names"]:
                    raise ValueError(
                        f"interpretation site {i} is unstable across runs "
                        f"({sites[i]['names']} vs {call['names']}); sites "
                        "must not depend on noisy draws")
            else:
                sites.append({"names": call["names"], "spec": call["spec"]})
        if len(calls) > len(prefix):
            names = calls[len(prefix)]["names"]
            for nm in reversed(names):
                frontier.append(tuple(prefix) + (nm,))
        else:
            combos.append(tuple(prefix))
        if len(combos) + len(frontier) > MAX_COMBOS:
            raise ValueError(f"interpretation lattice exceeds {MAX_COMBOS} "
                             "combinations")
    return sites, sorted(set(combos))


def meter_cost(fn, chart, item, combo):
    ctx = _make_ctx(chart, item, random.Random(0), forced=combo,
                    noise=False)
    try:
        fn(ctx)
    except (ProgramError, Exception):
        pass
    return max(ctx.budget.spent, 1.0)


def _run_reader(fn, chart, item, combo, effort, cost, rng):
    mult = rng.lognormvariate(0.0, config.VP_SIGMA)
    ctx = _make_ctx(chart, item, rng, forced=combo, effort=effort,
                    mult=mult, total_cost=cost)
    try:
        fn(ctx)
    except (ProgramError, Exception):
        return {"kind": "error", "value": None, "sigma": 0.0, "probs": None}, True
    if not ctx.responded or not isinstance(ctx.recorded, Estimate):
        return {"kind": "error", "value": None, "sigma": 0.0, "probs": None}, True
    return ctx.recorded.to_record(), False


def run_cells(source, chart_dict, item, n=None, seed=None,
              trace_lines=None):
    n = n or config.N_READERS_PER_CELL
    seed = config.EXEC_SEED if seed is None else seed
    fn = load_program(source)
    chart = ChartSpec(chart_dict)
    sites, combos = enumerate_lattice(fn, chart, item)
    out_combos = []
    for combo in combos:
        cost = meter_cost(fn, chart, item, combo)
        cells = {}
        for e in config.EFFORT_GRID:
            estimates, errors = [], 0
            for i in range(n):
                # Common random numbers: reader i draws identically in
                # every cell, so cells differ only through the strategy.
                rng = random.Random(f"{seed}|{i}")
                tracing = trace_lines is not None and i < 3
                if tracing:
                    def tracer(frame, event, arg):
                        if frame.f_code.co_filename == "<program>" \
                                and event == "line":
                            trace_lines.add(frame.f_lineno)
                        return tracer
                    sys.settrace(tracer)
                try:
                    rec, err = _run_reader(fn, chart, item, combo, e, cost, rng)
                finally:
                    if tracing:
                        sys.settrace(None)
                estimates.append(rec)
                errors += err
            cells[str(e)] = {"estimates": estimates, "error_rate": errors / n}
        out_combos.append({"choices": list(combo), "cost": cost,
                           "cells": cells})
    return {"options": [str(o) for o in item["options"]],
            "x_categories": [str(c) for c in chart.x_categories],
            "sites": sites, "combos": out_combos}


def zero_fit_dist(record):
    return response.predict_item(record, response.default_params())


def _deliberate_combo(sites, combos):
    """The all-deliberate combo: at each site, the first explicitly-weighted
    (non-Prior) hypothesis."""
    target = tuple(next((n for n in s["names"]
                         if not isinstance(s["spec"][n], dict)),
                        s["names"][0]) for s in sites)
    return target if target in combos else (combos[0] if combos else ())


def _single_dist(record, combo_choices):
    sub = dict(record)
    sub["combos"] = [c for c in record["combos"]
                     if tuple(c["choices"]) == tuple(combo_choices)]
    sub["sites"] = []   # with sites empty, combo_prob == 1 for the single combo
    return response.predict_item(sub, response.default_params())


def tvd(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


# ---------------------------------------------------------------------------
# Static lint
# ---------------------------------------------------------------------------

def _lint_source(source):
    problems = []
    tree = ast.parse(source)
    top_names = [n.name for n in tree.body if isinstance(n, ast.FunctionDef)]
    if "program" not in top_names:
        return ["no program() function"]
    for node in tree.body:
        if isinstance(node, ast.Assign):
            for t in node.targets:
                if getattr(t, "id", None) == "POLICIES":
                    problems.append("POLICIES is banned: declare hypotheses "
                                    "inside ctx.sample_interpretation")
    prog = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "program")

    stored, loaded = {}, set()
    for node in ast.walk(prog):
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Store):
                stored.setdefault(node.id, node.lineno)
            else:
                loaded.add(node.id)
        if (isinstance(node, ast.Attribute) and node.attr == "policy"
                and isinstance(node.value, ast.Name)
                and node.value.id == "ctx"):
            problems.append(f"line {node.lineno}: ctx.policy no longer "
                            "exists; branch on sample_interpretation draws")
    for name, lineno in stored.items():
        if name not in loaded and not name.startswith("_"):
            problems.append(f"line {lineno}: variable '{name}' assigned but "
                            "never used (unused)")
    return problems


def _executable_lines(source):
    tree = ast.parse(source)
    prog = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "program")
    lines = set()
    for node in ast.walk(prog):
        if isinstance(node, ast.stmt) and not isinstance(node, ast.FunctionDef):
            lines.add(node.lineno)
    lines.discard(prog.lineno)
    return lines


def _redundant_hypotheses(sites):
    problems = []
    for si, site in enumerate(sites):
        for name in site["names"]:
            for pat, op in REDUNDANT_NAME_PATTERNS:
                if re.search(pat, name.lower()):
                    problems.append(
                        f"site {si} hypothesis {name!r} duplicates an "
                        f"operator-derived error mode — {op} already "
                        "produces this behavior; remove the hypothesis")
    return problems


def validate_program(source, chart_dict, item, taxonomy_codes, n=40, seed=0):
    """Full validation. Returns (ok, problems, record) — record is the cell
    record when execution succeeded (reusable for zero-fit)."""
    problems = []
    try:
        problems += _lint_source(source)
        load_program(source)
    except (SyntaxError, ValueError) as e:
        return False, problems + [f"load error: {e}"], None
    if problems and any("POLICIES" in p or "no program()" in p
                        for p in problems):
        return False, problems, None

    trace_lines = set()
    try:
        record = run_cells(source, chart_dict, item, n=n, seed=seed,
                           trace_lines=trace_lines)
    except Exception as e:
        return False, problems + [f"execution error: {e}"], None

    sites, combos = record["sites"], [tuple(c["choices"])
                                      for c in record["combos"]]
    for si, site in enumerate(sites):
        for name, spec in site["spec"].items():
            if isinstance(spec, dict) and spec["code"] not in taxonomy_codes:
                problems.append(f"site {si} hypothesis {name!r}: category "
                                f"{spec['code']!r} is not a taxonomy code")
    problems += _redundant_hypotheses(sites)

    delib = _deliberate_combo(sites, combos)
    delib_rec = next(c for c in record["combos"]
                     if tuple(c["choices"]) == delib)
    mid = str(config.EFFORT_GRID[len(config.EFFORT_GRID) // 2])
    if delib_rec["cells"][mid]["error_rate"] > 0.5:
        problems.append(
            f"deliberate strategy fails for "
            f"{delib_rec['cells'][mid]['error_rate']:.0%} of readers")
    if all(est["kind"] == "error"
           for est in delib_rec["cells"][mid]["estimates"]):
        problems.append("program never reaches a respond_* operator; return "
                        "ctx.respond_x/value/category/bool(estimate)")

    uncovered = _executable_lines(source) - trace_lines
    if uncovered:
        problems.append("lines never executed under any combo (dead code): "
                        + ", ".join(str(l) for l in sorted(uncovered)))

    base = _single_dist(record, delib)
    for combo in combos:
        if combo == delib:
            continue
        if tvd(_single_dist(record, combo), base) < 0.02:
            diff = [c for c, d in zip(combo, delib) if c != d]
            problems.append(
                f"hypothesis {diff or list(combo)} produces the same answer "
                "distribution as the deliberate parse (useless hypothesis)")

    return not problems, problems, record
