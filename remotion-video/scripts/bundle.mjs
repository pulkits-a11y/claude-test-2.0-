// Bundle the project once and print the bundle directory (reused by subframes.mjs workers).
import { bundle } from "@remotion/bundler";
import path from "node:path";
console.log(await bundle({ entryPoint: path.resolve("src/index.ts"), onProgress: () => {} }));
