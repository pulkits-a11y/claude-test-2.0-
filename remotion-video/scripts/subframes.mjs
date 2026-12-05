// Render exact sub-frames of AshtonDistribution for a motion-blur average:
//   node scripts/subframes.mjs <outDir> <frame:samples[:shutter[:offset]],...> [serveUrl] [shutterFraction=0.6]
// Each frame gets `samples` stills at frame + offset + ((j + 0.5) / samples - 0.5) * shutter (a centred shutter); a
// frame's own shutter, when given, overrides the default. offset (default 0) draws a time between two frames, e.g. 0.5
// for the second frame of a 60 fps render of a 30 fps composition.
// Output: <outDir>/f<frame>_s<j>.png, or f<frame>_h<offset x 100>_s<j>.png with an offset
import { bundle } from "@remotion/bundler";
import { openBrowser, renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";
const [, , outDir, framesArg, serveArg, shutterArg = "0.6"] = process.argv;
const jobs = framesArg.split(",").filter(Boolean).map((x) => x.split(":").map(Number));
const shutter = Number(shutterArg);
const serveUrl = serveArg && fs.existsSync(serveArg) ? serveArg : await bundle({ entryPoint: path.resolve("src/index.ts"), onProgress: () => {} });
const browserExecutable = process.env.REMOTION_BROWSER || undefined;
// one browser per worker, reused for every still (launching Chrome per sample is most of the cost)
// WebGL effects (HtmlInCanvas, @remotion/effects) need a GL backend: REMOTION_GL=swangle renders them in software
const chromiumOptions = process.env.REMOTION_GL ? { gl: process.env.REMOTION_GL } : {};
const browser = await openBrowser("chrome", { browserExecutable, chromiumOptions });
const composition = await selectComposition({ serveUrl, id: process.env.COMP || "AshtonDistribution", browserExecutable, inputProps: {}, puppeteerInstance: browser, chromiumOptions });
fs.mkdirSync(outDir, { recursive: true });
for (const [f, n, sh, off = 0] of jobs) {
  for (let j = 0; j < n; j++) {
    const tag = off ? `_h${Math.round(off * 100)}` : "";
    const out = path.join(outDir, `f${String(f).padStart(3, "0")}${tag}_s${String(j).padStart(2, "0")}.png`);
    if (fs.existsSync(out)) continue;
    const props = { ...composition.props, withAudio: false, ...(process.env.PROPS ? JSON.parse(process.env.PROPS) : {}), subOffset: off + ((j + 0.5) / n - 0.5) * (Number.isFinite(sh) ? sh : shutter) };
    await renderStill({ composition: { ...composition, props }, serveUrl, frame: f, inputProps: props, output: out, imageFormat: "png", browserExecutable, puppeteerInstance: browser, chromiumOptions });
  }
  console.log("frame", f, "done");
}
await browser.close({ silent: true });
