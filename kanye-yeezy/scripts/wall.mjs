// Draws the two walls of thumbnails (assets/img/wall_{350,700}_{top,bottom}.webp) that slide behind "the 350s" and "the 700s".
// Each strip is flat: 1280x720 thumbnails on the piece's white, side by side; scene.js tilts and slides them.
// usage: node scripts/wall.mjs        (needs playwright and python3 with opencv; shoes and faces from prep.py)
import { createRequire } from "module"; import fs from "fs"; import path from "path"; import { execFileSync } from "child_process"; import { fileURLToPath } from "url";
const require = createRequire(import.meta.url); const { chromium } = require("playwright");
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."), IMG = path.join(ROOT, "assets/img");
const uri = (f, m) => `data:${m};base64,${fs.readFileSync(f).toString("base64")}`;
const im = (n) => uri(path.join(IMG, n + ".webp"), "image/webp"), font = (w, s) => uri(path.join(ROOT, `scripts/wall_fonts/montserrat-latin-${w}-${s}.woff2`), "font/woff2");
// p: picture, x / y: its left and top, w: width. t: title lines (*red*), tx: their left edge (c: their centre, r: their right edge), ts: size. l: label, m: small YEEZY mark
const shoe = (n) => "shoe_" + n;
const W350 = {
  top: [
    { t: ["The first", "*Boost 350*", "*June 2015*"], tx: 775, ts: 118, r: 1, pics: [{ p: shoe("350_low_turtledove_08"), x: 750, y: 14, w: 730 }], l: "$200 RETAIL", lx: 330 },
    { t: ["Yeezy", "Boost *350*", "*V2 Zebra*"], tx: 640, ts: 104, c: 1, pics: [{ p: "p_forbes", x: -500, y: 20, w: 960 }, { p: shoe("350_v2_zebra_08"), x: 880, y: 40, w: 720 }], l: "$220 RETAIL", lx: 34 },
    { t: ["Red", "*Stripe*"], tx: 470, ts: 150, pics: [{ p: shoe("350_v2_core_black_red_08"), x: -280, y: 14, w: 770 }], l: "$220 RETAIL", lx: 480 },
  ],
  bottom: [
    { t: ["Clay"], tx: 90, ts: 150, y: 170, pics: [{ p: shoe("350_v2_clay_06"), x: 520, y: 60, w: 960 }], m: 1 },
    { t: ["Semi", "*Frozen*"], tx: 60, ts: 158, y: 176, pics: [{ p: shoe("350_v2_semi_frozen_yellow_06"), x: 560, y: 24, w: 1060 }], m: 1 },
    { t: ["Pirate", "*Black*"], tx: 730, ts: 158, y: 176, pics: [{ p: shoe("350_low_pirate_black_2015_16"), x: -330, y: 24, w: 1060 }], m: 2 },
  ],
};
const W700 = {
  top: [
    { t: ["Boost 700", "*Inertia*"], tx: 775, ts: 118, r: 1, pics: [{ p: shoe("700_inertia_08"), x: 750, y: 22, w: 770 }], l: "$300 RETAIL", lx: 330 },
    { t: ["Boost *700*", "*Wave*", "*Runner*"], tx: 640, ts: 104, c: 1, pics: [{ p: "p_smile", x: -170, y: -6, w: 600 }, { p: shoe("wave_runner_700_solid_grey_08"), x: 880, y: 20, w: 730 }], l: "$300 RETAIL", lx: 34 },
    { t: ["Bright", "*Blue*"], tx: 470, ts: 150, pics: [{ p: shoe("700_bright_blue_08"), x: -280, y: 10, w: 770 }], l: "BOOST 700", lx: 480 },
  ],
  bottom: [
    { t: ["The", "*Magnet*"], tx: 50, ts: 142, y: 176, pics: [{ p: shoe("700_magnet_04"), x: 600, y: 20, w: 1080 }], m: 1 },
    { t: ["Enflame", "*Amber*"], tx: 700, ts: 128, y: 176, pics: [{ p: shoe("700_enflame_amber_16"), x: -340, y: 20, w: 1040 }], m: 2 },
    { t: ["Teal", "*Blue*"], tx: 730, ts: 158, y: 176, pics: [{ p: shoe("700_teal_blue_16"), x: -330, y: 24, w: 1060 }], m: 2 },
  ],
};
const MARK = `<svg viewBox="0 0 230 44" width="230" height="44"><g fill="none" stroke="#17161a" stroke-width="8"><path d="M4 2l14 20 14-20M18 22v20M50 4h28M50 22h24M50 40h28M50 0v44M100 4h28M100 22h24M100 40h28M100 0v44M148 4h30l-30 36h31M152 22h22M198 2l14 20 14-20M212 22v20"/></g></svg>`;
const line = (s) => s.replace(/\*([^*]+)\*/g, '<b>$1</b>');
const thumb = (d) => `<div class="th"><div class="p" style="height:${d.l ? 612 : 720}px">${d.pics.map((q) => `<img src="${im(q.p)}" style="left:${q.x}px;top:${q.y}px;width:${q.w}px">`).join("")}</div>
  <div class="t" style="font-size:${d.ts}px;${d.c ? `left:${d.tx}px;transform:translateX(-50%);text-align:center` : d.r ? `right:${1280 - d.tx}px;text-align:right` : `left:${d.tx}px`};top:${d.y ?? Math.round(360 - d.t.length * d.ts * .5 - 20)}px">${d.t.map((s) => `<div>${line(s)}</div>`).join("")}</div>
  ${d.l ? `<div class="l" style="left:${d.lx}px">${d.l}</div>` : ""}${d.m ? `<div class="m" style="${d.m === 2 ? "right:70px" : "left:92px"}">${MARK}</div>` : ""}</div>`;
const html = (list, gap) => `<style>@font-face{font-family:M;font-weight:800;src:url(${font(800, "normal")})}@font-face{font-family:M;font-weight:900;src:url(${font(900, "normal")})}@font-face{font-family:M;font-weight:900;font-style:italic;src:url(${font(900, "italic")})}
  *{margin:0;box-sizing:border-box}body{background:#fff;display:flex;gap:${gap}px;width:${list.length * 1280 + (list.length - 1) * gap}px;height:720px}.th{position:relative;width:1280px;height:720px;overflow:hidden;flex:none;background:#fff}
  .p{position:absolute;left:0;top:0;width:1280px;overflow:hidden}.th img{position:absolute}.t{position:absolute;font:800 100px/1.02 M;letter-spacing:-.035em;color:#1a191d;white-space:nowrap}.t b{font-weight:800;color:#d8293f}.l{position:absolute;bottom:18px;font:italic 900 72px/1 M;letter-spacing:-.01em;color:#17161a;white-space:nowrap}.m{position:absolute;top:64px}</style>${list.map(thumb).join("")}`;
const b = await chromium.launch(), tmp = fs.mkdtempSync("/tmp/wall-");
for (const [n, w] of [["350", W350], ["700", W700]]) for (const [row, gap] of [["top", 94], ["bottom", 164]]) {
  const L = w[row], p = await b.newPage({ viewport: { width: L.length * 1280 + (L.length - 1) * gap, height: 720 } }); await p.setContent(html(L, gap)); await p.evaluate(() => document.fonts.ready.then(() => Promise.all([...document.images].map((i) => i.decode()))));
  await p.screenshot({ path: `${tmp}/${n}_${row}.png` }); await p.close();
}
await b.close();
execFileSync("python3", ["-I", "-c", `import cv2,glob,os,sys
for f in glob.glob(sys.argv[1]+'/*.png'): cv2.imwrite(sys.argv[2]+'/wall_'+os.path.basename(f)[:-4]+'.webp', cv2.imread(f), [cv2.IMWRITE_WEBP_QUALITY, 90])`, tmp, IMG]);
fs.rmSync(tmp, { recursive: true }); console.log("walls drawn");
