"""Streamlit dashboard for browsing program-synthesis outputs.

Run from the repo root (or this folder):

    streamlit run program_synthesis/dashboard.py

Per item it shows: the chart image + question, the interpretation sites the
synthesizer proposed (hypotheses, categories, base rates, per-combo answer
distributions), the synthesized program source and resolved operator
library, and the predicted answer distributions next to the real
participants' empirical distribution.

Reads from program_synthesis/outputs/ and misconception_modeling/outputs/.
"""

import json
from collections import defaultdict
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

PS_OUT = Path(__file__).parent / "outputs"
MM_OUT = Path(__file__).parent.parent / "misconception_modeling" / "outputs"

# Categorical slots from the validated reference palette (fixed order).
METHOD_COLORS = {
    "Participants": "#2a78d6",
    "Program (fitted)": "#eb6834",
    "Program (zero-fit)": "#1baf7a",
    "LLM direct": "#eda100",
}
POLICY_BAR = "#2a78d6"  # single hue: per-policy charts encode magnitude only

st.set_page_config(page_title="Program Synthesis Explorer", layout="wide")


def read_jsonl(path):
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


@st.cache_data
def load_data():
    items = {it["item_id"]: it for it in json.loads((MM_OUT / "items.json").read_text())}

    human = defaultdict(dict)
    err = pd.read_csv(MM_OUT / "error_distributions.csv")
    for row in err.itertuples():
        human[row.item_id][str(row.answer)] = row.proportion

    programs = defaultdict(dict)   # item_id -> round -> record
    for rec in read_jsonl(PS_OUT / "programs.jsonl"):
        programs[rec["item_id"]][rec.get("round", 0)] = rec

    cells = defaultdict(dict)      # item_id -> round -> record
    for rec in read_jsonl(PS_OUT / "cell_records.jsonl"):
        cells[rec["item_id"]][rec.get("round", 0)] = rec

    library = {}
    lib_path = PS_OUT / "library_source.json"
    if lib_path.exists():
        library = json.loads(lib_path.read_text())

    predictions = json.loads((PS_OUT / "predictions.json").read_text())
    llm = {rec["item_id"]: rec["dist"] for rec in read_jsonl(PS_OUT / "baseline_llm_direct.jsonl")}

    specs = {}                      # item_id -> chart spec (incl. misleaders)
    for rec in read_jsonl(PS_OUT / "chart_specs.jsonl"):
        for iid in rec.get("item_ids", []):
            specs[iid] = rec.get("spec", {})

    summary = json.loads((PS_OUT / "evaluation_summary.json").read_text()) \
        if (PS_OUT / "evaluation_summary.json").exists() else {}

    return items, dict(human), dict(programs), dict(cells), predictions, llm, specs, summary, library


items, human, programs, cells, predictions, llm, specs, summary, library = load_data()

item_ids = sorted(programs.keys())

st.sidebar.title("Program Synthesis Explorer")
split_of = {iid: predictions.get(iid, {}).get("split", "?") for iid in item_ids}
split_filter = st.sidebar.multiselect("Split", ["train", "test"], default=["train", "test"])
shown = [iid for iid in item_ids if split_of[iid] in split_filter] or item_ids
item_id = st.sidebar.radio(
    "Item", shown,
    format_func=lambda i: f"[{split_of[i]}] {i}",
)
st.sidebar.divider()
st.sidebar.caption(f"{len(item_ids)} items · {len({i.split(' + ')[0] for i in item_ids})} questions")

item = items.get(item_id, {})
rounds = sorted(programs.get(item_id, {}))
rnd = rounds[-1] if len(rounds) == 1 else st.sidebar.selectbox("Synthesis round", rounds, index=len(rounds) - 1)
prog = programs.get(item_id, {}).get(rnd, {})
pred = predictions.get(item_id, {})
spec = specs.get(item_id, {})

# ---------------------------------------------------------------- header
st.title(item.get("question", item_id))
meta_bits = [f"split: **{split_of.get(item_id, '?')}**"]
if item.get("graph_type"):
    meta_bits.append(f"chart: {item['graph_type']}")
if item.get("task_category"):
    meta_bits.append(f"task: {item['task_category']}")
if item.get("n_responses"):
    meta_bits.append(f"{item['n_responses']} participants")
st.caption(" · ".join(meta_bits))

img_col, info_col = st.columns([2, 3], gap="large")
with img_col:
    if item.get("image_link"):
        st.image(item["image_link"], width="stretch")
    else:
        st.caption("No image available.")
with info_col:
    if item.get("options"):
        st.markdown("**Options:** " + ", ".join(
            f"**{o} ✓**" if str(o) == str(item.get("correct_answer")) else str(o)
            for o in item["options"]))
    if spec.get("misleaders"):
        st.markdown("**Chart misleaders (perceived):**")
        for m in spec["misleaders"]:
            st.markdown(f"- {m}")
    if prog.get("analysis"):
        st.markdown(f"**Synthesis analysis:** {prog['analysis']}")

st.divider()

# -------------------------------------------------------- interpretation sites
st.subheader("Interpretation sites")
rec = cells.get(item_id, {}).get(rnd, {})
rows = []
for si, site in enumerate(rec.get("sites", [])):
    for name in site["names"]:
        spec = site["spec"][name]
        if isinstance(spec, dict):
            rows.append({"site": si, "hypothesis": name,
                         "kind": "misconception", "category": spec["code"],
                         "base": spec["base"] if spec["base"] is not None
                         else "(remaining mass)"})
        else:
            rows.append({"site": si, "hypothesis": name,
                         "kind": "deliberate", "category": "—",
                         "base": spec})
if rows:
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
else:
    st.info("No cell record for this item/round.")

dists = rec.get("combo_dists", {})
if dists:
    options = [str(o) for o in item.get("options", [])] or sorted(
        {o for d in dists.values() for o in d})
    pdf = pd.DataFrame([
        {"combo": c, "answer": o, "probability": d.get(o, 0.0)}
        for c, d in dists.items() for o in options
    ])
    chart = (
        alt.Chart(pdf)
        .mark_bar(color=POLICY_BAR, cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("answer:N", sort=options, title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("probability:Q", scale=alt.Scale(domain=[0, 1]), title="P(answer)"),
            column=alt.Column("combo:N", sort=list(dists), title=None),
            tooltip=["combo", "answer", alt.Tooltip("probability", format=".3f")],
        )
        .properties(width=max(90, 40 * len(options)), height=160)
    )
    st.altair_chart(chart)

st.divider()

# ---------------------------------------------------------------- program
st.subheader("Synthesized program")
c1, c2 = st.columns(2)
c1.caption(f"round {rnd} · attempts: {prog.get('attempts', '—')} · valid: {prog.get('valid', '—')}")
st.code(prog.get("source", "# no program"), language="python")

lib_src = library.get(prog.get("library_hash", ""), "")
with st.expander("Resolved operator library (the full probabilistic model)"):
    st.code(lib_src or "# no library source recorded", language="python")

st.divider()

# ---------------------------------------------------------------- distributions
st.subheader("Answer distributions: program vs. participants")

options = [str(o) for o in item.get("options", [])]
methods = {
    "Participants": human.get(item_id, {}),
    "Program (fitted)": pred.get("fitted", {}).get("dist", {}),
    "Program (zero-fit)": pred.get("zero_fit", {}).get("dist", {}),
    "LLM direct": llm.get(item_id, {}),
}
methods = {m: d for m, d in methods.items() if d}
if not options:
    options = sorted({o for d in methods.values() for o in d})

ddf = pd.DataFrame([
    {"method": m, "answer": o, "probability": d.get(o, 0.0)}
    for m, d in methods.items() for o in options
])
order = [m for m in METHOD_COLORS if m in methods]
dist_chart = (
    alt.Chart(ddf)
    .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
    .encode(
        x=alt.X("answer:N", sort=options, title="Answer",
                axis=alt.Axis(labelAngle=0)),
        xOffset=alt.XOffset("method:N", sort=order),
        y=alt.Y("probability:Q", scale=alt.Scale(domain=[0, 1]), title="P(answer)"),
        color=alt.Color("method:N", sort=order,
                        scale=alt.Scale(domain=order,
                                        range=[METHOD_COLORS[m] for m in order]),
                        legend=alt.Legend(title=None, orient="top")),
        tooltip=["method", "answer", alt.Tooltip("probability", format=".3f")],
    )
    .properties(height=280)
)
st.altair_chart(dist_chart, width="stretch")

fit_rows = [
    {"method": name, "JSD": pred.get(key, {}).get("jsd"), "TVD": pred.get(key, {}).get("tvd")}
    for name, key in [("Program (fitted)", "fitted"), ("Program (zero-fit)", "zero_fit")]
    if pred.get(key)
]
if fit_rows:
    st.caption("Distance from the participant distribution (lower is better):")
    st.dataframe(pd.DataFrame(fit_rows), hide_index=True,
                 column_config={c: st.column_config.NumberColumn(format="%.4f")
                                for c in ("JSD", "TVD")})

with st.expander("Data table"):
    st.dataframe(
        ddf.pivot(index="answer", columns="method", values="probability").reindex(options),
        width="stretch",
    )

# ---------------------------------------------------------------- overview
if summary:
    with st.expander("Pipeline evaluation summary (all items)"):
        rows = [
            {"split": split, "method": m, **{k: v for k, v in stats.items()}}
            for split, per_method in summary.items()
            for m, stats in per_method.items()
        ]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
