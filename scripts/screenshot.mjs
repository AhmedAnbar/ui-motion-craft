#!/usr/bin/env node
// Screenshot set for a design review: desktop and phone viewport tiles, a few load frames, optional states.
//
// Usage:
//   node scripts/screenshot.mjs <url | file.html | folder> --out <dir> [options]
//
// Options:
//   --out <dir>            Where to write PNGs (created; existing PNGs in it are removed first).
//   --desktop <WxH>        Desktop viewport (default 1440x900).
//   --mobile <WxH>         Phone viewport (default 375x812).
//   --tiles <n>            Max desktop tiles down the page (default 6). Phone pages are taller, so phone gets n+2.
//                          A page that fits within the cap is covered completely; a longer one is sampled evenly.
//   --frames <ms,ms,...>   Capture the first desktop screen at these times after load (default 0,600,2000).
//                          Use --frames none to skip. Stills cannot show motion; frames show roughly what moves.
//   --click <selector>     Capture a state: reload, click the first match, wait, screenshot. Repeatable.
//   --browser <path>       Chromium/Chrome executable (or set CHROME_PATH). Default: Playwright's own browser.
//   --no-checks            Skip the page checks below.
//
// Page checks, at the phone viewport after one scroll-through (reported in "checks", never fatal):
//   overflow   page wider than the viewport (sideways scroll).
//   targets    controls under 44x44 px, the comfortable touch size. "belowAA" marks those under 24 px,
//              the WCAG 2.2 AA minimum (2.5.8). Links inside a sentence are exempt, as in WCAG.
//   contrast   text below 4.5:1 (3:1 for large text), measured against the pixels behind it in a
//              screenshot taken with the text hidden, so photos, gradients and textures count. Each line is
//              scored against its darkest and lightest backdrop. Text whose own colour is transparent
//              (gradient-filled type) is counted as "unmeasured": check it by eye. Skipped: text not drawn
//              (closed <details>), disabled controls (WCAG exempts them), and SVG text inside a picture
//              (aria-hidden or role=img: incidental text). Deferred to a later scroll stop: text covered by
//              sticky or fixed UI, text scrolled out of an inner scroll box, and text still fading in. Text
//              deferred at every stop is "unmeasured", with the reason in unmeasuredList. SVG text is
//              scored by its fill. Each low entry carries the backdrop range it was scored against.
//
// Needs Playwright: `npm i -D playwright && npx playwright install chromium`, or set
// PLAYWRIGHT_MODULE to an installed playwright / playwright-core folder.
// Files and folders are served from a temporary local server so module scripts and relative assets load.
// Prints a JSON summary (files, console errors) on stdout. Exit 1 on failure, 2 on bad usage.
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';

function fail(msg, code = 1) { console.error(`screenshot.mjs: ${msg}`); process.exit(code); }

// ---------- args ----------
const argv = process.argv.slice(2);
const opts = { desktop: '1440x900', mobile: '375x812', tiles: 6, frames: '0,600,2000', click: [], browser: process.env.CHROME_PATH || '', checks: true };
let target = '';
for (let i = 0; i < argv.length; i++) {
  const a = argv[i];
  const next = () => { if (i + 1 >= argv.length) fail(`${a} needs a value`, 2); return argv[++i]; };
  if (a === '--out') opts.out = next();
  else if (a === '--desktop') opts.desktop = next();
  else if (a === '--mobile') opts.mobile = next();
  else if (a === '--tiles') opts.tiles = Number(next());
  else if (a === '--frames') opts.frames = next();
  else if (a === '--click') opts.click.push(next());
  else if (a === '--browser') opts.browser = next();
  else if (a === '--no-checks') opts.checks = false;
  else if (a === '-h' || a === '--help') { console.log(fs.readFileSync(new URL(import.meta.url), 'utf8').split('\n').filter(l => l.startsWith('//')).map(l => l.slice(3)).join('\n')); process.exit(0); }
  else if (a.startsWith('--')) fail(`unknown option ${a}`, 2);
  else target = a;
}
if (!target || !opts.out) fail('usage: node screenshot.mjs <url | file.html | folder> --out <dir> [options]', 2);
const size = s => { const m = /^(\d+)x(\d+)$/.exec(s); if (!m) fail(`bad size ${s}, expected WxH`, 2); return { width: +m[1], height: +m[2] }; };
const DESK = size(opts.desktop), MOB = size(opts.mobile);
if (!(opts.tiles >= 1)) fail('--tiles must be >= 1', 2);
const frames = opts.frames === 'none' ? [] : opts.frames.split(',').map(Number);
if (frames.some(n => !Number.isFinite(n) || n < 0)) fail('--frames must be comma-separated milliseconds, or none', 2);

// ---------- playwright ----------
function loadPlaywright() {
  const names = [process.env.PLAYWRIGHT_MODULE, 'playwright', 'playwright-core'].filter(Boolean);
  for (const name of names) for (const base of [path.join(process.cwd(), 'noop.js'), import.meta.url]) {
    try { return createRequire(base)(name); } catch { /* try next */ }
  }
  fail('Playwright not found. Install it (npm i -D playwright && npx playwright install chromium) or set PLAYWRIGHT_MODULE to a playwright or playwright-core folder.');
}
const { chromium } = loadPlaywright();

// ---------- local server for files and folders ----------
const MIME = { '.html': 'text/html', '.htm': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.avif': 'image/avif', '.gif': 'image/gif', '.woff2': 'font/woff2', '.woff': 'font/woff', '.ttf': 'font/ttf', '.otf': 'font/otf', '.glb': 'model/gltf-binary', '.gltf': 'model/gltf+json', '.wasm': 'application/wasm', '.mp4': 'video/mp4', '.webm': 'video/webm', '.hdr': 'application/octet-stream', '.ktx2': 'image/ktx2' };
let server = null, url = target;
if (!/^https?:\/\//.test(target)) {
  const abs = path.resolve(target);
  if (!fs.existsSync(abs)) fail(`not found: ${abs}`);
  const root = fs.statSync(abs).isDirectory() ? abs : path.dirname(abs);
  const entry = fs.statSync(abs).isDirectory() ? 'index.html' : path.basename(abs);
  const realRoot = fs.realpathSync(root);
  server = http.createServer((req, res) => {
    const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    const file = path.normalize(path.join(root, rel.endsWith('/') ? rel + 'index.html' : rel));
    if (!file.startsWith(root + path.sep) && file !== root) { res.writeHead(403).end(); return; }
    // dotfiles (.env, .git), symlinks out of the folder and other Host names (DNS rebinding) are refused
    if (req.headers.host !== `127.0.0.1:${server.address().port}` || /[\\\0]/.test(rel)) { res.writeHead(403).end(); return; }
    let real;
    try { real = fs.realpathSync(file); } catch { res.writeHead(404).end(); return; }
    // checked on the file actually opened, so a symlink to .env inside the folder is refused too
    if (!real.startsWith(realRoot + path.sep) || path.relative(realRoot, real).split(path.sep).some(s => s.startsWith('.'))) { res.writeHead(403).end(); return; }
    fs.readFile(real, (err, buf) => {
      if (err) { res.writeHead(404).end(); return; }
      res.writeHead(200, { 'content-type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream' }).end(buf);
    });
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  url = `http://127.0.0.1:${server.address().port}/${encodeURIComponent(entry)}`;
}

// ---------- capture ----------
fs.mkdirSync(opts.out, { recursive: true });
for (const f of fs.readdirSync(opts.out)) if (f.endsWith('.png')) fs.rmSync(path.join(opts.out, f));
const files = [], consoleErrors = [];
let checks = null;

// Page checks. installChecks runs inside the page and keeps its state on window.__uc; checkPage drives it
// from here, one scroll stop at a time, because contrast needs a screenshot of what lies behind the text.
function installChecks() {
  const MAX = 25;
  const one = document.createElement('canvas'); one.width = one.height = 1;
  const oc = one.getContext('2d', { willReadFrequently: true });
  // Any CSS colour (oklch, color-mix, named) to sRGB 0-255 plus alpha, by painting one pixel.
  const rgba = c => {
    oc.clearRect(0, 0, 1, 1); oc.fillStyle = '#000'; oc.fillStyle = c; oc.fillRect(0, 0, 1, 1);
    const d = oc.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3] / 255];
  };
  const lin = v => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4;
  const lum = c => 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2]);
  const over = (top, under) => [0, 1, 2].map(i => top[i] * top[3] + under[i] * (1 - top[3]));
  const ratioOf = (x, y) => { const [a, b] = [lum(x), lum(y)].sort((m, n) => n - m); return (a + 0.05) / (b + 0.05); };
  const label = el => {
    const t = (el.getAttribute('aria-label') || el.textContent || el.value || '').trim().replace(/\s+/g, ' ').slice(0, 40);
    const cls = typeof el.className === 'string' && el.className.trim() ? '.' + el.className.trim().split(/\s+/)[0] : '';
    return `${el.tagName.toLowerCase()}${cls} "${t}"`;
  };
  const opacityOf = el => { let o = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) { const cs = getComputedStyle(n); if (cs.display === 'none' || cs.visibility === 'hidden') return 0; o *= parseFloat(cs.opacity); } return o; };
  const inside = r => r.width > 0 && r.height > 0 && r.top >= 0 && r.bottom <= innerHeight && r.left >= 0 && r.right <= innerWidth;
  const touches = r => r.width > 0 && r.height > 0 && r.bottom > 0 && r.top < innerHeight && r.right > 0 && r.left < innerWidth;
  const TARGET = 'a[href],button,input:not([type=hidden]),select,textarea,summary,[role=button],[role=link],[role=tab],[role=checkbox],[role=switch],[role=menuitem]';
  const textEls = [...document.body.querySelectorAll('*')].filter(e => !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE|OPTION)$/.test(e.tagName)
    && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()));
  const out = {
    overflow: { scrollWidth: document.documentElement.scrollWidth, viewport: innerWidth },
    targets: { checked: 0, under44Count: 0, belowAA: 0, under44: [] },
    contrast: { checked: 0, lowCount: 0, unmeasured: 0, low: [], unmeasuredList: [] },
  };
  out.overflow.sideways = out.overflow.scrollWidth > innerWidth + 1;
  const seenT = new Set(), seenC = new Set(), coveredC = new Map(), fadingC = new Set(), lowEls = new Set();
  let pending = [];
  window.__uc = {
    out,
    // Text still fading (a script-driven reveal) is put back for a later stop instead of scored mid-fade.
    settle() {
      pending = pending.filter(t => {
        if (Math.abs(opacityOf(t.el) - t.op) <= 0.02) return true;
        if (seenC.delete(t.el)) out.contrast.checked--;  // one element may have several line boxes
        fadingC.add(t.el); return false;
      });
      return pending.length;
    },
    result() {
      for (const el of fadingC) {
        if (seenC.has(el)) continue;
        out.contrast.unmeasured++;
        if (out.contrast.unmeasuredList.length < MAX) out.contrast.unmeasuredList.push({ text: label(el), why: 'still animating at every scroll stop' });
      }
      for (const [el, why] of coveredC) {
        out.contrast.unmeasured++;
        if (out.contrast.unmeasuredList.length < MAX) out.contrast.unmeasuredList.push({ text: label(el), why });
      }
      return out;
    },
    // Tap targets on screen now, and the text to score once the text-hidden screenshot exists.
    collect() {
      for (const el of document.querySelectorAll(TARGET)) {
        if (seenT.has(el)) continue;
        let r = el.getBoundingClientRect();
        if (!inside(r) || opacityOf(el) < 0.1 || el.closest('[inert],[aria-hidden="true"]')) continue;
        seenT.add(el); out.targets.checked++;
        // A link inside running text takes its size from the line (WCAG 2.5.8 inline exception).
        const p = el.parentElement;
        if (el.tagName === 'A' && getComputedStyle(el).display === 'inline' && p && [...p.childNodes].some(n => n.nodeType === 3 && n.textContent.trim().length > 2)) continue;
        for (const l of el.labels || []) { const lr = l.getBoundingClientRect(); if (lr.width * lr.height > r.width * r.height) r = lr; }
        if (r.width < 44 || r.height < 44) {
          const below = r.width < 24 || r.height < 24;
          out.targets.under44Count++;
          if (below) out.targets.belowAA++;
          if (out.targets.under44.length < MAX) out.targets.under44.push({ target: label(el), size: `${Math.round(r.width)}x${Math.round(r.height)}`, belowAA: below });
        }
      }
      pending = [];
      for (const el of textEls) {
        if (seenC.has(el)) continue;
        // The box around the element's own text: its direct text nodes, not children placed elsewhere.
        let r = null; const lines = [];
        for (const n of el.childNodes) {
          if (n.nodeType !== 3 || !n.textContent.trim()) continue;
          const range = document.createRange(); range.selectNodeContents(n);
          // Each line box separately: the union of wrapped lines also covers inline badges beside the text.
          for (const lr of range.getClientRects()) if (lr.width > 0 && lr.height > 0) lines.push(lr);
          const b = range.getBoundingClientRect();
          r = !r ? b : new DOMRect(Math.min(r.left, b.left), Math.min(r.top, b.top), Math.max(r.right, b.right) - Math.min(r.left, b.left), Math.max(r.bottom, b.bottom) - Math.min(r.top, b.top));
        }
        const op = opacityOf(el);
        const box = el.getBoundingClientRect();
        // Screen-reader-only text (clipped to a pixel) is never seen, so it has no contrast to check.
        if (!touches(r) || op < 0.1 || box.width < 2 || box.height < 2) continue;
        // Not drawn (closed <details>, content-visibility: hidden) or an inactive control (WCAG 1.4.3 exempts it).
        if (!el.checkVisibility() || el.closest(':disabled,[aria-disabled="true"]')) continue;
        // SVG text inside a picture (aria-hidden or role=img), like a label drawn on a bottle: WCAG exempts incidental text.
        if (el instanceof SVGElement && el.closest('[aria-hidden="true"],svg[role="img"]')) continue;
        // Covered here (even partly) by sticky or fixed UI: leave it unseen so a later scroll stop can score it.
        // Text covered at every stop ends up "unmeasured" (see result()).
        const cxp = Math.min(Math.max((r.left + r.right) / 2, 0), innerWidth - 1);
        // Only sticky or fixed UI counts: transparent overlays (custom radios, stretched links) sit on text all the time.
        const covered = [r.top + 2, (r.top + r.bottom) / 2, r.bottom - 2].some(y => {
          const hit = document.elementFromPoint(cxp, Math.min(Math.max(y, 0), innerHeight - 1));
          if (!hit || hit === el || el.contains(hit) || hit.contains(el)) return false;
          for (let n = hit; n && n.nodeType === 1; n = n.parentElement) {
            const pos = getComputedStyle(n).position;
            if (pos === 'fixed' || pos === 'sticky') return !n.contains(el);
          }
          return false;
        });
        if (covered) { coveredC.set(el, 'covered at every scroll stop'); continue; }
        // Scrolled out of an inner scroll box: what lies at its coordinates is other UI, not its backdrop.
        let clipped = false;
        for (let n = el.parentElement; n && n !== document.body && !clipped; n = n.parentElement) {
          const cs = getComputedStyle(n);
          if (cs.overflowX === 'visible' && cs.overflowY === 'visible') continue;
          const b = n.getBoundingClientRect();
          clipped = r.top < b.top - 1 || r.bottom > b.bottom + 1 || r.left < b.left - 1 || r.right > b.right + 1;
        }
        if (clipped) { coveredC.set(el, 'outside its scroll box at every scroll stop'); continue; }
        coveredC.delete(el); fadingC.delete(el); seenC.add(el); out.contrast.checked++;
        const cs = getComputedStyle(el);
        // SVG text is painted by `fill`, not `color`; gradients and patterns can't be scored.
        const svg = el instanceof SVGElement, paint = svg ? cs.fill : cs.color;
        const c = CSS.supports('color', paint) ? rgba(paint) : [0, 0, 0, 0];
        if (c[3] === 0) {  // gradient-clipped or invisible text: check by eye
          out.contrast.unmeasured++;
          if (out.contrast.unmeasuredList.length < MAX) out.contrast.unmeasuredList.push({ text: label(el), why: svg ? 'SVG fill is not a flat colour' : 'transparent text colour' });
          continue;
        }
        // SVG font sizes are in user units: scale them to screen pixels.
        const px = parseFloat(cs.fontSize) * (svg && el.getScreenCTM ? Math.hypot(el.getScreenCTM().a, el.getScreenCTM().b) || 1 : 1);
        const large = px >= 24 || (px >= 18.66 && parseInt(cs.fontWeight, 10) >= 700);
        for (const lr of lines.length ? lines : [r]) pending.push({ el, r: lr, op, fg: [c[0], c[1], c[2], c[3] * op], need: large ? 3 : 4.5, px });
      }
      return pending.length;
    },
    // b64: a PNG of the viewport with all text hidden, so its pixels are what each line of text sits on.
    async score(b64) {
      const img = new Image(); img.src = 'data:image/png;base64,' + b64; await img.decode();
      const cv = document.createElement('canvas'); cv.width = img.width; cv.height = img.height;
      const cx = cv.getContext('2d', { willReadFrequently: true }); cx.drawImage(img, 0, 0);
      const k = img.width / innerWidth;
      for (const t of pending) {
        // Only pixels wholly inside the text box: a box at y=124.75 must not sample row 124 (the edge of a pill, a border).
        const x0 = Math.max(0, Math.ceil(t.r.left * k)), y0 = Math.max(0, Math.ceil(t.r.top * k));
        const w = Math.min(cv.width, Math.floor(t.r.right * k)) - x0, h = Math.min(cv.height, Math.floor(t.r.bottom * k)) - y0;
        if (w < 1 || h < 1) continue;
        const d = cx.getImageData(x0, y0, w, h).data, step = Math.max(1, Math.floor(Math.sqrt(w * h / 900))), px = [];
        for (let y = 0; y < h; y += step) for (let x = 0; x < w; x += step) { const i = (y * w + x) * 4; px.push([d[i], d[i + 1], d[i + 2]]); }
        // Darkest and lightest backdrop, ignoring the outer 2% (stray pixels, hairlines).
        px.sort((m, n) => lum(m) - lum(n));
        const lo = px[Math.floor(px.length * 0.02)], hi = px[Math.min(px.length - 1, Math.floor(px.length * 0.98))];
        const ratio = Math.min(ratioOf(over(t.fg, lo), lo), ratioOf(over(t.fg, hi), hi));
        if (ratio < t.need && !lowEls.has(t.el)) {
          lowEls.add(t.el); out.contrast.lowCount++;
          if (out.contrast.low.length < MAX) out.contrast.low.push({ text: label(t.el), ratio: Math.round(ratio * 100) / 100, need: t.need, fontPx: t.px, fg: t.fg.map(v => Math.round(v * 100) / 100), backdrop: [lo, hi], box: [t.r.left, t.r.top, t.r.width, t.r.height].map(Math.round) });
        }
      }
      pending = [];
    },
  };
}
const NO_TRANSITIONS = '*,*::before,*::after{transition:none!important}';
const HIDE_TEXT = 'svg text,svg tspan,svg textPath{fill:transparent!important;stroke:transparent!important}*,*::before,*::after{color:transparent!important;-webkit-text-fill-color:transparent!important;text-shadow:none!important;-webkit-text-stroke-color:transparent!important;text-decoration-color:transparent!important;caret-color:transparent!important}';
// Scrolls use behavior 'instant': pages with CSS `scroll-behavior: smooth` would otherwise glide, and
// every position read after a fixed wait would depend on timing.
async function checkPage(page) {
  // Transitions off so colours read now are final and hiding the text never animates.
  await page.addStyleTag({ content: NO_TRANSITIONS });
  await page.evaluate(installChecks);
  const h = await page.evaluate(() => document.documentElement.scrollHeight);
  for (let y = 0; y < h; y += Math.round(MOB.height * 0.5)) {
    await page.evaluate(v => scrollTo({ top: v, behavior: 'instant' }), y);
    await page.waitForTimeout(300);
    // Let finite CSS / Web Animations (reveals) finish, up to 1.5 s; scroll-linked ones never end, so skip them.
    await page.evaluate(async () => {
      const t0 = performance.now();
      while (performance.now() - t0 < 1500 && document.getAnimations().some(a => a.playState === 'running'
        && a.timeline === document.timeline && Number.isFinite(a.effect?.getComputedTiming().endTime))) await new Promise(r => setTimeout(r, 100));
    });
    if (!await page.evaluate(() => window.__uc.collect())) continue;
    await page.waitForTimeout(250);
    if (!await page.evaluate(() => window.__uc.settle())) continue;
    const hide = await page.addStyleTag({ content: HIDE_TEXT });
    // Runtime CSS generators (Tailwind's browser build) restyle when a style tag appears: let that land first.
    await page.waitForTimeout(150);
    const png = await page.screenshot();
    await hide.evaluate(n => n.remove());
    await page.evaluate(b => window.__uc.score(b), png.toString('base64'));
  }
  await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' }));
  return page.evaluate(() => window.__uc.result());
}
const shot = async (page, name) => { const p = path.join(opts.out, name); await page.screenshot({ path: p }); files.push(name); };

let browser;
try {
  browser = await chromium.launch(opts.browser ? { executablePath: opts.browser } : {});
} catch (e) {
  fail(`could not launch Chromium (${e.message.split('\n')[0]}). Run "npx playwright install chromium" or pass --browser <path>.`);
}
try {
  async function open(viewport, { settle = true } = {}) {
    const page = await browser.newPage({ viewport });
    page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text().slice(0, 200)); });
    page.on('pageerror', e => consoleErrors.push(String(e.message).slice(0, 200)));
    await page.goto(url, { waitUntil: settle ? 'networkidle' : 'domcontentloaded', timeout: 60000 });
    if (!settle) return page;
    // Scroll through once so scroll-triggered content reaches its final state, then return to the top.
    const h = await page.evaluate(() => document.documentElement.scrollHeight);
    for (let y = 0; y < h; y += Math.round(viewport.height * 0.6)) { await page.evaluate(v => scrollTo({ top: v, behavior: 'instant' }), y); await page.waitForTimeout(150); }
    await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' }));
    await page.waitForTimeout(1200);
    return page;
  }
  async function tiles(viewport, max, prefix) {
    const page = await open(viewport);
    const h = await page.evaluate(() => document.documentElement.scrollHeight);
    const n = h <= viewport.height * 1.2 ? 1 : Math.min(max, Math.ceil(h / viewport.height));
    for (let i = 0; i < n; i++) {
      const y = n === 1 ? 0 : Math.round((h - viewport.height) * i / (n - 1));
      await page.evaluate(v => scrollTo({ top: v, behavior: 'instant' }), y);
      await page.waitForTimeout(500);
      await shot(page, `${prefix}-${i + 1}.png`);
    }
    await page.close();
  }
  await tiles(DESK, opts.tiles, 'desktop');
  await tiles(MOB, opts.tiles + 2, 'mobile');
  if (frames.length) {
    const page = await open(DESK, { settle: false });
    const t0 = Date.now();
    for (let i = 0; i < frames.length; i++) {
      const wait = frames[i] - (Date.now() - t0);
      if (wait > 0) await page.waitForTimeout(wait);
      await shot(page, `motion-${i + 1}.png`);
    }
    await page.close();
  }
  for (let i = 0; i < opts.click.length; i++) {
    const page = await open(DESK);
    const el = page.locator(opts.click[i]).first();
    if (await el.count() === 0) throw new Error(`--click selector matched nothing: ${opts.click[i]}`);
    await el.scrollIntoViewIfNeeded();
    await el.click();
    await page.waitForTimeout(900);
    await shot(page, `state-${i + 1}.png`);
    await page.close();
  }
  if (opts.checks) {
    const page = await open(MOB);
    checks = await checkPage(page);
    await page.close();
  }
} catch (e) {
  console.error(`screenshot.mjs: ${e.message.split('\n')[0]}`);
  process.exitCode = 1;
} finally {
  await browser.close();
  if (server) server.close();
}
if (!process.exitCode) console.log(JSON.stringify({ url: server ? '(local file server)' : url, out: path.resolve(opts.out), files, consoleErrors, checks }, null, 2));
