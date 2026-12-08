import "./base.css";
import "./style.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { readPrefs, writePrefs } from "./prefs";
import { Playback, reducedMotion } from "./playback";

type Method = "greedy" | "pure" | "nucleus0.95" | "human";
interface Case {
  id: string;
  opening: string;
  repeat: number[];
  control: number[];
  growth: number;
  completions: Record<Method, { text: string; repeats: boolean }>;
}
interface SiteData extends StudyData {
  case_claim_ids: string[];
  cohort: { mean_repeat: number[]; mean_control: number[]; growth_mean: number; n: number };
  cases: Case[];
}

const PREFS_KEY = "degeneration-viewer";
const METHOD_NAMES: Record<Method, string> = { greedy: "Greedy", pure: "Pure sampling", "nucleus0.95": "Nucleus, p 0.95", human: "Human text" };
const SVGNS = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends Element = HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

let playback: Playback | undefined;
let wired = false;

function claim(data: StudyData, id: string): { text: string; display_values: string[] } {
  const c = data.claims.find((x) => x.id === id);
  if (!c) throw new Error(`claim ${id} missing`);
  return c;
}

// Marks each sentence that repeats an earlier one, built with text nodes only.
function fillTranscript(el: HTMLElement, text: string): void {
  el.replaceChildren();
  const seen = new Set<string>();
  for (const part of text.match(/[^.!?\n]+[.!?]*|\n+/g) ?? []) {
    const key = part.trim();
    if (key.length >= 12 && seen.has(key)) {
      const m = document.createElement("mark");
      m.textContent = part;
      el.append(m);
    } else {
      el.append(document.createTextNode(part));
    }
    if (key.length >= 12) seen.add(key);
  }
}

function fmt(v: number): string {
  return v.toFixed(3);
}

function drawLadder(data: SiteData, c: Case, upTo: number): void {
  const svg = $<SVGSVGElement>("#ladder");
  for (const n of Array.from(svg.querySelectorAll("g"))) n.remove();
  const W = 520, H = 300, L = 56, R = 16, T = 16, B = 44;
  const all = [...c.repeat, ...c.control, ...data.cohort.mean_repeat, ...data.cohort.mean_control];
  const lo = Math.floor(Math.min(...all));
  const x = (r: number) => L + (r / 5) * (W - L - R);
  const y = (v: number) => T + (v / lo) * (H - T - B);
  const g = document.createElementNS(SVGNS, "g");
  const add = (tag: string, attrs: Record<string, string | number>, text?: string) => {
    const el = document.createElementNS(SVGNS, tag);
    for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
    if (text !== undefined) el.textContent = text;
    g.append(el);
    return el;
  };
  for (let v = 0; v >= lo; v--) {
    add("line", { x1: L, x2: W - R, y1: y(v), y2: y(v), class: "grid" });
    add("text", { x: L - 8, y: y(v) + 4, "text-anchor": "end", class: "tick" }, String(v));
  }
  for (let r = 0; r <= 5; r++) add("text", { x: x(r), y: H - B + 18, "text-anchor": "middle", class: "tick" }, String(r));
  add("text", { x: (L + W - R) / 2, y: H - 6, "text-anchor": "middle", class: "axis" }, "earlier copies");
  const path = (vals: number[], n: number, stepped: boolean) => {
    let d = `M${x(0)},${y(vals[0])}`;
    for (let r = 1; r <= n; r++) d += stepped ? `H${x(r)}V${y(vals[r])}` : `L${x(r)},${y(vals[r])}`;
    return d;
  };
  add("path", { d: path(data.cohort.mean_repeat, 5, true), class: "mean" });
  add("path", { d: path(data.cohort.mean_control, 5, false), class: "mean" });
  add("path", { d: path(c.control, upTo, false), class: "control" });
  add("path", { d: path(c.repeat, upTo, true), class: "repeat" });
  for (let r = 0; r <= upTo; r++) add("circle", { cx: x(r), cy: y(c.repeat[r]), r: 4, class: "repeat-dot" });
  svg.append(g);
  $("#ladder-desc").textContent = `Segment after 0 to 5 copies of itself: ${c.repeat.map(fmt).join(", ")}. After copies of other text: ${c.control.map(fmt).join(", ")}.`;
}

function showCase(data: SiteData, c: Case, method: Method): void {
  $("#case-growth").textContent = `${fmt(c.growth)} nats per token`;
  const tbody = $("#compare tbody");
  tbody.replaceChildren();
  const meanRepeat = claim(data, "C4").display_values.slice(2, 8);
  for (let r = 0; r <= 5; r++) {
    const tr = document.createElement("tr");
    const th = document.createElement("th");
    th.scope = "row";
    th.textContent = String(r);
    tr.append(th);
    for (const v of [fmt(c.repeat[r]), fmt(c.control[r]), meanRepeat[r]]) {
      const td = document.createElement("td");
      td.textContent = v;
      tr.append(td);
    }
    tbody.append(tr);
  }
  const comp = c.completions[method];
  $("#loop-flag").textContent = method === "human"
    ? "Human continuation from WebText. Ends in a repetition loop under the paper's rule: " + (comp.repeats ? "yes" : "no")
    : `${METHOD_NAMES[method]}, GPT-2 small, 100 tokens. Ends in a repetition loop under the paper's rule: ${comp.repeats ? "yes" : "no"}`;
  fillTranscript($("#completion"), comp.text);
  playback?.pause();
  playback = new Playback(6, 500, (i) => drawLadder(data, c, i), (s) => {
    $("#playstate").textContent = s;
    $("#play").textContent = s === "playing" ? "Pause" : s === "done" ? "Replay" : "Play";
  });
  drawLadder(data, c, 5);
  $("#playstate").textContent = "paused";
  $("#play").textContent = "Play";
}

function render(data: SiteData): void {
  const c1 = claim(data, "C1"), c2 = claim(data, "C2"), c4 = claim(data, "C4");
  $("#headline").textContent = `${c1.text} ${c2.text}`;
  const ctl = c4.display_values;
  $("#control-line").textContent = `Averaged over the 30 documents, copies of other text did not raise the segment's log probability: it was ${ctl[2]} with no copies and ${ctl[12]} after 5 copies of other text, while 5 copies of the segment itself brought it to ${ctl[7]}.`;
  const example = data.cases.find((c) => c.completions.greedy.repeats) ?? data.cases[0];
  fillTranscript($("#example"), example.completions.greedy.text);
  $("#example-note").textContent = `Document opening: "${example.opening} ..."`;
  $("#repro").textContent = claim(data, "C7").text;
  $("#baseline-note").textContent = claim(data, "C10").text;
  $("#ext-result").textContent = `${c4.text} ${claim(data, "C6").text}`;
  $("#ext-target").textContent = claim(data, "C3").text;
  $("#ext-single").textContent = claim(data, "C5").text;
  $("#limits").textContent = claim(data, "C11").text;
  $("#validation").textContent = claim(data, "C8").text;
  $("#rerun").textContent = claim(data, "C9").text;
  $("#cohort-growth").textContent = `${c1.display_values[2]} nats per token`;
  const list = $("#claims-list");
  list.replaceChildren(...data.claims.map((c) => {
    const li = document.createElement("li");
    const b = document.createElement("strong");
    b.textContent = `${c.id}. `;
    li.append(b, document.createTextNode(c.text));
    return li;
  }));

  const prefs = readPrefs(PREFS_KEY, { caseId: data.cases[0].id, method: "greedy" as Method });
  const select = $<HTMLSelectElement>("#case-select");
  select.replaceChildren(...data.cases.map((c) => new Option(`${c.opening} ...`, c.id)));
  const current = { caseObj: data.cases.find((c) => c.id === prefs.caseId) ?? data.cases[0], method: (prefs.method in METHOD_NAMES ? prefs.method : "greedy") as Method };
  select.value = current.caseObj.id;
  const radio = document.querySelector<HTMLInputElement>(`input[name=method][value="${current.method}"]`);
  if (radio) radio.checked = true;
  showCase(data, current.caseObj, current.method);
  if (reducedMotion.matches) $("#play").hidden = true;

  if (wired) return;
  wired = true;
  select.addEventListener("change", () => {
    current.caseObj = data.cases.find((c) => c.id === select.value) ?? data.cases[0];
    showCase(data, current.caseObj, current.method);
    writePrefs(PREFS_KEY, { caseId: current.caseObj.id, method: current.method });
  });
  for (const r of Array.from(document.querySelectorAll<HTMLInputElement>("input[name=method]"))) {
    r.addEventListener("change", () => {
      current.method = r.value as Method;
      showCase(data, current.caseObj, current.method);
      writePrefs(PREFS_KEY, { caseId: current.caseObj.id, method: current.method });
    });
  }
  $("#play").addEventListener("click", () => {
    if (!playback) return;
    if ($("#playstate").textContent === "playing") playback.pause();
    else {
      if ($("#playstate").textContent === "done") playback.jump(0);
      playback.play();
    }
  });
  $("#export").addEventListener("click", () => {
    const c = current.caseObj;
    downloadJson(`degeneration-case-${c.id}.json`, {
      case_id: c.id,
      growth: c.growth,
      repeat: c.repeat,
      control: c.control,
      cohort_growth_mean: data.cohort.growth_mean,
      method_shown: current.method,
      loop_flags: Object.fromEntries(Object.entries(c.completions).map(([m, v]) => [m, v.repeats])),
    }, data, data.case_claim_ids);
  });
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as SiteData;
    if (!Array.isArray(data.cases) || !data.cases.length || !data.cohort) throw new Error("unexpected data shape");
    render(data);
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

$("#retry").addEventListener("click", () => void start());
void start();
