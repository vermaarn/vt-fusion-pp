"""Baseline: Claude predicts the human answer distribution directly from the
image + question, with no program. Same information diet as the synthesizer
(no empirical data, no item-specific inferences)."""

import argparse

from pydantic import BaseModel, Field

import common
import config


class DirectPrediction(BaseModel):
    reasoning: str = Field(description=(
        "Which misreadings this chart+question invites and how common each "
        "resulting answer will be."))
    distribution: dict[str, float] = Field(description=(
        "option -> predicted fraction of real participants choosing it. "
        "Keys must exactly match the option strings; values sum to 1."))


SYSTEM = (
    "You are a researcher predicting how a population of ~80 crowdworkers "
    "answers a multiple-choice question about a visualization. Most read "
    "carefully but some misread the chart in systematic ways invited by its "
    "design. Predict the full answer distribution, not just the correct "
    "answer."
)


def worker(t):
    item = t["item"]
    options = "\n".join(f"- {o}" for o in item["options"])
    prompt = (f"Question about the visualization above:\n{item['question']}\n\n"
              f"Answer options:\n{options}\n\n"
              "Predict the distribution of answers across ~80 real "
              "participants.")
    out = common.claude_utils.structured_call(
        [common.claude_utils.image_block(item["image_link"]),
         {"type": "text", "text": prompt}],
        DirectPrediction, system=SYSTEM)
    return {"key": t["key"], "item_id": item["item_id"],
            "dist": {str(k): float(v) for k, v in out.distribution.items()}}


def main(limit=None):
    items = common.load_items()
    emp = common.load_empirical_distributions()
    targets = [{"key": iid, "item": items[iid]} for iid in sorted(emp)]
    print(f"{len(targets)} items")
    common.claude_utils.run_cached(targets, config.LLM_DIRECT_JSONL, worker,
                                   limit=limit)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    main(**vars(ap.parse_args()))
