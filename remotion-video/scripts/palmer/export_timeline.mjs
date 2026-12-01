// Export the computed PalmerTitles timeline (both versions) as compact JSON for the HyperFrames port.
// usage (from remotion-video/): node scripts/palmer/export_timeline.mjs <outDir> [palmer|stark ...]
import { build } from "esbuild";
import fs from "node:fs";
import path from "node:path";
import { createRequire } from "node:module";

const [, , outDir, ...versions] = process.argv;
const vs = versions.length ? versions : ["palmer", "stark"];
const tmp = path.resolve("node_modules/.cache/palmer_timeline.cjs");
fs.mkdirSync(path.dirname(tmp), { recursive: true });
await build({ entryPoints: [path.resolve("src/PalmerTitles/timeline.ts")], bundle: true, platform: "node", format: "cjs", outfile: tmp, loader: { ".json": "json" }, logLevel: "error" });
const require = createRequire(import.meta.url);
const { getTimeline, DURATION } = require(tmp);
const r = (x, d = 2) => Math.round(x * 10 ** d) / 10 ** d;

for (const v of vs) {
  const tl = getTimeline(v);
  const srcs = [];
  const srcIdx = new Map();
  const key = (s) => {
    let k;
    if (s.k === "face") k = `face|${s.id}|${s.t}|${s.reg || ""}`;
    else if (s.k === "hero") k = `hero|${s.id}|${s.t}|${s.x}|${s.y}|${s.w}|${s.h}`;
    else if (s.k === "hw") k = `hw|${s.id}|${s.t}|${r(s.fx, 3)}|${r(s.fy, 3)}|${r(s.fw, 1)}`;
    else if (s.k === "tex") k = `tex|${s.tex}`;
    else if (s.k === "solid") k = `solid|${s.color}`;
    else k = "blank";
    if (!srcIdx.has(k)) {
      srcIdx.set(k, srcs.length);
      srcs.push(k);
    }
    return srcIdx.get(k);
  };
  const frag = (f) => [r(f.x, 1), r(f.y, 1), r(f.w, 1), r(f.h, 1), key(f.src), f.poly || 0, r(f.dx), r(f.dy), r(f.s, 4), r(f.b, 3), r(f.c, 3), r(f.op, 3), f.warp || 0];
  const states = tl.states.map((s) => ({ f: s.f, b: s.L.base ? [s.L.base.id, s.L.base.t, r(s.L.base.b, 3), r(s.L.base.c, 3), s.L.base.op ?? 1] : 0, fr: s.L.frags.map(frag) }));
  const out = {
    version: v, dur: DURATION, cams: tl.cams, states, srcs,
    cards: tl.cards, hands: tl.hands, sketches: tl.sketches, header: tl.header, hot: tl.hot,
    collapse: tl.collapse, titleF: tl.titleF, title: tl.title,
  };
  fs.mkdirSync(outDir, { recursive: true });
  const fn = path.join(outDir, `${v}.json`);
  fs.writeFileSync(fn, JSON.stringify(out));
  console.log(v, "states", states.length, "srcs", srcs.length, "frags", states.reduce((a, s) => a + s.fr.length, 0), (fs.statSync(fn).size / 1e6).toFixed(2) + " MB");
}
