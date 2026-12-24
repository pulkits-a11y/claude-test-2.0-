// Draws the wall behind "25 assistants": the 25 on a video call, numbered, in two strips of two rows (assets/img/wall_{top,bottom}.webp)
// that scene.js tilts and slides.   usage: node scripts/wall.mjs       (needs playwright and python3 with opencv; assistants from cutouts.py)
import { createRequire } from "module"; import fs from "fs"; import path from "path"; import { execFileSync } from "child_process"; import { fileURLToPath } from "url";
const require = createRequire(import.meta.url); const { chromium } = require("playwright");
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."), IMG = path.join(ROOT, "assets/img"), cut = JSON.parse(fs.readFileSync(path.join(IMG, "cut.json")));
const uri = (f, m) => `data:${m};base64,${fs.readFileSync(f).toString("base64")}`, W = 556, H = 404, G = 22;
const COL = ["#f3d9cf", "#cfe3ee", "#e9e1f3", "#dbe8d6", "#f4e6c3", "#e3e3e8", "#f1d3dc", "#d3dff3"], ROWS = [[1, 6], [7, 13], [14, 19], [20, 25]];      // rows from the top; the number of the first and the last tile
const tile = (n) => { const id = "as_" + String(n - 1).padStart(2, "0"), [w, h, x0, y0, x1, y1] = cut[id], s = 366 / (y1 - y0), c = COL[(n * 5 + (n >> 2)) % 8];
  return `<div class="t" style="background:linear-gradient(180deg,${c},color-mix(in srgb,${c} 82%,#fff))"><img src="${uri(path.join(IMG, id + ".webp"), "image/webp")}" style="width:${w * s}px;left:${W / 2 - ((x0 + x1) / 2) * s}px;top:${H - 4 - y1 * s}px"><b>${n}</b><i></i></div>`; };
const row = ([a, b], px) => `<div class="r" style="padding-left:${px}px">${Array.from({ length: b - a + 1 }, (_, j) => tile(a + j)).join("")}</div>`;
const html = (r, p) => `<style>@font-face{font-family:C;src:url(${uri(path.join(ROOT, "assets/fonts/CalCurl.woff2"), "font/woff2")})}*{margin:0;box-sizing:border-box}body{background:#fff;width:${7 * (W + G)}px;height:${2 * (H + G)}px}
  .r{display:flex;gap:${G}px;height:${H + G}px;padding-top:${G / 2}px}.t{position:relative;width:${W}px;height:${H}px;border-radius:30px;overflow:hidden;flex:none}.t img{position:absolute}
  .t b{position:absolute;left:16px;bottom:16px;min-width:58px;height:50px;border-radius:14px;padding:0 13px;background:#1b181b;color:#f8f5f8;font:34px/46px C;text-align:center}.t i{position:absolute;right:20px;top:20px;width:17px;height:17px;border-radius:9px;background:#3fbf5c}</style>${row(ROWS[r], p[0])}${row(ROWS[r + 1], p[1])}`;
const b = await chromium.launch(), tmp = fs.mkdtempSync("/tmp/wall-"), half = (W + G) / 2;
for (const [n, r, p] of [["top", 0, [half, 0]], ["bottom", 2, [half * .55, half * 1.45]]]) { const g = await b.newPage({ viewport: { width: 7 * (W + G), height: 2 * (H + G) } }); await g.setContent(html(r, p)); await g.evaluate(() => document.fonts.ready.then(() => Promise.all([...document.images].map((i) => i.decode())))); await g.screenshot({ path: `${tmp}/${n}.png` }); await g.close(); }
await b.close();
execFileSync("python3", ["-I", "-c", `import cv2,glob,os,sys
for f in glob.glob(sys.argv[1]+'/*.png'): cv2.imwrite(sys.argv[2]+'/wall_'+os.path.basename(f)[:-4]+'.webp', cv2.imread(f), [cv2.IMWRITE_WEBP_QUALITY, 90])`, tmp, IMG]);
fs.rmSync(tmp, { recursive: true }); console.log("wall drawn");
