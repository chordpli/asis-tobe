// Captures a finished document with headless Chrome to check that boxes sit in place. Also crops the images for PR bodies.
//
//   NODE_PATH=<node_modules containing puppeteer-core> node render_check.mjs <doc.html> <out-dir> [--width 1280]
//
// Without NODE_PATH the global packages are used (npm install -g puppeteer-core).
//
// Produces: <out-dir>/render.first.<width>.png and render.first.420.png (the first screen with nothing opened),
//           <out-dir>/render.pair<N>.png (one per screen stage .stage, side-by-side mode),
//           <out-dir>/render.<dusk|bloom>.<width>.<NN>.png (the whole page with all details and all six scenario cells expanded,
//             cut into slices 2,000px tall, top to bottom: both color schemes at 1280px, default Dusk at 420px width).
//             One image of the whole page is not written: past 16,384 device pixels Chrome repeats the top of the page.
// Prints one JSON line: pairs (stages found), foldedHeight (page height at the given width before anything is opened),
//   outside (stages whose boxes or numbers leave the image), overflowX (variants that scroll sideways),
//   cutTables (tables with a cell that runs past the right edge of its box at 360px), consoleErrors,
//   slices (how many slices each variant has), out.
// e.g. NODE_PATH=<app repo>/node_modules. The script may live outside it (createRequire).
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync } from 'node:fs';
import { delimiter, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const args = process.argv.slice(2);
const widthAt = args.indexOf('--width');
const width = widthAt >= 0 ? Number(args.splice(widthAt, 2)[1]) : 1280;
const [doc, outDir] = args;
if (!doc || !outDir) {
  console.error('usage: node render_check.mjs <doc.html> <out-dir> [--width 1280]');
  process.exit(2);
}
const holds = (dir) => dir && existsSync(resolve(dir, 'puppeteer-core/package.json'));
const globalPackages = () => { try { return execFileSync('npm', ['root', '-g'], { encoding: 'utf8', env: { ...process.env, npm_config_update_notifier: 'false' } }).trim(); } catch { return ''; } };
const base = (process.env.NODE_PATH ?? '').split(delimiter).find(holds) ?? globalPackages();
if (!holds(base)) {
  console.error('puppeteer-core not found. Set NODE_PATH to a node_modules that contains it, or run: npm install -g puppeteer-core');
  process.exit(2);
}
const puppeteer = createRequire(resolve(base) + '/')('puppeteer-core');
// CHROME_PATH wins; otherwise the first Chrome or Chromium found in the usual places on macOS, Linux, and Windows
const candidates = [
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/Applications/Chromium.app/Contents/MacOS/Chromium',
  '/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium',
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
];
const chrome = process.env.CHROME_PATH ?? candidates.find((p) => existsSync(p)) ?? candidates[0];
if (!existsSync(chrome)) {
  console.error(`Chrome not found: ${chrome} (set CHROME_PATH)`);
  process.exit(2);
}
mkdirSync(outDir, { recursive: true });

const browser = await puppeteer.launch({ executablePath: chrome, headless: 'new' });
try {
  const page = await browser.newPage();
  const consoleErrors = [];
  page.on('console', (m) => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', (e) => consoleErrors.push(String(e)));
  // Expand: open details and put each scenario in the 「여섯 단계 모두 펼치기」 (expand all six) state. Cells are not counted, so it does not depend on the number of .step
  const openAll = () => page.evaluate(() => {
    document.querySelectorAll('details').forEach((d) => { d.open = true; });
    document.querySelectorAll('.scn').forEach((s) => s.classList.add('all'));
  });
  // The whole page as slices. A single full-page image wraps around at Chrome's texture limit, so each slice is its own capture
  const SLICE = 2000;
  const sliced = async (base, w) => {
    await page.evaluate(() => scrollTo(0, 0));
    const h = await page.evaluate(() => document.documentElement.scrollHeight);
    const n = Math.ceil(h / SLICE);
    for (let i = 0; i < n; i++) {
      const clip = { x: 0, y: i * SLICE, width: w, height: Math.min(SLICE, h - i * SLICE) };
      await page.screenshot({ path: `${base}.${String(i + 1).padStart(2, '0')}.png`, clip, captureBeyondViewport: true });
    }
    return n;
  };
  await page.setViewport({ width, height: 1000, deviceScaleFactor: 2 });
  await page.goto(pathToFileURL(resolve(doc)).href, { waitUntil: 'load' });
  // What the reader scrolls before opening anything: the page height with every <details> closed and one scenario cell open
  const foldedHeight = await page.evaluate(() => document.documentElement.scrollHeight);
  // The first screen as the reader meets it, at both widths, before anything is opened
  await page.screenshot({ path: `${outDir}/render.first.${width}.png` });
  await page.setViewport({ width: 420, height: 1000, deviceScaleFactor: 2 });
  await page.screenshot({ path: `${outDir}/render.first.420.png` });
  await page.setViewport({ width, height: 1000, deviceScaleFactor: 2 });
  await openAll();
  const pairs = await page.$$('.stage, .pair');
  // The sticky table of contents would sit on top of each stage's title in these crops, so it is taken out of the way for them only
  const unstick = await page.addStyleTag({ content: 'nav.toc { position: static !important; }' });
  for (const [i, el] of pairs.entries()) {
    await el.screenshot({ path: `${outDir}/render.pair${i + 1}.png` });
  }
  await unstick.evaluate((el) => el.remove());
  // Check mechanically once whether boxes, or the numbers hung outside them, went outside the image. Whether they cover text is checked by eye
  const outside = await page.evaluate(() =>
    [...document.querySelectorAll('.shot')].flatMap((shot, s) => {
      const r = shot.getBoundingClientRect();
      return [...shot.querySelectorAll('.mark, .mark .n')]
        .map((m) => m.getBoundingClientRect())
        .filter((m) => m.left < r.left - 1 || m.top < r.top - 1 || m.right > r.right + 1 || m.bottom > r.bottom + 1)
        .map(() => s + 1);
    }),
  );
  // Looking at the layout in only one form misses things. Capture one more each for both color schemes and the narrow width. dusk is the default, with no data-theme
  const variants = [['dusk', width], ['bloom', width], ['dusk', 420]];
  const overflowX = [];
  const slices = {};
  for (const [scheme, w] of variants) {
    // The theme is set by data-theme on html, not by the system setting
    await page.evaluate((t) => { if (t === 'dusk') delete document.documentElement.dataset.theme; else document.documentElement.dataset.theme = t; }, scheme);
    await page.setViewport({ width: w, height: 1000, deviceScaleFactor: 2 });
    await openAll();
    slices[`${scheme}.${w}`] = await sliced(`${outDir}/render.${scheme}.${w}`, w);
    // If the page scrolls horizontally at the narrow width, a table or long identifier has leaked out
    const sw = await page.evaluate(() => document.documentElement.scrollWidth);
    if (sw > w) overflowX.push(`${scheme}.${w}:${sw}`);
  }
  // A table scrolls inside its own box, so overflowX says nothing about it. On a phone a table cut after 「지금」 looks finished, with nothing to show a column is missing
  await page.setViewport({ width: 360, height: 800, deviceScaleFactor: 1 });
  await openAll();
  const cutTables = await page.evaluate(() => [...document.querySelectorAll('table.ft')].filter((t) => {
    const box = t.parentElement.getBoundingClientRect();
    // on a phone the header row of a stacked table is there for screen readers only: it is clipped, not cut
    const rows = [...t.rows].filter((r) => getComputedStyle(r.parentElement).position !== 'absolute');
    return box.width && rows.some((r) => [...r.cells].some((c) => c.getBoundingClientRect().right > box.right + 1));
  }).length);
  console.log(JSON.stringify({ pairs: pairs.length, foldedHeight, outside, overflowX, cutTables, consoleErrors, slices, out: resolve(outDir) }));
} finally {
  // The results are printed by now. close() waits for Chrome to quit and has no timeout of its own, so a Chrome that does not quit
  // would keep this gate from ever finishing. Give it 10s, then kill Chrome
  let timer;
  const quit = new Promise((r) => { timer = setTimeout(r, 10000); });
  await Promise.race([browser.close().catch(() => {}), quit]);
  clearTimeout(timer);
  browser.process()?.kill('SIGKILL');
}
