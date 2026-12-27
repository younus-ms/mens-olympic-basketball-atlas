/* shots.js -- real screenshots of every screen in both languages.
   Run: node verify/shots.js app/index.html screenshots */
const path = require("path");
const fs = require("fs");
const { launch, sleep } = require("./cdp");

const file = path.resolve(process.argv[2] || path.join(__dirname, "..", "app", "index.html"));
const outDir = path.resolve(process.argv[3] || path.join(__dirname, "..", "screenshots"));

(async () => {
  fs.mkdirSync(outDir, { recursive: true });
  const { session, close } = await launch({ width: 1440, height: 1400 });
  const shots = [];
  try {
    await session.goto("file://" + file);
    await session.evaluate("new Promise(r => setTimeout(r, 700))");
    for (const lang of ["ar", "en"]) {
      await session.evaluate(`document.getElementById("btn-${lang}").click()`);
      await sleep(350);
      for (const sc of ["overview", "series", "comparison", "simulation", "analyses", "sources"]) {
        await session.evaluate(`document.querySelector('nav.tabs button[data-screen="${sc}"]').click()`);
        await sleep(350);
        if (sc === "analyses") {
          await session.evaluate(`(() => { const d = document.querySelector("details.analysis"); if (d) d.open = true; })()`);
          await sleep(200);
        }
        if (sc === "simulation") {
          await session.evaluate(`document.getElementById("screen-simulation").scrollIntoView()`);
        }
        const f = path.join(outDir, `${sc}-${lang}.png`);
        await session.screenshot(f);
        shots.push(f);
      }
    }
    // a couple of detail shots: the Egypt all-time record note and the explanations
    await session.evaluate('document.getElementById("btn-en").click()');
    await session.evaluate('document.querySelector(\'nav.tabs button[data-screen="analyses"]\').click()');
    await session.evaluate(`(() => { const d = document.querySelectorAll("details.analysis")[28]; if (d) { d.open = true; d.scrollIntoView(); } })()`);
    await sleep(300);
    await session.screenshot(path.join(outDir, "analysis-card-en.png"));
    await session.evaluate('document.getElementById("btn-ar").click()');
    await sleep(300);
    await session.screenshot(path.join(outDir, "analysis-card-ar.png"));
  } catch (e) {
    console.error("driver: " + e.message);
    process.exitCode = 1;
  } finally {
    await close();
  }
  console.log(shots.length + 2 + " screenshots in " + outDir);
})();
