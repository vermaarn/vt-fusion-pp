"""Stage 3: Monte-Carlo execute every valid program over the interpretation
lattice x effort grid, recording typed internal Estimates per cell.

Fitting (stage 4) only re-mixes these cached records analytically — no
re-execution per candidate parameter vector. Pure local computation.
When an item has several program rounds (refinement), the latest wins.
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


def build_record(prog, chart_dict, item, n=None, seed=None):
    record = executor.run_cells(prog["source"], chart_dict, item,
                                n=n, seed=seed)
    combo_dists = {}
    for c in record["combos"]:
        key = "|".join(c["choices"]) or "(no sites)"
        combo_dists[key] = executor._single_dist(record, tuple(c["choices"]))
    return {"item_id": prog["item_id"], "round": prog.get("round", 0),
            **record,
            "zero_fit_dist": executor.zero_fit_dist(record),
            "combo_dists": combo_dists}


def main():
    items = common.load_items()
    specs = synthesize_programs.load_chart_specs()
    programs = latest_programs()
    print(f"{len(programs)} items with valid programs")

    results, failures = {}, 0
    for item_id, prog in sorted(programs.items()):
        item = items[item_id]
        spec = specs[item["image_link"]]
        try:
            results[item_id] = build_record(prog, spec, item,
                                            n=config.N_READERS_PER_CELL,
                                            seed=config.EXEC_SEED)
        except Exception as e:
            print(f"  FAILED {item_id}: {e}")
            failures += 1
    with open(config.CELL_RECORDS_JSONL, "w") as f:
        for rec in results.values():
            f.write(json.dumps(rec) + "\n")
    print(f"wrote {len(results)} ({failures} failures) -> "
          f"{config.CELL_RECORDS_JSONL.name}")


if __name__ == "__main__":
    main()
