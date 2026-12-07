import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";

type Group = "metric_only" | "alg2_only" | "both_miss" | "both_hit";
interface Row { seed: number; n_uncovered: number; size: number[]; alg2Miss: boolean[]; metricMiss: boolean[]; share2: number }
interface Chart { k: number; alg2: number; metric: number }

const PREFS_KEY = "study-130-case";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const seedSelect = document.querySelector<HTMLSelectElement>("#seed")!;
const playBtn = document.querySelector<HTMLButtonElement>("#play")!;
const pauseBtn = document.querySelector<HTMLButtonElement>("#pause")!;
const playState = document.querySelector<HTMLElement>("#playstate")!;

let data: StudyData;
let rows: Row[] = [];
let group: Group = "metric_only";
let current: Row | undefined;
let wired = false;

function toRows(d: StudyData): Row[] {
  const f = d.row_fields as string[];
  const at = (name: string) => f.indexOf(name);
  return (d.rows as (number)[][]).map((r) => ({
    seed: r[at("seed")],
    n_uncovered: r[at("n_uncovered")],
    size: [1, 2, 3].map((k) => r[at(`size_${k}`)]),
    alg2Miss: [1, 2, 3].map((k) => r[at(`alg2_miss_${k}`)] === 1),
    metricMiss: [1, 2, 3].map((k) => r[at(`metric_miss_${k}`)] === 1),
    share2: r[at("metric_uncovered_share_2")],
  }));
}

function groupOf(r: Row): Group {
  const a = r.alg2Miss[1], m = r.metricMiss[1];
  if (a && m) return "both_miss";
  if (a) return "alg2_only";
  if (m) return "metric_only";
  return "both_hit";
}

function fillClaims(d: StudyData): void {
  const byId = new Map(d.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    const c = byId.get(el.dataset.claim!);
    el.textContent = c ? c.text : "";
  });
  const list = document.querySelector("#claim-list")!;
  list.replaceChildren(...d.claims.map((c) => {
    const li = document.createElement("li");
    const label = (c as { label?: string }).label ?? "";
    li.innerHTML = `<span class="cid">${c.id}</span> <span class="clabel">${label}</span> `;
    li.append(document.createTextNode(c.text));
    return li;
  }));
}

function drawChart(points: Chart[], total: number): void {
  const w = 520, rowH = 64, top = 24, left = 56, right = 24, h = top + rowH * points.length + 28;
  const top_ = Math.max(...points.map((p) => Math.max(p.alg2, p.metric))) * 1.1;
  const x = (v: number) => left + (v / top_) * (w - left - right);
  const ns = "http://www.w3.org/2000/svg";
  const svg = document.createElementNS(ns, "svg");
  svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
  svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", points.map((p) => `k = ${p.k}: Algorithm 2 ${p.alg2}, metric rule ${p.metric} misses of ${total}`).join("; "));
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const el = document.createElementNS(ns, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    if (text !== undefined) el.textContent = text;
    svg.append(el);
    return el;
  };
  const axisY = top + rowH * points.length;
  add("line", { x1: left, x2: w - right, y1: axisY, y2: axisY, class: "axis" });
  add("line", { x1: x(0), x2: x(0), y1: top - 8, y2: axisY, class: "grid" });
  add("text", { x: x(0), y: axisY + 20, class: "tick", "text-anchor": "start" }, "0");
  add("text", { x: w - right, y: axisY + 20, class: "tick", "text-anchor": "end" }, `misses of ${total}`);
  points.forEach((p, i) => {
    const y = top + rowH * i + rowH / 2;
    add("text", { x: 0, y: y + 5, class: "klabel" }, `k = ${p.k}`);
    add("line", { x1: x(p.alg2), x2: x(p.metric), y1: y, y2: y, class: "gap" });
    add("circle", { cx: x(p.alg2), cy: y, r: 7, class: "dot-alg2" });
    add("rect", { x: x(p.metric) - 6, y: y - 6, width: 12, height: 12, class: "dot-metric" });
    add("text", { x: x(p.alg2), y: y - 14, class: "val val-alg2", "text-anchor": p.k === 3 ? "start" : "middle" }, String(p.alg2));
    add("text", { x: x(p.metric), y: y + 26, class: "val val-metric", "text-anchor": "middle" }, String(p.metric));
  });
  document.querySelector("#chart")!.replaceChildren(svg);
}

function cell(miss: boolean): string {
  return miss ? `<span class="miss">root missed</span>` : `<span class="hit">root in set</span>`;
}

function renderCase(r: Row): void {
  current = r;
  const tbody = document.querySelector("#case tbody")!;
  tbody.innerHTML = [0, 1, 2].map((i) => `<tr data-k="${i + 1}"><th scope="row">k = ${i + 1}</th><td class="num">${r.size[i]}${r.size[i] === 0 ? " (empty set)" : ""}</td><td>${cell(r.alg2Miss[i])}</td><td>${cell(r.metricMiss[i])}</td></tr>`).join("");
  const facts = document.querySelector("#facts")!;
  facts.innerHTML = `<dt>Uncovered vertices in this tree</dt><dd class="num">${r.n_uncovered}</dd>` +
    `<dt>Share of the metric rule's picks that are uncovered, k = 2</dt><dd class="num">${r.share2.toFixed(3)}</dd>`;
  const a = r.alg2Miss[1], m = r.metricMiss[1];
  const say = (miss: boolean) => (miss ? "missed the root" : "kept the root");
  document.querySelector("#verdict")!.textContent = `Tree ${r.seed} at k = 2: Algorithm 2 ${say(a)} and the metric rule ${say(m)}, both with ${r.size[1]} vertices.`;
  writePrefs(PREFS_KEY, { group, seed: r.seed });
}

function setGroup(g: Group, seed?: number): void {
  group = g;
  document.querySelectorAll<HTMLButtonElement>("[data-group]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.group === g)));
  const members = rows.filter((r) => groupOf(r) === g);
  seedSelect.replaceChildren(...members.map((r) => new Option(String(r.seed), String(r.seed))));
  const pick = members.find((r) => r.seed === seed) ?? members[0];
  if (pick) { seedSelect.value = String(pick.seed); renderCase(pick); }
}

const playback = new Playback(3, 900, (i) => {
  document.querySelectorAll("#case tbody tr").forEach((tr, j) => tr.classList.toggle("on", j === i));
}, (s) => { playState.textContent = s; });

function render(d: StudyData): void {
  data = d;
  rows = toRows(d);
  fillClaims(d);
  drawChart(d.chart as Chart[], d.cohort_n as number);
  const example = rows.find((r) => groupOf(r) === "metric_only")!;
  document.querySelector("#example-text")!.textContent = `Saved example: tree ${example.seed}. At k = 2 the metric rule missed the root and Algorithm 2 kept it, with the same ${example.size[1]} vertices.`;
  const saved = readPrefs<{ group: Group; seed: number | null }>(PREFS_KEY, { group: "metric_only", seed: null });
  const valid: Group[] = ["metric_only", "alg2_only", "both_miss", "both_hit"];
  setGroup(valid.includes(saved.group) ? saved.group : "metric_only", typeof saved.seed === "number" ? saved.seed : undefined);
  if (reducedMotion.matches) { playBtn.hidden = true; pauseBtn.hidden = true; playState.hidden = true; }
  if (wired) return;
  wired = true;
  document.querySelectorAll<HTMLButtonElement>("[data-group]").forEach((b) => b.addEventListener("click", () => setGroup(b.dataset.group as Group)));
  seedSelect.addEventListener("change", () => { const r = rows.find((x) => String(x.seed) === seedSelect.value); if (r) renderCase(r); });
  document.querySelector("#example-link")!.addEventListener("click", () => setGroup("metric_only", example.seed));
  playBtn.addEventListener("click", () => { playback.reset(); playback.play(); });
  pauseBtn.addEventListener("click", () => playback.pause());
  document.querySelector("#export")!.addEventListener("click", () => {
    if (!current) return;
    const r = current;
    const byK = Object.fromEntries([0, 1, 2].map((i) => [String(i + 1), { set_size: r.size[i], alg2_has_root: !r.alg2Miss[i], metric_has_root: !r.metricMiss[i] }]));
    downloadJson(`case-${r.seed}.json`, { case: { seed: r.seed, group_at_k2: group, n_uncovered: r.n_uncovered, by_k: byK } }, data, ["C1", "C3", "C5"]);
  });
}

async function start(): Promise<void> {
  status.hidden = false;
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray(d.rows) || !Array.isArray(d.chart)) throw new Error("unexpected data shape");
    render(d);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
