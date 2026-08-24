"""Run the full program-synthesis pipeline.

    python run_pipeline.py                 # full run
    python run_pipeline.py --limit 5       # smoke test (5 images / items)
    python run_pipeline.py --skip-refine   # no residual-driven refinement

Stages:
  1. perceive_chart      image -> ChartSpec (1 API call per image, cached)
  2. synthesize_programs item -> validated reader program (cached)
  3. execute_programs    Monte-Carlo cell-record distributions (local)
  4. fit_weights         zero-fit + global category-strength fit (local)
  5. evaluate            JSD/TVD vs. human distributions (local)
  then MAX_REFINE_ROUNDS of: refine worst train items -> 3 -> 4 -> 5.
"""

import argparse

import config
import evaluate
import execute_programs
import fit_weights
import perceive_chart
import synthesize_programs


def local_stages():
    execute_programs.main()
    fit_weights.main()
    evaluate.main()


def main(limit=None, skip_refine=False):
    print("== stage 1: perceive charts ==")
    perceive_chart.main(limit=limit)
    print("\n== stage 2: synthesize programs ==")
    synthesize_programs.main(limit=limit)
    print("\n== stages 3-5: execute, fit, evaluate ==")
    local_stages()

    if skip_refine:
        return
    for rnd in range(1, config.MAX_REFINE_ROUNDS + 1):
        print(f"\n== refinement round {rnd} (train items only) ==")
        synthesize_programs.main(limit=limit, refine_round=rnd)
        local_stages()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--skip-refine", action="store_true")
    args = ap.parse_args()
    main(limit=args.limit, skip_refine=args.skip_refine)
