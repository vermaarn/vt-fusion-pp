"""Stage 5: Turn misconceptions into item features and test whether they
explain difficulty beyond test / task / graph type.

This is the bridge back to the CogSci paper (Verma & Fan, 2025), which found
those three coarse features explain only a modest share of reliable item-level
difficulty variance. Here each item gets one feature per misconception
category: the share of the item's responses that landed on cycle-consistent
distractors affording that misconception. We then compare binomial GLMs
predicting item accuracy:

  baseline:  correct ~ test + task_category + graph_type
  full:      baseline + misconception-category features

and report McFadden pseudo-R^2 / deviance explained for each. (The paper used
trial-level mixed-effects logistic models in R; this is a Python item-level
approximation — export ITEM_FEATURES_CSV into the existing lme4 workflow in
analysis/ for the publication-grade version.)

No API calls.
"""

import json
import re

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

import claude_utils
import config


def build_features():
    with open(config.ITEMS_JSON) as f:
        items = pd.DataFrame(json.load(f))
    with open(config.TAXONOMY_JSON) as f:
        tax = json.load(f)
    sims = claude_utils.load_jsonl(config.SIMULATIONS_JSONL)
    inferences = claude_utils.load_jsonl(config.INFERENCES_JSONL)
    flag = tax["consistency_flag"]

    # Sanitize codes into valid patsy/model-formula identifiers.
    def clean(code):
        return "m_" + re.sub(r"\W+", "_", code).strip("_")

    code_map = {c["code"]: clean(c["code"]) for c in tax["categories"]}
    codes = sorted(set(code_map.values()))
    feat = pd.DataFrame(0.0, index=items.item_id, columns=codes)
    for key, code in tax["assignments"].items():
        sim = sims.get(key)
        inf = inferences.get(key)
        if sim is None or inf is None or not sim.get(flag) or code not in code_map:
            continue
        # Feature value = share of the item's responses on this distractor.
        feat.loc[inf["item_id"], code_map[code]] += inf["proportion"]

    feat = feat.reset_index()
    out = items.merge(feat, on="item_id")
    out.to_csv(config.ITEM_FEATURES_CSV, index=False)
    print(f"Wrote item features ({len(codes)} misconception columns) -> "
          f"{config.ITEM_FEATURES_CSV}")
    return out, codes


def fit_models(df, codes):
    df = df.copy()
    df["n_correct"] = (df.prop_correct * df.n_responses).round().astype(int)
    df["n_wrong"] = df.n_responses - df.n_correct
    df["task_type"] = df.task_type.fillna("unknown").astype(str)
    df["graph_type_common"] = df.graph_type_common.fillna("unknown").astype(str)

    # Drop misconception columns that never occur (all-zero -> singular).
    active = [c for c in codes if df[c].sum() > 0]

    base_formula = "n_correct + n_wrong ~ C(test) + C(task_type) + C(graph_type_common)"
    full_formula = base_formula + " + " + " + ".join(active) if active else base_formula

    results = {}
    for name, formula in [("baseline", base_formula), ("full", full_formula)]:
        m = smf.glm(formula, data=df, family=sm.families.Binomial()).fit()
        null = smf.glm("n_correct + n_wrong ~ 1", data=df,
                       family=sm.families.Binomial()).fit()
        mcfadden = 1 - m.llf / null.llf
        dev_expl = 1 - m.deviance / null.deviance
        results[name] = (m, mcfadden, dev_expl)

    lines = []
    for name, (m, mcf, dev) in results.items():
        lines.append(f"{name:>8}: df_model={int(m.df_model)}  "
                     f"McFadden R2={mcf:.3f}  deviance explained={dev:.3f}  "
                     f"AIC={m.aic:.1f}")
    (mb, mcf_b, _), (mf, mcf_f, _) = results["baseline"], results["full"]
    lr = 2 * (mf.llf - mb.llf)
    lines.append(f"LR chi2 (full vs baseline) = {lr:.1f} on "
                 f"{int(mf.df_model - mb.df_model)} df")
    report = "\n".join(lines) + "\n\n" + str(results["full"][0].summary())
    with open(config.REGRESSION_SUMMARY, "w") as f:
        f.write(report)
    print("\n".join(lines))
    print(f"Full summary -> {config.REGRESSION_SUMMARY}")


def main():
    df, codes = build_features()
    fit_models(df, codes)


if __name__ == "__main__":
    main()
