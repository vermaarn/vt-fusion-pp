"""Load, validate, and Monte-Carlo-execute synthesized reader programs.

Validation enforces the no-useless-code contract:
  1. the source compiles and defines POLICIES (with "veridical") + program(ctx)
  2. no assigned-but-never-read variables, no branches on policies that are
     not declared in POLICIES
  3. every executable line of program() runs under at least one policy
  4. every declared misconception policy actually shifts the answer
     distribution away from the veridical one (otherwise it is dead weight)
"""

import ast
import random
import sys
from collections import Counter

from dsl import ChartSpec, Ctx, ProgramError

SAFE_BUILTINS = {k: __builtins__[k] if isinstance(__builtins__, dict)
                 else getattr(__builtins__, k)
                 for k in ["abs", "min", "max", "sum", "len", "round", "sorted",
                           "range", "enumerate", "zip", "float", "int", "str",
                           "bool", "list", "dict", "tuple", "set", "any", "all",
                           "map", "filter", "reversed", "isinstance",
                           "ValueError", "KeyError", "IndexError", "Exception"]}

NOISE_SIGMA = 0.35  # lognormal sd of per-reader noise_scale


def load_program(source):
    ns = {"__builtins__": SAFE_BUILTINS, "ProgramError": ProgramError}
    code = compile(source, "<program>", "exec")
    exec(code, ns)
    policies = ns.get("POLICIES")
    fn = ns.get("program")
    if not isinstance(policies, dict) or "veridical" not in policies:
        raise ValueError("POLICIES must be a dict containing 'veridical'")
    if not callable(fn):
        raise ValueError("program(ctx) not defined")
    return policies, fn


def _make_ctx(chart, item, policy, rng):
    return Ctx(chart, item["options"], rng, policy=policy,
               noise_scale=rng.lognormvariate(0.0, NOISE_SIGMA),
               correct_answer=item.get("correct_answer"))


def run_policy(fn, chart, item, policy, n, seed, trace_lines=None):
    """Run `fn` for n simulated readers under one policy.

    Returns ({option: prob}, error_rate). Reader-level failures (ProgramError
    or anything else) fall back to a uniform guess — a reader who cannot
    execute their strategy still answers. If `trace_lines` is a set, executed
    line numbers of the synthesized source are added to it (first 3 readers).
    """
    counts = Counter()
    errors = 0
    for i in range(n):
        # Common random numbers across policies: reader i has the same
        # noise draws under every policy, so policy distributions differ
        # only where the strategy differs (and the useless-policy check
        # is exact rather than drowned in MC noise).
        rng = random.Random(f"{seed}|{i}")
        ctx = _make_ctx(chart, item, policy, rng)
        tracing = trace_lines is not None and i < 3
        if tracing:
            def tracer(frame, event, arg):
                if frame.f_code.co_filename == "<program>" and event == "line":
                    trace_lines.add(frame.f_lineno)
                return tracer
            sys.settrace(tracer)
        try:
            ans = fn(ctx)
        except ProgramError:
            errors += 1
            ans = ctx.guess()
        except Exception:
            errors += 1
            ans = ctx.guess()
        finally:
            if tracing:
                sys.settrace(None)
        ans = str(ans)
        if ans not in ctx.options:
            errors += 1
            ans = ctx.guess()
        counts[ans] += 1
    total = sum(counts.values())
    return ({o: counts.get(str(o), 0) / total for o in item["options"]},
            errors / n)


def policy_distributions(source, chart_dict, item, n=200, seed=0):
    """{policy: {option: prob}}, {policy: error_rate}, executed line set."""
    policies, fn = load_program(source)
    chart = ChartSpec(chart_dict)
    dists, errs, lines = {}, {}, set()
    for pol in policies:
        dists[pol], errs[pol] = run_policy(fn, chart, item, pol, n, seed,
                                           trace_lines=lines)
    return dists, errs, lines


def tvd(p, q):
    keys = set(p) | set(q)
    return 0.5 * sum(abs(p.get(k, 0.0) - q.get(k, 0.0)) for k in keys)


# ---------------------------------------------------------------------------
# Static lint (unused assignments, undeclared policy branches)
# ---------------------------------------------------------------------------

def _lint_source(source, declared_policies):
    problems = []
    tree = ast.parse(source)
    prog = next((n for n in tree.body
                 if isinstance(n, ast.FunctionDef) and n.name == "program"), None)
    if prog is None:
        return ["no program() function"]

    stored, loaded = {}, set()
    for node in ast.walk(prog):
        if isinstance(node, ast.Name):
            if isinstance(node.ctx, ast.Store):
                stored.setdefault(node.id, node.lineno)
            else:
                loaded.add(node.id)
    for name, lineno in stored.items():
        if name not in loaded and not name.startswith("_"):
            problems.append(f"line {lineno}: variable '{name}' assigned but "
                            "never used")

    for node in ast.walk(prog):
        if (isinstance(node, ast.Compare)
                and isinstance(node.left, ast.Attribute)
                and node.left.attr == "policy"):
            for comp in node.comparators:
                vals = []
                if isinstance(comp, ast.Constant):
                    vals = [comp.value]
                elif isinstance(comp, (ast.Tuple, ast.List, ast.Set)):
                    vals = [e.value for e in comp.elts
                            if isinstance(e, ast.Constant)]
                for v in vals:
                    if v not in declared_policies:
                        problems.append(
                            f"line {node.lineno}: branch on policy {v!r} "
                            "which is not declared in POLICIES (dead code)")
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


def validate_program(source, chart_dict, item, taxonomy_codes, n=60, seed=0):
    """Full validation. Returns (ok, problems, dists) — dists is the
    per-policy distribution dict when execution succeeded."""
    problems = []
    try:
        policies, _fn = load_program(source)
    except (SyntaxError, ValueError) as e:
        return False, [f"load error: {e}"], None

    for pol, spec in policies.items():
        if not isinstance(spec, dict) or "weight" not in spec:
            problems.append(f"policy {pol!r}: missing weight")
            continue
        if pol != "veridical":
            cat = spec.get("category")
            if cat not in taxonomy_codes:
                problems.append(f"policy {pol!r}: category {cat!r} is not a "
                                "taxonomy code")

    problems += _lint_source(source, set(policies))

    try:
        dists, errs, lines = policy_distributions(source, chart_dict, item,
                                                  n=n, seed=seed)
    except Exception as e:
        return False, problems + [f"execution error: {e}"], None

    if errs.get("veridical", 1.0) > 0.5:
        problems.append(f"veridical policy fails on {errs['veridical']:.0%} "
                        "of readers (falls back to guessing)")

    uncovered = _executable_lines(source) - lines
    if uncovered:
        problems.append("lines never executed under any policy (dead code): "
                        + ", ".join(str(l) for l in sorted(uncovered)))

    for pol, d in dists.items():
        if pol == "veridical":
            continue
        if tvd(d, dists["veridical"]) < 0.02:
            problems.append(f"policy {pol!r} produces the same answer "
                            "distribution as veridical (useless policy)")

    return not problems, problems, dists
