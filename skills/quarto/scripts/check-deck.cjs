#!/usr/bin/env node
// Visit every Reveal.js slide and fragment state over HTTP; capture screenshots and a JSON report.
// Bundled with the quarto skill for revealjs output; works on any page exposing a global `Reveal`.
//
// Usage:
//   node check-deck.cjs <deck-url> <out-dir> [--viewport 1600x900] [--frame-ready <css>]
//                       [--motion reduce|no-preference] [--pdf]
//
//   --frame-ready  CSS selector that must exist inside every same-origin iframe on the current
//                  slide before capture (an app's own "rendered" signal). Without it, frames
//                  only need a loaded document.
//   --motion       prefers-reduced-motion to emulate (default: reduce, which also stabilises
//                  fragment captures and exercises the deck's reduced-motion policy).
//   --pdf          Also open ?print-pdf, write deck.pdf, and report pages and iframes that would
//                  print live.
//
// Exit 0: automated checks passed (visual review still required); 1: execution failed;
// 2: usage/dependency error; 3: completed with findings requiring review.
// Requires Node 18+ and Puppeteer. Use NODE_PATH for an existing install and
// PUPPETEER_EXECUTABLE_PATH to drive an installed Chrome instead of Puppeteer's download.
"use strict";
const fs = require("fs");
const path = require("path");

let puppeteer;
try {
  puppeteer = require("puppeteer");
} catch {
  console.error("check-deck: Puppeteer not found. Install it (npm install puppeteer) or point NODE_PATH at an " +
    "existing node_modules; set PUPPETEER_EXECUTABLE_PATH to use an installed Chrome.");
  process.exit(2);
}

function parseArgs(argv) {
  const pos = [], opt = { viewport: "1600x900", frameReady: null, motion: "reduce", pdf: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--viewport") opt.viewport = argv[++i];
    else if (a === "--frame-ready") opt.frameReady = argv[++i];
    else if (a === "--motion") opt.motion = argv[++i];
    else if (a === "--pdf") opt.pdf = true;
    else pos.push(a);
  }
  if (pos.length !== 2 || !/^[1-9]\d*x[1-9]\d*$/.test(opt.viewport) ||
      !["reduce", "no-preference"].includes(opt.motion)) {
    console.error("usage: check-deck.cjs <deck-url> <out-dir> [--viewport WxH] [--frame-ready <css>] [--motion reduce|no-preference] [--pdf]");
    process.exit(2);
  }
  const [width, height] = opt.viewport.split("x").map(Number);
  return { url: pos[0], outdir: pos[1], width, height, ...opt };
}

async function openDeck(browser, url, o, log) {
  const page = await browser.newPage();
  await page.setViewport({ width: o.width, height: o.height });
  await page.emulateMediaFeatures([{ name: "prefers-reduced-motion", value: o.motion }]);
  if (log) {
    page.on("request", (r) => {
      const u = new URL(r.url());
      if (/^https?:$/.test(u.protocol) && !["127.0.0.1", "localhost", "[::1]"].includes(u.hostname)) log.external.add(u.origin);
    });
    page.on("console", (m) => ["error", "warn"].includes(m.type()) && log.problems.push(`console.${m.type()}: ${m.text()}`));
    page.on("pageerror", (e) => log.problems.push(`pageerror: ${e.message}`));
    page.on("requestfailed", (r) => log.problems.push(`requestfailed: ${r.url()} ${r.failure()?.errorText}`));
    page.on("response", (r) => r.status() >= 400 && log.problems.push(`http ${r.status()}: ${r.url()}`));
  }
  await page.goto(url, { waitUntil: "networkidle0" });
  await page.waitForFunction(() => window.Reveal && Reveal.isReady && Reveal.isReady(), { timeout: 30000 });
  await page.evaluate(() => window.deckReady || null); // decks that expose their own readiness promise
  await page.evaluate(() => document.fonts.ready);
  return page;
}

// Runs in the page both while polling and when collecting diagnostics after a timeout.
function inspectSlideAssets(selector, wait) {
  const slide = Reveal.getCurrentSlide();
  const background = Reveal.getSlideBackground(slide);
  const visible = (el) => getComputedStyle(el).display !== "none";
  const images = [...slide.querySelectorAll("img")].filter(visible);
  const frames = [...slide.querySelectorAll("iframe"), ...(background?.querySelectorAll("iframe") || [])];
  const unchecked = [];
  let complete = images.every((image) => image.complete && image.naturalWidth > 0);
  for (const [index, frame] of frames.entries()) {
    if (!visible(frame)) continue;
    const doc = frame.contentDocument;
    if (!doc && frame.contentWindow) {
      unchecked.push(index + 1);
      continue;
    }
    const pendingNavigation = doc?.URL === "about:blank" && !frame.hasAttribute("srcdoc") &&
      (frame.getAttribute("src") || frame.dataset.src || "about:blank") !== "about:blank";
    if (!doc || pendingNavigation || doc.readyState !== "complete" || (selector && !doc.querySelector(selector))) {
      complete = false;
    }
  }
  return wait && !complete ? false : { complete, unchecked };
}

let browser;
(async () => {
  const o = parseArgs(process.argv.slice(2));
  fs.mkdirSync(o.outdir, { recursive: true });
  const log = { external: new Set(), problems: [] };
  browser = await puppeteer.launch({ headless: true });
  const page = await openDeck(browser, o.url, o, log);

  const info = await page.evaluate(() => {
    // Record the deck's own settings before the checker disables transitions for stable captures.
    const c = Reveal.getConfig();
    const config = { transition: c.transition, backgroundTransition: c.backgroundTransition, viewDistance: c.viewDistance,
      autoAnimate: c.autoAnimate, pdfSeparateFragments: c.pdfSeparateFragments, showNotes: c.showNotes };
    Reveal.configure({ transition: "none", backgroundTransition: "none", autoAnimate: false });
    return { version: Reveal.VERSION, plugins: Object.keys(Reveal.getPlugins()), config,
      slides: Reveal.getHorizontalSlides().map((h) => Math.max(1, h.querySelectorAll(":scope > section").length)) };
  });

  const report = { url: o.url, viewport: o.viewport, motion: o.motion, reveal: info.version, plugins: info.plugins,
    config: info.config, states: [], findings: [],
    limits: ["Visual review, custom animation, keyboard interaction and offline reload require separate checks."] };
  if (o.motion === "reduce") {
    for (const [key, expected] of Object.entries({ transition: "none", backgroundTransition: "none", autoAnimate: false })) {
      if (info.config[key] !== expected) report.findings.push(`reduced-motion: ${key}=${info.config[key]}; expected ${expected}`);
    }
  }
  const uncheckedFrames = new Set();
  for (let h = 0; h < info.slides.length; h++) {
    for (let v = 0; v < info.slides[h]; v++) {
      const fragments = await page.evaluate((h, v) => {
        Reveal.slide(h, v, -1);
        const s = Reveal.getCurrentSlide();
        return new Set([...s.querySelectorAll(".fragment")].map((f) => f.dataset.fragmentIndex)).size;
      }, h, v);
      for (let f = -1; f < fragments; f++) {
        await page.evaluate((h, v, f) => Reveal.slide(h, v, f), h, v, f);
        let assets;
        try {
          const handle = await page.waitForFunction(inspectSlideAssets, { timeout: 20000 }, o.frameReady, true);
          assets = await handle.jsonValue();
          await handle.dispose();
        } catch (error) {
          if (error.name !== "TimeoutError") throw error;
          assets = await page.evaluate(inspectSlideAssets, o.frameReady, false);
        }
        for (const frame of assets.unchecked) uncheckedFrames.add(`slide ${h + 1}.${v + 1} frame ${frame}`);
        const ready = assets.complete && assets.unchecked.length ? null : assets.complete;
        await page.evaluate(() => Reveal.layout());
        const m = await page.evaluate(() => {
          const s = Reveal.getCurrentSlide();
          const head = s.querySelector("h1,h2,h3");
          return {
            title: (head?.textContent || "").trim().slice(0, 90),
            overflowY: s.scrollHeight - s.clientHeight,
            overflowX: s.scrollWidth - s.clientWidth,
            notes: !!s.querySelector("aside.notes"),
            iframes: [...s.querySelectorAll("iframe")].map((i) => i.getAttribute("src") || `data-src:${i.dataset.src}`),
          };
        });
        const shot = `slide-${String(h + 1).padStart(2, "0")}${info.slides[h] > 1 ? `.${v + 1}` : ""}${f >= 0 ? `-f${f + 1}` : ""}.png`;
        await page.screenshot({ path: path.join(o.outdir, shot) });
        report.states.push({ slide: h + 1, vertical: v + 1, fragment: f + 1, ready, ...m, shot });
      }
    }
  }

  if (o.pdf) {
    const u = new URL(o.url);
    u.searchParams.set("print-pdf", "");
    const pp = await openDeck(browser, u.toString(), o, log);
    await pp.emulateMediaType("print");
    const printReady = await pp.waitForFunction(() =>
      document.querySelector(".pdf-page") && [...document.images]
        .filter((i) => i.getClientRects().length > 0)
        .every((i) => i.complete && i.naturalWidth > 0),
    { timeout: 20000 }).then(() => true, () => false);
    const liveFrames = await pp.evaluate(() =>
      [...document.querySelectorAll(".reveal iframe")].filter((f) => getComputedStyle(f).display !== "none").length);
    const out = path.join(o.outdir, "deck.pdf");
    await pp.pdf({ path: out, preferCSSPageSize: true, printBackground: true,
      margin: { top: 0, right: 0, bottom: 0, left: 0 } });
    const pages = (fs.readFileSync(out, "latin1").match(/\/Type\s*\/Page[^s]/g) || []).length;
    report.pdf = { file: "deck.pdf", pages, ready: printReady, liveIframes: liveFrames };
    if (!printReady) report.findings.push("pdf: print layout or visible images not ready; inspect diagnostic export");
    if (liveFrames) report.findings.push(`pdf: ${liveFrames} live iframe(s); provide print stills`);
    if (!pages) report.findings.push("pdf: page count unavailable; inspect export with a PDF reader");
  }

  report.external = [...log.external];
  report.problems = log.problems;
  for (const s of report.states) {
    const id = `${s.slide}.${s.vertical} fragment ${s.fragment}`;
    if (s.ready === false) report.findings.push(`${id}: assets not ready`);
    if (s.overflowY > 1 || s.overflowX > 1) report.findings.push(`${id}: possible overflow ${s.overflowY}/${s.overflowX}`);
  }
  for (const frame of uncheckedFrames) report.findings.push(frame + ": iframe contents inaccessible; verify the app visually or via its own readiness signal");
  report.findings.push(...log.problems);
  report.automatedChecksPassed = report.findings.length === 0;
  fs.writeFileSync(path.join(o.outdir, "report.json"), JSON.stringify(report, null, 2));
  for (const s of report.states) {
    const id = `${s.slide}${s.vertical > 1 ? "." + s.vertical : ""}${s.fragment ? " f" + s.fragment : ""}`;
    const flag = !s.ready || s.overflowY > 0 || s.overflowX > 0 ? "CHECK" : "ok";
    console.log(`${flag}\t${id}\tready=${s.ready}\toverflow=${s.overflowY}/${s.overflowX}\tnotes=${s.notes}\t${s.title}`);
  }
  console.log(`reveal ${report.reveal}; plugins: ${report.plugins.join(",")}; deck config: ${JSON.stringify(report.config)}`);
  if (report.pdf) console.log(`pdf: ${report.pdf.pages} pages; iframes printing live: ${report.pdf.liveIframes}`);
  console.log(`external origins: ${report.external.join(", ") || "none"}; problems: ${report.problems.length}`);
  report.problems.forEach((p) => console.log("  " + p));
  console.log(`automated checks: ${report.automatedChecksPassed ? "passed" : "review required"}; visual review still required`);
  report.findings.forEach((f) => console.log("  " + f));
  if (!report.automatedChecksPassed) process.exitCode = 3;
})().catch((e) => { console.error(`check-deck: ${e.message}`); process.exitCode = 1; })
  .finally(async () => { if (browser) await browser.close(); });
