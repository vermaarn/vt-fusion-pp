"""Stage 1: Misconception inference (MISTAKE's Infer_Misconception, grounded in
real error data).

For every (item, popular wrong answer) pair, show Claude the chart image, the
question, the options, and the observed wrong answer, and ask it to infer the
general misconception that would lead a student to that answer.

Unlike the MISTAKE paper, we don't need to sample candidate wrong answers with
an LM: the empirical error distribution from ~80 participants per item tells us
which wrong answers real people actually gave, and how often.
"""

import argparse
import json

import pandas as pd
from pydantic import BaseModel, Field

import claude_utils
import config


class MisconceptionInference(BaseModel):
    reasoning_trace: str = Field(description=(
        "Step-by-step account of how a person reading this visualization "
        "would arrive at the given incorrect answer."))
    misconception: str = Field(description=(
        "A concise, GENERAL statement of the underlying misconception — one "
        "that could apply to other visualizations of this kind, not just this "
        "item. E.g. 'Reads the top of a stacked bar segment as the segment's "
        "absolute value.'"))
    short_label: str = Field(description="3-8 word label for the misconception.")
    error_kind: str = Field(description=(
        "One of: 'conceptual' (systematic misunderstanding of the encoding or "
        "task), 'perceptual' (misreading a visual feature, e.g. adjacent bar, "
        "wrong gridline), 'computational' (arithmetic slip), 'plausible-guess' "
        "(answer consistent with guessing or partial knowledge, no clear "
        "systematic cause)."))


SYSTEM = (
    "You are a researcher studying how people misread data visualizations. "
    "You will see a visualization, a multiple-choice question about it, and an "
    "incorrect answer that a meaningful fraction of real study participants "
    "chose. Your job is to infer the latent misconception — about the visual "
    "encoding, the task, or the required computation — that would lead a "
    "person to that specific incorrect answer. Prefer misconceptions that are "
    "general (transferable across items) over item-specific narrations."
)


def build_targets():
    with open(config.ITEMS_JSON) as f:
        items = {it["item_id"]: it for it in json.load(f)}
    err = pd.read_csv(config.ERROR_DIST_CSV)
    err = err[(err.is_correct == 0) & (err["count"] >= config.MIN_ERROR_COUNT)]
    err = err[err.answer.notna()]

    targets = []
    for _, row in err.iterrows():
        item = items.get(row.item_id)
        if item is None or not item["options"]:
            continue
        targets.append({
            "key": f"{row.item_id}||{row.answer}",
            "item": item,
            "wrong_answer": row.answer,
            "count": int(row["count"]),
            "proportion": float(row.proportion),
            "mean_ability_of_choosers": float(row.mean_ability_of_choosers),
        })
    return targets


def worker(t):
    item = t["item"]
    options = "\n".join(f"- {o}" for o in item["options"])
    prompt = (
        f"Question about the visualization above:\n{item['question']}\n\n"
        f"Answer options:\n{options}\n\n"
        f"Correct answer: {item['correct_answer']}\n\n"
        f"Observed incorrect answer to explain: {t['wrong_answer']}\n"
        f"({t['count']} participants, {t['proportion']:.0%} of respondents, "
        f"chose this answer.)\n\n"
        "Infer the misconception that would lead a person to this answer."
    )
    result = claude_utils.structured_call(
        [claude_utils.image_block(item["image_link"]),
         {"type": "text", "text": prompt}],
        MisconceptionInference,
        system=SYSTEM,
    )
    return {
        "key": t["key"],
        "item_id": item["item_id"],
        "test": item["test"],
        "wrong_answer": t["wrong_answer"],
        "count": t["count"],
        "proportion": t["proportion"],
        "mean_ability_of_choosers": t["mean_ability_of_choosers"],
        **result.model_dump(),
    }


def main(limit=None):
    targets = build_targets()
    print(f"{len(targets)} (item, wrong answer) targets across all tests")
    claude_utils.run_cached(targets, config.INFERENCES_JSONL, worker, limit=limit)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None,
                    help="only run this many new inferences (smoke test)")
    main(**vars(ap.parse_args()))
