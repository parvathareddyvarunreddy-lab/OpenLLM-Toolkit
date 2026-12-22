"use strict";
const $ = id => document.getElementById(id);
const pages = [...document.querySelectorAll("section")];
const demo = () => $("mode").value === "demo";
const money = n => n.toLocaleString("en-US", {
  style: "currency", currency: "USD", maximumFractionDigits: n && n < 1 ? 8 : 2
});
const sum = (list, field) => list.reduce((n, row) => n + row[field], 0);
let models, enabled, historyRows = [], busy = false;

function save(key, value) {
  try { localStorage.setItem(key, JSON.stringify(value)); }
  catch { $("notice").textContent = "Browser storage unavailable. Changes are temporary."; }
}
try {
  const saved = JSON.parse(localStorage.getItem("ollm.history") || "[]");
  if (Array.isArray(saved)) historyRows = saved.filter(r => r && typeof r.demo === "boolean").slice(-1000);
  const dark = JSON.parse(localStorage.getItem("ollm.dark") || "null");
  document.documentElement.classList.toggle("dark", dark ?? matchMedia("(prefers-color-scheme:dark)").matches);
} catch { $("notice").textContent = "Could not load local settings."; }
$("theme").onclick = () => save("ollm.dark", document.documentElement.classList.toggle("dark"));

function element(tag, value) {
  const node = document.createElement(tag);
  node.textContent = value;
  return node;
}
function row(body, ...values) {
  const tr = $(body).insertRow();
  for (const value of values) tr.insertCell().append(value);
  return tr;
}
function show(index) {
  pages.forEach((page, i) => {
    page.hidden = i !== index;
    document.querySelector("nav").children[i].setAttribute("aria-current", i === index);
  });
  if (index === 4) analytics();
  window.scrollTo(0, 0);
}
function calculate() {
  const valid = ["tin","tout","calls"].every(id => $(id).value && $(id).validity.valid);
  const count = +$("calls").value;
  const input = +$("tin").value * count;
  const output = +$("tout").value * count;
  const cost = m => (input * m.input + output * m.output) / 1e6;
  const selected = models.find(m => m.id === $("model").value);
  $("total").textContent = valid ? money(cost(selected)) : "Check workload";
  $("unit").textContent = valid ? money(cost(selected) / count) + " per call" : "Enter whole numbers within limits.";
  $("inCost").textContent = valid ? money(input * selected.input / 1e6) : "—";
  $("outCost").textContent = valid ? money(output * selected.output / 1e6) : "—";
  $("volume").textContent = valid ? (input + output).toLocaleString() : "—";
  $("rates").replaceChildren();
  for (const m of [...models].sort((a,b) => cost(a) - cost(b))) {
    const link = element("a", m.provider === "Ollama" ? "Local ↗" : "Source ↗");
    link.href = m.source;
    link.target = "_blank";
    link.rel = "noopener noreferrer";
    const choose = element("button", m.name);
    choose.append(element("span", m.provider));
    choose.onclick = () => { $("model").value = m.id; calculate(); $("model").focus(); };
    row("rates", choose, money(m.input), money(m.output), valid ? money(cost(m)) : "—", link)
      .classList.toggle("active", m === selected);
  }
}
function tokens() {
  const bytes = new TextEncoder().encode($("sample").value).length;
  const n = Math.ceil(bytes / 4);
  $("estimate").textContent = "≈ " + n.toLocaleString() + " tokens · " + bytes.toLocaleString() + " bytes";
  return n;
}
function validate() {
  $("formatted").textContent = "";
  try {
    const obj = JSON.parse($("json").value, (key, value) => {
      if (typeof value === "number" && (!Number.isFinite(value) ||
          (Number.isInteger(value) && !Number.isSafeInteger(value)))) {
        throw Error("Number outside safe display range. Use a string to preserve digits.");
      }
      return value;
    });
    $("formatted").textContent = JSON.stringify(obj, null, 2);
    $("valid").textContent = "Valid JSON";
  } catch (error) { $("valid").textContent = error.message; }
}
function analytics() {
  const list = historyRows.filter(r => r.demo === demo());
  $("scope").textContent = demo() ? "Offline demo only · simulated costs, local timings" : "Live calls only · estimated costs";
  $("summary").textContent = list.length + " calls · " + money(sum(list, "cost")) + " estimated";
  $("stats").replaceChildren();
  for (const model of models) {
    const group = list.filter(r => r.id === model.id);
    if (group.length) row("stats", model.name, group.length,
      sum(group,"incoming") + sum(group,"outgoing"),
      (sum(group,"ms") / group.length).toFixed(2), money(sum(group,"cost")));
  }
}
function setupRun() {
  $("second").hidden = !$("b").value;
  const ids = [$("a").value, $("b").value].filter(Boolean);
  const count = ids.length * +$("repeat").value;
  const missing = !demo() && ids.some(id => !enabled.includes(id));
  $("explain").textContent = demo()
    ? "Offline demo · deterministic text statistics, not AI answers. Timings measure local processing only."
    : "Live mode sends prompts to selected providers and may incur charges. Enabled at startup: " +
      (enabled.join(", ") || "none") + ". See README for setup.";
  $("run").disabled = missing || busy;
  $("run").textContent = missing ? "Provider disabled" : "Run " + count + (demo() ? " demo" : " live") + (count === 1 ? " call" : " calls");
  analytics();
}
async function request(model, prompt, offline) {
  const response = await fetch("/run", {
    method:"POST", headers:{"Content-Type":"application/json"},
    body:JSON.stringify({model, prompt, demo:offline})
  });
  if (!response.headers.get("content-type")?.includes("application/json")) throw Error("Check request size and server.");
  const data = await response.json();
  if (!response.ok) throw Error(data.error);
  const {answer, ...metrics} = data;
  historyRows.push({...metrics, id:model, demo:offline, date:new Date().toISOString()});
  historyRows = historyRows.slice(-1000);
  save("ollm.history", historyRows);
  analytics();
  return data;
}
async function run() {
  const offline = demo();
  const prompt = $("prompt").value;
  if (!prompt.trim()) { $("progress").textContent = "Enter a prompt first."; return; }
  if (!offline && !confirm($("run").textContent + "? Prompts will be shared with the selected providers. Charges may apply.")) return;
  const controls = ["mode","a","b","repeat","prompt","alternate"];
  busy = true;
  controls.forEach(id => $(id).disabled = true);
  setupRun();
  $("results").replaceChildren();
  const jobs = ["a","b"].filter(id => $(id).value).map(id => {
    const model = $(id).value;
    const card = document.createElement("article");
    const status = element("p", "Queued");
    card.append(element("h2", id.toUpperCase() + " · " + model), status);
    $("results").append(card);
    return {card, status, model, times:[], prompt:id === "b" && $("alternate").value.trim() ? $("alternate").value : prompt};
  });
  let attempted = 0, completed = 0;
  try {
    for (let i=0; i < +$("repeat").value; i++) {
      for (const job of jobs) {
        if (job.failed) continue;
        $("progress").textContent = "Running call " + (++attempted) + "…";
        try {
          const result = await request(job.model, job.prompt, offline);
          completed++;
          job.times.push(result.ms);
          const sorted = [...job.times].sort((a,b) => a-b);
          const mean = sorted.reduce((a,b) => a+b,0) / sorted.length;
          job.status.textContent = (offline ? "Demo" : "Live") + " · Mean " + mean.toFixed(2) +
            " ms · p95 " + sorted[Math.ceil(.95 * sorted.length)-1] + " ms";
          job.card.append(element("p", "#" + (i+1) + " · " + result.ms + " ms · " +
            result.incoming + " in / " + result.outgoing + " out · ≈ " + money(result.cost)),
            element("pre", result.answer));
          const check = element("button","Check JSON");
          check.onclick = () => { $("json").value = result.answer; show(3); validate(); };
          job.card.append(check);
        } catch (error) {
          job.failed = true;
          job.card.append(element("p", error.message));
        }
      }
    }
  } finally {
    $("progress").textContent = completed + " successful calls. Failed models skip remaining runs.";
    controls.forEach(id => $(id).disabled = false);
    busy = false;
    setupRun();
  }
}
async function init() {
  const catalog = await (await fetch("/models")).json();
  models = catalog.models;
  enabled = catalog.enabled;
  $("stamp").textContent = "Standard text rates checked " + catalog.checked + " · Select a model to calculate its cost.";
  pages.forEach((page,i) => {
    const button = element("button",page.dataset.title);
    button.onclick = () => show(i);
    document.querySelector("nav").append(button);
  });
  for (const id of ["model","a","b"]) {
    for (const m of models) $(id).add(new Option(m.provider + " · " + m.name, m.id));
  }
  $("b").value = models[1].id;
  for (const id of ["model","tin","tout","calls"]) $(id).oninput = calculate;
  for (const id of ["mode","a","b","repeat"]) $(id).onchange = () => {
    $("results").replaceChildren();
    $("progress").textContent = "";
    setupRun();
  };
  $("sample").oninput = tokens;
  $("use").onclick = () => { $("tin").value = tokens(); calculate(); show(0); };
  $("validate").onclick = validate;
  $("json").oninput = () => { $("valid").textContent = ""; $("formatted").textContent = ""; };
  $("run").onclick = run;
  $("clear").onclick = () => {
    if (confirm("Delete all toolkit usage history here?")) {
      historyRows = []; save("ollm.history", []); analytics();
    }
  };
  $("export").onclick = () => {
    const link = element("a","");
    link.href = URL.createObjectURL(new Blob([JSON.stringify(historyRows.filter(r => r.demo === demo()),null,2)],{type:"application/json"}));
    link.download = "openllm-usage.json";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href),1000);
  };
  show(0); calculate(); tokens(); setupRun();
}
init().catch(() => $("notice").textContent = "Unable to load toolkit. Restart Python and reload.");
