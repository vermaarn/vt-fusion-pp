"""Response layer: map recorded internal Estimates to option probabilities.

Pure numpy, no Ctx dependency — shared verbatim by executor (zero-fit
distributions), fit_weights (candidate parameters; mirrored in pytensor),
and validation. The response is metacognitive: softmax over options scaled
by the estimate's own sigma, opt-out onto a skip-style option when
normalized sigma exceeds a criterion (Bays et al. 2024, 'Access to memory
uncertainty'), plus a small capped lapse.
"""

import math

import numpy as np

import config
from dsl import parse_scalar, year_frac, year_distance, is_datelike
from kernels import effort_weights, interp_probs

SKIPLIKE_MARKERS = ("skip", "don't know", "dont know", "cannot", "can't",
                    "not enough", "unanswerable", "none of")

_TRUE = {"true", "yes"}
_FALSE = {"false", "no"}


def _median_gap(vals):
    vs = sorted(v for v in vals if v is not None)
    gaps = [b - a for a, b in zip(vs, vs[1:]) if b > a]
    return float(np.median(gaps)) if gaps else 1.0


def build_options_meta(options, x_categories):
    labels = [str(o) for o in options]
    lower = [l.strip().lower() for l in labels]
    values = [parse_scalar(l) for l in labels]
    cat_lower = [str(c).strip().lower() for c in x_categories]
    x_values, datelike = [], []
    for l, ll in zip(labels, lower):
        if ll in cat_lower:
            x_values.append(float(cat_lower.index(ll)))
        elif is_datelike(l):
            x_values.append(year_frac(l))
        else:
            x_values.append(parse_scalar(l))
        datelike.append(is_datelike(l))
    skip_idx = next((i for i, ll in enumerate(lower)
                     if any(k in ll for k in SKIPLIKE_MARKERS)), None)
    return {"labels": labels, "values": values, "x_values": x_values,
            "datelike": datelike, "skip_idx": skip_idx,
            "scale_value": max(_median_gap(values), 1e-9),
            "scale_x": max(_median_gap(x_values), 1e-9)}


def _match_label(label, labels):
    """Fuzzy label -> option index (exact, then substring)."""
    key = str(label).strip().lower()
    lower = [l.strip().lower() for l in labels]
    if key in lower:
        return lower.index(key)
    for i, ll in enumerate(lower):
        if key in ll or ll in key:
            return i
    head = key.split(",")[0].split(".")[0]
    if head in _TRUE or any(head.startswith(w) for w in _TRUE):
        for i, ll in enumerate(lower):
            h = ll.split(",")[0].split(".")[0]
            if h in _TRUE or any(h.startswith(w) for w in _TRUE):
                return i
    if head in _FALSE or any(head.startswith(w) for w in _FALSE):
        for i, ll in enumerate(lower):
            h = ll.split(",")[0].split(".")[0]
            if h in _FALSE or any(h.startswith(w) for w in _FALSE):
                return i
    return None


def option_probs(record, meta, tau, skip_log_sigma, skip_kappa):
    """One reader record -> probability vector over the item's options."""
    k = len(meta["labels"])
    uniform = np.full(k, 1.0 / k)
    kind = record["kind"]
    if kind == "error":
        return uniform

    if record.get("probs") is not None:               # categorical / bool
        p = np.zeros(k)
        unmatched = 0.0
        for label, mass in record["probs"].items():
            idx = _match_label(label, meta["labels"])
            if idx is None:
                unmatched += mass
            else:
                p[idx] += mass
        p += unmatched * uniform
        tot = p.sum()
        return p / tot if tot > 0 else uniform

    vals = meta["x_values"] if kind == "x" else meta["values"]
    scale = meta["scale_x"] if kind == "x" else meta["scale_value"]
    v, sigma = float(record["value"]), max(float(record["sigma"]), 1e-9)
    d = np.array([
        (year_distance(ov, year_frac(v)) if kind == "x" and meta["datelike"][i]
         and ov is not None else
         abs(v - ov) if ov is not None else np.inf)
        for i, ov in enumerate(vals)])
    s = max(tau * sigma / scale, 1e-9)
    logits = -0.5 * (d / scale / s) ** 2
    finite = np.isfinite(logits)
    if not finite.any():
        return uniform
    p = np.where(finite, np.exp(logits - logits[finite].max()), 0.0)
    p = p / p.sum()

    if meta["skip_idx"] is not None:
        z = (math.log(sigma / scale) - skip_log_sigma) / skip_kappa
        p_skip = 1.0 / (1.0 + math.exp(-z))
        p = (1.0 - p_skip) * p
        p[meta["skip_idx"]] += p_skip
    return p


def default_params():
    return {"alpha": config.DEFAULT_EFFORT_ALPHA,
            "beta": config.DEFAULT_EFFORT_BETA,
            "cat_strength": {},
            "tau": config.RESP_TAU,
            "skip_log_sigma": config.SKIP_LOG_SIGMA,
            "skip_kappa": config.SKIP_KAPPA,
            "lapse": config.ZERO_FIT_LAPSE}


def combo_prob(sites, choices, effort, cat_strength):
    """P(this interpretation combo | effort) = product over sites."""
    p = 1.0
    for site, choice in zip(sites, choices):
        p *= interp_probs(site["spec"], effort, cat_strength)[choice]
    return p


def predict_item(rec, params):
    """Analytic mixture over (combo x effort) cells of recorded estimates."""
    meta = build_options_meta(rec["options"], rec.get("x_categories", []))
    k = len(meta["labels"])
    w_e = effort_weights(params["alpha"], params["beta"], config.EFFORT_GRID)
    total = np.zeros(k)
    for qi, e in enumerate(config.EFFORT_GRID):
        cell_key = str(e)
        combo_ps = [combo_prob(rec["sites"], c["choices"], e,
                               params["cat_strength"]) for c in rec["combos"]]
        z = sum(combo_ps) or 1.0
        for c, cp in zip(rec["combos"], combo_ps):
            cell = c["cells"].get(cell_key)
            if cell is None or not cell["estimates"]:
                continue
            mean_p = np.mean([option_probs(est, meta, params["tau"],
                                           params["skip_log_sigma"],
                                           params["skip_kappa"])
                              for est in cell["estimates"]], axis=0)
            total += w_e[qi] * (cp / z) * mean_p
    total = (1.0 - params["lapse"]) * total + params["lapse"] / k
    total = total / total.sum()
    return {l: float(p) for l, p in zip(meta["labels"], total)}
