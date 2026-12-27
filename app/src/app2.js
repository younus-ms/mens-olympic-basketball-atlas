/* app2.js (part 2) -- comparison, simulation, analyses, sources, and boot. */

/* ----------------------------------------------------------- comparison ---- */
function teamAggregate(code) {
  const rows = DATA.teams.filter(t => t.code === code);
  if (!rows.length) return null;
  const games = sum(rows.map(t => t.games));
  const comp = sum(rows.map(t => t.games_comp));
  const wins = sum(rows.map(t => t.wins));
  const pf = sum(rows.map(t => t.pts_for));
  const pa = sum(rows.map(t => t.pts_against));
  const fga = sum(rows.map(t => t.t_fga || 0));
  const fgm = sum(rows.map(t => t.t_fgm || 0));
  const tpa = sum(rows.map(t => t.t_tpa || 0));
  const tpm = sum(rows.map(t => t.t_tpm || 0));
  const fta = sum(rows.map(t => t.t_fta || 0));
  const ftm = sum(rows.map(t => t.t_ftm || 0));
  return {
    code, name: rows[0].name, editions: rows.length, games, comp, wins,
    losses: games - wins,
    ppg: comp ? sum(rows.map(t => t.ppg_for_comp * t.games_comp)) / comp : null,
    opp: comp ? sum(rows.map(t => t.ppg_against_comp * t.games_comp)) / comp : null,
    fg: fga ? 100 * fgm / fga : null,
    tp: tpa ? 100 * tpm / tpa : null,
    ft: fta ? 100 * ftm / fta : null,
    ts: fga ? 100 * sum(rows.map(t => t.t_pts)) / (2 * (fga + 0.44 * fta)) : null,
  };
}

function editionAggregate(season) {
  const ed = DATA.editions.find(e => e.season === season);
  const rows = DATA.teams.filter(t => t.season === season);
  const comp = 2 * (ed.games - ed.forfeit_games);
  return {
    label: String(season), teams: ed.teams, games: ed.games,
    ppg: ed.ppg_team, opp: ed.ppg_team, margin: ed.margin_mean,
    fg: ed.fg_pct, tp: ed.tp_pct, ts: ed.ts_pct,
  };
}

function renderComparison() {
  const modeSel = document.getElementById("cp-mode");
  const aSel = document.getElementById("cp-a");
  const bSel = document.getElementById("cp-b");
  const teamCodes = Array.from(new Set(DATA.teams.map(t => t.code))).sort();
  if (!modeSel.options.length) {
    modeSel.innerHTML = `<option value="teams">${t("منتخب مقابل منتخب", "Nation v nation")}</option>
      <option value="editions">${t("نسخة مقابل نسخة", "Tournament v tournament")}</option>`;
    const opts = teamCodes.map(c => `<option value="${c}">${c}</option>`).join("");
    aSel.innerHTML = opts; bSel.innerHTML = opts;
    const eopts = editionsSorted().map(e => `<option value="${e.season}">${e.season}</option>`).join("");
    document.getElementById("cp-ea").innerHTML = eopts;
    document.getElementById("cp-eb").innerHTML = eopts;
    modeSel.value = state.compare.mode;
    aSel.value = state.compare.a; bSel.value = state.compare.b;
    document.getElementById("cp-ea").value = state.compare.ea;
    document.getElementById("cp-eb").value = state.compare.eb;
  }
  const mode = state.compare.mode;
  const isTeams = mode === "teams";
  document.querySelectorAll(".cp-team").forEach(n => { n.style.display = isTeams ? "flex" : "none"; });
  document.querySelectorAll(".cp-ed").forEach(n => { n.style.display = isTeams ? "none" : "flex"; });
  let A, B, labelA, labelB;
  if (isTeams) {
    A = teamAggregate(state.compare.a);
    B = teamAggregate(state.compare.b);
    labelA = state.compare.a; labelB = state.compare.b;
  } else {
    A = editionAggregate(Number(state.compare.ea));
    B = editionAggregate(Number(state.compare.eb));
    labelA = String(state.compare.ea); labelB = String(state.compare.eb);
  }
  const host = document.getElementById("cp-chart");
  host.innerHTML = "";
  if (!A || !B) {
    host.innerHTML = `<p class="lede">${t("أحد الطرفين لا يوجد في الأرشيف.", "One of the two sides is not in the archive.")}</p>`;
    document.getElementById("cp-table").innerHTML = "";
    return;
  }
  const groups = [
    { label: t("نقاط/مباراة", "Pts/game"), a: A.ppg, b: B.ppg },
    { label: t("نقاط مستقبلة", "Conceded"), a: A.opp, b: B.opp },
    { label: t("دقة التصويب %", "FG %"), a: A.fg, b: B.fg },
    { label: t("ثلاثية %", "3P %"), a: A.tp, b: B.tp },
    { label: t("تسديد حقيقي %", "TS %"), a: A.ts, b: B.ts },
  ].filter(g => g.a !== null || g.b !== null);
  host.appendChild(groupedBars({
    groups, height: 320, nameA: labelA, nameB: labelB,
    colorA: "#0b6b5b", colorB: "#b4531a",
  }));
  const rows = [
    [t("نقاط/مباراة", "Points per game"), A.ppg, B.ppg],
    [t("نقاط مستقبلة", "Points conceded"), A.opp, B.opp],
    [t("دقة التصويب", "FG%"), A.fg, B.fg],
    [t("الرمية الثلاثية", "3P%"), A.tp, B.tp],
    [t("الرمية الحرة", "FT%"), A.ft, B.ft],
    [t("التسديد الحقيقي", "TS%"), A.ts, B.ts],
  ].map(r => `<tr><td>${r[0]}</td><td class="num">${num(r[1])}</td><td class="num">${num(r[2])}</td></tr>`).join("");
  const head = isTeams
    ? `<tr><th>${t("المقياس", "Measure")}</th><th class="num">${labelA}</th><th class="num">${labelB}</th></tr>`
    : `<tr><th>${t("المقياس", "Measure")}</th><th class="num">${labelA}</th><th class="num">${labelB}</th></tr>`;
  document.getElementById("cp-table").innerHTML = `<div class="table-scroll"><table class="data">
    <thead>${head}</thead><tbody>${rows}</tbody></table></div>`;
  document.getElementById("cp-note").textContent = isTeams
    ? t(`مجموع مباريات ${labelA}: ${A.games} (فاز ${A.wins}) — مجموع مباريات ${labelB}: ${B.games} (فاز ${B.wins}).`,
        `${labelA}: ${A.games} games (${A.wins} won) — ${labelB}: ${B.games} games (${B.wins} won).`)
    : t(`النسختان ${labelA} و${labelB}: عدد المباريات ${A.games} و${B.games}.`,
        `Editions ${labelA} and ${labelB}: ${A.games} and ${B.games} games.`);
}

/* ----------------------------------------------------------- simulation ---- */
function mulberry32(seed) {
  let a = seed >>> 0;
  return function () {
    a |= 0; a = a + 0x6D2B79F5 | 0;
    let x = Math.imul(a ^ a >>> 15, 1 | a);
    x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x;
    return ((x ^ x >>> 14) >>> 0) / 4294967296;
  };
}

function egypt1988() { return DATA.teams.find(t => t.season === 1988 && t.code === "EGY"); }

function renderSimulation() {
  const e = egypt1988();
  const games = e.games_comp;
  const fgaPg = e.t_fga / games;
  const ftaPg = e.t_fta / games;
  const ftm = e.t_ftm, fta = e.t_fta;
  const ftPct = fta ? ftm / fta : 0;
  const measuredPpg = e.ppg_for_comp;
  const measuredMargin = e.margin_comp;
  const poss = e.poss_pg || (e.t_fga + 0.44 * e.t_fta - e.t_oreb + e.t_tov) / games;

  /* --- sim 1: scoring model --- */
  const fg = state.sim.fg / 100;
  const projected1 = fgaPg * fg * 2 + ftaPg * ftPct;
  const targetPpg = state.sim.target;
  const requiredFg = ((targetPpg - ftaPg * ftPct) / (2 * fgaPg)) * 100;
  document.getElementById("sim1-out").innerHTML = `
    <div class="sim-card"><div class="l">${t("نقاط مصر المسجلة فعليًا", "Egypt's measured points")} <span class="tag measured">${t("مقاس", "measured")}</span></div>
      <div class="v">${num(measuredPpg)}</div></div>
    <div class="sim-card"><div class="l">${t("النقاط المتوقعة بالدقة المختارة", "Projected points at the chosen accuracy")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(projected1)}</div></div>
    <div class="sim-card"><div class="l">${t("الفرق عن المقاس", "Gap to measured")}</div>
      <div class="v">${num(projected1 - measuredPpg, 1)}</div></div>
    <div class="sim-card"><div class="l">${t("الدقة المطلوبة للهدف", "Accuracy needed for the target")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(requiredFg)}%</div></div>`;
  document.getElementById("sim1-formula").textContent =
    `points = FGA/game × FG% × 2 + FTA/game × FT%  →  ${num(fgaPg)} × ${num(fg * 100)}% × 2 + ${num(ftaPg)} × ${num(ftPct * 100)}% = ${num(projected1)}`;
  document.getElementById("sim1-rev").textContent =
    `FG% needed = (target − FTA/game × FT%) ÷ (2 × FGA/game)  →  (${num(targetPpg)} − ${num(ftaPg)} × ${num(ftPct * 100)}%) ÷ (2 × ${num(fgaPg)}) = ${num(requiredFg)}%`;

  /* --- sim 2: margin model --- */
  const fgE = state.sim.fg / 100, fgO = state.sim.fgOpp / 100;
  const projected2 = (fgE - fgO) * 2 * poss;
  const targetMargin = 5; // the documented target: win by five points
  const needDiff = targetMargin / (2 * poss);
  document.getElementById("sim2-out").innerHTML = `
    <div class="sim-card"><div class="l">${t("الفارق المقاس لمصر 1988", "Egypt's measured margin, 1988")} <span class="tag measured">${t("مقاس", "measured")}</span></div>
      <div class="v">${num(measuredMargin)}</div></div>
    <div class="sim-card"><div class="l">${t("الفارق المتوقع", "Projected margin")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(projected2)}</div></div>
    <div class="sim-card"><div class="l">${t("الحيازات المقاسة للمباراة", "Measured possessions a game")} <span class="tag measured">${t("مقاس", "measured")}</span></div>
      <div class="v">${num(poss)}</div></div>
    <div class="sim-card"><div class="l">${t("فارق الدقة المطلوب لهذا الفارق", "Accuracy gap needed for the target margin")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(needDiff * 100)}</div></div>`;
  document.getElementById("sim2-formula").textContent =
    `margin = (FG%ᵉ − FG%ᵒ) × 2 × possessions  →  (${num(fgE * 100)}% − ${num(fgO * 100)}%) × 2 × ${num(poss)} = ${num(projected2)}`;
  document.getElementById("sim2-rev").textContent =
    `FG% gap needed = target margin ÷ (2 × possessions)  →  ${num(targetMargin)} ÷ (2 × ${num(poss)}) = ${num(needDiff * 100)} points of accuracy`;

  /* --- sim 3: knockout probability, 2024 field --- */
  const field = DATA.teams.filter(t => t.season === 2024)
    .map(t => ({ code: t.code, r: (t.ppg_for_comp || 0) - (t.ppg_against_comp || 0), rank: t.final_rank }))
    .sort((a, b) => b.r - a.r).slice(0, 8);
  const team = field.find(f => f.code === state.compare.a) || field[0];
  const lbl = document.getElementById("sim-team-label");
  if (lbl) lbl.textContent = team.code + " · " + num(team.r, 1);
  const bump = state.sim.rating;
  const K = 12;
  const pWin = (ra, rb) => 1 / (1 + Math.pow(10, -(ra - rb) / K));
  const N = 20000;
  let rnd = mulberry32(20241226);
  let semis = 0;
  for (let i = 0; i < N; i++) {
    // 8-team bracket: 1v8, 4v5, 3v6, 2v7
    const order = [0, 7, 3, 4, 2, 5, 1, 6];
    let alive = order.map(ix => ({ ...field[ix], r: field[ix].r + (field[ix].code === team.code ? bump : 0) }));
    const reachSemis = new Set();
    // quarter-finals
    let next = [];
    for (let k = 0; k < 8; k += 2) {
      const w = rnd() < pWin(alive[k].r, alive[k + 1].r) ? alive[k] : alive[k + 1];
      const l = w === alive[k] ? alive[k + 1] : alive[k];
      reachSemis.add(w.code);
      next.push(w);
    }
    alive = next; next = [];
    for (let k = 0; k < 4; k += 2) {
      const w = rnd() < pWin(alive[k].r, alive[k + 1].r) ? alive[k] : alive[k + 1];
      next.push(w);
    }
    const finalist = next;
    if (reachSemis.has(team.code)) semis++;
  }
  const pSemis = semis / N;
  // reverse: bump that gives a 50% chance of reaching the semi-finals
  let lo = -30, hi = 30, mid = 0;
  for (let it = 0; it < 30; it++) {
    mid = (lo + hi) / 2;
    let rr = mulberry32(20241226), ok = 0;
    for (let i = 0; i < 4000; i++) {
      const order = [0, 7, 3, 4, 2, 5, 1, 6];
      let alive = order.map(ix => ({ ...field[ix], r: field[ix].r + (field[ix].code === team.code ? mid : 0) }));
      const semi = new Set(); let next = [];
      for (let k = 0; k < 8; k += 2) {
        const w = rr() < pWin(alive[k].r, alive[k + 1].r) ? alive[k] : alive[k + 1];
        semi.add(w.code); next.push(w);
      }
      if (semi.has(team.code)) ok++;
    }
    if (ok / 4000 > 0.5) hi = mid; else lo = mid;
  }
  document.getElementById("sim3-out").innerHTML = `
    <div class="sim-card"><div class="l">${t("تقييم الفريق المقاس (فارق النقاط)", "Measured team rating (point differential)")} <span class="tag measured">${t("مقاس", "measured")}</span></div>
      <div class="v">${num(team.r, 1)}</div></div>
    <div class="sim-card"><div class="l">${t("احتمال الوصول لنصف النهائي", "Chance of reaching the semi-finals")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(pSemis * 100)}%</div></div>
    <div class="sim-card"><div class="l">${t("التقييم المطلوب لاحتمال 50%", "Rating needed for a 50% chance")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(mid, 1)}</div></div>
    <div class="sim-card"><div class="l">${t("عدد المحاكاات", "Brackets simulated")}</div><div class="v">${num(N, 0)}</div></div>`;
  document.getElementById("sim3-formula").textContent =
    `p(win) = 1 ÷ (1 + 10^(−(rA − rB) ÷ ${K})) ; bracket of 8 seeded by measured rating ; ${N} seeded draws`;
  document.getElementById("sim3-rev").textContent =
    `rating needed for p(semi-final) = 50% : ${num(mid, 1)} points of differential (search over −30 … +30, 4,000 draws per step)`;

  /* --- sim 4: three-point trend --- */
  const pts = editionsSorted().filter(e => e.season >= 1988 && e.tpa_pg)
    .map(e => ({ x: e.season, y: e.tpa_pg }));
  const n = pts.length;
  const mx = mean(pts.map(p => p.x)), my = mean(pts.map(p => p.y));
  const b = sum(pts.map(p => (p.x - mx) * (p.y - my))) / sum(pts.map(p => (p.x - mx) ** 2));
  const a0 = my - b * mx;
  const proj2028 = a0 + b * 2028;
  const lastMeasured = pts[pts.length - 1];
  const targetTp = state.sim.target2;
  const yearTarget = (targetTp - a0) / b;
  const passed = yearTarget <= lastMeasured.x;
  document.getElementById("sim4-out").innerHTML = `
    <div class="sim-card"><div class="l">${t("محاولات 2024 المقاسة", "Measured 2024 attempts")} <span class="tag measured">${t("مقاس", "measured")}</span></div>
      <div class="v">${num(lastMeasured.y)}</div></div>
    <div class="sim-card"><div class="l">${t("تقدير 2028", "2028 estimate")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${num(proj2028)}</div></div>
    <div class="sim-card"><div class="l">${t("ميل الاتجاه لكل سنة", "Slope per year")} <span class="tag measured">${t("مقاس", "measured")}</span></div>
      <div class="v">${num(b, 3)}</div></div>
    <div class="sim-card"><div class="l">${t("السنة التي يقطع فيها الاتجاه الهدف", "Year the trend crosses the target")} <span class="tag projected">${t("متوقع", "projected")}</span></div>
      <div class="v">${passed ? t("تجاوزناه قبل 2024", "already passed before 2024") : num(yearTarget, 0)}</div></div>`;
  document.getElementById("sim4-formula").textContent =
    `attempts = ${num(a0, 2)} + ${num(b, 3)} × year  →  2028: ${num(a0, 2)} + ${num(b, 3)} × 2028 = ${num(proj2028)}`;
  document.getElementById("sim4-rev").textContent =
    `year = (target − ${num(a0, 2)}) ÷ ${num(b, 3)}  →  (${num(targetTp)} − ${num(a0, 2)}) ÷ ${num(b, 3)} = ${num(yearTarget, 0)}`;
}

/* ------------------------------------------------------------- analyses ---- */
function renderAnalyses() {
  const secSel = document.getElementById("an-section");
  if (!secSel.options.length) {
    secSel.innerHTML = `<option value="all">${t("كل الأبواب", "All sections")}</option>` +
      ["egypt", "africa", "editions", "teams", "records", "compare"].map(s =>
        `<option value="${s}">${t(DATA.section_ar[s], DATA.section_en[s])}</option>`).join("");
    secSel.value = state.analyses.section;
  }
  const q = state.analyses.q.trim().toLowerCase();
  const list = DATA.analyses.filter(a => {
    if (state.analyses.section !== "all" && a.section !== state.analyses.section) return false;
    if (!q) return true;
    return (a.title_ar + " " + a.title_en + " " + a.conclusion_ar + " " + a.conclusion_en +
      " " + a.indicator_ar + " " + a.indicator_en).toLowerCase().includes(q);
  });
  document.getElementById("an-count").textContent =
    t(`${list.length} من ${DATA.analyses.length} تحليلًا`, `${list.length} of ${DATA.analyses.length} analyses`);
  const html = list.map(a => {
    const L = state.lang;
    const figs = a.figures.map(f => `<div class="fig">
        <div class="l">${L === "ar" ? f.l_ar : f.l_en}</div>
        <div class="v" data-figure="${a.id}">${f.v_ar !== undefined ? (L === "ar" ? f.v_ar : f.v_en) : f.v}</div>
        <div class="u">${L === "ar" ? f.u_ar : f.u_en}</div></div>`).join("");
    const note = (L === "ar" ? a.note_ar : a.note_en)
      ? `<div class="note">${L === "ar" ? a.note_ar : a.note_en}</div>` : "";
    return `<details class="analysis" data-analysis="${a.id}" data-section="${a.section}">
      <summary><span class="num">#${a.id}</span>
        <span><span class="ttl">${L === "ar" ? a.title_ar : a.title_en}</span>
        <span class="meta">${L === "ar" ? a.indicator_ar : a.indicator_en} · ${L === "ar" ? a.place_ar : a.place_en} · ${a.year}</span></span>
      </summary>
      <div class="inner">
        <div class="figs">${figs}</div>
        <div class="block"><div class="h">${t("الصيغة بالأرقام", "Formula with the numbers")}</div>
          <div class="formula">${L === "ar" ? a.formula_ar : a.formula_en}</div></div>
        <div class="block"><div class="h">${t("الافتراض", "Assumption")}</div>
          <div>${L === "ar" ? a.assumption_ar : a.assumption_en}</div></div>
        <div class="block"><div class="h">${t("الاستنتاج", "Conclusion")}</div>
          <div>${L === "ar" ? a.conclusion_ar : a.conclusion_en}</div></div>
        ${note}
      </div></details>`;
  }).join("");
  document.getElementById("an-list").innerHTML = html || `<p class="lede">${t("لا نتائج مطابقة.", "No matching analyses.")}</p>`;
}

/* -------------------------------------------------------------- sources ---- */
function renderSources() {
  const urls = DATA.sources.map(s => `<li><code>${s.url}</code><span class="pill">${s.count}</span><br>
      <span class="lede">${t(s.ar, s.en)}</span></li>`).join("");
  document.getElementById("src-urls").innerHTML = `<ul class="src-list">${urls}</ul>`;
  const probs = DATA.problems.map(p => `<li><strong>${t(p.title_ar, p.title_en)}</strong><br>
      <span>${t(p.detail_ar, p.detail_en)}</span><br>
      <span class="pill">${t(p.handling_ar, p.handling_en)}</span></li>`).join("");
  document.getElementById("src-problems").innerHTML = `<ol class="src-list">${probs}</ol>`;
  document.getElementById("src-method").innerHTML = DATA.method.map(m =>
    `<li>${t(m.ar, m.en)}</li>`).join("");
  document.getElementById("src-licence").textContent = t(DATA.licence.ar, DATA.licence.en);
  document.getElementById("src-verify").innerHTML = DATA.verify.map(v =>
    `<li>${t(v.ar, v.en)}</li>`).join("");
}

/* ---------------------------------------------------- explanation slots ---- */
const EXPL_SLOTS = {
  "ov-kpi-expl": "overview_kpi", "ov-ppg-expl": "overview_ppg",
  "ov-titles-expl": "overview_titles", "ov-table-expl": "overview_table",
  "sr-controls-expl": "series_controls", "sr-chart-expl": "series_chart",
  "sr-table-expl": "series_table",
  "cp-controls-expl": "compare_controls", "cp-chart-expl": "compare_chart",
  "sim1-expl": "sim_controls", "sim2-expl": "sim_formula",
  "sim3-expl": "sim_formula", "sim4-expl": "sim_formula",
  "an-controls-expl": "analyses_controls",
  "src-urls-expl": "sources_urls", "src-problems-expl": "sources_problems",
  "src-method-expl": "sources_method", "src-licence-expl": "sources_licence",
};

function fillExplanations() {
  Object.entries(EXPL_SLOTS).forEach(([id, key]) => {
    const n = document.getElementById(id);
    if (n) n.innerHTML = explain(key);
  });
  const list = document.getElementById("an-list");
  if (list && !list.dataset.explained) {
    list.dataset.explained = "1";
    list.insertAdjacentHTML("beforebegin", explain("analyses_card"));
  }
}

/* ----------------------------------------------------------------- boot ---- */
function bind() {
  document.getElementById("btn-ar").addEventListener("click", () => setLang("ar"));
  document.getElementById("btn-en").addEventListener("click", () => setLang("en"));
  document.querySelectorAll("nav.tabs button").forEach(b => {
    b.addEventListener("click", () => show(b.dataset.screen));
  });
  document.getElementById("sr-metric").addEventListener("change", ev => {
    state.series.metric = ev.target.value; renderSeries();
  });
  document.getElementById("sr-scope").addEventListener("change", ev => {
    state.series.scope = ev.target.value; renderSeries();
  });
  document.getElementById("cp-mode").addEventListener("change", ev => {
    state.compare.mode = ev.target.value; renderComparison();
  });
  ["a", "b", "ea", "eb"].forEach(k => {
    document.getElementById("cp-" + k).addEventListener("change", ev => {
      state.compare[k] = ev.target.value; renderComparison();
    });
  });
  ["fg", "fgOpp", "rating", "target", "target2"].forEach(k => {
    const init = document.getElementById("sim-" + k);
    if (init) state.sim[k] = Number(init.value);
  });
  ["fg", "fgOpp", "rating", "target", "target2"].forEach(k => {
    const inp = document.getElementById("sim-" + k);
    if (!inp) return;
    inp.addEventListener("input", ev => {
      const v = Number(ev.target.value);
      state.sim[k] = v;
      const out = document.getElementById("sim-" + k + "-val");
      if (out) out.textContent = String(v);
      const mirror = document.getElementById("sim-fg-mirror");
      if (mirror) mirror.textContent = String(state.sim.fg);
      renderSimulation();
    });
  });
  document.getElementById("an-section").addEventListener("change", ev => {
    state.analyses.section = ev.target.value; renderAnalyses();
  });
  document.getElementById("an-search").addEventListener("input", ev => {
    state.analyses.q = ev.target.value; renderAnalyses();
  });
}

function setLang(lang) {
  state.lang = lang;
  store(LS_LANG, lang);
  applyStatic();
  fillExplanations();
  renderScreen(state.screen);
}

function boot() {
  state.lang = read(LS_LANG, "ar");
  applyStatic();
  bind();
  fillExplanations();
  show("overview");
  document.body.dataset.ready = "1";
}
document.addEventListener("DOMContentLoaded", boot);
