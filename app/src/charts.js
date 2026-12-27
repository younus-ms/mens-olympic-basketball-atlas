/* charts.js -- every chart in the atlas is hand-written SVG here. No library,
   no external font, no network request. Each function returns an SVG element
   built with document.createElementNS and the standard svg namespace. */
const SVGNS = "http://www.w3.org/2000/svg";

function el(name, attrs, parent) {
  const n = document.createElementNS(SVGNS, name);
  if (attrs) for (const k in attrs) n.setAttribute(k, attrs[k]);
  if (parent) parent.appendChild(n);
  return n;
}

function txt(parent, x, y, s, cls, anchor) {
  const t = el("text", { x: x, y: y, class: cls || "lbl" }, parent);
  if (anchor) t.setAttribute("text-anchor", anchor);
  t.textContent = s;
  return t;
}

function niceTicks(min, max, count) {
  if (min === max) { min -= 1; max += 1; }
  const span = max - min;
  const step0 = span / Math.max(1, count);
  const mag = Math.pow(10, Math.floor(Math.log10(step0)));
  const norm = step0 / mag;
  const step = (norm >= 5 ? 5 : norm >= 2 ? 2 : 1) * mag;
  const lo = Math.floor(min / step) * step;
  const hi = Math.ceil(max / step) * step;
  const out = [];
  for (let v = lo; v <= hi + step / 2; v += step) out.push(Math.round(v * 1e6) / 1e6);
  return out;
}

function frame(width, height, pad) {
  const svg = el("svg", {
    viewBox: `0 0 ${width} ${height}`, width: "100%", height: height,
    role: "img", class: "chart", preserveAspectRatio: "xMidYMid meet"
  });
  return { svg, x0: pad.l, y0: pad.t, x1: width - pad.r, y1: height - pad.b, w: width, h: height };
}

/* A line chart over an ordered x (years). opts: series[{name, color, points:[{x,y}]}],
   yLabel, height, rtl (reverse x order for right-to-left reading). */
function lineChart(opts) {
  const height = opts.height || 300;
  const width = 900;
  const f = frame(width, height, { l: 52, r: 16, t: 18, b: 34 });
  const all = opts.series.flatMap(s => s.points);
  const xs = all.map(p => p.x), ys = all.map(p => p.y);
  const xmin = Math.min(...xs), xmax = Math.max(...xs);
  const ticksY = niceTicks(Math.min(...ys), Math.max(...ys), 5);
  const ymin = ticksY[0], ymax = ticksY[ticksY.length - 1];
  const sx = v => f.x0 + (xmax === xmin ? 0.5 : (v - xmin) / (xmax - xmin)) * (f.x1 - f.x0);
  const sy = v => f.y1 - (ymax === ymin ? 0.5 : (v - ymin) / (ymax - ymin)) * (f.y1 - f.y0);

  ticksY.forEach(t => {
    el("line", { x1: f.x0, x2: f.x1, y1: sy(t), y2: sy(t), class: "gridline" }, f.svg);
    txt(f.svg, f.x0 - 8, sy(t) + 4, String(t), "lbl", "end");
  });
  el("line", { x1: f.x0, x2: f.x1, y1: f.y1, y2: f.y1, class: "axis" }, f.svg);

  const xTicks = opts.xTicks || Array.from(new Set(xs)).sort((a, b) => a - b);
  const step = Math.ceil(xTicks.length / 10);
  xTicks.filter((_, i) => i % step === 0).forEach(t => {
    txt(f.svg, sx(t), f.y1 + 16, String(t), "lbl", "middle");
  });

  opts.series.forEach((s, si) => {
    const pts = s.points.slice().sort((a, b) => a.x - b.x);
    if (!pts.length) return;
    const d = pts.map((p, i) => `${i ? "L" : "M"}${sx(p.x).toFixed(1)},${sy(p.y).toFixed(1)}`).join(" ");
    el("path", { d: d, class: "line", stroke: s.color || PALETTE[si % PALETTE.length] }, f.svg);
    pts.forEach(p => {
      const c = el("circle", { cx: sx(p.x), cy: sy(p.y), r: 3.4, class: "dot",
        fill: s.color || PALETTE[si % PALETTE.length] }, f.svg);
      el("title", {}, c).textContent = `${s.name} · ${p.x}: ${p.y}`;
    });
  });

  if (opts.yLabel) {
    const t = txt(f.svg, 12, f.y0 + 2, opts.yLabel, "title");
    t.setAttribute("transform", `rotate(-90 12 ${f.y0 + 2})`);
    t.setAttribute("text-anchor", "end");
  }
  return f.svg;
}

/* A single-series bar chart. items:[{label, value, color, note}] */
function barChart(opts) {
  const height = opts.height || 280;
  const width = 900;
  const f = frame(width, height, { l: 52, r: 16, t: 16, b: opts.tall ? 64 : 40 });
  const vals = opts.items.map(i => i.value);
  const ticks = niceTicks(Math.min(0, ...vals), Math.max(0, ...vals), 5);
  const ymin = ticks[0], ymax = ticks[ticks.length - 1];
  const sy = v => f.y1 - (ymax === ymin ? 0.5 : (v - ymin) / (ymax - ymin)) * (f.y1 - f.y0);
  ticks.forEach(t => {
    el("line", { x1: f.x0, x2: f.x1, y1: sy(t), y2: sy(t), class: "gridline" }, f.svg);
    txt(f.svg, f.x0 - 8, sy(t) + 4, String(t), "lbl", "end");
  });
  const n = opts.items.length || 1;
  const bw = Math.min(46, (f.x1 - f.x0) / n * 0.72);
  const stepX = (f.x1 - f.x0) / n;
  const zero = sy(Math.max(ymin, 0));
  opts.items.forEach((it, i) => {
    const x = f.x0 + stepX * i + (stepX - bw) / 2;
    const y = it.value >= 0 ? sy(it.value) : zero;
    const h = Math.abs(sy(it.value) - zero);
    const r = el("rect", { x: x, y: y, width: bw, height: Math.max(1, h), class: "bar",
      fill: it.color || PALETTE[0] }, f.svg);
    el("title", {}, r).textContent = `${it.label}: ${it.value}`;
    if (n <= 24) {
      const t = txt(f.svg, x + bw / 2, f.y1 + 14, String(it.label), "lbl", "middle");
      if (opts.rotate) { t.setAttribute("transform", `rotate(-45 ${x + bw / 2} ${f.y1 + 14})`); t.setAttribute("text-anchor", "end"); }
    }
    if (n <= 14) txt(f.svg, x + bw / 2, y - 4, String(it.value), "lbl", "middle");
  });
  return f.svg;
}

/* Two series side by side per group. groups:[{label, a, b}] */
function groupedBars(opts) {
  const height = opts.height || 300;
  const width = 900;
  const f = frame(width, height, { l: 52, r: 16, t: 26, b: 46 });
  const vals = opts.groups.flatMap(g => [g.a, g.b]);
  const ticks = niceTicks(Math.min(0, ...vals), Math.max(0, ...vals), 5);
  const ymin = ticks[0], ymax = ticks[ticks.length - 1];
  const sy = v => f.y1 - (ymax === ymin ? 0.5 : (v - ymin) / (ymax - ymin)) * (f.y1 - f.y0);
  ticks.forEach(t => {
    el("line", { x1: f.x0, x2: f.x1, y1: sy(t), y2: sy(t), class: "gridline" }, f.svg);
    txt(f.svg, f.x0 - 8, sy(t) + 4, String(t), "lbl", "end");
  });
  const n = opts.groups.length || 1;
  const stepX = (f.x1 - f.x0) / n;
  const bw = Math.min(30, stepX * 0.3);
  const zero = sy(Math.max(ymin, 0));
  opts.groups.forEach((g, i) => {
    const cx = f.x0 + stepX * i + stepX / 2;
    [[g.a, -1, opts.colorA || PALETTE[0]], [g.b, 1, opts.colorB || PALETTE[1]]].forEach(([v, side, color]) => {
      const x = cx + (side < 0 ? -bw - 1 : 1);
      const y = v >= 0 ? sy(v) : zero;
      const h = Math.abs(sy(v) - zero);
      const r = el("rect", { x: x, y: y, width: bw, height: Math.max(1, h), class: "bar", fill: color }, f.svg);
      el("title", {}, r).textContent = `${g.label}: ${v}`;
    });
    txt(f.svg, cx, f.y1 + 16, String(g.label), "lbl", "middle");
  });
  // legend
  const lx = f.x0;
  [[opts.nameA, opts.colorA || PALETTE[0]], [opts.nameB, opts.colorB || PALETTE[1]]].forEach(([nm, c], i) => {
    el("rect", { x: lx + i * 150, y: 4, width: 10, height: 10, fill: c, rx: 2 }, f.svg);
    txt(f.svg, lx + i * 150 + 15, 13, nm, "lbl");
  });
  return f.svg;
}

/* Scatter with a least-squares line. points:[{x,y,label}] */
function scatterChart(opts) {
  const height = opts.height || 320;
  const width = 900;
  const f = frame(width, height, { l: 56, r: 18, t: 18, b: 44 });
  const xs = opts.points.map(p => p.x), ys = opts.points.map(p => p.y);
  const tx = niceTicks(Math.min(...xs), Math.max(...xs), 6);
  const ty = niceTicks(Math.min(...ys), Math.max(...ys), 5);
  const xmin = tx[0], xmax = tx[tx.length - 1], ymin = ty[0], ymax = ty[ty.length - 1];
  const sx = v => f.x0 + (v - xmin) / (xmax - xmin || 1) * (f.x1 - f.x0);
  const sy = v => f.y1 - (v - ymin) / (ymax - ymin || 1) * (f.y1 - f.y0);
  ty.forEach(t => {
    el("line", { x1: f.x0, x2: f.x1, y1: sy(t), y2: sy(t), class: "gridline" }, f.svg);
    txt(f.svg, f.x0 - 8, sy(t) + 4, String(t), "lbl", "end");
  });
  tx.forEach(t => txt(f.svg, sx(t), f.y1 + 16, String(t), "lbl", "middle"));
  el("line", { x1: f.x0, x2: f.x1, y1: f.y1, y2: f.y1, class: "axis" }, f.svg);
  opts.points.forEach(p => {
    const c = el("circle", { cx: sx(p.x), cy: sy(p.y), r: 3.2, fill: p.color || PALETTE[2], opacity: .78 }, f.svg);
    el("title", {}, c).textContent = `${p.label}: x=${p.x}, y=${p.y}`;
  });
  const n = xs.length;
  const mx = xs.reduce((a, b) => a + b, 0) / n, my = ys.reduce((a, b) => a + b, 0) / n;
  const sxy = xs.reduce((a, x, i) => a + (x - mx) * (ys[i] - my), 0);
  const sxx = xs.reduce((a, x) => a + (x - mx) ** 2, 0);
  if (sxx) {
    const b = sxy / sxx, a = my - b * mx;
    el("line", {
      x1: sx(xmin), y1: sy(a + b * xmin), x2: sx(xmax), y2: sy(a + b * xmax),
      stroke: "#b4531a", "stroke-width": 1.8, "stroke-dasharray": "6 5"
    }, f.svg);
  }
  if (opts.xLabel) txt(f.svg, (f.x0 + f.x1) / 2, f.h - 6, opts.xLabel, "title", "middle");
  if (opts.yLabel) {
    const t = txt(f.svg, 12, f.y0 + 2, opts.yLabel, "title");
    t.setAttribute("transform", `rotate(-90 12 ${f.y0 + 2})`);
    t.setAttribute("text-anchor", "end");
  }
  return f.svg;
}

const PALETTE = ["#0b6b5b", "#b4531a", "#2f5aa8", "#8a5a00", "#6b3fa0", "#0f7c8c", "#a4243b", "#3d7d2a"];
