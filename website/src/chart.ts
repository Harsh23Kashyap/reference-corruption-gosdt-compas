// Crossing chart: each cell placed by (root bound minus no-guess optimum, objective lost) on signed log axes.
export interface ChartCell { fold: number; dose: number; side: string; result: string; root_guess_bound: number; control_objective: number; delta_R: number }

const NS = "http://www.w3.org/2000/svg";
const W = 640, H = 400, L = 72, R = 24, T = 32, B = 64;
// Linear core of one leaf's penalty, so cells near the crossing stay apart while dose 0.3 still fits.
const CORE = 0.001;
const slog = (v: number) => Math.sign(v) * Math.log10(1 + Math.abs(v) / CORE);
const X0 = slog(-0.012), X1 = slog(0.24), Y0 = slog(-0.0004), Y1 = slog(0.2);
const sx = (v: number) => L + ((slog(v) - X0) / (X1 - X0)) * (W - L - R);
const sy = (v: number) => H - B - ((slog(v) - Y0) / (Y1 - Y0)) * (H - T - B);

function el(name: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(NS, name);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

export const keyOf = (fold: number, dose: number) => `${fold}:${dose}`;

export function mark(kind: string, x: number, y: number): SVGElement {
  if (kind === "band") return el("path", { d: `M${x} ${y - 6}L${x + 6} ${y}L${x} ${y + 6}L${x - 6} ${y}Z`, class: "m-band" });
  if (kind === "gap") return el("circle", { cx: x, cy: y, r: 4.5, class: "m-gap" });
  return el("circle", { cx: x, cy: y, r: 5, class: "m-tie" });
}

export function drawChart(host: HTMLElement, cells: ChartCell[], band: number, tie: number): (key: string) => void {
  const svg = el("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-labelledby": "chart-svg-title chart-svg-desc" }) as SVGSVGElement;
  svg.append(el("title", { id: "chart-svg-title" }, "Crossing chart of the corrupted-reference cells"));
  const below = cells.filter((c) => c.side === "below"), above = cells.filter((c) => c.side === "above");
  svg.append(el("desc", { id: "chart-svg-desc" },
    `${cells.length} cells. Below the crossing ${below.filter((c) => c.result === "tie").length} of ${below.length} tie. ` +
    `Above the band ${above.filter((c) => c.result === "gap").length} of ${above.length} lose objective. ` +
    `${cells.length - below.length - above.length} cells sit in the band. The same values are listed in the run ledger.`));

  const plotTop = T, plotBottom = H - B;
  svg.append(el("rect", { x: sx(0), y: plotTop, width: sx(band) - sx(0), height: plotBottom - plotTop, class: "c-stripe" }));
  svg.append(el("rect", { x: L, y: sy(tie), width: W - L - R, height: plotBottom - sy(tie), class: "c-stripe" }));

  const xt = [-0.005, 0, 0.005, 0.02, 0.1], yt = [0, 0.001, 0.005, 0.02, 0.1];
  for (const v of xt) {
    svg.append(el("line", { x1: sx(v), x2: sx(v), y1: plotTop, y2: plotBottom, class: "c-grid" }));
    svg.append(el("text", { x: sx(v), y: plotBottom + 18, "text-anchor": "middle", class: "c-tick" }, String(v)));
  }
  for (const v of yt) {
    svg.append(el("line", { x1: L, x2: W - R, y1: sy(v), y2: sy(v), class: "c-grid" }));
    svg.append(el("text", { x: L - 8, y: sy(v) + 4, "text-anchor": "end", class: "c-tick" }, String(v)));
  }
  svg.append(el("line", { x1: sx(band), x2: sx(band), y1: plotTop, y2: plotBottom, class: "c-edge" }));
  svg.append(el("line", { x1: sx(0), x2: sx(0), y1: plotTop - 8, y2: plotBottom, class: "c-cross" }));
  svg.append(el("path", { d: `M${L} ${plotTop}V${plotBottom}H${W - R}`, class: "c-axis" }));

  svg.append(el("text", { x: sx(0) - 8, y: plotTop - 12, "text-anchor": "end", class: "c-label" }, "rule says tie"));
  svg.append(el("text", { x: sx(band) + 8, y: plotTop - 12, class: "c-label" }, "rule says gap"));
  svg.append(el("text", { x: W - R, y: sy(tie) - 6, "text-anchor": "end", class: "c-label" }, "tie band"));
  svg.append(el("text", { x: (L + W - R) / 2, y: H - 16, "text-anchor": "middle", class: "c-label" }, "Guessed root bound minus no-guess optimum"));
  svg.append(el("text", { x: 16, y: (plotTop + plotBottom) / 2, transform: `rotate(-90 16 ${(plotTop + plotBottom) / 2})`, "text-anchor": "middle", class: "c-label" }, "Objective lost, ΔR"));

  const pos = new Map<string, [number, number]>();
  for (const c of cells) {
    const x = sx(c.root_guess_bound - c.control_objective), y = sy(c.delta_R);
    pos.set(keyOf(c.fold, c.dose), [x, y]);
    svg.append(mark(c.side === "band" ? "band" : c.result, x, y));
  }
  const ring = el("circle", { r: 10, class: "m-sel", cx: -20, cy: -20 });
  svg.append(ring);
  host.replaceChildren(svg);

  return (key: string) => {
    const p = pos.get(key);
    if (!p) return;
    ring.setAttribute("cx", String(p[0]));
    ring.setAttribute("cy", String(p[1]));
  };
}
