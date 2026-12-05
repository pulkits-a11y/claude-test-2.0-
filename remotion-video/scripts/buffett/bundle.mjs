// bundle the Remotion project once into a fixed folder so still/sub-frame renders reuse it
import { bundle } from "@remotion/bundler";
import path from "node:path";
const out = process.argv[2];
const url = await bundle({ entryPoint: path.resolve("src/index.ts"), outDir: out, onProgress: () => {} });
console.log(url);
