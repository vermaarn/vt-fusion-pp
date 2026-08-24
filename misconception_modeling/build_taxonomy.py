"""Stage 3: Consolidate per-item misconceptions into a cross-test taxonomy.

Takes every cycle-consistent misconception (pass --weak to also include
weakly-consistent ones) and asks Claude to induce a compact taxonomy of
visualization misconceptions, then assigns every misconception to a category.
This is what turns item-level explanations into reusable item FEATURES for the
difficulty models (stage 5).

Single text-only call over all misconceptions (they fit comfortably in
context), so there's no image handling here.
"""

import argparse
import json
from typing import List

from pydantic import BaseModel, Field

import claude_utils
import config


class Category(BaseModel):
    code: str = Field(description="Short snake_case identifier, e.g. 'stacked_bar_absolute_reading'.")
    name: str = Field(description="Human-readable category name.")
    definition: str = Field(description="One-two sentence definition of the misconception class.")


class Assignment(BaseModel):
    key: str = Field(description="The misconception's key, copied verbatim.")
    code: str = Field(description="The code of the category it belongs to.")


class Taxonomy(BaseModel):
    categories: List[Category] = Field(description=(
        "10-25 mutually distinguishable misconception categories that together "
        "cover the provided misconceptions. Categories should be general "
        "(about encodings, tasks, computations, or misleading design), not "
        "item-specific."))
    assignments: List[Assignment] = Field(description=(
        "Exactly one assignment per provided misconception key."))


SYSTEM = (
    "You are a researcher building a taxonomy of data-visualization "
    "misconceptions from a list of item-level misconception descriptions "
    "collected across five visualization literacy tests. Induce general, "
    "reusable categories and assign every misconception to exactly one."
)


def main(weak=False):
    sims = claude_utils.load_jsonl(config.SIMULATIONS_JSONL)
    flag = "not_correct" if weak else "cycle_consistent"
    kept = [r for r in sims.values() if r[flag]]
    if not kept:
        raise SystemExit("No consistent misconceptions found — run stages 1-2 first.")
    print(f"Building taxonomy from {len(kept)} {'weakly' if weak else 'strongly'} "
          f"cycle-consistent misconceptions")

    listing = "\n".join(
        f"key={r['key']} | [{r['test']}] {r['misconception']}" for r in kept)
    prompt = (
        "Below are misconception descriptions inferred from real participants' "
        "wrong answers on data-visualization literacy tests. Each line has a "
        "unique key and the misconception text.\n\n"
        f"{listing}\n\n"
        "Induce a taxonomy of general misconception categories and assign "
        "every key to exactly one category."
    )
    result = claude_utils.structured_call(
        [{"type": "text", "text": prompt}], Taxonomy, system=SYSTEM)

    assigned = {a.key: a.code for a in result.assignments}
    valid_codes = {c.code for c in result.categories}
    missing = [r["key"] for r in kept if r["key"] not in assigned]
    bad = [k for k, c in assigned.items() if c not in valid_codes]
    if missing:
        print(f"WARNING: {len(missing)} misconceptions unassigned")
    if bad:
        print(f"WARNING: {len(bad)} assignments reference unknown codes")

    out = {
        "categories": [c.model_dump() for c in result.categories],
        "assignments": assigned,
        "consistency_flag": flag,
    }
    with open(config.TAXONOMY_JSON, "w") as f:
        json.dump(out, f, indent=2)
    print(f"Wrote {len(result.categories)} categories, {len(assigned)} "
          f"assignments -> {config.TAXONOMY_JSON}")
    for c in result.categories:
        n = sum(1 for v in assigned.values() if v == c.code)
        print(f"  {c.code}: {n}  — {c.name}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--weak", action="store_true",
                    help="include weakly-consistent (not-correct) misconceptions")
    main(**vars(ap.parse_args()))
