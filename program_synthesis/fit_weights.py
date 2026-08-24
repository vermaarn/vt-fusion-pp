"""Stage 4: fit the global cognitive parameters and write predictions.

zero_fit: literature-prior mode — config defaults, cat_strength = 1.
fitted: PyMC posterior over the FITTED TIER only (effort Beta alpha/beta,
    per-taxonomy-category prior strengths, response scale tau, opt-out
    criterion, lapse), Multinomial likelihood over observed human counts on
    TRAIN items. Execution-tier perception constants stay at their
    literature values (see config.py); recorded estimates make P(option)
    analytic in the fitted parameters, so no program re-executes.

Writes fitted_weights.json (posterior mean + sd), fit_posterior.json, and
predictions.json in the schema evaluate.py already reads.
"""

import json
from dataclasses import dataclass

import numpy as np

import common
import config
import response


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


# ---------------------------------------------------------------------------
# Precompute: everything about an item that does not depend on fitted params
# ---------------------------------------------------------------------------

@dataclass
class PrecomputedItem:
    item_id: str
    labels: list
    # numeric-reader tensors  [combo, effort, reader, option] / [c,e,r]
    D: np.ndarray            # normalized distances (np.inf = unmatchable)
    S: np.ndarray            # normalized sigmas (>0); 0 marks non-numeric
    FIXED: np.ndarray        # [c,e,r,o] response rows for categorical/error
    is_numeric: np.ndarray   # [c,e,r] bool
    skip_idx: int            # -1 if none
    sites: list              # from the record
    combo_choices: list      # list of tuples
    cat_codes: list          # sorted category codes appearing in sites


def precompute(rec):
    meta = response.build_options_meta(rec["options"],
                                       rec.get("x_categories", []))
    labels = meta["labels"]
    k = len(labels)
    n_c = len(rec["combos"])
    n_e = len(config.EFFORT_GRID)
    n_r = max(len(c["cells"][str(config.EFFORT_GRID[0])]["estimates"])
              for c in rec["combos"])
    D = np.full((n_c, n_e, n_r, k), np.inf)
    S = np.zeros((n_c, n_e, n_r))
    FIXED = np.zeros((n_c, n_e, n_r, k))
    is_num = np.zeros((n_c, n_e, n_r), bool)
    from dsl import year_frac, year_distance
    for ci, combo in enumerate(rec["combos"]):
        for ei, e in enumerate(config.EFFORT_GRID):
            ests = combo["cells"][str(e)]["estimates"]
            for ri, est in enumerate(ests):
                if est["kind"] in ("value", "x", "count") \
                        and est.get("probs") is None:
                    kind = est["kind"]
                    vals = meta["x_values"] if kind == "x" else meta["values"]
                    scale = meta["scale_x"] if kind == "x" \
                        else meta["scale_value"]
                    v = float(est["value"])
                    for oi, ov in enumerate(vals):
                        if ov is None:
                            continue
                        if kind == "x" and meta["datelike"][oi]:
                            D[ci, ei, ri, oi] = year_distance(
                                ov, year_frac(v)) / scale
                        else:
                            D[ci, ei, ri, oi] = abs(v - ov) / scale
                    S[ci, ei, ri] = max(float(est["sigma"]), 1e-9) / scale
                    is_num[ci, ei, ri] = True
                else:
                    FIXED[ci, ei, ri] = response.option_probs(
                        est, meta, 1.0, 0.0, 1.0)
    codes = sorted({spec["code"] for s in rec["sites"]
                    for spec in s["spec"].values() if isinstance(spec, dict)})
    return PrecomputedItem(
        item_id=rec.get("item_id", "?"), labels=labels, D=D, S=S,
        FIXED=FIXED, is_numeric=is_num,
        skip_idx=-1 if meta["skip_idx"] is None else meta["skip_idx"],
        sites=rec["sites"],
        combo_choices=[tuple(c["choices"]) for c in rec["combos"]],
        cat_codes=codes)


def _combo_weight_np(pre, ci, effort, cat_strength):
    from kernels import interp_probs
    p = 1.0
    for site, choice in zip(pre.sites, pre.combo_choices[ci]):
        p *= interp_probs(site["spec"], effort, cat_strength)[choice]
    return p


def item_probs_numpy(pre, params):
    """Numpy mirror of the pytensor graph; parity-tested vs response.py."""
    from kernels import effort_weights
    k = len(pre.labels)
    w_e = effort_weights(params["alpha"], params["beta"], config.EFFORT_GRID)
    total = np.zeros(k)
    for ei, e in enumerate(config.EFFORT_GRID):
        cw = np.array([_combo_weight_np(pre, ci, e, params["cat_strength"])
                       for ci in range(len(pre.combo_choices))])
        cw = cw / (cw.sum() or 1.0)
        for ci in range(len(pre.combo_choices)):
            probs = _reader_probs_numpy(pre, ci, ei, params)
            total += w_e[ei] * cw[ci] * probs.mean(axis=0)
    total = (1 - params["lapse"]) * total + params["lapse"] / k
    return total / total.sum()


def _reader_probs_numpy(pre, ci, ei, params):
    k = len(pre.labels)
    out = pre.FIXED[ci, ei].copy()
    num = pre.is_numeric[ci, ei]
    if num.any():
        D, S = pre.D[ci, ei][num], pre.S[ci, ei][num][:, None]
        s = np.maximum(params["tau"] * S, 1e-9)
        logits = -0.5 * (D / s) ** 2
        finite = np.isfinite(logits)
        has_finite = finite.any(axis=1)
        mx = np.where(finite, logits, -np.inf).max(axis=1, keepdims=True)
        mx = np.where(has_finite[:, None], mx, 0.0)  # avoid inf-inf=nan warnings
        p = np.where(finite, np.exp(logits - mx), 0.0)
        denom = np.where(has_finite[:, None], p.sum(axis=1, keepdims=True), 1.0)
        p = p / denom
        if pre.skip_idx >= 0:
            z = (np.log(pre.S[ci, ei][num]) - params["skip_log_sigma"]) \
                / params["skip_kappa"]
            p_skip = 1.0 / (1.0 + np.exp(-z))
            p_mixed = p * (1 - p_skip[:, None])
            p_mixed[:, pre.skip_idx] += p_skip
            p = np.where(has_finite[:, None], p_mixed, p)
        # rows with no finite logit at all -> uniform, bypassing skip mixing
        # (matches response.option_probs' early return for this case).
        p[~has_finite] = 1.0 / k
        out[num] = p
    return out


# ---------------------------------------------------------------------------
# PyMC fit
# ---------------------------------------------------------------------------

def fit(train_pre, counts_by_item, draws=800, tune=800, chains=2):
    import pymc as pm
    import pytensor.tensor as pt

    all_codes = sorted({c for pre in train_pre for c in pre.cat_codes})
    code_ix = {c: i for i, c in enumerate(all_codes)}
    grid = np.asarray(config.EFFORT_GRID)

    with pm.Model() as model:
        alpha = pm.Gamma("alpha", 4.0, 2.0)
        beta_ = pm.Gamma("beta", 4.0, 2.0)
        log_s = pm.Normal("log_s", 0.0, 0.5,
                          shape=max(len(all_codes), 1))
        tau = pm.LogNormal("tau", 0.0, 0.3)
        skip = pm.Normal("skip_log_sigma", 0.0, 1.0)
        lapse = pm.Deterministic(
            "lapse", config.LAPSE_MAX * pm.Beta("lapse_raw", 1.0, 9.0))

        logw = (alpha - 1) * pt.log(grid) + (beta_ - 1) * pt.log(1 - grid)
        w_e = pt.exp(logw - pt.logsumexp(logw))

        for pre in train_pre:
            counts = np.array([counts_by_item[pre.item_id].get(l, 0)
                               for l in pre.labels])
            p = _item_probs_pt(pre, pt, w_e, log_s, code_ix, tau, skip,
                               lapse)
            pm.Multinomial(f"obs_{pre.item_id}", n=int(counts.sum()),
                           p=p, observed=counts)

        idata = pm.sample(draws=draws, tune=tune, chains=chains,
                          progressbar=False, random_seed=7,
                          target_accept=0.9)

    post = idata.posterior
    point = {
        "alpha": float(post["alpha"].mean()),
        "beta": float(post["beta"].mean()),
        "tau": float(post["tau"].mean()),
        "skip_log_sigma": float(post["skip_log_sigma"].mean()),
        "skip_kappa": config.SKIP_KAPPA,
        "lapse": float(post["lapse"].mean()),
        "cat_strength": {c: float(np.exp(post["log_s"][:, :, i].mean()))
                         for c, i in code_ix.items()},
    }
    return idata, point


def _item_probs_pt(pre, pt, w_e, log_s, code_ix, tau, skip, lapse):
    """pytensor mirror of item_probs_numpy."""
    k = len(pre.labels)
    total = pt.zeros(k)
    for ei, e in enumerate(config.EFFORT_GRID):
        cw = []
        for ci in range(len(pre.combo_choices)):
            p = pt.constant(1.0)
            for site, choice in zip(pre.sites, pre.combo_choices[ci]):
                spec = site["spec"]
                terms = {}
                for n, v in spec.items():
                    if isinstance(v, dict):
                        base = v["base"]
                        if base is None:
                            explicit = sum(x for x in spec.values()
                                           if not isinstance(x, dict))
                            n_marked = sum(isinstance(x, dict)
                                           for x in spec.values())
                            base = max(1 - explicit, 0.0) / max(n_marked, 1)
                        terms[n] = base * pt.exp(log_s[code_ix[v["code"]]]) \
                            * (1 - e)
                    else:
                        terms[n] = pt.constant(float(v))
                z = sum(terms.values())
                p = p * terms[choice] / z
            cw.append(p)
        cws = pt.stack(cw)
        cwn = cws / pt.sum(cws)
        for ci in range(len(pre.combo_choices)):
            num = pre.is_numeric[ci, ei]
            fixed_mean = pre.FIXED[ci, ei][~num].sum(axis=0)
            n_readers = pre.is_numeric[ci, ei].shape[0]
            if num.any():
                D = pt.constant(np.where(np.isfinite(pre.D[ci, ei][num]),
                                         pre.D[ci, ei][num], 1e9))
                fin = pt.constant(
                    np.isfinite(pre.D[ci, ei][num]).astype(float))
                row_has = pt.sum(fin, axis=1)
                S = pt.constant(pre.S[ci, ei][num][:, None])
                s = pt.maximum(tau * S, 1e-9)
                logits = -0.5 * (D / s) ** 2
                ex = pt.exp(logits - pt.max(logits, axis=1, keepdims=True)) \
                    * fin
                denom = pt.switch(row_has[:, None] > 0,
                                  pt.sum(ex, axis=1, keepdims=True), 1.0)
                pnum = ex / denom
                if pre.skip_idx >= 0:
                    z = (pt.log(pt.constant(pre.S[ci, ei][num])) - skip) \
                        / config.SKIP_KAPPA
                    ps = 1.0 / (1.0 + pt.exp(-z))
                    pnum = pnum * (1 - ps[:, None])
                    pnum = pt.set_subtensor(
                        pnum[:, pre.skip_idx],
                        pnum[:, pre.skip_idx] + ps)
                # rows with no finite logit -> uniform, replacing the whole
                # row AFTER skip mixing (matches option_probs' early return,
                # which bypasses skip mixing entirely for that case).
                pnum = pt.switch(row_has[:, None] > 0, pnum, 1.0 / k)
                cell_mean = (pt.sum(pnum, axis=0) + fixed_mean) / n_readers
            else:
                cell_mean = pt.constant(fixed_mean / max(n_readers, 1))
            total = total + w_e[ei] * cwn[ci] * cell_mean
    total = (1 - lapse) * total + lapse / k
    return total / pt.sum(total)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def load_cell_records():
    recs = {}
    with open(config.CELL_RECORDS_JSONL) as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                recs[r["item_id"]] = r
    return recs


def main():
    items = common.load_items()
    emp = common.load_empirical_distributions()
    counts = common.load_empirical_counts()
    recs = load_cell_records()
    train_ids, test_ids = common.train_test_split(items)
    split = {**{i: "train" for i in train_ids},
             **{i: "test" for i in test_ids}}

    pres = {iid: precompute(r) for iid, r in recs.items()
            if iid in items and iid in emp}
    train_pre = [p for iid, p in pres.items()
                 if split.get(iid) == "train" and iid in counts]
    print(f"{len(pres)} items ({len(train_pre)} train) — fitting")

    idata, point = fit(train_pre, counts)
    zero = response.default_params()
    with open(config.FITTED_WEIGHTS_JSON, "w") as f:
        json.dump(point, f, indent=1)
    sd = {v: float(idata.posterior[v].std())
          for v in ("alpha", "beta", "tau", "skip_log_sigma", "lapse")}
    with open(config.FIT_POSTERIOR_JSON, "w") as f:
        json.dump({"posterior_sd": sd}, f, indent=1)

    preds = {}
    for iid, pre in pres.items():
        entry = {"split": split.get(iid, "train")}
        empv = np.array([emp[iid][l] for l in pre.labels])
        for mode, params in (("zero_fit", zero), ("fitted", point)):
            p = item_probs_numpy(pre, params)
            entry[mode] = {"dist": {l: float(v)
                                    for l, v in zip(pre.labels, p)},
                           "jsd": jsd(p, empv), "tvd": tvd(p, empv)}
        preds[iid] = entry
    with open(config.PREDICTIONS_JSON, "w") as f:
        json.dump(preds, f, indent=1)
    print(f"wrote predictions for {len(preds)} items")


if __name__ == "__main__":
    main()
