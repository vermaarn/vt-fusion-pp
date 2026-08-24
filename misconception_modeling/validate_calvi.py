"""Stage 4: Validate inferred misconceptions against CALVI's ground truth.

CALVI's trick items were *designed* around known misleaders, and the stimulus
metadata records each item's misleader type and its designed misleading answer.
This is our analog of the EEDI expert annotations in the MISTAKE paper.

For each CALVI trick item where a real participants' wrong answer matches the
designed misleading answer, we take our inferred misconception (stage 1) and
ask a judge model to classify it into CALVI's 11 misleader types (or 'none').
Accuracy = how often the classification matches the item's ground-truth
misleader — evaluated blind: the judge never sees the item or its label, only
the misconception text.
"""

import argparse
import json
from collections import Counter

from pydantic import BaseModel, Field

import claude_utils
import config


class MisleaderClassification(BaseModel):
    reasoning: str = Field(description="Brief justification.")
    misleader_type: str = Field(description=(
        "The single best-matching misleader type from the provided list, "
        "copied verbatim, or 'none' if no listed type matches."))


SYSTEM = (
    "You classify descriptions of data-visualization misconceptions into a "
    "fixed taxonomy of chart 'misleaders' (deceptive design techniques) from "
    "the CALVI test. You see only the misconception text — pick the misleader "
    "type whose exploitation would produce that misconception, or 'none'."
)


def build_targets():
    with open(config.ITEMS_JSON) as f:
        items = {it["item_id"]: it for it in json.load(f)}
    inferences = claude_utils.load_jsonl(config.INFERENCES_JSONL)

    targets = []
    for key, inf in inferences.items():
        item = items.get(inf["item_id"])
        if item is None or item["test"] != "calvi" or not item["misleader_type"]:
            continue
        # Only score the wrong answer the misleader was designed to elicit.
        if item["misleading_answer"] and inf["wrong_answer"].strip() != item["misleading_answer"]:
            continue
        targets.append({
            "key": key,
            "inference": inf,
            "ground_truth": item["misleader_type"],
        })
    return targets


def worker(t):
    inf = t["inference"]
    types = "\n".join(f"- {m}" for m in config.CALVI_MISLEADER_TYPES)
    prompt = (
        f"Misleader types:\n{types}\n\n"
        f"Misconception to classify:\n\"{inf['misconception']}\"\n\n"
        f"Reasoning trace behind it:\n{inf['reasoning_trace']}\n\n"
        "Which misleader type best matches?"
    )
    result = claude_utils.structured_call(
        [{"type": "text", "text": prompt}], MisleaderClassification, system=SYSTEM)
    return {
        "key": t["key"],
        "item_id": inf["item_id"],
        "misconception": inf["misconception"],
        "predicted": result.misleader_type,
        "ground_truth": t["ground_truth"],
        "correct": result.misleader_type == t["ground_truth"],
        # Coarse match: scale-manipulation subtypes collapsed together.
        "correct_coarse": result.misleader_type.split(" - ")[0] == t["ground_truth"].split(" - ")[0],
    }


def main(limit=None):
    targets = build_targets()
    print(f"{len(targets)} CALVI (item, misleading answer) pairs with inferred "
          f"misconceptions to validate")
    done = claude_utils.run_cached(targets, config.CALVI_VALIDATION_JSONL, worker, limit=limit)
    recs = list(done.values())
    if not recs:
        return
    acc = sum(r["correct"] for r in recs) / len(recs)
    acc_c = sum(r["correct_coarse"] for r in recs) / len(recs)
    # Majority-class baseline for reference.
    base = Counter(r["ground_truth"] for r in recs).most_common(1)[0][1] / len(recs)
    summary = {
        "n": len(recs),
        "accuracy_exact": acc,
        "accuracy_coarse": acc_c,
        "majority_class_baseline": base,
        "chance_11way": 1 / 11,
    }
    with open(config.CALVI_VALIDATION_SUMMARY, "w") as f:
        json.dump(summary, f, indent=2)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    main(**vars(ap.parse_args()))
