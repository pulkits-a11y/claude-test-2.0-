// Draws pictures of the film straight from its canvas (assets/scene.js, the same code HyperFrames runs) into renders/frames/NNN.png. HyperFrames'
// own capture takes a screenshot of the page for every picture, about two seconds each without a graphics card; this takes the canvas itself.
// usage: node scripts/frames.mjs 0-137 137-224 ...      (from picture - up to picture; one range for each core at a time; needs playwright)
import http from "http"; import os from "os"; import fs from "fs"; import path from "path"; import { fileURLToPath } from "url"; import { createRequire } from "module";
const { chromium } = createRequire(import.meta.url)("playwright"), ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), ".."), OUT = path.join(ROOT, "renders/frames"), TYPE = { ".js": "text/javascript", ".json": "application/json", ".webp": "image/webp", ".woff2": "font/woff2" };
fs.mkdirSync(OUT, { recursive: true });
const srv = http.createServer((q, r) => { const u = q.url.split("?")[0]; if (u === "/") { r.setHeader("content-type", "text/html"); return r.end('<canvas id="c" width="1920" height="1080"></canvas><script src="assets/scene.js"></script>'); } const f = path.join(ROOT, path.normalize(u)); if (!fs.existsSync(f)) { r.statusCode = 404; return r.end(); } r.setHeader("content-type", TYPE[path.extname(f)] || "application/octet-stream"); fs.createReadStream(f).pipe(r); });
await new Promise((ok) => srv.listen(0, ok));
async function draw(range) {
  const [a, b] = range.split("-").map(Number), t0 = Date.now(), br = await chromium.launch({ args: ["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] }), p = await br.newPage(); let bad = null; p.on("pageerror", (e) => (bad = e));
  await p.goto(`http://localhost:${srv.address().port}/`); await p.evaluate(() => KanyeFilm.load(document.getElementById("c")));
  for (let k = a; k < b; k++) { const s = await p.evaluate(async (k) => { KanyeFilm.renderAt(KanyeFilm.timeOf(k) + 1e-4); const c = document.getElementById("c"), u = new Uint8Array(await (await new Promise((ok) => c.toBlob(ok, "image/png"))).arrayBuffer()); let s = ""; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(null, u.subarray(i, i + 32768)); return btoa(s); }, k); if (bad) throw bad; fs.writeFileSync(path.join(OUT, String(k).padStart(3, "0") + ".png"), Buffer.from(s, "base64")); }
  await br.close(); console.log(`${range} drawn, ${((Date.now() - t0) / (b - a) / 1000).toFixed(2)} s a picture`);
}
const todo = process.argv.slice(2); await Promise.all([...Array(Math.max(2, os.cpus().length)).keys()].map(async () => { while (todo.length) await draw(todo.shift()); })); srv.close();
