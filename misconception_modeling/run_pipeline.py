"""Orchestrator: run the misconception-modeling pipeline end to end.

    python run_pipeline.py                 # all stages
    python run_pipeline.py --stages 0 1    # specific stages
    python run_pipeline.py --limit 5       # smoke-test the API stages

Stages:
  0  prepare_data         (no API) items table + empirical error distributions
  1  infer_misconceptions (API)    wrong answer -> misconception
  2  simulate_students    (API)    misconception -> answer, cycle check
  3  build_taxonomy       (API)    consolidate into misconception categories
  4  validate_calvi       (API)    score against CALVI misleader ground truth
  5  difficulty_features  (no API) features + difficulty regressions

All API stages cache to outputs/*.jsonl and are safely re-runnable.
Requires ANTHROPIC_API_KEY in the environment for stages 1-4.
"""

import argparse
import os
import sys

STAGES = {
    0: ("prepare_data", False),
    1: ("infer_misconceptions", True),
    2: ("simulate_students", True),
    3: ("build_taxonomy", True),
    4: ("validate_calvi", True),
    5: ("difficulty_features", False),
}


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stages", type=int, nargs="+", default=sorted(STAGES),
                    help="which stages to run (default: all)")
    ap.add_argument("--limit", type=int, default=None,
                    help="cap new API calls per stage (smoke test)")
    ap.add_argument("--weak", action="store_true",
                    help="stage 3: include weakly-consistent misconceptions")
    args = ap.parse_args()

    needs_api = any(STAGES[s][1] for s in args.stages)
    if needs_api and not (os.environ.get("ANTHROPIC_API_KEY")
                          or os.environ.get("ANTHROPIC_AUTH_TOKEN")):
        sys.exit("Set ANTHROPIC_API_KEY (or run `ant auth login`) before "
                 "running API stages 1-4.")

    for s in args.stages:
        module_name, is_api = STAGES[s]
        print(f"\n=== Stage {s}: {module_name} " + "=" * 40)
        module = __import__(module_name)
        if module_name in ("infer_misconceptions", "simulate_students", "validate_calvi"):
            module.main(limit=args.limit)
        elif module_name == "build_taxonomy":
            module.main(weak=args.weak)
        else:
            module.main()


if __name__ == "__main__":
    main()
