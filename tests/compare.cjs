// node tests/compare.cjs BASELINE_DIR CANDIDATE_DIR [TRIALS]
// Fresh browser contexts, alternating order, same local files and input sequence.
// Body sizes are requested file bytes (no HTTP compression, no cache), not bandwidth.
const { fixture, launch } = require("./playground.cjs");
const assert = require("node:assert/strict");

const bytes = files => files.reduce((n, f) => n + f.bytes, 0);
async function metrics(client) {
  const { metrics } = await client.send("Performance.getMetrics");
  return Object.fromEntries(metrics.map(m => [m.name, m.value]));
}

async function measure(browser, directory) {
  // Tall enough that the preview is visible even with the original 32-card grid.
  const { page, assets, errors } = await fixture(browser, directory, 1360, 1540);
  const client = await page.context().newCDPSession(page);
  await client.send("Performance.enable");
  await page.addInitScript(() => {
    window.timing = {};
    const observer = new MutationObserver(() => {
      if (document.querySelectorAll(".preset-btn").length === 19) {
        timing.controlsMs = performance.now();
        observer.disconnect();
      }
    });
    observer.observe(document, { subtree: true, childList: true });
    document.addEventListener("load", e => {
      if (e.target.id !== "home-wp") return;
      timing.firstWallpaperMs ??= performance.now();
      if (e.target.src.endsWith("-home.webp")) timing.liveWallpaperMs ??= performance.now();
    }, true);
  });
  await page.goto("https://preview.invalid/", {waitUntil: "domcontentloaded"});
  await page.waitForFunction(() => timing.liveWallpaperMs && timing.controlsMs);
  await page.waitForTimeout(120);
  const timing = await page.evaluate(() => window.timing);
  const firstLoad = assets.slice();
  const start = await metrics(client);
  // Identical ten choices, 60 ms apart, via the same preset click handler.
  await page.evaluate(async () => {
    const presets = [...document.querySelectorAll(".preset-btn")].filter(b => !b.dataset.id.endsWith("-static"));
    for (const button of presets.slice(0, 10)) {
      button.click();
      await new Promise(res => setTimeout(res, 60));
    }
  });
  await page.waitForTimeout(500);
  const end = await metrics(client);
  const switches = assets.slice(firstLoad.length);
  assert.deepEqual(errors, []);
  await page.close();
  return {
    ...timing,
    initialRequests: firstLoad.length, initialBytes: bytes(firstLoad),
    hiddenColumnBytes: bytes(firstLoad.filter(f => f.name.endsWith("column-pet.svg"))),
    burstBytes: bytes(switches),
    fullMoviesRequested: switches.filter(f => f.name.endsWith("-home.webp")).length,
    burstMainThreadMs: 1000 * (end.TaskDuration - start.TaskDuration),
    jsHeapMiB: end.JSHeapUsedSize / 1048576
  };
}

// There is no interactive companion in the upstream comparator. Measure
// the new view on its own rather than inventing a "before" latency.
async function play(browser, directory) {
  const { page, assets, errors } = await fixture(browser, directory, 1360, 1080);
  const client = await page.context().newCDPSession(page);
  await client.send("Performance.enable");
  await page.addInitScript(() => {
    const original = CanvasRenderingContext2D.prototype.clearRect;
    window.paints = [];
    CanvasRenderingContext2D.prototype.clearRect = function (...args) {
      if (this.canvas.id === "orbit-canvas") paints.push(performance.now());
      return original.apply(this, args);
    };
  });
  await page.goto("https://preview.invalid/#orbit");
  await page.waitForFunction(() => paints.length > 0);
  await page.waitForTimeout(250);
  const poll = () => page.evaluate(() => paints.splice(0));
  await poll();
  const a = await metrics(client);
  await page.waitForTimeout(2000);
  const b = await metrics(client);
  const idleDraws = (await poll()).length;
  const press = id => page.evaluate(name => {
    const t = performance.now();
    document.getElementById(name).click();
    return t;
  }, id);
  const start = await press("orbit-send");
  await page.waitForTimeout(1100);
  const feedbackMs = (await poll())[0] - start;
  const c = await metrics(client);
  await page.waitForTimeout(5000);
  const d = await metrics(client);
  const samples = await poll();
  const stop = await press("orbit-finish");
  await page.waitForFunction(() => document.getElementById("stage-orbit").dataset.phase === "idle");
  const stopFeedbackMs = (await poll())[0] - stop;
  assert.deepEqual(errors, []);
  assert(samples.length > 0 && feedbackMs >= 0 && stopFeedbackMs >= 0);
  await page.close();
  const task = (x,y) => 1000 * (y.TaskDuration-x.TaskDuration) / (y.Timestamp-x.Timestamp);
  return {
    feedbackMs, stopFeedbackMs, idleDraws,
    activeDrawsPerSec: samples.length / (d.Timestamp - c.Timestamp),
    idleMainMsPerSec: task(a,b), activeMainMsPerSec: task(c,d),
    jsHeapMiB: d.JSHeapUsedSize / 1048576,
    atlasBytes: bytes(assets.filter(f => f.name.endsWith("poses.webp")))
  };
}

function summarize(trials) {
  return Object.fromEntries(Object.keys(trials[0]).map(k => {
    const a = trials.map(v => v[k]).sort((x,y) => x-y);
    return [k, Number(a[Math.floor(a.length/2)].toFixed(2))];
  }));
}

(async () => {
  const browser = await launch();
  const count = Number(process.argv[4] || 5), runs = [[], []];
  try {
    // Exclude initial browser and filesystem warmup from both samples.
    for (let i = -1; i < count; i++) {
      for (const index of (i % 2 ? [1,0] : [0,1])) {
        const row = await measure(browser, process.argv[index + 2]);
        if (i >= 0) runs[index].push(row);
      }
    }
    const motion = [];
    for (let i = 0; i < 3; i++) motion.push(await play(browser, process.argv[3]));
    console.log(JSON.stringify({
      browser: browser.version(), count, before: summarize(runs[0]), after: summarize(runs[1]),
      companion: summarize(motion), runs, motion
    }, null, 2));
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
