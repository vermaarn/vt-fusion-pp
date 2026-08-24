"""Stage 2: synthesize a reader program per item.

Claude sees the image, the shared ChartSpec, the question/options, the sibling
questions on the same image, and the global misconception taxonomy — but NOT
the item's empirical answer distribution or the item-specific misconception
inferences (those were derived from the human data this model must predict;
showing them would leak the target for held-out items).

Each candidate program is validated (executable, no dead code, every policy
consequential); validation failures are fed back for up to MAX_ATTEMPTS
repair rounds. `--refine` re-synthesizes train items whose predicted
distribution diverges most from the human one, showing the residuals
(MDA-style) — train items only, so held-out items stay untouched.
"""

import argparse
import json
import os
import threading

from pydantic import BaseModel, Field

import common
import config
import executor

MAX_ATTEMPTS = 3
VALIDATION_N = 60

_LIBRARY_LOCK = threading.Lock()

DSL_API = '''
# INTERPRETATION (probabilistic language of thought) — for CONCEPTUAL
# ambiguity only: what the encoding means, what the question asks.
ctx.sample_interpretation({name: salience_or_prior, ...})  # -> chosen name
ctx.prior(taxonomy_code, base=None)  # marks a misconception hypothesis;
    # base None = the remaining probability mass split among marked ones.
    # Low-effort readers accept these shallow parses; high-effort readers
    # verify and recover the deliberate one. The harness handles all of it.

# SCENE ACCESS (exact, free)
ctx.series(name)          # exact/legend name lookup (single series: no arg)
ctx.series_names(); ctx.categories(); ctx.x_of(label); ctx.x_label(xnum)

# PERCEPTUAL READS — all return an Estimate (value + its own precision);
# noise is channel- and magnitude-scaled and shrinks toward gridlines; a
# strategy with more/costlier reads gets LESS precision per read.
ctx.perceive_value(s, x)          # value at x (position channel, cost 1)
ctx.perceive_length(s, x)         # bar length, no common baseline (noisier)
ctx.perceive_slope(s, x0, x1)     # rendered slope at the DRAWN scale
ctx.perceive_area(s)              # area judgment (Stevens-compressed)
ctx.perceive_crossing(s, thr, direction="above", which="first")  # cost 2
ctx.find_extremum(s, mode="max")  # pop-out search: cheap, reliable
ctx.onset_of_rise(s, threshold=None)  # cheap shallow feature: the climb start
ctx.gist_trend(s); ctx.gist_mean(s); ctx.gist_span(s)  # ensemble reads, cost 0.5
ctx.count_where(s, lambda x, y: ...)  # exact <=4, noisy beyond
ctx.perceive_cell(row, col)       # table/map lookup
ctx.axis_fraction(s, x)           # truncated axis taken at face value
ctx.stacked_top(s, below=[...])   # cumulative boundary as a Series

# BINDING & WORKING MEMORY (errors emerge here — do NOT declare them)
ctx.bind_legend(name)   # fuzzy binding; swap errors grow with series
                        # count/similarity automatically
ctx.hold(est)           # keep an Estimate across later reads; it decays

# TRANSFORMS (noisy mental computation on Estimates)
ctx.compare(a, b)       # -> bool Estimate {"greater","less"} by separation
ctx.add(a, b); ctx.subtract(a, b); ctx.ratio(a, b)
est.sample(ctx.rng)     # concrete draw, for control flow on a noisy value

# RESPONSE (return the result of exactly one of these)
ctx.respond_x(est); ctx.respond_value(est)
ctx.respond_category(est_or_label)
ctx.respond_bool(est_or_bool, true_if=None)
    # yes/no via a comparison: ctx.respond_bool(ctx.compare(a, b),
    # true_if="greater") means "yes iff a > b"
# The response is a softmax over options scaled by the estimate's own
# precision, opts out onto Skip-style options when too uncertain, and
# includes lapse — never model those yourself.
'''.strip()

EXAMPLE = '''
Example (line chart; "When did unemployment first go above 6.9 on planet
Mandel?", options are dates; two similar-colored lines; the Mandel line is
flat then climbs steeply through the threshold):

def program(ctx):
    # Conceptual ambiguity: what does "first go above 6.9" pick out?
    # The deliberate parse is the threshold crossing; the shallow parse
    # pattern-matches to the visually salient steep climb.
    q = ctx.sample_interpretation({
        "crossing": 0.75,
        "onset_of_rise": ctx.prior("threshold_judgment"),
    })
    s = ctx.bind_legend("Mandel")     # legend swaps emerge automatically
    if q == "crossing":
        x = ctx.perceive_crossing(s, 6.9)   # expensive deliberate read
    else:
        x = ctx.onset_of_rise(s)            # cheap shallow feature
    return ctx.respond_x(x)
'''.strip()

SYSTEM = (
    "You are a cognitive modeler. For each visualization question you write "
    "a small GENERATIVE program in a chart-reading language of thought: one "
    "program that EVERY simulated reader runs. Readers differ only in their "
    "effort budget and their draws — interpretation draws, perceptual "
    "noise, binding errors. Pooled over readers, the program's answers "
    "should reproduce the real human answer distribution.\n\n"
    "Where the wrong-answer mass comes from (use the right mechanism):\n"
    "- CONCEPTUAL misreadings (what the encoding means, what the question "
    "asks) -> sample_interpretation hypotheses. The deliberate parse gets "
    "an explicit salience; each shallow/misconception parse gets "
    "ctx.prior(taxonomy_code). Only include hypotheses THIS chart+question "
    "genuinely invites (misleaders and the option set are evidence).\n"
    "- PERCEPTUAL imprecision, near-miss answers, gridline snapping, "
    "legend swaps, opt-outs, guessing -> already produced by the operators "
    "and the response layer. Declaring hypotheses for these is REJECTED.\n"
    "- COST: prefer the operators a real reader would use. Cheap shallow "
    "features (onset_of_rise, gist_*, find_extremum) vs. expensive "
    "deliberate reads (perceive_crossing, multi-read arithmetic with "
    "hold) — the harness makes low-effort readers favor shallow parses "
    "and makes expensive strategies noisier per read.\n\n"
    "Rules:\n"
    "- Define exactly one top-level function program(ctx). No POLICIES "
    "dict, no ctx.policy — those are rejected.\n"
    "- Every non-deliberate hypothesis must use ctx.prior with one of the "
    "given taxonomy codes.\n"
    "- Every hypothesis must change the answer distribution (dead "
    "hypotheses are rejected); every line must execute under some "
    "interpretation combo (dead code is rejected); no unused variables.\n"
    "- Branch only on sample_interpretation results or est.sample(ctx.rng) "
    "draws. End with exactly one ctx.respond_* call and return its result.\n"
    "- Interpretation sites (sample_interpretation calls) must be reached "
    "unconditionally — never place one inside a branch that depends on an "
    "est.sample() draw.\n"
    "- Do not add noise, lapse, or option-matching yourself — perception, "
    "response, and metacognition are the harness's job. Model only the "
    "STRATEGY and its conceptual ambiguity."
)


class SynthesisOut(BaseModel):
    analysis: str = Field(description=(
        "Which misconceptions this chart+question invites and which wrong "
        "options they produce; how the veridical strategy reads the answer."))
    program_source: str = Field(description=(
        "Python source defining program(ctx), nothing else."))


def load_chart_specs():
    return {r["image_link"]: r["spec"]
            for r in common.claude_utils.load_jsonl(config.CHART_SPECS_JSONL).values()}


def taxonomy_block():
    return "\n".join(f"- {c['code']}: {c['name']} — {c['definition']}"
                     for c in common.taxonomy_categories())


def item_prompt(item, spec, siblings, feedback=None):
    parts = [
        f"ChartSpec (shared by all questions on this image):\n"
        f"{json.dumps(spec, indent=1)}\n",
        f"Question: {item['question']}",
        "Options:\n" + "\n".join(f"- {o}" for o in item["options"]),
        f"Correct answer: {item['correct_answer']}",
    ]
    if siblings:
        parts.append(
            "Other questions asked about this same image (their programs "
            "share this ChartSpec; misconceptions about this chart's design "
            "tend to recur across them):\n"
            + "\n".join(f"- {s['question']}" for s in siblings))
    parts.append("Misconception taxonomy (the only valid category codes):\n"
                 + taxonomy_block())
    parts.append("DSL reference:\n" + DSL_API)
    parts.append(EXAMPLE)
    if feedback:
        parts.append("FEEDBACK ON YOUR PREVIOUS ATTEMPT — fix all of it:\n"
                     + feedback)
    parts.append("Write the analysis and the program for THIS question.")
    return "\n\n".join(parts)


def save_library(program_source):
    """Resolve the program's operator library, upsert it into the dedup
    store, and return its content hash."""
    from dsl import resolve_library_source, library_hash
    resolved = resolve_library_source(program_source)
    h = library_hash(resolved)
    with _LIBRARY_LOCK:
        store = {}
        if config.LIBRARY_JSON.exists():
            store = json.loads(config.LIBRARY_JSON.read_text())
        if h not in store:
            store[h] = resolved
            tmp_path = config.LIBRARY_JSON.with_suffix(".json.tmp")
            tmp_path.write_text(json.dumps(store, indent=1))
            os.replace(tmp_path, config.LIBRARY_JSON)
    return h


def synthesize_item(item, spec, siblings, taxonomy_codes, feedback=None):
    """Returns (record, ok). Retries with validation feedback."""
    attempts = []
    for attempt in range(MAX_ATTEMPTS):
        prompt = item_prompt(item, spec, siblings, feedback=feedback)
        out = common.claude_utils.structured_call(
            [common.claude_utils.image_block(item["image_link"]),
             {"type": "text", "text": prompt}],
            SynthesisOut, system=SYSTEM)
        source = out.program_source
        ok, problems, _ = executor.validate_program(
            source, spec, item, taxonomy_codes, n=VALIDATION_N)
        attempts.append({"problems": problems})
        if ok:
            return {"source": source, "analysis": out.analysis,
                    "attempts": attempt + 1,
                    "library_hash": save_library(source)}, True
        feedback = "\n".join(f"- {p}" for p in problems)
    return {"source": source, "analysis": out.analysis,
            "attempts": MAX_ATTEMPTS, "unresolved_problems": problems}, False


def build_targets(refine_targets=None):
    items = common.load_items()
    specs = load_chart_specs()
    by_img = common.items_by_image(items)
    taxonomy_codes = {c["code"] for c in common.taxonomy_categories()}
    targets = []
    for item in items.values():
        spec = specs.get(item["image_link"])
        if spec is None:
            continue
        if refine_targets is not None and item["item_id"] not in refine_targets:
            continue
        siblings = [i for i in by_img[item["image_link"]]
                    if i["item_id"] != item["item_id"]]
        rnd = 0
        if refine_targets is not None:
            rnd = refine_targets[item["item_id"]]["round"]
        targets.append({
            "key": f"{item['item_id']}||r{rnd}",
            "item": item, "spec": spec, "siblings": siblings,
            "round": rnd,
            "taxonomy_codes": taxonomy_codes,
            "residual_feedback": (refine_targets or {}).get(
                item["item_id"], {}).get("feedback"),
        })
    return targets


def worker(t):
    rec, ok = synthesize_item(t["item"], t["spec"], t["siblings"],
                              t["taxonomy_codes"],
                              feedback=t.get("residual_feedback"))
    return {"key": t["key"], "item_id": t["item"]["item_id"],
            "round": t["round"], "valid": ok, **rec}


def residual_feedback_targets(round_no):
    """Train items whose current prediction diverges most from humans get a
    refinement round with the residual shown (MDA-style)."""
    with open(config.PREDICTIONS_JSON) as f:
        preds = json.load(f)
    train_ids, _ = common.train_test_split()
    emp = common.load_empirical_distributions()
    targets = {}
    for item_id in train_ids:
        p = preds.get(item_id, {}).get("fitted") or \
            preds.get(item_id, {}).get("zero_fit")
        if p is None or item_id not in emp:
            continue
        jsd = p.get("jsd")
        if jsd is None or jsd <= config.REFINE_JSD_THRESHOLD:
            continue
        lines = [f"- {o!r}: humans {emp[item_id][o]:.2f}, "
                 f"your program {p['dist'].get(o, 0.0):.2f}"
                 for o in emp[item_id]]
        targets[item_id] = {"round": round_no, "feedback": (
            "Your previous program's pooled distribution diverged from the "
            f"real human answer distribution (JSD={jsd:.2f}):\n"
            + "\n".join(lines)
            + "\nPropose a STRUCTURALLY DIFFERENT account: change the "
            "interpretation hypotheses/priors that produce the over- or "
            "under-predicted options, switch to cheaper/costlier operators "
            "where the effort story is wrong, or fix the deliberate "
            "strategy. Do not just tweak salience numbers.")}
    return targets


def main(limit=None, refine_round=None):
    refine_targets = None
    if refine_round:
        refine_targets = residual_feedback_targets(refine_round)
        print(f"refine round {refine_round}: {len(refine_targets)} train "
              "items above JSD threshold")
    targets = build_targets(refine_targets)
    print(f"{len(targets)} items to synthesize")
    common.claude_utils.run_cached(targets, config.PROGRAMS_JSONL, worker,
                                   limit=limit)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--refine-round", type=int, default=None,
                    help="re-synthesize poorly-fit TRAIN items, showing "
                         "residuals (run execute/fit/evaluate first)")
    args = ap.parse_args()
    main(limit=args.limit, refine_round=args.refine_round)
