"""Sensitivity sweep over execution-tier perception constants.

The execution tier is fixed at literature values, not fitted; this sweep
(spec success criterion) shows test JSD degrades smoothly, not cliff-like,
under +/-50% perturbations of each constant.

    python sensitivity.py --param J_MAX
    python sensitivity.py --all
"""

import argparse
import contextlib
import json

import numpy as np

import common
import config
import executor

SWEEPABLE = ["J_MAX", "SETSIZE_GAMMA", "SWAP_BASE", "HOLD_DECAY",
             "SWAP_SIMILARITY_BOOST", "VP_SIGMA", "STEVENS_AREA",
             "MAGNITUDE_FLOOR"] + \
    [f"CHANNEL_WEBER.{k}" for k in config.CHANNEL_WEBER]


@contextlib.contextmanager
def scaled(param, factor):
    if param.startswith("CHANNEL_WEBER."):
        key = param.split(".", 1)[1]
        old = config.CHANNEL_WEBER[key]
        config.CHANNEL_WEBER[key] = old * factor
        try:
            yield
        finally:
            config.CHANNEL_WEBER[key] = old
    else:
        old = getattr(config, param)
        setattr(config, param, old * factor)
        try:
            yield
        finally:
            setattr(config, param, old)


def sweep_one_item(source, chart_dict, item, param, factors=(0.5, 1.0, 1.5),
                   n=None, seed=None):
    out = {}
    for f in factors:
        with scaled(param, f):
            rec = executor.run_cells(source, chart_dict, item, n=n, seed=seed)
            out[f] = executor.zero_fit_dist(rec)
    return out


def sweep(param, factors=(0.5, 1.0, 1.5), limit=None):
    import execute_programs
    import fit_weights
    import synthesize_programs
    items = common.load_items()
    emp = common.load_empirical_distributions()
    specs = synthesize_programs.load_chart_specs()
    programs = execute_programs.latest_programs()
    _, test_ids = common.train_test_split(items)
    targets = [i for i in sorted(programs) if i in emp and i in test_ids]
    if limit:
        targets = targets[:limit]
    results = {}
    for f in factors:
        jsds = []
        failed = 0
        with scaled(param, f):
            for iid in targets:
                item = items[iid]
                try:
                    rec = executor.run_cells(
                        programs[iid]["source"], specs[item["image_link"]],
                        item, n=config.N_READERS_PER_CELL,
                        seed=config.EXEC_SEED)
                    d = executor.zero_fit_dist(rec)
                    labels = list(d)
                    jsds.append(fit_weights.jsd(
                        [d[l] for l in labels], [emp[iid][l] for l in labels]))
                except Exception:
                    failed += 1
                    continue
        results[f] = {"mean_jsd": float(np.mean(jsds)) if jsds else None,
                      "n_items": len(jsds), "n_failed": failed}
        print(f"{param} x{f}: mean test JSD = {results[f]['mean_jsd']} "
              f"({len(jsds)} items, {failed} failed)")
    return results


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--param", choices=SWEEPABLE)
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--limit", type=int, default=None)
    args = ap.parse_args()
    params = SWEEPABLE if args.all else [args.param]
    out = {p: sweep(p, limit=args.limit) for p in params if p}
    print(json.dumps(out, indent=1))
