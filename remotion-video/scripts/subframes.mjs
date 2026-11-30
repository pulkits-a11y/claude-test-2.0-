// Render 16 sub-frames (centred 180-degree shutter) for each given frame of AshtonDistribution as PNGs:
//   node scripts/subframes.mjs <outDir> <f1,f2,...>
// Output: <outDir>/f<frame>_s<j>.png, j = 0..15, at frame + (j - 7.5) / 32.
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
import fs from "node:fs";
const [, , outDir, framesArg, serveArg] = process.argv;
const frames = framesArg.split(",").filter(Boolean).map(Number);
const serveUrl = serveArg && fs.existsSync(serveArg) ? serveArg : await bundle({ entryPoint: path.resolve("src/index.ts"), onProgress: () => {} });
const browserExecutable = process.env.REMOTION_BROWSER || undefined;
const composition = await selectComposition({ serveUrl, id: "AshtonDistribution", browserExecutable, inputProps: {} });
fs.mkdirSync(outDir, { recursive: true });
for (const f of frames) {
  for (let j = 0; j < 16; j++) {
    const out = path.join(outDir, `f${String(f).padStart(3, "0")}_s${String(j).padStart(2, "0")}.png`);
    if (fs.existsSync(out)) continue;
    const props = { ...composition.props, subOffset: (j - 7.5) / 32 };
    await renderStill({ composition: { ...composition, props }, serveUrl, frame: f, inputProps: props, output: out, imageFormat: "png", browserExecutable });
  }
  console.log("frame", f, "done");
}
