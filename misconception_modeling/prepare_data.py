"""Stage 0: Build the item table and empirical error distributions.

Aggregates trial-level responses (all five tests) into:
  - outputs/items.json: one record per item (question, options, correct answer,
    image URL, test/task/graph metadata, CALVI misleader labels where present)
  - outputs/error_distributions.csv: one row per (item, chosen answer), with
    counts, proportions, and the mean ability of participants who chose it.

No API calls. Run first.
"""

import json

import numpy as np
import pandas as pd

import config


def normalize(ans):
    if pd.isna(ans):
        return None
    return str(ans).strip()


# Coarse task types following the paper's common categories (value
# identification / arithmetic computation / statistical inference).
# Heuristic mapping over the raw per-test labels.
TASK_MAP = {
    "value_identification": {
        "retrieve_value", "retrieve value", "elementary", "level_1",
        "min", "max", "find_extremum", "find extremum",
    },
    "arithmetic_computation": {
        "average", "intersection", "intermediate", "level_2",
        "make_comparisons", "make comparisons", "determine_range",
        "aggregate values",
    },
    "statistical_inference": {
        "trend", "trendcomp", "find correlations/trends",
        "find_correlations_trends", "comprehensive", "level_3",
        "make predictions", "find_anomolies", "find_clusters",
        "characterize_distribution",
    },
}
_TASK_LOOKUP = {raw: coarse for coarse, raws in TASK_MAP.items() for raw in raws}


def coarse_task(raw):
    if pd.isna(raw):
        return "unknown"
    return _TASK_LOOKUP.get(str(raw).strip().lower(), "unknown")


def coarse_graph(raw):
    """Normalize the messy per-test graph labels (incl. BRBF filenames)."""
    if pd.isna(raw):
        return "unknown"
    g = str(raw).strip().lower()
    if "table" in g:
        return "table"
    if g.startswith("bg"):
        return "bar"
    if g.startswith("lg"):
        return "line"
    if g.startswith("sp"):
        return "scatter"
    if "100" in g:
        return "100_stacked_bar"
    if "stacked area" in g:
        return "stacked_area"
    if "stacked bar" in g:
        return "stacked_bar"
    for key, name in [("scatter", "scatter"), ("bubble", "scatter"),
                      ("choropleth", "map"), ("histogram", "histogram"),
                      ("treemap", "treemap"), ("pie", "pie"),
                      ("dot", "dot_plot"), ("radial", "radial"),
                      ("area", "area"), ("bar", "bar"), ("line", "line")]:
        if key in g:
            return name
    return "unknown"


def main():
    df = pd.read_csv(config.RESPONSES_CSV, low_memory=False)
    df["answer_norm"] = df["answer"].map(normalize)
    df["correct_norm"] = df["correct_answer"].map(normalize)

    # Participant ability = overall proportion correct across their session.
    ability = df.groupby("participant_id")["is_correct"].mean().rename("ability")
    df = df.merge(ability, on="participant_id")

    # ---- items table -------------------------------------------------------
    mc_cols = [f"mc{i}" for i in range(1, 21) if f"mc{i}" in df.columns]
    items = []
    for qi, g in df.groupby("question_image"):
        row = g.iloc[0]
        options = []
        for c in mc_cols:
            vals = g[c].dropna().unique()
            if len(vals):
                v = normalize(vals[0])
                if v and v not in options:
                    options.append(v)
        items.append({
            "item_id": qi,
            "question": row["question"],
            "options": options,
            "correct_answer": normalize(row["correct_answer"]),
            "image_link": row["image_link"],
            "test": row["test_type"],
            "task_category": row.get("task_category"),
            "graph_type": row.get("graph_type") if pd.notna(row.get("graph_type")) else row.get("chart_type"),
            "task_type": coarse_task(row.get("task_category")),
            "graph_type_common": coarse_graph(
                row.get("graph_type") if pd.notna(row.get("graph_type")) else row.get("chart_type")),
            "misleader_type": row["misleader_type"] if pd.notna(row["misleader_type"]) else None,
            "misleading_answer": normalize(row["misleading_answer"]),
            "n_responses": int(len(g)),
            "prop_correct": float(g["is_correct"].mean()),
        })
    with open(config.ITEMS_JSON, "w") as f:
        json.dump(items, f, indent=2)

    # ---- error distributions ----------------------------------------------
    rows = []
    for qi, g in df.groupby("question_image"):
        correct = normalize(g.iloc[0]["correct_answer"])
        n = len(g)
        for ans, ga in g.groupby("answer_norm"):
            rows.append({
                "item_id": qi,
                "test": g.iloc[0]["test_type"],
                "answer": ans,
                "is_correct": int(ans == correct),
                "count": len(ga),
                "proportion": len(ga) / n,
                "mean_ability_of_choosers": float(ga["ability"].mean()),
                "mean_rt_of_choosers": float(ga["time_spent"].mean()),
            })
    err = pd.DataFrame(rows).sort_values(["item_id", "count"], ascending=[True, False])
    err.to_csv(config.ERROR_DIST_CSV, index=False)

    n_targets = len(err[(err.is_correct == 0) & (err["count"] >= config.MIN_ERROR_COUNT)])
    print(f"Wrote {len(items)} items -> {config.ITEMS_JSON}")
    print(f"Wrote {len(err)} (item, answer) rows -> {config.ERROR_DIST_CSV}")
    print(f"{n_targets} wrong answers with count >= {config.MIN_ERROR_COUNT} "
          f"(these become misconception-inference targets)")


if __name__ == "__main__":
    main()
