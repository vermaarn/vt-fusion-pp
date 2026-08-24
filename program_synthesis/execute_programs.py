"""Stage 3: Monte-Carlo execute every valid program, one distribution per
policy.

For each item this caches {policy: {option: prob}} plus the program's
LLM-proposed policy weights. Fitting (stage 4) then only mixes these cached
per-policy distributions — no re-execution per candidate weight vector.

Pure local computation, no API calls. When an item has several program rounds
(refinement), the latest round wins.
"""

import json

import common
import config
import executor
import synthesize_programs


def latest_programs():
    """item_id -> newest valid program record (highest refinement round)."""
    best = {}
    recs = common.claude_utils.load_jsonl(config.PROGRAMS_JSONL)
    for rec in recs.values():
        if not rec.get("valid"):
            continue
        cur = best.get(rec["item_id"])
        if cur is None or rec.get("round", 0) > cur.get("round", 0):
            best[rec["item_id"]] = rec
    return best


def main():
    items = common.load_items()
    specs = synthesize_programs.load_chart_specs()
    programs = latest_programs()
    print(f"{len(programs)} items with valid programs")

    results = {}
    failures = 0
    for item_id, prog in sorted(programs.items()):
        item = items[item_id]
        spec = specs[item["image_link"]]
        try:
            policies, _fn = executor.load_program(prog["source"])
            dists, errs, _ = executor.policy_distributions(
                prog["source"], spec, item,
                n=config.N_READERS_PER_POLICY, seed=config.EXEC_SEED)
        except Exception as e:
            print(f"  FAILED {item_id}: {e}")
            failures += 1
            continue
        results[item_id] = {
            "item_id": item_id,
            "round": prog.get("round", 0),
            "policy_weights": {p: float(spec_.get("weight", 0.0))
                               for p, spec_ in policies.items()},
            "policy_categories": {p: spec_.get("category")
                                  for p, spec_ in policies.items()
                                  if p != "veridical"},
            "policy_dists": dists,
            "policy_error_rates": errs,
        }

    with open(config.POLICY_DISTS_JSONL, "w") as f:
        for rec in results.values():
            f.write(json.dumps(rec) + "\n")
    print(f"wrote {len(results)} ({failures} failures) -> "
          f"{config.POLICY_DISTS_JSONL.name}")


if __name__ == "__main__":
    main()
