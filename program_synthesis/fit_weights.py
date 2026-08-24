"""Stage 4: turn per-policy distributions into predicted answer
distributions, in two modes.

zero_fit: pure synthesis — the LLM-proposed policy weights are used as-is
    (normalized), plus a small fixed lapse rate. No human data touched.

fitted: MDA-style global fit — one strength multiplier s_c per taxonomy
    category (shared across ALL items; per-item free weights would just
    memorize each distribution) and one lapse rate, fit on TRAIN items by
    minimizing Jensen-Shannon divergence to the empirical distributions.
    Item-level weight = LLM weight * s_{category}, renormalized. The
    veridical multiplier is fixed at 1 for identifiability.

Writes predictions.json with both modes for every item, tagged by split.
"""

import json
import math

import numpy as np
from scipy.optimize import minimize

import common
import config

ZERO_FIT_LAPSE = 0.02


def jsd(p, q):
    """Jensen-Shannon divergence, base 2 (in [0, 1])."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    p, q = p / p.sum(), q / q.sum()
    m = 0.5 * (p + q)

    def kl(a, b):
        mask = a > 0
        return float(np.sum(a[mask] * np.log2(a[mask] / b[mask])))
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)


def tvd(p, q):
    p, q = np.asarray(p, float), np.asarray(q, float)
    return 0.5 * float(np.abs(p / p.sum() - q / q.sum()).sum())


def load_policy_records():
    recs = {}
    with open(config.POLICY_DISTS_JSONL) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                recs[r["item_id"]] = r
    return recs


class ItemMixture:
    """Precomputed matrices for one item: mix policies -> option probs."""

    def __init__(self, rec, options, emp=None):
        self.options = options
        self.policies = list(rec["policy_dists"].keys())
        self.Q = np.array([[rec["policy_dists"][p].get(str(o), 0.0)
                            for o in options] for p in self.policies])
        self.llm_w = np.array([max(rec["policy_weights"].get(p, 0.0), 1e-4)
                               for p in self.policies])
        self.cats = [rec["policy_categories"].get(p) for p in self.policies]
        self.emp = (np.array([emp[str(o)] for o in options])
                    if emp is not None else None)

    def predict(self, cat_strength=None, lapse=ZERO_FIT_LAPSE):
        w = self.llm_w.copy()
        if cat_strength is not None:
            for i, c in enumerate(self.cats):
                if c is not None:
                    w[i] *= cat_strength.get(c, 1.0)
        w = w / w.sum()
        p = w @ self.Q
        k = len(self.options)
        return (1.0 - lapse) * p + lapse / k


def fit_global(mixtures, categories):
    """Fit log-strengths per category + lapse on train mixtures."""
    train = [m for m in mixtures if m.emp is not None]
    cat_list = sorted(categories)

    def unpack(theta):
        strengths = {c: math.exp(t) for c, t in zip(cat_list, theta[:-1])}
        lapse = config.LAPSE_MAX / (1.0 + math.exp(-theta[-1]))
        return strengths, lapse

    def loss(theta):
        strengths, lapse = unpack(theta)
        return float(np.mean([jsd(m.predict(strengths, lapse), m.emp)
                              for m in train]))

    x0 = np.zeros(len(cat_list) + 1)
    x0[-1] = -2.0  # lapse starts small
    res = minimize(loss, x0, method="L-BFGS-B",
                   options={"maxiter": 300})
    strengths, lapse = unpack(res.x)
    return strengths, lapse, float(res.fun)


def main():
    items = common.load_items()
    emp = common.load_empirical_distributions()
    recs = load_policy_records()
    train_ids, test_ids = common.train_test_split(items)
    split = {**{i: "train" for i in train_ids}, **{i: "test" for i in test_ids}}

    mixtures = {}
    for item_id, rec in recs.items():
        if item_id not in items or item_id not in emp:
            continue
        m = ItemMixture(rec, [str(o) for o in items[item_id]["options"]],
                        emp[item_id])
        m.item_id = item_id
        m.split = split.get(item_id, "train")
        mixtures[item_id] = m

    train_mixtures = [m for m in mixtures.values() if m.split == "train"]
    categories = {c for m in mixtures.values() for c in m.cats if c}
    print(f"{len(mixtures)} items with programs+empirical data "
          f"({len(train_mixtures)} train); {len(categories)} active categories")

    strengths, lapse, train_loss = fit_global(train_mixtures, categories)
    print(f"fitted lapse={lapse:.3f}, mean train JSD={train_loss:.4f}")
    with open(config.FITTED_WEIGHTS_JSON, "w") as f:
        json.dump({"category_strengths": strengths, "lapse": lapse,
                   "mean_train_jsd": train_loss}, f, indent=1)

    preds = {}
    for item_id, m in mixtures.items():
        entry = {"split": m.split}
        for mode, p in [("zero_fit", m.predict()),
                        ("fitted", m.predict(strengths, lapse))]:
            entry[mode] = {
                "dist": {o: float(v) for o, v in zip(m.options, p)},
                "jsd": jsd(p, m.emp), "tvd": tvd(p, m.emp),
            }
        preds[item_id] = entry
    with open(config.PREDICTIONS_JSON, "w") as f:
        json.dump(preds, f, indent=1)
    print(f"wrote predictions for {len(preds)} items -> "
          f"{config.PREDICTIONS_JSON.name}")


if __name__ == "__main__":
    main()
