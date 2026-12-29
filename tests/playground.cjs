// Optional browser regression suite: node tests/playground.cjs <staged-pages>
// Playwright is a test-only tool. All requests are fulfilled from the supplied
// build, without a network server, model access, or a user's browser profile.
const { chromium } = require("playwright");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

async function fixture(browser, directory, width, height, reduced = false, deviceScaleFactor = 1) {
  const root = path.resolve(directory);
  const page = await browser.newPage({
    viewport: { width, height }, deviceScaleFactor, serviceWorkers: "block",
    reducedMotion: reduced ? "reduce" : "no-preference"
  });
  const errors = [], assets = [];
  page.setDefaultTimeout(6500);
  page.on("pageerror", err => errors.push(err.message));
  page.on("console", msg => { if (msg.type() === "error") errors.push(msg.text()); });
  await page.route("**/*", async route => {
    const url = new URL(route.request().url());
    const name = decodeURIComponent(url.pathname.slice(1)) || "index.html";
    const file = path.resolve(root, name);
    if (url.origin !== "https://preview.invalid" || !file.startsWith(root + path.sep) || !fs.existsSync(file)) {
      errors.push(name);
      return route.abort();
    }
    assets.push({ name, bytes: fs.statSync(file).size });
    await route.fulfill({ path: file });
  });
  return { page, errors, assets };
}

async function check(browser, width, quiet) {
  const {page, errors, assets} = await fixture(browser, process.argv[2], width, 900, quiet);
  const click = id => page.locator("#" + id).click();
  const phase = expected => page.waitForFunction(p => document.querySelector("#stage-orbit").dataset.phase === p, expected);
  const input = page.locator("#orbit-input");
  await page.addInitScript(() => {
    const original = CanvasRenderingContext2D.prototype.clearRect;
    window.orbitDraws = 0;
    CanvasRenderingContext2D.prototype.clearRect = function (...args) {
      if (this.canvas.id === "orbit-canvas") window.orbitDraws++;
      return original.apply(this, args);
    };
  });
  await page.goto("https://preview.invalid/");
  await page.waitForSelector("#home-wp[src]");
  assert.equal(await page.locator("#theme-choice option").count(), 32);
  assert.equal(await page.locator(".preset-btn").count(), 32);
  assert(!assets.some(a => a.name.endsWith(".json") || a.name.includes("column") || a.name.includes("poses")));
  await click("show-grid");
  await page.locator(".preset-btn").first().click();
  await click("show-grid");
  await click("view-chat");
  assert(await page.locator("#chat-ai-intro").isVisible());
  assert(!(await page.locator("#home-wp").getAttribute("src")));
  await click("view-orbit");
  await phase("idle");
  await page.waitForFunction(() => window.orbitDraws > 0);
  assert(assets.some(a => a.name.endsWith("poses.webp")));
  assert(!assets.some(a => a.name.endsWith(".png")));
  assert(!(await page.locator("#chat-col-wp").getAttribute("src")));
  assert.equal(await page.locator("#orbit-canvas").evaluate(c => getComputedStyle(c).pointerEvents), "none");

  if (!quiet) {
    // Reuse ONE backing store, like the real player. A dangling save() on
    // either pivot would progressively shrink the rest of the lap.
    const frames = await page.evaluate(async () => {
      const sheet = new Image();
      sheet.src = "./companion/poses.webp";
      await sheet.decode();
      const canvas = document.createElement("canvas");
      canvas.width = 540;
      canvas.height = 240;
      const ctx = canvas.getContext("2d", { willReadFrequently: true });
      const motion = GeminiMotion.createMotion();
      motion.change("answering");
      for (let i = 0; i < 360; i++) {
        motion.advance(1000/60);
        GeminiPaint.paint(ctx, sheet, motion.sample(false), 540, 240, false);
        if (!ctx.getTransform().isIdentity) throw Error("Canvas transform leaked on frame " + i);
        if (i % 10 === 0) {
          const pixels = ctx.getImageData(0, 0, 540, 240).data;
          let opaque = 0;
          for (let j = 3; j < pixels.length; j += 4) if (pixels[j] > 200) opaque++;
          if (opaque < 1300 || opaque > 16000) throw Error("Unexpected coverage on frame " + i);
        }
      }
      return 360;
    });
    assert.equal(frames, 360);
  }
  await input.fill("🌠 <i>local only</i>");
  await phase("typing");
  await input.dispatchEvent("compositionstart");
  assert(await page.locator("#orbit-send").isDisabled());
  await input.dispatchEvent("compositionend");
  await input.press("Enter");
  await phase("waiting");
  assert.equal(await page.locator("#orbit-question i").count(), 0);
  assert(await page.locator("#orbit-send").isDisabled());
  await phase("answering");
  if (!quiet) {
    const count = () => page.evaluate(() => window.orbitDraws);
    await page.evaluate(() => {
      document.body.style.paddingBottom = "1600px";
      window.scrollTo(0, document.body.scrollHeight);
    });
    await page.waitForTimeout(150);
    const asleep = await count();
    await page.waitForTimeout(220);
    assert.equal(await count(), asleep, "Offscreen canvas kept drawing");
    await page.evaluate(() => { document.body.style.paddingBottom = ""; window.scrollTo(0, 0); });
    await page.waitForFunction(n => window.orbitDraws > n, asleep);
  }
  await input.fill("second");
  await input.press("Enter");
  await phase("waiting");
  await input.press("Escape");
  await phase("stopped");
  await phase("idle");
  await page.selectOption("#orbit-scenario", "short");
  await click("orbit-send");
  await phase("done");
  await page.selectOption("#orbit-scenario", "failure");
  await click("orbit-send");
  await phase("error");
  await click("orbit-send");
  await phase("answering");
  await click("lang-toggle");
  assert.equal(await page.locator("#orbit-status").textContent(), "Answering");
  await click("orbit-finish");
  await phase("done");

  // A static preset or reduced motion must not run a hidden animation loop.
  const ids = await page.locator("#theme-choice").evaluate(sel => [...sel.options].map(o => o.value));
  for (const id of ids) {
    await page.selectOption("#theme-choice", id);
    assert(await page.locator("#stage-orbit").isVisible());
    assert.equal(await page.locator(".preset-btn.active").getAttribute("data-id"), id);
    const minContrast = await page.evaluate(() => {
      function lum(rgb) {
        return .05 + rgb.match(/\d+/g).slice(0,3).reduce((sum, channel, i) => {
          const c = channel / 255;
          return sum + [.2126,.7152,.0722][i] * (c <= .04045 ? c/12.92 : ((c+.055)/1.055)**2.4);
        }, 0);
      }
      return Math.min(...["question","send","scenario","answer"].map(key => {
        const el = document.getElementById("orbit-" + key);
        const ink = lum(getComputedStyle(el).color);
        const bg = lum(getComputedStyle(key === "answer" ? document.body : el).backgroundColor);
        return Math.max(ink,bg) / Math.min(ink,bg);
      }));
    });
    assert(minContrast >= 4.5, id + " failed foreground contrast");
  }
  const rect = await page.evaluate(() => {
    const box = id => document.querySelector(id).getBoundingClientRect();
    return { overflow: document.documentElement.scrollWidth - innerWidth,
      above: box("#orbit-canvas").top - box(".orbit-conversation").bottom,
      below: box("#orbit-form").top - box("#orbit-canvas").bottom };
  });
  assert(rect.overflow <= 0 && rect.above >= 0 && rect.below >= 0, JSON.stringify(rect));
  await page.selectOption("#theme-choice", quiet ? ids[0] : ids.find(id => id.endsWith("-static")));
  await click("orbit-send");
  await phase("answering");
  const snapshot = () => page.locator("#orbit-canvas").evaluate(c => c.toDataURL());
  const first = await snapshot();
  await page.waitForTimeout(360);
  assert.equal(first === await snapshot(), true, "Quiet animation moved");
  await click("view-chat");
  await click("view-orbit");
  await phase("idle");
  assert.equal(await input.inputValue(), "");
  await page.selectOption("#orbit-scenario", "normal");
  await click("orbit-send");
  await click("view-home");
  await click("view-orbit");
  await phase("idle");
  await page.waitForTimeout(620);
  assert.equal(await page.getAttribute("#stage-orbit", "data-phase"), "idle");
  await click("view-home");
  if (quiet) {
    await page.waitForTimeout(220);
    assert(!assets.some(a => a.name.endsWith("-home.webp") || a.name.endsWith("-column-pet.svg")));
  }
  assert.deepEqual(errors, []);
  console.log(width, "px | 32 selections, IME, replace, ESC, instant, error, retry, finish, quiet, return: PASS");
  await page.close();
}

async function launch() {
  return chromium.launch({
    executablePath: process.env.CHROMIUM_PATH || undefined, headless: true,
    args: ["--disable-background-networking", "--disable-sync", "--mute-audio"]
  });
}

module.exports = { fixture, launch };
if (require.main === module) (async () => {
  const browser = await launch();
  try {
    await check(browser, 1280, false);
    await check(browser, 390, true);
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
