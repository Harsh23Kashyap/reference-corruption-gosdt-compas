import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";
import { drawChart, keyOf, mark } from "./chart";

interface Cell {
  fold: number; dose: number; side: "below" | "band" | "above"; result: "tie" | "gap" | "below_control";
  ref_train_errors: number; n_train: number; root_guess_bound: number; control_objective: number; delta_R: number;
  theorem43_bound: number; bound_holds: boolean; slack_share: number | null; status: string;
  train_errors: number; leaves: number; depth: number; train_acc: number; test_acc: number;
}
interface Control {
  fold: number; status: string; train_errors: number; n_train: number; n_test: number; leaves: number; depth: number;
  objective: number; train_acc: number; test_acc: number;
}
interface Site extends StudyData {
  rule: { tie_margin: number; band: number; lambda: number };
  doses: number[];
  cells: Cell[];
  controls: Control[];
  saved: { fold: number; dose: number };
  claims: { id: string; text: string; label: string; display_values: string[]; evidence: string[] }[];
}

const PREFS_KEY = "gosdt-crossing-prefs";
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const status = $("#status"), errorBox = $("#error"), app = $("#app"), chartBlock = $("#chart-block");

const signed = (v: number, digits: number) => (v > 0 ? "+" : v < 0 ? "-" : "") + Math.abs(v).toFixed(digits);
const fixed = (v: number, digits: number) => v.toFixed(digits);
const statusWord = (s: string) => (s.endsWith("NON_CONVERGENCE") ? "not converged" : s.endsWith("CONVERGED") ? "converged" : s);
const ruleSays = (c: Cell) => (c.side === "below" ? "tie" : c.side === "above" ? "gap" : "not scored");
const observed = (c: Cell) => (c.result === "below_control" ? "under the control" : c.result);

function h<K extends keyof HTMLElementTagNameMap>(tag: K, props: Partial<Record<string, string>> = {}, ...kids: (Node | string)[]) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(props)) if (v !== undefined) node.setAttribute(k, v);
  node.append(...kids);
  return node;
}

// Overlay scrollbars hide the cue, so a region whose content is wider than its box says that it scrolls.
const hints = new Map<Element, HTMLElement>();
const scrollWatch = new ResizeObserver((entries) => {
  for (const e of entries) {
    const region = e.target.closest<HTMLElement>(".scroll-region");
    const hint = region && hints.get(region);
    if (region && hint) hint.hidden = region.scrollWidth <= region.clientWidth + 1;
  }
});
function watchScroll(region: HTMLElement): void {
  if (hints.has(region)) return;
  const hint = h("p", { class: "scroll-hint", "aria-hidden": "true", hidden: "" }, region.dataset.scrollHint ?? "Scroll sideways for the rest of the table");
  region.after(hint);
  hints.set(region, hint);
  scrollWatch.observe(region);
  if (region.firstElementChild) scrollWatch.observe(region.firstElementChild);
}
function unwatchScroll(region: HTMLElement): void {
  scrollWatch.unobserve(region);
  if (region.firstElementChild) scrollWatch.unobserve(region.firstElementChild);
  hints.delete(region);
}

function pairs(list: [string, string][]): DocumentFragment {
  const frag = document.createDocumentFragment();
  for (const [k, v] of list) frag.append(h("dt", {}, k), h("dd", {}, v));
  return frag;
}

// Claims a cell bears on: its side's primary rate, the band or miss notes, and the tie definition.
function claimIds(c: Cell): string[] {
  const ids = c.side === "below" ? ["C1", "C3"] : c.side === "above" ? ["C2", "C3"] : ["C5"];
  if (c.side === "above" && c.result === "tie") ids.push("C4", "C6");
  if (c.side === "below" && c.delta_R !== 0) ids.push("C22");
  return [...ids, "C9"];
}

function reading(c: Cell) {
  const predicted = c.side === "below" ? "tie" : c.side === "above" ? "gap" : null;
  return { predicted, observed: c.result, rule_agrees: predicted === null ? null : predicted === c.result };
}

function verdict(c: Cell, band: number): string {
  const margin = signed(c.root_guess_bound - c.control_objective, 5);
  const where = c.side === "below" ? "under the no-guess optimum: the rule says tie"
    : c.side === "above" ? `past the optimum by more than ${band}: the rule says gap`
    : `inside the ${band} band: not scored`;
  const r = reading(c);
  const judged = r.rule_agrees === null ? "" : r.rule_agrees ? " The rule was right." : " The rule was wrong.";
  return `Root bound ${margin}, ${where}. Observed ${observed(c)}, ΔR ${signed(c.delta_R, 5)}.${judged}`;
}

function render(data: Site): void {
  const controls = new Map(data.controls.map((c) => [c.fold, c]));
  const cells = new Map(data.cells.map((c) => [keyOf(c.fold, c.dose), c]));
  const folds = data.controls.map((c) => c.fold);
  const prefs = readPrefs(PREFS_KEY, { fold: data.saved.fold, dose: data.saved.dose });
  let fold = folds.includes(Number(prefs.fold)) ? Number(prefs.fold) : data.saved.fold;
  let dose = data.doses.includes(Number(prefs.dose)) ? Number(prefs.dose) : data.saved.dose;

  // Saved run line on the first screen.
  const saved = cells.get(keyOf(data.saved.fold, data.saved.dose))!;
  const savedCtl = controls.get(saved.fold)!;
  $("#saved-line").replaceChildren(
    h("p", { class: "run-line" }, `Fold ${saved.fold}, dose ${saved.dose}`),
    h("dl", { class: "pair-list" }, pairs([
      ["Root bound past the no-guess optimum", signed(saved.root_guess_bound - saved.control_objective, 5)],
      ["Rule says", ruleSays(saved)],
      ["Objective lost, ΔR", signed(saved.delta_R, 5)],
      ["Observed", `${observed(saved)}, with ${saved.leaves} leaves against the control's ${savedCtl.leaves}`],
    ])),
  );

  const place = drawChart($("#chart"), data.cells, data.rule.band, data.rule.tie_margin);
  const legend = $("#legend");
  legend.replaceChildren();
  for (const [kind, text] of [["tie", "Tie"], ["gap", "Gap"], ["band", "Band, not scored"]] as const) {
    const icon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    icon.setAttribute("viewBox", "-8 -8 16 16");
    icon.setAttribute("aria-hidden", "true");
    icon.append(mark(kind, 0, 0));
    legend.append(h("li", {}, icon, text));
  }
  const selIcon = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  selIcon.setAttribute("viewBox", "-8 -8 16 16");
  selIcon.setAttribute("aria-hidden", "true");
  const ringIcon = document.createElementNS("http://www.w3.org/2000/svg", "circle");
  ringIcon.setAttribute("r", "6");
  ringIcon.setAttribute("class", "m-sel");
  selIcon.append(ringIcon);
  legend.append(h("li", {}, selIcon, "Chosen run"));

  const foldBox = $("#folds");
  foldBox.replaceChildren();
  const foldButtons = folds.map((f) => {
    const b = h("button", { type: "button", "data-fold": String(f), "aria-pressed": "false" }, `Fold ${f}`);
    b.addEventListener("click", () => { playback.pause(); choose(f, dose); });
    foldBox.append(b);
    return b;
  });

  const table = $("#runs");
  let compareRegion: HTMLElement | null = null;
  document.querySelectorAll<HTMLElement>("#main .scroll-region").forEach(watchScroll);
  function drawRuns(): void {
    const ctl = controls.get(fold)!;
    const head = h("thead", {}, h("tr", {},
      h("th", { scope: "col" }, "Dose"), h("th", { scope: "col" }, "Past optimum"), h("th", { scope: "col" }, "Rule says"),
      h("th", { scope: "col" }, "ΔR"), h("th", { scope: "col" }, "Observed"), h("th", { scope: "col" }, "Leaves"),
      h("th", { scope: "col" }, "Training errors"), h("th", { scope: "col" }, "Solver")));
    const body = h("tbody", {}, h("tr", { class: "control-line" },
      h("th", { scope: "row" }, "Control, no guess"), h("td", {}, ""), h("td", {}, ""), h("td", {}, ""), h("td", {}, ""),
      h("td", {}, String(ctl.leaves)), h("td", {}, String(ctl.train_errors)), h("td", {}, statusWord(ctl.status))));
    for (const d of data.doses) {
      const c = cells.get(keyOf(fold, d))!;
      const btn = h("button", { type: "button", "data-dose": String(d), "aria-pressed": String(d === dose), "aria-label": `Dose ${d}` }, String(d));
      btn.addEventListener("click", () => { playback.pause(); choose(fold, d); });
      body.append(h("tr", {}, h("th", { scope: "row" }, btn), h("td", {}, signed(c.root_guess_bound - c.control_objective, 5)),
        h("td", {}, ruleSays(c)), h("td", {}, signed(c.delta_R, 5)), h("td", {}, observed(c)), h("td", {}, String(c.leaves)),
        h("td", {}, String(c.train_errors)), h("td", {}, statusWord(c.status))));
    }
    table.replaceChildren(h("caption", {}, `Fold ${fold}: the control and its 8 dosed runs`), head, body);
  }

  function drawEvidence(): void {
    const c = cells.get(keyOf(fold, dose))!;
    const ctl = controls.get(fold)!;
    $("#case-title").textContent = `Fold ${fold}, dose ${dose}`;
    $("#verdict").textContent = verdict(c, data.rule.band);
    const row = (label: string, a: string, b: string) => h("tr", {}, h("th", { scope: "row" }, label), h("td", {}, a), h("td", {}, b));
    if (compareRegion) unwatchScroll(compareRegion);
    compareRegion = h("div", { class: "scroll-region", role: "region", "aria-label": "Guessed tree against the control", tabindex: "0" }, h("table", { class: "compare" },
      h("caption", {}, "Guessed tree against the control on this fold"),
      h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Measure"), h("th", { scope: "col" }, "Guessed tree"), h("th", { scope: "col" }, "Control"))),
      h("tbody", {},
        row(`Training errors of\u00a0${c.n_train}`, String(c.train_errors), String(ctl.train_errors)),
        row("Leaves and depth", `${c.leaves}, ${c.depth}`, `${ctl.leaves}, ${ctl.depth}`),
        row("Objective", fixed(c.control_objective + c.delta_R, 5), fixed(ctl.objective, 5)),
        row(`Test accuracy on ${ctl.n_test}\u00a0rows`, fixed(c.test_acc, 4), fixed(ctl.test_acc, 4)),
        row("Solver", statusWord(c.status), statusWord(ctl.status)),
        row("Guessed root bound, e(p)\u00a0+\u00a0λ", fixed(c.root_guess_bound, 5), "no guess"),
        row("Theorem 4.3 bound", `${fixed(c.theorem43_bound, 5)}, ${c.bound_holds ? "holds" : "violated"}`, ""),
        row("Share of that slack used", c.slack_share === null ? "none, a tie" : fixed(c.slack_share, 3), ""))));
    $("#compare").replaceChildren(compareRegion,
      ...(c.status.endsWith("NON_CONVERGENCE") ? [h("p", { class: "note" }, "This fit did not converge: gosdt warned that the result may not be optimal. The protocol counts it as recorded.")] : []));
    watchScroll(compareRegion);
    place(keyOf(fold, dose));
  }

  function choose(f: number, d: number): void {
    const foldChanged = f !== fold || !table.hasChildNodes();
    fold = f; dose = d;
    foldButtons.forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.fold) === fold)));
    if (foldChanged) drawRuns();
    else table.querySelectorAll<HTMLButtonElement>("button[data-dose]").forEach((b) => b.setAttribute("aria-pressed", String(Number(b.dataset.dose) === dose)));
    drawEvidence();
    writePrefs(PREFS_KEY, { fold, dose });
  }

  const playBtn = $<HTMLButtonElement>("#play"), playState = $("#playstate");
  let playing = false;
  const playback = new Playback(data.doses.length, 900, (i) => {
    choose(fold, data.doses[i]);
    if (playing) playState.textContent = `Playing, dose ${dose}`;
  }, (s) => {
    playing = s === "playing";
    playBtn.textContent = playing ? "Pause" : "Play doses";
    playState.textContent = playing ? `Playing, dose ${dose}` : s === "paused" ? `Paused at dose ${dose}` : `Finished at dose ${dose}`;
  });
  playBtn.onclick = () => {
    if (playing) { playback.pause(); return; }
    const at = data.doses.indexOf(dose);
    playback.jump(at === data.doses.length - 1 ? 0 : at);
    playback.play();
  };
  const applyMotion = () => { playBtn.hidden = reducedMotion.matches; playState.hidden = reducedMotion.matches; $("#motion-note").hidden = !reducedMotion.matches; };
  applyMotion();
  reducedMotion.addEventListener("change", () => { playback.pause(); applyMotion(); });

  $("#export").onclick = () => {
    const c = cells.get(keyOf(fold, dose))!;
    downloadJson(`run-line-fold${fold}-dose${dose}.json`, { case: c, control: controls.get(fold), rule: data.rule, reading: reading(c) }, data, claimIds(c));
  };

  $("#open-saved").onclick = () => { playback.pause(); choose(data.saved.fold, data.saved.dose); };

  const claimsTable = $("#claims-table");
  const tbody = h("tbody", {});
  for (const c of data.claims) tbody.append(h("tr", {}, h("td", {}, c.id), h("td", {}, c.text), h("td", {}, c.label), h("td", {}, c.evidence.join(" "))));
  claimsTable.replaceChildren(h("thead", {}, h("tr", {}, h("th", { scope: "col" }, "Claim"), h("th", { scope: "col" }, "Text"),
    h("th", { scope: "col" }, "Evidence label"), h("th", { scope: "col" }, "Evidence files"))), tbody);

  choose(fold, dose);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.cells) || !Array.isArray(data.controls) || !Array.isArray(data.doses)) throw new Error("unexpected data shape");
    render(data);
    chartBlock.hidden = false;
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
