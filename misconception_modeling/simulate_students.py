"""Stage 2: Student simulation + cycle-consistency check (MISTAKE's
Simulate_Student and Check_Cycle).

For each inferred misconception, simulate a student who holds that
misconception answering the item — WITHOUT revealing which wrong answer the
misconception was inferred from. A misconception is cycle-consistent if the
simulated answer reproduces the original observed wrong answer.

Following the paper's variants, each record gets two flags:
  - cycle_consistent: simulated answer == original wrong answer (strong,
    MISTAKE-CYCLE+CORRECT condition)
  - not_correct:      simulated answer != correct answer (weak, MISTAKE-CYCLE)
"""

import argparse
import json

from pydantic import BaseModel, Field

import claude_utils
import config


class StudentSimulation(BaseModel):
    reasoning_trace: str = Field(description=(
        "The student's step-by-step (flawed) reasoning while reading the "
        "visualization and answering, written in first person."))
    answer: str = Field(description=(
        "The exact text of the answer option the student selects. Must be "
        "copied verbatim from the provided options."))


SYSTEM = (
    "You simulate students answering questions about data visualizations. "
    "You will be given a visualization, a multiple-choice question, and a "
    "description of a misconception the student holds. Faithfully role-play a "
    "student with exactly that misconception: reason the way they would, and "
    "pick the answer option they would pick. Do NOT answer correctly unless "
    "the misconception genuinely wouldn't affect this question."
)


def build_targets():
    with open(config.ITEMS_JSON) as f:
        items = {it["item_id"]: it for it in json.load(f)}
    inferences = claude_utils.load_jsonl(config.INFERENCES_JSONL)
    targets = []
    for key, inf in inferences.items():
        item = items.get(inf["item_id"])
        if item is None:
            continue
        targets.append({"key": key, "item": item, "inference": inf})
    return targets


def worker(t):
    item, inf = t["item"], t["inference"]
    options = "\n".join(f"- {o}" for o in item["options"])
    prompt = (
        f"Question about the visualization above:\n{item['question']}\n\n"
        f"Answer options:\n{options}\n\n"
        f"The student holds this misconception:\n\"{inf['misconception']}\"\n\n"
        "Simulate this student's reasoning and the answer they would select."
    )
    result = claude_utils.structured_call(
        [claude_utils.image_block(item["image_link"]),
         {"type": "text", "text": prompt}],
        StudentSimulation,
        system=SYSTEM,
    )
    simulated = result.answer.strip()
    return {
        "key": t["key"],
        "item_id": item["item_id"],
        "test": item["test"],
        "misconception": inf["misconception"],
        "short_label": inf["short_label"],
        "error_kind": inf["error_kind"],
        "original_wrong_answer": inf["wrong_answer"],
        "simulated_answer": simulated,
        "simulated_reasoning": result.reasoning_trace,
        "cycle_consistent": simulated == inf["wrong_answer"].strip(),
        "not_correct": simulated != (item["correct_answer"] or "").strip(),
    }


def main(limit=None):
    targets = build_targets()
    print(f"{len(targets)} misconceptions to simulate")
    done = claude_utils.run_cached(targets, config.SIMULATIONS_JSONL, worker, limit=limit)
    recs = list(done.values())
    if recs:
        cc = sum(r["cycle_consistent"] for r in recs)
        nc = sum(r["not_correct"] for r in recs)
        print(f"cycle-consistent (strong): {cc}/{len(recs)} ({cc/len(recs):.0%})")
        print(f"not-correct (weak):        {nc}/{len(recs)} ({nc/len(recs):.0%})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    main(**vars(ap.parse_args()))
