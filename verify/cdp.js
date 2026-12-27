/* cdp.js -- a tiny Chrome DevTools Protocol driver used by the verification and
   screenshot scripts. No puppeteer, no npm install: node's built-in WebSocket. */
const { spawn } = require("child_process");
const fs = require("fs");
const path = require("path");

const CHROME = process.env.CHROME_BIN || "/usr/bin/google-chrome";
const PORT = Number(process.env.CDP_PORT || 9333);

function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

async function waitForVersion(tries = 60) {
  for (let i = 0; i < tries; i++) {
    try {
      const r = await fetch(`http://127.0.0.1:${PORT}/json/version`);
      if (r.ok) return await r.json();
    } catch (e) { /* not up yet */ }
    await sleep(250);
  }
  throw new Error("chrome did not expose the debugging port");
}

class Session {
  constructor(ws) {
    this.ws = ws;
    this.id = 0;
    this.pending = new Map();
    this.events = [];
    this.errors = [];
    ws.addEventListener("message", ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(JSON.stringify(msg.error))); else resolve(msg.result);
      } else if (msg.method) {
        this.events.push(msg);
        if (msg.method === "Runtime.exceptionThrown") {
          const d = msg.params.exceptionDetails;
          this.errors.push("exception: " + (d.exception && d.exception.description || d.text));
        }
        if (msg.method === "Runtime.consoleAPICalled" && (msg.params.type === "error" || msg.params.type === "warning")) {
          this.errors.push("console." + msg.params.type + ": " +
            msg.params.args.map(a => a.value !== undefined ? a.value : a.description).join(" "));
        }
        if (msg.method === "Log.entryAdded" && msg.params.entry.level === "error") {
          this.errors.push("log: " + msg.params.entry.text);
        }
      }
    });
  }
  send(method, params) {
    const id = ++this.id;
    this.ws.send(JSON.stringify({ id, method, params: params || {} }));
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      setTimeout(() => {
        if (this.pending.has(id)) { this.pending.delete(id); reject(new Error("timeout " + method)); }
      }, 30000);
    });
  }
  async evaluate(expr) {
    const r = await this.send("Runtime.evaluate", {
      expression: expr, returnByValue: true, awaitPromise: true, userGesture: true,
    });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.text + " " +
      (r.exceptionDetails.exception && r.exceptionDetails.exception.description || ""));
    return r.result.value;
  }
  async screenshot(file) {
    const r = await this.send("Page.captureScreenshot", { format: "png", captureBeyondViewport: true });
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, Buffer.from(r.data, "base64"));
    return file;
  }
  async goto(url) {
    const loaded = new Promise(res => {
      const h = ev => {
        const m = JSON.parse(ev.data);
        if (m.method === "Page.loadEventFired") { this.ws.removeEventListener("message", h); res(); }
      };
      this.ws.addEventListener("message", h);
    });
    await this.send("Page.navigate", { url });
    await loaded;
    await sleep(400);
  }
}

async function launch(opts = {}) {
  const profile = "/tmp/cdp-profile-" + process.pid;
  const args = [
    "--headless=new", "--disable-gpu", "--no-sandbox", "--disable-dev-shm-usage",
    `--remote-debugging-port=${PORT}`, `--user-data-dir=${profile}`,
    "--window-size=" + (opts.width || 1440) + "," + (opts.height || 1100),
    "--force-device-scale-factor=1", "--hide-scrollbars", "--font-render-hinting=none",
    "about:blank",
  ];
  const proc = spawn(CHROME, args, { stdio: "ignore" });
  const version = await waitForVersion();
  const wsUrl = version.webSocketDebuggerUrl;
  const browser = new WebSocket(wsUrl);
  await new Promise((res, rej) => {
    browser.addEventListener("open", res);
    browser.addEventListener("error", rej);
  });
  const bs = new Session(browser);
  const { targetId } = await bs.send("Target.createTarget", { url: "about:blank" });
  const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
  const page = list.find(t => t.id === targetId) || list.find(t => t.type === "page");
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((res, rej) => {
    ws.addEventListener("open", res);
    ws.addEventListener("error", rej);
  });
  const s = new Session(ws);
  await s.send("Page.enable");
  await s.send("Runtime.enable");
  await s.send("Log.enable");
  await s.send("Emulation.setDeviceMetricsOverride", {
    width: opts.width || 1440, height: opts.height || 1100, deviceScaleFactor: 1, mobile: false,
  });
  return {
    session: s,
    async close() {
      try { ws.close(); } catch (e) {}
      try { browser.close(); } catch (e) {}
      proc.kill("SIGKILL");
      try { fs.rmSync(profile, { recursive: true, force: true }); } catch (e) {}
    },
  };
}

module.exports = { launch, sleep };
