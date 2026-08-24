"""Stage 1: image -> ChartSpec.

One Claude vision call per *image* (not per item). All questions asked about
the image are shown so extraction covers every element any of them needs; the
resulting spec is shared by every item on that image.
"""

import argparse
from typing import Optional

from pydantic import BaseModel, Field

import common
import config


class PointSpec(BaseModel):
    x: str = Field(description=(
        "x position: numeric string, date (e.g. '07/01/08'), or category "
        "label, exactly as the axis shows it."))
    y: str = Field(description="Data value at this x (numeric string).")


class SeriesSpec(BaseModel):
    name: str = Field(description=(
        "Series name as the legend/labels give it (or the single implicit "
        "series' axis title)."))
    mark: str = Field(description=(
        "One of: line, bar, point, area, arc, segment."))
    color: str = Field(default="", description=(
        "Rendered color of this series' marks, as a simple color word "
        "('blue', 'light green'). Used to model legend-confusion errors "
        "between similar-looking series."))
    stack: Optional[str] = Field(default=None, description=(
        "Stack group id if this series is a segment of a stacked bar/area; "
        "list series bottom-to-top order as 'group:index' e.g. 'stack:0'."))
    points: list[PointSpec] = Field(description=(
        "The series' data, densely enough sampled that values, extrema, "
        "crossings, and trends can be recomputed from the points alone. For "
        "stacked marks give SEGMENT values (lengths), not cumulative tops."))
    notes: str = Field(default="", description=(
        "Anything unusual about how this series is drawn."))


class AxisSpec(BaseModel):
    label: str = Field(default="")
    kind: str = Field(description="One of: linear, log, categorical, time.")
    min: Optional[str] = Field(default=None, description="Axis minimum shown.")
    max: Optional[str] = Field(default=None, description="Axis maximum shown.")
    ticks: list[str] = Field(default_factory=list, description=(
        "Labeled tick/gridline positions, in order. Sparse gridlines matter: "
        "list exactly the ones drawn."))
    categories: list[str] = Field(default_factory=list, description=(
        "For categorical/time axes: the category labels left-to-right."))
    truncated: bool = Field(default=False, description=(
        "True if a quantitative axis does not start at zero."))
    reversed: bool = Field(default=False, description=(
        "True if the axis runs opposite to convention."))


class TableRow(BaseModel):
    row: str = Field(description="Row label.")
    cells: dict[str, str] = Field(description="column label -> cell value.")


class ChartSpecOut(BaseModel):
    chart_type: str = Field(description=(
        "e.g. line, bar, stacked_bar, 100_stacked_bar, stacked_area, area, "
        "scatter, bubble, pie, radial, map, table, treemap, histogram, "
        "dot_plot."))
    x_axis: AxisSpec
    y_axis: AxisSpec
    series: list[SeriesSpec]
    legend: dict[str, str] = Field(default_factory=dict, description=(
        "legend label -> series name, when they differ or mapping is "
        "error-prone (adjacent similar colors etc.)."))
    table: list[TableRow] = Field(default_factory=list, description=(
        "For table/map/treemap charts where per-region or per-cell values "
        "fit a table better than series."))
    annotations: list[str] = Field(default_factory=list, description=(
        "Text annotations, callouts, reference lines drawn on the chart."))
    misleaders: list[str] = Field(default_factory=list, description=(
        "Deceptive or error-inviting design features: truncated/inverted "
        "axes, sparse gridlines, missing data, misleading annotations, "
        "cherry-picked ranges, non-normalized values, partial final "
        "periods, confusable legend colors, 3D distortion, etc."))


SYSTEM = (
    "You extract a faithful structured scene description of a data "
    "visualization so that downstream programs can recompute, from your "
    "numbers alone, anything a careful human reader could read off the "
    "chart. Estimate values as precisely as the rendering allows. Also "
    "record the chart's error-inviting design features, because the "
    "downstream programs model how real readers misread this chart."
)


def build_targets():
    by_img = common.items_by_image()
    targets = []
    for image_link, its in sorted(by_img.items()):
        targets.append({"key": image_link, "image_link": image_link,
                        "items": sorted(its, key=lambda i: i["item_id"])})
    return targets


def worker(t):
    questions = "\n".join(
        f"- {it['question']} (options: {', '.join(map(str, it['options']))})"
        for it in t["items"])
    prompt = (
        "Extract the ChartSpec for the visualization above.\n\n"
        "These questions will be asked about it — make sure every element, "
        "series, region, and axis detail they touch is captured:\n"
        f"{questions}\n\n"
        "For stacked charts give segment values bottom-to-top with the "
        "'stack' field. For tables/maps fill `table`. List all misleaders."
    )
    result = common.claude_utils.structured_call(
        [common.claude_utils.image_block(t["image_link"]),
         {"type": "text", "text": prompt}],
        ChartSpecOut,
        system=SYSTEM,
    )
    spec = result.model_dump()
    # Flatten table rows for the DSL's fuzzy lookup.
    spec["table"] = [{"row": r["row"], **r["cells"]} for r in spec["table"]]
    spec["x_axis"]["ticks"] = spec["x_axis"].get("ticks") or []
    return {"key": t["key"], "image_link": t["image_link"],
            "item_ids": [it["item_id"] for it in t["items"]], "spec": spec}


def main(limit=None):
    targets = build_targets()
    print(f"{len(targets)} unique images")
    common.claude_utils.run_cached(targets, config.CHART_SPECS_JSONL, worker,
                                   limit=limit)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=None)
    main(**vars(ap.parse_args()))
