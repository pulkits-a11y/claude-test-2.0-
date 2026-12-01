// Render exact sub-frames of AshtonDistribution for a motion-blur average:
//   node scripts/subframes.mjs <outDir> <frame:samples,frame:samples,...> [serveUrl] [shutterFraction=0.6]
// Each frame gets `samples` stills at frame + ((j + 0.5) / samples - 0.5) * shutter (a centred shutter).
// Output: <outDir>/f<frame>_s<j>.png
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
const browser = await openBrowser("chrome", { browserExecutable });
const composition = await selectComposition({ serveUrl, id: process.env.COMP || "AshtonDistribution", browserExecutable, inputProps: {}, puppeteerInstance: browser });
fs.mkdirSync(outDir, { recursive: true });
for (const [f, n] of jobs) {
  for (let j = 0; j < n; j++) {
    const out = path.join(outDir, `f${String(f).padStart(3, "0")}_s${String(j).padStart(2, "0")}.png`);
    if (fs.existsSync(out)) continue;
    const props = { ...composition.props, subOffset: ((j + 0.5) / n - 0.5) * shutter };
    await renderStill({ composition: { ...composition, props }, serveUrl, frame: f, inputProps: props, output: out, imageFormat: "png", browserExecutable, puppeteerInstance: browser });
  }
  console.log("frame", f, "done");
}
await browser.close({ silent: true });
