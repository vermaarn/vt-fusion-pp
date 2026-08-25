// Static re-implementation of dashboard.py: same data, same filters, same layout.

const state = {
  taxonomy: null,
  inferences: null,
  items: null,
  selection: "(overview)",
  testFilter: new Set(),
  kindFilter: new Set(),
  minProp: 0,
  sortBy: "max distractor proportion (desc)",
};

async function loadData() {
  const [taxonomy, inferences, items] = await Promise.all([
    fetch("data/taxonomy.json").then((r) => r.json()),
    fetch("data/misconception_inferences.json").then((r) => r.json()),
    fetch("data/items.json").then((r) => r.json()),
  ]);

  const assignments = taxonomy.assignments;
  for (const rec of inferences) {
    rec.category = assignments[rec.key] ?? null;
  }

  const itemsById = {};
  for (const it of items) itemsById[it.item_id] = it;

  state.taxonomy = taxonomy;
  state.inferences = inferences;
  state.items = itemsById;
  state.categories = Object.fromEntries(taxonomy.categories.map((c) => [c.code, c]));

  state.byCategory = {};
  for (const rec of inferences) {
    if (rec.category) {
      (state.byCategory[rec.category] ??= []).push(rec);
    }
  }

  state.testFilter = new Set([...new Set(inferences.map((r) => r.test))].sort());
  state.kindFilter = new Set([...new Set(inferences.map((r) => r.error_kind))].sort());
}

function catCodesSorted() {
  return Object.keys(state.byCategory).sort(
    (a, b) => state.byCategory[b].length - state.byCategory[a].length
  );
}

function catLabel(code) {
  const nItems = new Set(state.byCategory[code].map((r) => r.item_id)).size;
  return `${state.categories[code].name} (${nItems} items)`;
}

function keep(rec) {
  return (
    state.testFilter.has(rec.test) &&
    state.kindFilter.has(rec.error_kind) &&
    rec.proportion >= state.minProp
  );
}

function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (k === "class") node.className = v;
    else if (k === "html") node.innerHTML = v;
    else if (k.startsWith("on")) node.addEventListener(k.slice(2), v);
    else node.setAttribute(k, v);
  }
  for (const c of [].concat(children)) {
    if (c == null) continue;
    node.appendChild(typeof c === "string" ? document.createTextNode(c) : c);
  }
  return node;
}

// ---------------- sidebar ----------------

function renderSidebar() {
  const nav = document.getElementById("cat-nav");
  nav.innerHTML = "";

  const overviewBtn = el(
    "button",
    {
      class: "cat-item" + (state.selection === "(overview)" ? " active" : ""),
      onclick: () => {
        state.selection = "(overview)";
        render();
      },
    },
    "All misconceptions (overview)"
  );
  nav.appendChild(overviewBtn);

  for (const code of catCodesSorted()) {
    const btn = el(
      "button",
      {
        class: "cat-item" + (state.selection === code ? " active" : ""),
        onclick: () => {
          state.selection = code;
          render();
        },
      },
      catLabel(code)
    );
    nav.appendChild(btn);
  }

  const testDiv = document.getElementById("test-filter");
  testDiv.innerHTML = "";
  const allTests = [...new Set(state.inferences.map((r) => r.test))].sort();
  for (const t of allTests) {
    const id = `test-${t}`;
    testDiv.appendChild(
      el("label", { for: id }, [
        el("input", {
          type: "checkbox",
          id,
          checked: state.testFilter.has(t) ? "checked" : null,
          onchange: (e) => {
            if (e.target.checked) state.testFilter.add(t);
            else state.testFilter.delete(t);
            renderContent();
          },
        }),
        t,
      ])
    );
  }

  const kindDiv = document.getElementById("kind-filter");
  kindDiv.innerHTML = "";
  const allKinds = [...new Set(state.inferences.map((r) => r.error_kind))].sort();
  for (const k of allKinds) {
    const id = `kind-${k}`;
    kindDiv.appendChild(
      el("label", { for: id }, [
        el("input", {
          type: "checkbox",
          id,
          checked: state.kindFilter.has(k) ? "checked" : null,
          onchange: (e) => {
            if (e.target.checked) state.kindFilter.add(k);
            else state.kindFilter.delete(k);
            renderContent();
          },
        }),
        k,
      ])
    );
  }

  const minPropInput = document.getElementById("min-prop");
  minPropInput.value = state.minProp;
  minPropInput.oninput = (e) => {
    state.minProp = parseFloat(e.target.value);
    document.getElementById("min-prop-value").textContent = state.minProp.toFixed(2);
    renderContent();
  };
  document.getElementById("min-prop-value").textContent = state.minProp.toFixed(2);
}

// ---------------- overview ----------------

function renderOverview(container) {
  container.appendChild(el("h2", {}, "Misconception taxonomy overview"));
  container.appendChild(
    el(
      "div",
      { class: "caption" },
      `${state.taxonomy.categories.length} categories · ${state.inferences.length} distractor inferences · ` +
        `${Object.keys(state.items).length} items · consistency: ${state.taxonomy.consistency_flag}`
    )
  );

  const rows = [];
  for (const code of catCodesSorted()) {
    const recs = state.byCategory[code].filter(keep);
    if (!recs.length) continue;
    rows.push({
      code,
      name: state.categories[code].name,
      items: new Set(recs.map((r) => r.item_id)).size,
      distractors: recs.length,
      meanProp: recs.reduce((s, r) => s + r.proportion, 0) / recs.length,
      definition: state.categories[code].definition,
    });
  }

  if (!rows.length) {
    container.appendChild(el("div", { class: "empty-state" }, "No records match the current filters."));
    return;
  }

  rows.sort((a, b) => b.items - a.items);
  const maxItems = Math.max(...rows.map((r) => r.items));

  const chart = el("div", { class: "bar-chart" });
  for (const r of rows) {
    const pct = (r.items / maxItems) * 100;
    chart.appendChild(
      el("div", { class: "bar-row" }, [
        el("div", { class: "bar-label", title: r.name }, r.name),
        el("div", { class: "bar-track" }, el("div", { class: "bar-fill", style: `width:${pct}%` })),
        el("div", { class: "bar-value" }, String(r.items)),
      ])
    );
  }
  container.appendChild(chart);

  const table = el("table", { class: "overview-table" });
  table.appendChild(
    el("thead", {}, el("tr", {}, ["Misconception", "Items", "Distractors", "Mean proportion", "Definition"].map((h) => el("th", {}, h))))
  );
  const tbody = el("tbody");
  for (const r of rows) {
    tbody.appendChild(
      el("tr", {}, [
        el("td", {}, r.name),
        el("td", {}, String(r.items)),
        el("td", {}, String(r.distractors)),
        el("td", {}, r.meanProp.toFixed(2)),
        el("td", {}, r.definition),
      ])
    );
  }
  table.appendChild(tbody);
  container.appendChild(table);

  container.appendChild(
    el("div", { class: "caption", style: "margin-top:20px" }, "Pick a misconception in the sidebar to see its items and images.")
  );
}

// ---------------- single category ----------------

function renderCategory(container, code) {
  const cat = state.categories[code];
  const recs = state.byCategory[code].filter(keep);

  container.appendChild(el("h2", {}, cat.name));
  container.appendChild(el("div", { class: "code-tag" }, `code: ${cat.code}`));
  container.appendChild(el("div", { class: "definition" }, [el("strong", {}, "Definition: "), cat.definition]));

  const itemIds = [...new Set(recs.map((r) => r.item_id))];
  const meanProp = recs.length ? recs.reduce((s, r) => s + r.proportion, 0) / recs.length : null;

  container.appendChild(
    el("div", { class: "metrics-row" }, [
      el("div", { class: "metric" }, [el("div", { class: "value" }, String(itemIds.length)), el("div", { class: "label" }, "Items")]),
      el("div", { class: "metric" }, [el("div", { class: "value" }, String(recs.length)), el("div", { class: "label" }, "Distractors")]),
      el("div", { class: "metric" }, [
        el("div", { class: "value" }, meanProp === null ? "—" : meanProp.toFixed(2)),
        el("div", { class: "label" }, "Mean proportion"),
      ]),
    ])
  );

  if (!recs.length) {
    container.appendChild(el("div", { class: "empty-state" }, "No records match the current filters."));
    return;
  }

  const select = el(
    "select",
    {
      class: "sort-select",
      onchange: (e) => {
        state.sortBy = e.target.value;
        renderContent();
      },
    },
    ["max distractor proportion (desc)", "item difficulty (hardest first)", "item id"].map((opt) =>
      el("option", { value: opt, selected: state.sortBy === opt ? "selected" : null }, opt)
    )
  );
  container.appendChild(el("div", {}, [el("div", { class: "filter-label" }, "Sort items by"), select]));

  const perItem = {};
  for (const iid of itemIds) perItem[iid] = recs.filter((r) => r.item_id === iid);

  if (state.sortBy.startsWith("max")) {
    itemIds.sort((a, b) => Math.max(...perItem[b].map((r) => r.proportion)) - Math.max(...perItem[a].map((r) => r.proportion)));
  } else if (state.sortBy.startsWith("item difficulty")) {
    itemIds.sort((a, b) => (state.items[a]?.prop_correct ?? 1) - (state.items[b]?.prop_correct ?? 1));
  } else {
    itemIds.sort();
  }

  for (const iid of itemIds) {
    const item = state.items[iid] ?? {};
    const card = el("div", { class: "item-card" });

    const imgCol = el("div", {});
    if (item.image_link) {
      imgCol.appendChild(el("img", { class: "item-image", src: item.image_link, alt: item.question ?? iid }));
    } else {
      imgCol.appendChild(el("div", { class: "item-image-placeholder" }, "No image available."));
    }
    card.appendChild(imgCol);

    const infoCol = el("div", {});
    infoCol.appendChild(el("div", { class: "item-question" }, item.question ?? iid));

    const metaParts = [
      item.test ? item.test.toUpperCase() : null,
      item.graph_type,
      item.task_category,
      item.n_responses ? `${item.n_responses} responses` : null,
      item.prop_correct != null ? `${Math.round(item.prop_correct * 100)}% correct` : null,
    ].filter(Boolean);
    infoCol.appendChild(el("div", { class: "item-meta" }, metaParts.join(" · ")));

    if (item.options) {
      infoCol.appendChild(el("div", { class: "item-field" }, [el("strong", {}, "Options: "), item.options.join(", ")]));
    }
    infoCol.appendChild(el("div", { class: "item-field" }, [el("strong", {}, "Correct answer: "), item.correct_answer ?? "—"]));
    if (item.misleader_type) {
      infoCol.appendChild(el("div", { class: "item-field" }, [el("strong", {}, "Misleader: "), item.misleader_type]));
    }

    const sortedRecs = [...perItem[iid]].sort((a, b) => b.proportion - a.proportion);
    for (const rec of sortedRecs) {
      const dcard = el("div", { class: "distractor-card" });
      dcard.appendChild(
        el("div", { class: "distractor-wrong" }, [
          el("strong", {}, "Wrong answer: "),
          `${rec.wrong_answer} — ${Math.round(rec.proportion * 100)}% of responses ` +
            `(mean ability ${rec.mean_ability_of_choosers.toFixed(2)}, ${rec.error_kind})`,
        ])
      );
      dcard.appendChild(el("div", { class: "distractor-label" }, [el("em", {}, rec.short_label), ` — ${rec.misconception}`]));
      dcard.appendChild(
        el("details", { class: "reasoning" }, [el("summary", {}, "Reasoning trace"), el("div", {}, rec.reasoning_trace)])
      );
      infoCol.appendChild(dcard);
    }

    card.appendChild(infoCol);
    container.appendChild(card);
  }
}

// ---------------- render ----------------

function renderContent() {
  const container = document.getElementById("content");
  container.innerHTML = "";
  if (state.selection === "(overview)") {
    renderOverview(container);
  } else {
    renderCategory(container, state.selection);
  }
}

function render() {
  renderSidebar();
  renderContent();
}

loadData().then(render);
