/* app.js (part 1) -- language, state, and the overview and series screens.
   Everything is driven by the DATA object embedded at the top of the page. */

const state = {
  lang: "ar",
  screen: "overview",
  series: { metric: "ppg_team", scope: "all" },
  compare: { mode: "teams", a: "EGY", b: "USA", ea: 1988, eb: 2024 },
  sim: { fg: 46, fgOpp: 46, rating: 0, target: 10 },
  analyses: { section: "all", q: "" },
};

const LS_LANG = "oba.lang";

function store(k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
function read(k, d) { try { return localStorage.getItem(k) || d; } catch (e) { return d; } }

function t(ar, en) { return state.lang === "ar" ? ar : en; }
function num(x, d) {
  if (x === null || x === undefined || x === "") return "—";
  const n = Number(x);
  if (!isFinite(n)) return String(x);
  return n.toLocaleString(state.lang === "ar" ? "en-EG" : "en-GB",
    { minimumFractionDigits: d === undefined ? (Math.abs(n) % 1 ? 1 : 0) : d,
      maximumFractionDigits: d === undefined ? 1 : d });
}
function pct(x, d) { return x === null || x === undefined ? "—" : num(x, d === undefined ? 1 : d) + "%"; }

/* every static label carries both languages in data-ar / data-en */
function applyStatic() {
  document.documentElement.lang = state.lang;
  document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
  document.querySelectorAll("[data-ar][data-en]").forEach(n => {
    n.textContent = n.getAttribute(state.lang === "ar" ? "data-ar" : "data-en");
  });
  document.querySelectorAll("[data-ph-ar][data-ph-en]").forEach(n => {
    n.setAttribute("placeholder", n.getAttribute(state.lang === "ar" ? "data-ph-ar" : "data-ph-en"));
  });
  document.getElementById("btn-ar").setAttribute("aria-pressed", String(state.lang === "ar"));
  document.getElementById("btn-en").setAttribute("aria-pressed", String(state.lang === "en"));
  document.getElementById("def-lang").textContent =
    t("اللغة الافتراضية المحفوظة: " + (read(LS_LANG, "ar") === "ar" ? "العربية" : "الإنجليزية"),
      "Saved default language: " + (read(LS_LANG, "ar") === "ar" ? "Arabic" : "English"));
}

/* a collapsed explanation, the same four questions on every screen */
function explain(key) {
  const e = EXPL[key];
  if (!e) return "";
  const L = state.lang;
  return `<details class="explain"><summary>${L === "ar" ? "شرح مبسط" : "Plain explanation"}</summary>
    <div class="body"><dl>
      <dt>${L === "ar" ? "ماذا يقيس؟" : "What it measures"}</dt><dd>${e.what[L]}</dd>
      <dt>${L === "ar" ? "تشبيه من الحياة" : "An everyday analogy"}</dt><dd>${e.analogy[L]}</dd>
      <dt>${L === "ar" ? "من أين تأتي الأرقام؟" : "Where the numbers come from"}</dt><dd>${e.source[L]}</dd>
      <dt>${L === "ar" ? "لماذا يهم؟" : "Why it matters"}</dt><dd>${e.why[L]}</dd>
    </dl></div></details>`;
}

function show(screen) {
  state.screen = screen;
  document.querySelectorAll("nav.tabs button").forEach(b => {
    b.setAttribute("aria-current", String(b.dataset.screen === screen));
  });
  document.querySelectorAll("section.screen").forEach(s => {
    s.classList.toggle("active", s.id === "screen-" + screen);
  });
  renderScreen(screen);
}

function renderScreen(screen) {
  if (screen === "overview") renderOverview();
  if (screen === "series") renderSeries();
  if (screen === "comparison") renderComparison();
  if (screen === "simulation") renderSimulation();
  if (screen === "analyses") renderAnalyses();
  if (screen === "sources") renderSources();
}

/* ---------------------------------------------------------------- helpers -- */
function editionsSorted() { return DATA.editions.slice().sort((a, b) => a.season - b.season); }
function teamsOf(season) { return DATA.teams.filter(t => t.season === season); }
function mean(a) { const v = a.filter(x => x !== null && x !== undefined && isFinite(x)); return v.length ? v.reduce((x, y) => x + y, 0) / v.length : null; }
function sum(a) { return a.reduce((x, y) => x + y, 0); }

const SCOPES = {
  all: { ar: "كل الفرق", en: "All teams" },
  africa: { ar: "الفرق الأفريقية", en: "African teams" },
  egypt: { ar: "مصر", en: "Egypt" },
  top4: { ar: "المراكز 1-4", en: "Top four" },
  rest: { ar: "بقية الفرق", en: "Everyone else" },
};

const METRICS = {
  ppg_team: { ar: "نقاط الفريق في المباراة", en: "Points per team per game", d: 1, kind: "edition" },
  fg_pct: { ar: "دقة التصويب %", en: "Field-goal accuracy %", d: 1, kind: "edition" },
  tp_pct: { ar: "دقة الرمية الثلاثية %", en: "Three-point accuracy %", d: 1, kind: "edition" },
  tpa_pg: { ar: "محاولات ثلاثية للمباراة", en: "Three-point attempts a game", d: 1, kind: "edition" },
  reb_pg: { ar: "متابعات للمباراة", en: "Rebounds a game", d: 1, kind: "edition" },
  ast_pg: { ar: "تمريرات حاسمة للمباراة", en: "Assists a game", d: 1, kind: "edition" },
  tov_pg: { ar: "فقدان الكرة للمباراة", en: "Turnovers a game", d: 1, kind: "edition" },
  margin_mean: { ar: "متوسط فارق النقاط", en: "Average point margin", d: 1, kind: "edition" },
  ts_pct: { ar: "التسديد الحقيقي %", en: "True shooting %", d: 1, kind: "edition" },
  teams: { ar: "عدد الفرق", en: "Teams in the field", d: 0, kind: "edition" },
  forfeit_games: { ar: "مباريات منسحبة", en: "Forfeit games", d: 0, kind: "edition" },
};

/* metric value for a scope inside one edition */
function scopeValue(season, metric, scope) {
  const ed = DATA.editions.find(e => e.season === season);
  if (metric === "teams") return ed.teams;
  if (metric === "forfeit_games") return ed.forfeit_games;
  if (metric === "ppg_team" || metric === "margin_mean") {
    const ts = teamsOf(season).filter(t => {
      if (scope === "africa") return t.africa;
      if (scope === "egypt") return t.egypt;
      if (scope === "top4") return t.final_rank && t.final_rank <= 4;
      if (scope === "rest") return !t.africa;
      return true;
    });
    if (!ts.length) return null;
    if (metric === "ppg_team") return mean(ts.map(t => t.ppg_for_comp));
    return mean(ts.map(t => t.margin_comp));
  }
  if (metric === "fg_pct" || metric === "tp_pct" || metric === "ts_pct") {
    const ts = teamsOf(season).filter(t => {
      if (scope === "africa") return t.africa;
      if (scope === "egypt") return t.egypt;
      if (scope === "top4") return t.final_rank && t.final_rank <= 4;
      if (scope === "rest") return !t.africa;
      return true;
    }).filter(t => t[metric] !== null && t[metric] !== undefined);
    if (!ts.length) return null;
    const w = metric === "ts_pct"
      ? mean(ts.map(t => t.ts_pct))
      : mean(ts.map(t => t[metric]));
    return w;
  }
  const key = { tpa_pg: "tpa_pg", reb_pg: "reb_pg", ast_pg: "ast_pg", tov_pg: "tov_pg" }[metric];
  const ts = teamsOf(season).filter(t => {
    if (scope === "africa") return t.africa;
    if (scope === "egypt") return t.egypt;
    if (scope === "top4") return t.final_rank && t.final_rank <= 4;
    if (scope === "rest") return !t.africa;
    return true;
  }).filter(t => t[key] !== null && t[key] !== undefined);
  return ts.length ? mean(ts.map(t => t[key])) : null;
}

/* ------------------------------------------------------------- overview ---- */
function renderOverview() {
  const box = document.getElementById("ov-kpis");
  const eds = editionsSorted();
  const games = DATA.games.length;
  const teamsCount = new Set(DATA.teams.map(t => t.code)).size;
  const egy = DATA.teams.filter(t => t.egypt);
  const egyGames = sum(egy.map(t => t.games));
  const kpis = [
    { v: eds.length, ar: "نسخة أولمبية", en: "Olympic tournaments", n_ar: "1952 – 2024", n_en: "1952 – 2024" },
    { v: games, ar: "مباراة", en: "games", n_ar: "كل النتائج المسجلة", n_en: "every recorded result" },
    { v: teamsCount, ar: "منتخبًا", en: "national teams", n_ar: "ظهرت في الأرشيف", n_en: "appearing in the archive" },
    { v: DATA.counts.players, ar: "لاعبًا", en: "player records", n_ar: "صفوف صناديق المباريات", n_en: "box-score rows" },
    { v: egyGames, ar: "مباراة لمصر", en: "games for Egypt", n_ar: "في 5 نسخ", n_en: "across 5 editions" },
    { v: DATA.analyses.length, ar: "تحليلًا مرقّمًا", en: "numbered analyses", n_ar: "كلها من هذه البيانات", n_en: "all computed from this data" },
  ];
  box.innerHTML = kpis.map(k => `<div class="kpi"><div class="v">${num(k.v, 0)}</div>
      <div class="l">${t(k.ar, k.en)}</div><div class="n">${t(k.n_ar, k.n_en)}</div></div>`).join("");

  const line = lineChart({
    height: 300,
    yLabel: t("نقاط الفريق في المباراة", "points per team per game"),
    series: [{ name: t("نقاط الفريق/مباراة", "points per team"), color: "#0b6b5b",
      points: eds.map(e => ({ x: e.season, y: e.ppg_team })) }],
    xTicks: eds.map(e => e.season),
  });
  const c1 = document.getElementById("ov-chart-ppg");
  c1.innerHTML = "";
  c1.appendChild(line);

  const titles = {};
  eds.forEach(e => { if (e.champion) titles[e.champion] = (titles[e.champion] || 0) + 1; });
  const items = Object.entries(titles).sort((a, b) => b[1] - a[1]).map(([c, n]) => ({ label: c, value: n }));
  const c2 = document.getElementById("ov-chart-titles");
  c2.innerHTML = "";
  c2.appendChild(barChart({ items, height: 260 }));

  const rows = eds.map(e => `<tr>
      <td>${e.season}</td>
      <td>${e.teams}</td>
      <td>${e.games}</td>
      <td class="num">${num(e.ppg_team)}</td>
      <td class="num">${num(e.margin_mean)}</td>
      <td>${e.champion || "—"}</td>
      <td>${e.africa_teams.length ? e.africa_teams.join(", ") : "—"}</td>
      <td>${e.forfeit_games || 0}</td>
    </tr>`).join("");
  document.getElementById("ov-table").innerHTML = `<div class="table-scroll"><table class="data">
    <thead><tr>
      <th>${t("النسخة", "Edition")}</th><th>${t("فرق", "Teams")}</th><th>${t("مباريات", "Games")}</th>
      <th class="num">${t("نقاط/فريق", "Pts/team")}</th><th class="num">${t("متوسط الفارق", "Avg margin")}</th>
      <th>${t("البطل", "Champion")}</th><th>${t("فرق أفريقية", "African teams")}</th>
      <th>${t("انسحاب", "Forfeits")}</th>
    </tr></thead><tbody>${rows}</tbody></table></div>`;
}

/* --------------------------------------------------------------- series ---- */
function renderSeries() {
  const metricSel = document.getElementById("sr-metric");
  const scopeSel = document.getElementById("sr-scope");
  if (!metricSel.options.length) {
    metricSel.innerHTML = Object.entries(METRICS).map(([k, m]) =>
      `<option value="${k}">${t(m.ar, m.en)}</option>`).join("");
    scopeSel.innerHTML = Object.entries(SCOPES).map(([k, s]) =>
      `<option value="${k}">${t(s.ar, s.en)}</option>`).join("");
    metricSel.value = state.series.metric;
    scopeSel.value = state.series.scope;
  }
  const metric = state.series.metric, scope = state.series.scope;
  const eds = editionsSorted();
  const pts = eds.map(e => ({ x: e.season, y: scopeValue(e.season, metric, scope) }))
    .filter(p => p.y !== null && p.y !== undefined);
  const host = document.getElementById("sr-chart");
  host.innerHTML = "";
  if (pts.length) {
    host.appendChild(lineChart({
      height: 320, series: [{ name: t(METRICS[metric].ar, METRICS[metric].en), color: "#2f5aa8", points: pts }],
      yLabel: t(METRICS[metric].ar, METRICS[metric].en), xTicks: pts.map(p => p.x),
    }));
  } else {
    host.innerHTML = `<p class="lede">${t("لا توجد قيم لهذا المقياس في هذا النطاق.", "No values for this metric in this scope.")}</p>`;
  }
  const rows = pts.map(p => `<tr><td>${p.x}</td><td class="num">${num(p.y, METRICS[metric].d)}</td></tr>`).join("");
  const tbl = `<div class="table-scroll"><table class="data"><thead><tr>
      <th>${t("النسخة", "Edition")}</th><th class="num">${t(METRICS[metric].ar, METRICS[metric].en)}</th>
    </tr></thead><tbody>${rows}</tbody></table></div>`;
  document.getElementById("sr-table").innerHTML = tbl;
  document.getElementById("sr-note").textContent = t(
    `النطاق: ${SCOPES[scope].ar} — عدد النقاط المعروضة ${pts.length}.`,
    `Scope: ${SCOPES[scope].en} — ${pts.length} plotted points.`);
}
