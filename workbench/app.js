"use strict";

const byId = id => document.getElementById(id);
const params = new URLSearchParams(location.search);
const views = ["library", "architecture", "handoff"];
const drafts = new Map();
const domains = ["域 1", "域 2", "域 3", "域 4", "域 5"];
const levels = ["L0", "L1", "L2", "L3", "L4"];
const viewOf = path => new URL(`../${path}`, location.href).href;
let registry;
let selected;
let view = views.includes(params.get("view")) ? params.get("view") : "library";

function node(tag, text, className) {
  const item = document.createElement(tag);
  if (text !== undefined) item.textContent = text;
  if (className) item.className = className;
  return item;
}

function showView(next, update = true) {
  view = next;
  for (const id of views) {
    byId(id).hidden = id !== view;
    const button = document.querySelector(`[data-view="${id}"]`);
    if (id === view) button.setAttribute("aria-current", "page");
    else button.removeAttribute("aria-current");
  }
  if (update) updateUrl();
}

function updateUrl() {
  const url = new URL(location.href);
  if (view === "library") url.searchParams.delete("view");
  else url.searchParams.set("view", view);
  if (selected) url.searchParams.set("template", selected.id);
  history.replaceState(null, "", url);
}

function selectEditor(open) {
  byId("editorPanel").hidden = !open;
  byId("preview").hidden = open;
  byId("readTab").setAttribute("aria-pressed", String(!open));
  byId("editTab").setAttribute("aria-pressed", String(open));
  if (!open) renderMarkdown(byId("preview"), byId("editor").value);
}

function renderList() {
  const token = byId("query").value.trim().toLowerCase();
  const matches = registry.templates.filter(item => [item.id, item.title, ...item.tags, item.content]
    .some(text => text.toLowerCase().includes(token)));
  byId("count").textContent = matches.length ? `${matches.length} 个档案` : "未找到匹配的档案";
  byId("templates").replaceChildren(...matches.map(item => {
    const button = node("button", item.title, "template");
    button.append(node("small", [item.id, ...item.tags].join(" · ")));
    button.setAttribute("aria-pressed", String(item.id === selected?.id));
    button.onclick = () => selectTemplate(item);
    return button;
  }));
}

function selectTemplate(item, update = true) {
  selected = item;
  byId("detail").hidden = false;
  byId("caseTitle").textContent = item.title;
  byId("caseId").textContent = item.id;
  byId("original").href = viewOf(item.path);
  byId("original").download = "prompt.md";
  byId("sourceNote").textContent = item.source_note || "";
  byId("sourceLink").hidden = !item.source_url;
  if (item.source_url) byId("sourceLink").href = item.source_url;
  byId("editor").value = drafts.get(item.id) ?? item.content;
  byId("newId").value = "";
  byId("status").textContent = "";
  selectEditor(false);
  renderList();
  renderAudit();
  if (update) updateUrl();
}

function auditCurrent() {
  const md = byId("editor").value;
  const timestamps = md.match(/(?<![0-9])0[0-9]:[0-5][0-9](?![0-9])/g) || [];
  const missing = domains.filter(domain => !md.includes(domain));
  const checks = [
    { name:"zero_hardcoded_timestamps", label:"显式时间戳", passed:!timestamps.length, detail:timestamps.slice(0,5).join("、") },
    { name:"five_domains_complete", label:"五域标注", passed:!missing.length, detail:missing.join("、") },
    { name:"z_index_protocol", label:"L0–L4 叠放协议", passed:/(Z-Index|z_index)/.test(md) && levels.every(level => md.includes(level)) },
    { name:"measured_vs_approx_labeled", label:"实测与近似标注", passed:md.includes("实测") && md.includes("近似") },
    { name:"cutout_fallback_declared", label:"抠像降级标记", passed:!/(抠像|cutout_required)/.test(md) || /(降级|fallback_module|无需)/.test(md) }
  ];
  return { passed: checks.every(check => check.passed), checks };
}

function renderAudit() {
  const audit = auditCurrent();
  byId("gateStatus").className = audit.passed ? "good" : "bad";
  byId("gateStatus").textContent = audit.passed ? "通过当前静态扫描" : "有待修正的静态项目";
  byId("checks").replaceChildren(...audit.checks.map(check => node(
    "li", `${check.label} · ${check.passed ? "通过" : "待修正"}${check.detail ? ` · ${check.detail}` : ""}`,
    check.passed ? "good" : "bad"
  )));
  return audit;
}

function download(name, text, type) {
  const link = node("a");
  const url = URL.createObjectURL(new Blob([text], { type }));
  link.href = url;
  link.download = name;
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function setDraft(text) {
  drafts.set(selected.id, text);
  byId("editor").value = text;
  renderAudit();
  if (!byId("preview").hidden) renderMarkdown(byId("preview"), text);
}

async function requestApi(action, payload = {}) {
  const response = await fetch(`/api/${action}`, {
    method: "POST", headers: {"Content-Type":"application/json"}, body:JSON.stringify(payload)
  });
  const result = await response.json();
  if (!response.ok) throw new Error(result.error || "本地操作失败");
  return result;
}

async function load() {
  const response = await fetch("./registry.json", {cache:"no-cache"});
  if (!response.ok) throw new Error(`档案索引读取失败（HTTP ${response.status}）。`);
  registry = await response.json();
  const record = registry.templates.find(item => item.id === params.get("template")) || registry.templates[0];
  byId("mode").textContent = registry.local ? "本地工作台" : "独立网页工作台";
  byId("localTools").hidden = !registry.local;
  byId("localSave").hidden = !registry.local;
  byId("revision").textContent = `档案版本 ${registry.revision.slice(0,12)}`;
  for (const [link, asset] of Object.entries({pdfLink:"pdf",architectureLink:"architecture",protocolLink:"protocol",skillLink:"skill"})) {
    byId(link).href = viewOf(registry.assets[asset].path);
  }
  for (const [target, asset] of Object.entries({architectureBody:"architecture",protocolBody:"protocol",skillBody:"skill"})) {
    renderMarkdown(byId(target), registry.assets[asset].content);
  }
  if (record) selectTemplate(record, false);
  else renderList();
}

for (const button of document.querySelectorAll("[data-view]")) button.onclick = () => showView(button.dataset.view);
byId("query").oninput = () => { if (registry) renderList(); };
byId("readTab").onclick = () => selectEditor(false);
byId("editTab").onclick = () => selectEditor(true);
byId("editor").oninput = event => { drafts.set(selected.id, event.target.value); renderAudit(); };
byId("restore").onclick = () => { setDraft(selected.content); byId("status").textContent = "已恢复仓库原稿。"; };
byId("importPrompt").onchange = async event => {
  const input = event.currentTarget;
  const file = input.files[0];
  input.value = "";
  if (!file) return;
  const target = selected;
  try {
    const text = await file.text();
    if (selected !== target) return;
    if (!text.trim()) throw new Error("选择的 Markdown 文件为空。");
    setDraft(text);
    byId("status").textContent = `已将 ${file.name} 导入当前草稿。`;
  } catch (error) {
    byId("status").textContent = error.message;
  }
};
byId("runAudit").onclick = renderAudit;
byId("downloadPrompt").onclick = () => download("prompt.md", byId("editor").value, "text/markdown;charset=utf-8");
byId("downloadAudit").onclick = async () => {
  const text = byId("editor").value;
  const filename = `${selected.id}-gate2.json`;
  const result = {template_id:selected.id, ...renderAudit()};
  if (crypto.subtle) {
    const digest = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
    result.prompt_sha256 = Array.from(new Uint8Array(digest), value => value.toString(16).padStart(2, "0")).join("");
  }
  download(filename, JSON.stringify(result, null, 2) + "\n", "application/json");
};
byId("savePrompt").onclick = async () => {
  const id = byId("newId").value.trim() || selected.id;
  try {
    await requestApi("templates", {template_id:id, content:byId("editor").value});
    const url = new URL(location.href);
    url.searchParams.set("template", id);
    location.assign(url.href);
  } catch (error) {
    byId("status").textContent = error.message;
  }
};
for (const button of document.querySelectorAll("[data-api]")) {
  button.onclick = async () => {
    const out = byId("localResult");
    button.disabled = true;
    try { out.textContent = JSON.stringify(await requestApi(button.dataset.api), null, 2); }
    catch (error) { out.textContent = error.message; }
    finally { button.disabled = false; }
  };
}
showView(view, false);
load().catch(error => { byId("fatal").textContent = error.message; byId("mode").textContent = "档案加载失败"; });
