"""Stage 5: compare predicted distributions to the human ones.

Metrics per item: JSD (base 2), TVD, and predicted-vs-empirical correlation
of per-option proportions (pooled across items for the summary).

Comparisons: zero_fit programs, fitted programs, uniform baseline,
all-mass-on-correct baseline, and (if baseline_llm_direct.py was run) Claude
directly predicting the distribution with no program.
"""

import json

import numpy as np
import pandas as pd

import common
import config
from fit_weights import jsd, tvd


def baselines(item, emp_vec, options):
    k = len(options)
    uniform = np.full(k, 1.0 / k)
    oracle_correct = np.full(k, 0.005)
    try:
        ci = options.index(str(item["correct_answer"]))
        oracle_correct[ci] = 1.0
    except ValueError:
        pass
    oracle_correct /= oracle_correct.sum()
    return {"uniform": uniform, "all_correct": oracle_correct}


def load_llm_direct():
    if not config.LLM_DIRECT_JSONL.exists():
        return {}
    return {r["item_id"]: r["dist"]
            for r in common.claude_utils.load_jsonl(config.LLM_DIRECT_JSONL).values()}


def main():
    items = common.load_items()
    emp = common.load_empirical_distributions()
    with open(config.PREDICTIONS_JSON) as f:
        preds = json.load(f)
    llm_direct = load_llm_direct()

    rows = []
    pooled = {}  # method -> (pred_props, emp_props) pooled over options
    for item_id, entry in preds.items():
        item = items[item_id]
        options = [str(o) for o in item["options"]]
        emp_vec = np.array([emp[item_id][o] for o in options])

        methods = {
            "program_zero_fit": np.array(
                [entry["zero_fit"]["dist"][o] for o in options]),
            "program_fitted": np.array(
                [entry["fitted"]["dist"][o] for o in options]),
            **baselines(item, emp_vec, options),
        }
        if item_id in llm_direct:
            d = llm_direct[item_id]
            v = np.array([max(float(d.get(o, 0.0)), 0.0) for o in options])
            if v.sum() > 0:
                methods["llm_direct"] = v / v.sum()

        for name, p in methods.items():
            rows.append({
                "item_id": item_id, "test": item["test"],
                "split": entry["split"], "method": name,
                "jsd": jsd(p, emp_vec), "tvd": tvd(p, emp_vec),
            })
            a, b = pooled.setdefault(name, ([], []))
            a.extend(p / p.sum())
            b.extend(emp_vec / emp_vec.sum())

    df = pd.DataFrame(rows)
    df.to_csv(config.EVAL_CSV, index=False)

    summary = {}
    for (split, method), grp in df.groupby(["split", "method"]):
        summary.setdefault(split, {})[method] = {
            "n_items": int(grp.item_id.nunique()),
            "mean_jsd": float(grp.jsd.mean()),
            "mean_tvd": float(grp.tvd.mean()),
        }
    for method, (a, b) in pooled.items():
        r = float(np.corrcoef(a, b)[0, 1])
        for split in summary:
            if method in summary[split]:
                summary[split][method]["pooled_option_corr_all_items"] = r

    with open(config.EVAL_SUMMARY_JSON, "w") as f:
        json.dump(summary, f, indent=1)

    for split in ["test", "train"]:
        if split not in summary:
            continue
        print(f"\n== {split} ==")
        for method, s in sorted(summary[split].items(),
                                key=lambda kv: kv[1]["mean_jsd"]):
            print(f"  {method:20s} JSD={s['mean_jsd']:.4f} "
                  f"TVD={s['mean_tvd']:.4f} (n={s['n_items']})")


if __name__ == "__main__":
    main()
