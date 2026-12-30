// Load the built fonts in headless Chromium and time how long a page of 5,000 words takes to lay out.
//
//   npm i playwright && npx playwright install chromium   (once)
//   node test/browser_check.mjs
//
// Checks that the browser accepts each font (Chrome and Firefox run fonts through the OTS sanitiser and drop a
// font it rejects) and prints load and layout times next to plain Vazirmatn. Writes build/browser-check.html and
// build/browser-check.png (the first lines, with their red lines).
import { readFileSync, writeFileSync, mkdirSync, existsSync } from "node:fs";
import { gunzipSync } from "node:zlib";
import { fileURLToPath, pathToFileURL } from "node:url";
import { chromium } from "playwright";

const root = fileURLToPath(new URL("..", import.meta.url));
const freq = JSON.parse(gunzipSync(readFileSync(root + "data/freq.json.gz")).toString("utf-8")).words.slice(0, 30000);
const wrong = readFileSync(root + "rules/words.tsv", "utf-8").split("\n")
  .filter((l) => l && !l.startsWith("#") && !l.endsWith("\tlaal")).map((l) => l.split("\t")[0]).filter((w) => !w.includes(" "));
let seed = 7;
const rnd = () => ((seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648);
const total = freq.reduce((a, [, c]) => a + c, 0);
const pick = () => { let r = rnd() * total; for (const [w, c] of freq) { if ((r -= c) <= 0) return w; } return freq[0][0]; };
const words = Array.from({ length: 5000 }, (_, i) => (i % 25 === 0 ? wrong[Math.floor(rnd() * wrong.length)] : pick()));

const fonts = [["Base", "base/Vazirmatn-Regular.ttf"], ["LaalLite", "fonts/LaalLite-Regular.woff2"], ["LaalFull", "fonts/Laal-Regular.woff2"]]
  .filter(([, f]) => existsSync(root + f));
mkdirSync(root + "build", { recursive: true });
writeFileSync(root + "build/browser-check.html", `<!doctype html><meta charset=utf-8><style>
${fonts.map(([n, f]) => `@font-face{font-family:${n};src:url(../${f});font-display:block}`).join("\n")}
body{direction:rtl;line-height:2.4;font-size:20px;width:900px}#demo{font-family:LaalFull}</style>
<p id=demo>کتاب را روی میز گزاشتم و او حاظر است. من میروم. این خانه زیباست. ${words.slice(0, 40).join(" ")}</p><div id=big></div>
<script>window.TEXT=${JSON.stringify(words.join(" "))};window.FAMS=${JSON.stringify(fonts.map(([n]) => n))};</script>`);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1000, height: 900 } });
await page.goto(pathToFileURL(root + "build/browser-check.html").href);
const res = await page.evaluate(async () => {
  const out = {};
  for (const fam of window.FAMS) {
    const t0 = performance.now();
    await document.fonts.load(`20px ${fam}`, "کتاب");
    const status = [...document.fonts].find((f) => f.family === fam)?.status;
    const big = document.getElementById("big");
    big.style.fontFamily = fam; big.textContent = ""; big.offsetHeight;
    const t1 = performance.now();
    big.textContent = window.TEXT; big.offsetHeight;
    out[fam] = { status, loadMs: Math.round(t1 - t0), layout5000WordsMs: Math.round(performance.now() - t1) };
  }
  document.getElementById("big").textContent = "";
  return out;
});
await page.screenshot({ path: root + "build/browser-check.png", clip: { x: 0, y: 0, width: 1000, height: 330 } });
await browser.close();
console.log(res);
process.exit(Object.values(res).every((r) => r.status === "loaded") ? 0 : 1);
