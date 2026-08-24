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

from pydantic import BaseModel, Field

import common
import config
import executor

MAX_ATTEMPTS = 3
VALIDATION_N = 60

DSL_API = '''
ctx.policy                      # active policy name ("veridical" or one of yours)
ctx.options                     # the item's option strings
ctx.series(name=None)           # fuzzy lookup; None -> the only series
ctx.series_names(); ctx.categories()
ctx.x_of(label); ctx.x_label(xnum)   # category/date label <-> numeric x
ctx.value_at(s, x)              # noisy interpolated read of series value
ctx.x_where_crosses(s, thr, direction="above", which="first")
ctx.argmax(s); ctx.argmin(s); ctx.max_value(s); ctx.min_value(s)
ctx.window(s, x0, x1)           # sub-series restricted to [x0, x1]
ctx.change(s, x0, x1)           # value_at(x1) - value_at(x0)
ctx.trend(s)                    # 'increasing'/'decreasing'/'constant' from values
ctx.visual_trend(s)             # trend from rendered slope at the drawn axis
                                #   scale (inappropriate-scale misreading)
ctx.aggregate(s, fn)            # fn in mean/sum/max/min
ctx.count_where(s, lambda x, y: ...)   # y passed with perceptual noise
ctx.stacked_top(s, below=[...]) # cumulative boundary read as segment value
ctx.axis_fraction(s, x)         # truncated axis taken at face value
ctx.onset_of_rise(s, threshold=None)   # start of steep climb, not the crossing
ctx.bias_x(x, ticks=0.5)        # shift by fraction of gridline gap (+later/-earlier)
ctx.adjacent_x(x, step=1)       # slip to neighboring category/tick
ctx.other_series(s)             # legend-mapping slip to a wrong series
ctx.table_value(row, col)       # fuzzy table/map cell lookup (noisy)
ctx.noisy_y(v); ctx.noisy_x(v)  # add reader-level perceptual noise yourself
ctx.rng                         # random.Random for this reader
# Answer selection (return the result of exactly one of these):
ctx.choose_value(v)             # snap number to nearest numeric option
ctx.choose_x(xnum)              # snap x position to nearest date/label option
ctx.choose_category(name); ctx.choose_bool(b); ctx.choose_option(label)
ctx.unanswerable()              # the Skip / Don't know style option
ctx.guess()                     # uniform random option
'''.strip()

EXAMPLE = '''
Example (line chart; "When did unemployment first go above 6.9 on planet
Mandel?", options are dates; sparse gridlines every 2 years; the line is flat
then climbs steeply through the threshold):

POLICIES = {
    "veridical": {"weight": 0.35},
    "rise_onset_as_crossing": {"category": "threshold_judgment", "weight": 0.3,
        "note": "reports the start of the steep climb as the crossing"},
    "late_interpolation": {"category": "perceptual_precision", "weight": 0.2,
        "note": "sparse gridlines drag the judged crossing toward where the "
                "line is clearly above the threshold"},
    "gridline_anchor": {"category": "wrong_target", "weight": 0.15,
        "note": "anchors the answer on the last labeled gridline before the rise"},
}

def program(ctx):
    s = ctx.series("Mandel")
    if ctx.policy == "rise_onset_as_crossing":
        x = ctx.onset_of_rise(s, threshold=6.9)
    elif ctx.policy == "gridline_anchor":
        x = ctx.bias_x(ctx.x_where_crosses(s, 6.9), ticks=-1.0)
    else:
        x = ctx.x_where_crosses(s, 6.9)
        if ctx.policy == "late_interpolation":
            x = ctx.bias_x(x, ticks=0.5)
    return ctx.choose_x(x)
'''.strip()

SYSTEM = (
    "You are a cognitive modeler. For each visualization question you write "
    "a small Python program in a chart-reading DSL that simulates the "
    "POPULATION of people answering it: the veridical reading strategy plus "
    "the misconception strategies this specific chart+question invites. "
    "Executed over many simulated readers (one sampled policy each, plus "
    "perceptual noise), the pooled answers should reproduce the real human "
    "answer distribution over the options — the correct answer at roughly "
    "the rate skilled-but-fallible readers achieve it, and each plausible "
    "wrong option at a rate reflecting how strongly the chart invites that "
    "error.\n\n"
    "Rules:\n"
    "- POLICIES maps policy names to {weight, category, note}; weights are "
    "your estimate of the fraction of readers using that strategy and must "
    "roughly sum to 1. 'veridical' has no category; every other policy's "
    "category must be one of the taxonomy codes given.\n"
    "- Only propose policies this chart+question genuinely invites (use the "
    "listed misleaders and the option set: a wrong option that a policy "
    "would produce is evidence for that policy). 2-5 policies total is "
    "typical, including veridical.\n"
    "- EVERY line of program() must contribute to the returned answer under "
    "at least one policy. No unused variables, no branches on undeclared "
    "policies, no computations whose result is never consumed. Programs "
    "violating this are rejected.\n"
    "- Each misconception policy must actually change the produced answer "
    "distribution relative to veridical, otherwise it is rejected.\n"
    "- program(ctx) must return one of the option strings, normally via a "
    "ctx.choose_* call. Raise nothing; if a strategy can fail, the harness "
    "already converts errors into guesses.\n"
    "- Perception is already noisy (value/position reads include "
    "reader-level noise); do not add noise for ordinary imprecision, only "
    "model SYSTEMATIC misreadings as policies."
)


class SynthesisOut(BaseModel):
    analysis: str = Field(description=(
        "Which misconceptions this chart+question invites and which wrong "
        "options they produce; how the veridical strategy reads the answer."))
    program_source: str = Field(description=(
        "Python source defining POLICIES and program(ctx), nothing else."))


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
                    "attempts": attempt + 1}, True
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
            + "\nPropose a STRUCTURALLY DIFFERENT account: add/replace "
            "policies that produce the over/under-predicted options, or fix "
            "the veridical strategy. Do not just tweak weights.")}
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
