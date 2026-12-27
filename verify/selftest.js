/* selftest.js -- click every screen, every control and every analysis in both
   languages, and fail on any JavaScript error.
   Run: node verify/selftest.js app/index.html */
const path = require("path");
const fs = require("fs");
const { launch, sleep } = require("./cdp");

const file = path.resolve(process.argv[2] || path.join(__dirname, "..", "app", "index.html"));

(async () => {
  const { session, close } = await launch({ width: 1440, height: 1100 });
  const out = { file, screens: [], analyses_clicked: 0, controls: [], errors: [], ok: false };
  try {
    await session.goto("file://" + file);
    await session.evaluate("new Promise(r => { if (document.body.dataset.ready) r(1); else setTimeout(() => r(1), 800); })");

    for (const lang of ["ar", "en"]) {
      await session.evaluate(`document.getElementById("btn-${lang}").click()`);
      await sleep(250);
      const dir = await session.evaluate("document.documentElement.dir");
      const langAttr = await session.evaluate("document.documentElement.lang");
      out.screens.push({ step: "lang-" + lang, dir, lang: langAttr });

      const screens = ["overview", "series", "comparison", "simulation", "analyses", "sources"];
      for (const sc of screens) {
        await session.evaluate(`document.querySelector('nav.tabs button[data-screen="${sc}"]').click()`);
        await sleep(200);
        const visible = await session.evaluate(
          `document.getElementById("screen-${sc}").classList.contains("active")`);
        const svgCount = await session.evaluate(
          `document.getElementById("screen-${sc}").querySelectorAll("svg").length`);
        const emptyBoxes = await session.evaluate(
          `Array.from(document.getElementById("screen-${sc}").querySelectorAll("[id$='-out'],[id$='-table'],[id$='-list'],[id$='-kpis']"))
            .filter(n => !n.textContent.trim()).map(n => n.id)`);
        out.screens.push({ step: sc, lang, visible, svgCount, emptyBoxes });
        if (!visible) out.errors.push(`screen ${sc} did not open`);
      }

      // every control: selects, ranges, search
      const controls = await session.evaluate(`(() => {
        const res = [];
        document.querySelectorAll("select").forEach((s, i) => {
          const before = s.value;
          if (s.options.length > 1) { s.selectedIndex = (s.selectedIndex + 1) % s.options.length; s.dispatchEvent(new Event("change", {bubbles:true})); res.push("select:" + (s.id||i) + ":" + before + "->" + s.value); }
        });
        document.querySelectorAll("input[type=range]").forEach(r => {
          r.value = String(Math.round((Number(r.min) + Number(r.max)) / 2));
          r.dispatchEvent(new Event("input", {bubbles:true})); res.push("range:" + r.id + "=" + r.value);
        });
        const sr = document.getElementById("an-search");
        if (sr) { sr.value = "${lang === "ar" ? "مصر" : "Egypt"}"; sr.dispatchEvent(new Event("input", {bubbles:true})); res.push("search=" + sr.value); }
        return res;
      })()`);
      out.controls.push({ lang, controls });

      // every analysis card, opened
      await session.evaluate(`document.getElementById("an-search").value = ""; document.getElementById("an-search").dispatchEvent(new Event("input", {bubbles:true}));`);
      await session.evaluate(`document.getElementById("an-section").value = "all"; document.getElementById("an-section").dispatchEvent(new Event("change", {bubbles:true}));`);
      const total = await session.evaluate(`document.querySelectorAll("details.analysis").length`);
      for (let i = 0; i < total; i++) {
        await session.evaluate(`(() => { const d = document.querySelectorAll("details.analysis")[${i}];
          if (d && !d.open) { d.querySelector("summary").click(); } })()`);
      }
      const opened = await session.evaluate(`document.querySelectorAll("details.analysis[open]").length`);
      out.analyses_clicked += opened;
      out.screens.push({ step: "analyses-opened", lang, opened, total });
      if (opened !== total) out.errors.push(`only ${opened}/${total} analyses opened in ${lang}`);

      // explanation blocks all present and bilingual
      const expl = await session.evaluate(`document.querySelectorAll("details.explain").length`);
      out.screens.push({ step: "explain-blocks", lang, count: expl });
      if (expl < 8) out.errors.push("too few explanation blocks: " + expl);
    }

    // language persistence: reload and check the saved language survives
    await session.evaluate(`document.getElementById("btn-en").click()`);
    await session.goto("file://" + file);
    await sleep(400);
    const persisted = await session.evaluate("document.documentElement.lang");
    out.persisted_lang = persisted;
    if (persisted !== "en") out.errors.push("language did not persist across reload: " + persisted);

    out.errors = out.errors.concat(session.errors);
    out.ok = out.errors.length === 0;
  } catch (e) {
    out.errors.push("driver: " + e.message);
  } finally {
    await close();
  }
  const dir = path.join(__dirname, "out");
  fs.mkdirSync(dir, { recursive: true });
  fs.writeFileSync(path.join(dir, "selftest.json"), JSON.stringify(out, null, 1));
  console.log(JSON.stringify({ ok: out.ok, errors: out.errors.slice(0, 10), analyses_clicked: out.analyses_clicked, persisted: out.persisted_lang }, null, 1));
  process.exit(out.ok ? 0 : 1);
})();
