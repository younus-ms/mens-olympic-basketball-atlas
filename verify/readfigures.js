/* readfigures.js -- open the built page in headless Chrome, find each analysis
   card by its English title, and read the figure the page actually prints.
   Run: node verify/readfigures.js app/index.html verify/out/expected.json */
const path = require("path");
const fs = require("fs");
const { launch, sleep } = require("./cdp");

const file = path.resolve(process.argv[2] || path.join(__dirname, "..", "app", "index.html"));
const expectedFile = path.resolve(process.argv[3] || path.join(__dirname, "out", "expected.json"));

function norm(s) {
  return String(s).toLowerCase().replace(/[0-9٠-٩.,%()/–—-]+/g, " ").replace(/\s+/g, " ").trim();
}
function labelNorm(s) {
  return String(s).toLowerCase().replace(/[\u066b\u066c]/g, "").replace(/\s+/g, " ").trim();
}

(async () => {
  const expected = JSON.parse(fs.readFileSync(expectedFile, "utf-8"));
  const { session, close } = await launch({ width: 1400, height: 1000 });
  const printed = {};
  try {
    await session.goto("file://" + file);
    await session.evaluate("new Promise(r => setTimeout(r, 600))");
    await session.evaluate('document.getElementById("btn-en").click()');
    await session.evaluate('document.querySelector(\'nav.tabs button[data-screen="analyses"]\').click()');
    await sleep(300);
    const cards = await session.evaluate(`Array.from(document.querySelectorAll("details.analysis")).map(d => ({
      id: d.dataset.analysis,
      title: d.querySelector(".ttl").textContent,
      figs: Array.from(d.querySelectorAll(".fig")).map(f => ({
        l: f.querySelector(".l").textContent,
        v: f.querySelector(".v").textContent
      }))
    }))`);
    for (const c of expected) {
      const want = norm(c.title);
      let card = cards.find(k => norm(k.title).startsWith(want.slice(0, 34)));
      if (!card) card = cards.find(k => norm(k.title).includes(want.slice(0, 24)));
      if (!card) { printed[c.name] = null; continue; }
      const wantLabel = labelNorm(c.label);
      const fig = card.figs.find(f => labelNorm(f.l) === wantLabel) ||
                  card.figs.find(f => labelNorm(f.l).includes(wantLabel));
      printed[c.name] = fig ? fig.v : null;
    }
    fs.mkdirSync(path.join(__dirname, "out"), { recursive: true });
    fs.writeFileSync(path.join(__dirname, "out", "printed.json"), JSON.stringify(printed, null, 1));
    console.log("read " + Object.keys(printed).length + " printed figures");
    if (session.errors.length) console.log("page errors: " + JSON.stringify(session.errors.slice(0, 5)));
  } catch (e) {
    console.error("driver error: " + e.message);
    process.exitCode = 1;
  } finally {
    await close();
  }
})();
