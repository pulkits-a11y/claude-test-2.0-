// Render chosen frames of a composition as JPEG stills (one bundle): node scripts/stills.mjs <outDir> <f1,f2,...> [compositionId]
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import path from "node:path";
const [,, outDir, framesArg, compId = "AshtonDistribution", propsJson = "{}"] = process.argv;
const inputProps = JSON.parse(propsJson);
const frames = framesArg.split(",").map(Number);
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), onProgress: () => {} });
const browserExecutable = "/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell";
const composition = await selectComposition({ serveUrl, id: compId, browserExecutable, inputProps });
for (const f of frames) {
  const t0 = Date.now();
  await renderStill({ composition, serveUrl, inputProps, frame: f, output: path.join(outDir, `f${String(f).padStart(3, "0")}.png`), imageFormat: "png", browserExecutable });
  console.log("frame", f, (Date.now() - t0) + "ms");
}
