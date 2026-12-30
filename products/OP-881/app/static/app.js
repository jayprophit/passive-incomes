const state = { meta: null, table: null, rows: [], editingId: null };
const $ = (id) => document.getElementById(id);
function toast(msg, isError = false) {
  const el = $("toast"); el.textContent = msg; el.hidden = false;
  el.style.background = isError ? "#8b1e2d" : "#182026";
  clearTimeout(toast._t); toast._t = setTimeout(() => { el.hidden = true; }, 3800);
}
async function api(path, options = {}) {
  const res = await fetch(path, { headers: { "Content-Type": "application/json" }, ...options });
  if (!res.ok) { let msg = res.status + " " + res.statusText; let detail = null; try { detail = await res.json(); msg = detail.error || detail.errors || msg; } catch (_) {} const err = new Error(typeof msg === "string" ? msg : JSON.stringify(msg)); err.detail = detail; throw err; }
  return res.status === 204 ? null : res.json();
}
function el(tag, text, cls) { const n = document.createElement(tag); if (text !== undefined && text !== null) n.textContent = String(text); if (cls) n.className = cls; return n; }
function prettyKey(k) { return k.replaceAll("_", " ").replace(/^./, c => c.toUpperCase()); }
function formatNumber(v) { return typeof v === "number" ? (Number.isInteger(v) ? v.toLocaleString() : v.toLocaleString(undefined, { maximumFractionDigits: 2 })) : String(v); }
function summaryCards(data) {
  const root = $("summary"); root.replaceChildren();
  Object.entries(data).forEach(([k, v]) => {
    const card = el("div", null, "card");
    card.append(el("div", formatNumber(v), "value"), el("div", prettyKey(k), "label"));
    root.append(card);
  });
  renderCharts(data);
}
function svgEl(tag, attrs, text) {
  const n = document.createElementNS("http://www.w3.org/2000/svg", tag);
  Object.entries(attrs || {}).forEach(([k, v]) => n.setAttribute(k, String(v)));
  if (text !== undefined && text !== null) n.textContent = String(text);
  return n;
}
function renderCharts(data) {
  const root = $("charts"); if (!root) return; root.replaceChildren();
  const app = state.meta && state.meta.app_id;
  const sets = app === "OP-881" ? [
    {title: "Recorded flows", items: [["Pledges", data.pledges_recorded], ["Allocations", data.allocations_recorded], ["Unallocated record", data.unallocated_record]]}
  ] : [
    {title: "Treasury events (synthetic)", items: [["Revenue", data.revenue_recorded], ["Rewards", data.rewards_recorded], ["Sinks", data.sinks_recorded], ["Conversion reserve", data.conversion_reserve_recorded]]},
    {title: "Lifetime cost scenarios", items: [["Today", data.lifetime_cost_today], ["Inflated scenario", data.lifetime_cost_inflated_scenario]]}
  ];
  sets.forEach(set => {
    const card = el("div", null, "chart-card"); card.append(el("h3", set.title));
    const items = set.items.filter(x => typeof x[1] === "number" && Number.isFinite(x[1]));
    if (!items.length) { card.append(el("p", "No numeric data yet.", "muted")); root.append(card); return; }
    const max = Math.max(...items.map(x => Math.max(0, x[1])), 1);
    const rowH = 34, labelW = 120, barW = 170, top = 10, h = top * 2 + items.length * rowH;
    const svg = svgEl("svg", {viewBox: "0 0 360 " + h, role: "img", "aria-label": set.title});
    items.forEach((item, i) => {
      const y = top + i * rowH;
      svg.append(svgEl("text", {x: 0, y: y + 14, class: "chart-label"}, item[0]));
      const val = Math.max(0, item[1]);
      const width = Math.max(2, Math.round((val / max) * barW));
      svg.append(svgEl("rect", {x: labelW, y: y + 3, width: width, height: 16, rx: 3, class: "chart-bar"}));
      svg.append(svgEl("text", {x: labelW + barW + 8, y: y + 14, class: "chart-value"}, formatNumber(val)));
    });
    card.append(svg); root.append(card);
  });
}
async function loadSummary() { try { summaryCards(await api("/api/summary")); } catch (e) { toast(e.message, true); } }
function renderTabs() {
  const nav = $("tabs"); nav.replaceChildren();
  Object.entries(state.meta.tables).forEach(([name, info]) => {
    const b = el("button", info.label, "tab" + (state.table === name ? " active" : "")); b.type = "button";
    b.addEventListener("click", () => selectTable(name)); nav.append(b);
  });
}
function fieldControl(name, label, value = "") {
  const wrap = el("div"); const lab = el("label", label); lab.htmlFor = "f-" + name;
  const input = el("input"); input.id = "f-" + name; input.name = name; input.value = value ?? "";
  wrap.append(lab, input); return wrap;
}
function renderForm() {
  const panel = el("div", null, "panel"); const heading = el("h3", (state.editingId ? "Edit " : "Add ") + state.meta.tables[state.table].label); panel.append(heading);
  const form = el("form"); const grid = el("div", null, "form-grid");
  state.meta.tables[state.table].fields.forEach(([name, label]) => grid.append(fieldControl(name, label)));
  const actions = el("div", null, "form-actions");
  const save = el("button", state.editingId ? "Save changes" : "Add record", "btn"); save.type = "submit";
  const cancel = el("button", "Clear", "btn secondary"); cancel.type = "button"; cancel.addEventListener("click", () => { state.editingId = null; renderWorkspace(); });
  actions.append(save, cancel); form.append(grid, actions);
  form.addEventListener("submit", async (ev) => {
    ev.preventDefault(); const data = {};
    new FormData(form).forEach((v, k) => { if (String(v).trim() !== "") data[k] = String(v).trim(); });
    try {
      if (state.editingId) await api(`/api/${state.table}/${state.editingId}`, { method: "PUT", body: JSON.stringify(data) });
      else await api(`/api/${state.table}`, { method: "POST", body: JSON.stringify(data) });
      state.editingId = null; toast("Saved"); await loadSummary(); await selectTable(state.table);
    } catch (e) { toast(e.message, true); }
  });
  panel.append(form); return panel;
}
function renderRecords() {
  const panel = el("div", null, "panel"); panel.append(el("h3", "Records (" + state.rows.length + ")"));
  if (!state.rows.length) { panel.append(el("p", "No records yet. Add one above. Fields are validated by the server.", "muted")); return panel; }
  const list = el("div", null, "records");
  state.rows.forEach(row => {
    const rec = el("article", null, "record"); rec.append(el("h3", row.title || row.stage || row.name || row.module || ("Record #" + row.id)));
    const dl = el("dl", null, "kv");
    Object.entries(row).forEach(([k, v]) => { if (k === "id") return; dl.append(el("dt", prettyKey(k)), el("dd", v === null || v === "" ? "—" : v)); });
    const acts = el("div", null, "record-actions");
    const edit = el("button", "Edit", "btn secondary"); edit.type = "button"; edit.addEventListener("click", () => { state.editingId = row.id; renderWorkspace(row); });
    const del = el("button", "Delete", "btn danger"); del.type = "button"; del.addEventListener("click", async () => { if (!confirm("Delete this record?")) return; try { await api(`/api/${state.table}/${row.id}`, { method: "DELETE" }); toast("Deleted"); await loadSummary(); await selectTable(state.table); } catch (e) { toast(e.message, true); } });
    acts.append(edit, del); rec.append(dl, acts); list.append(rec);
  });
  panel.append(list); return panel;
}
function fillForm(row) {
  const form = $("workspace").querySelector("form"); if (!form || !row) return;
  Object.entries(row).forEach(([k, v]) => { const input = form.elements.namedItem(k); if (input) input.value = v ?? ""; });
  $("workspace").scrollIntoView({ behavior: "smooth", block: "start" });
}
function renderWorkspace(prefill = null) {
  const root = $("workspace"); root.replaceChildren();
  const info = state.meta.tables[state.table];
  if (info && info.read_only) { root.append(renderRecords()); return; }
  root.append(renderForm(), renderRecords());
  if (prefill) fillForm(prefill);
}
async function selectTable(name) {
  state.table = name; state.editingId = null; renderTabs();
  const root = $("workspace"); root.replaceChildren(el("p", "Loading…", "muted"));
  try { state.rows = await api(`/api/${name}`); renderWorkspace(); } catch (e) { root.replaceChildren(el("p", e.message)); toast(e.message, true); }
}
async function boot() {
  try {
    state.meta = await api("/api/meta");
    document.title = state.meta.app_id + " " + state.meta.title;
    $("app-title").textContent = state.meta.title; $("app-desc").textContent = state.meta.description;
    const ul = $("boundaries"); state.meta.boundaries.forEach(b => ul.append(el("li", b)));
    const sel = $("import-table"); sel.replaceChildren();
    Object.entries(state.meta.tables).forEach(([name, info]) => { if (info.read_only) return; const o = el("option", info.label); o.value = name; sel.append(o); });
    await loadSummary(); await selectTable(Object.keys(state.meta.tables)[0]);
  } catch (e) { $("app-title").textContent = "Could not load app"; $("app-desc").textContent = e.message; }
}
async function runImport(commit) {
  const table = $("import-table").value; const format = $("import-format").value; const raw = $("import-data").value.trim();
  if (!table || !raw) { toast("Select a table and enter data", true); return; }
  const payload = { table, format };
  try {
    if (format === "json") { payload.rows = JSON.parse(raw); if (!Array.isArray(payload.rows)) throw new Error("JSON must be an array of row objects"); }
    else { payload.data = raw; }
    const rep = await api(commit ? "/api/import/commit" : "/api/import/preview", { method: "POST", body: JSON.stringify(payload) });
    const pre = $("import-result"); pre.hidden = false; pre.textContent = JSON.stringify(rep, null, 2);
    toast(commit ? "Import committed: " + (rep.imported || 0) + " row(s)" : "Preview: " + rep.valid + " valid, " + rep.invalid + " invalid");
    if (commit) { await loadSummary(); await selectTable(table); }
  } catch (e) {
    const pre = $("import-result"); pre.hidden = false; pre.textContent = JSON.stringify(e.detail || { error: e.message }, null, 2); toast(e.message, true);
  }
}
$("import-preview-btn").addEventListener("click", () => runImport(false));
$("import-commit-btn").addEventListener("click", () => runImport(true));
$("refresh-btn").addEventListener("click", async () => { await loadSummary(); if (state.table) await selectTable(state.table); });
boot();
if ("serviceWorker" in navigator) { window.addEventListener("load", () => navigator.serviceWorker.register("/sw.js").catch(() => {})); }
