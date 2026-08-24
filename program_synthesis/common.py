"""Shared data loading: items, empirical distributions, taxonomy, split."""

import hashlib
import json
import random
from collections import defaultdict

import pandas as pd

import config

# claude_utils lives in misconception_modeling; config put it on sys.path.
import claude_utils  # noqa: F401  (re-exported for the pipeline stages)


def load_items():
    with open(config.ITEMS_JSON) as f:
        return {it["item_id"]: it for it in json.load(f)}


def load_taxonomy():
    with open(config.TAXONOMY_JSON) as f:
        return json.load(f)


def taxonomy_categories():
    """[{code, name, definition}] excluding the non-category bucket."""
    return [c for c in load_taxonomy()["categories"]
            if c["code"] != "no_systematic"]


def load_inferences_by_item():
    by_item = defaultdict(list)
    with open(config.INFERENCES_JSONL) as f:
        for line in f:
            if line.strip():
                rec = json.loads(line)
                by_item[rec["item_id"]].append(rec)
    return by_item


def load_empirical_distributions():
    """item_id -> {option: proportion} over the item's option list.

    Options never chosen by anyone get proportion 0. Proportions are
    renormalized over the item's listed options (a handful of free-text
    responses in the raw data fall outside the option list).
    """
    items = load_items()
    err = pd.read_csv(config.ERROR_DIST_CSV)
    dists = {}
    for item_id, grp in err.groupby("item_id"):
        item = items.get(item_id)
        if item is None or not item["options"]:
            continue
        counts = {str(o): 0.0 for o in item["options"]}
        for _, row in grp.iterrows():
            a = str(row["answer"])
            if a in counts:
                counts[a] += float(row["count"])
        total = sum(counts.values())
        if total > 0:
            dists[item_id] = {o: c / total for o, c in counts.items()}
    return dists


def load_empirical_counts():
    """item_id -> {option: integer count} over the item's listed options."""
    items = load_items()
    err = pd.read_csv(config.ERROR_DIST_CSV)
    counts = {}
    for item_id, grp in err.groupby("item_id"):
        item = items.get(item_id)
        if item is None or not item["options"]:
            continue
        c = {str(o): 0 for o in item["options"]}
        for _, row in grp.iterrows():
            a = str(row["answer"])
            if a in c:
                c[a] += int(row["count"])
        if sum(c.values()) > 0:
            counts[item_id] = c
    return counts


def train_test_split(items=None):
    """Deterministic item split, stratified by test battery.

    Returns (train_ids, test_ids). All questions sharing an image land on the
    same side, so image-level context sharing never crosses the split.
    """
    items = items or load_items()
    by_image = defaultdict(list)
    for it in items.values():
        by_image[(it["test"], it["image_link"])].append(it["item_id"])

    rng = random.Random(config.SPLIT_SEED)
    by_test = defaultdict(list)
    for (test, _img), ids in sorted(by_image.items()):
        by_test[test].append(ids)

    train, test = [], []
    for t, groups in sorted(by_test.items()):
        rng.shuffle(groups)
        n_test = max(1, round(len(groups) * config.TEST_FRACTION))
        for i, ids in enumerate(groups):
            (test if i < n_test else train).extend(ids)
    return sorted(train), sorted(test)


def item_key(item_id: str) -> str:
    """Stable short key for filenames/caches."""
    return hashlib.sha1(item_id.encode()).hexdigest()[:12]


def items_by_image(items=None):
    items = items or load_items()
    by_img = defaultdict(list)
    for it in items.values():
        by_img[it["image_link"]].append(it)
    return by_img
