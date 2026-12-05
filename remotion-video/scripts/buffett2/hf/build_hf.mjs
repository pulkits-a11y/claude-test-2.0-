// Build the HyperFrames scene for BuffettV2 (from remotion-video/):  node scripts/buffett2/hf/build_hf.mjs ../buffett-v2
// The component runs unchanged (hosted): esbuild bundles src/BuffettV2 with React, `remotion` and `@remotion/media`
// resolve to remotion-shim.tsx, and the bundle is inlined into <project>/compositions/film.html, whose GSAP timeline
// calls draw(frame) on every seek.
import { build } from "esbuild";
import fs from "node:fs";
import path from "node:path";
const project = path.resolve(process.argv[2] ?? "../buffett-v2");
const shim = path.resolve("scripts/buffett2/hf/remotion-shim.tsx");
const res = await build({
  entryPoints: [path.resolve("scripts/buffett2/hf/entry.tsx")],
  bundle: true,
  format: "iife",
  jsx: "automatic",
  minify: true,
  target: "chrome120",
  alias: { remotion: shim, "@remotion/media": shim },
  define: { "process.env.NODE_ENV": '"production"' },
  write: false,
  logLevel: "warning",
});
// React DOM names its private DOM properties with a random suffix (Math.random, twice); it never changes what is drawn,
// but HyperFrames' determinism lint rejects it, so the suffix is fixed (one React on the page, so it stays unique)
const js = res.outputFiles[0].text.replaceAll("Math.random().toString(36).slice(2)", '"bv2"').replace(/<\/script/gi, "<\\/script");
if (js.includes("Math.random")) throw new Error("unseeded Math.random left in the bundle");
const samples = Number(process.env.SAMPLES ?? 3);
const html = `<template>
  <style>
    @font-face { font-family: "Satoshi BV2"; font-weight: 500; src: url("assets/buffett2/fonts/Satoshi-Medium.woff2") format("woff2"); }
    #root { position: absolute; left: 0; top: 0; width: 1080px; height: 1080px; overflow: hidden; background: rgb(6, 6, 7); }
    #root .stage { position: absolute; left: 0; top: 0; width: 1080px; height: 1080px; overflow: hidden; }
    #root img { max-width: none; }
  </style>
  <!-- film: Warren Buffett, cut frame for frame on the WIIVE reel's opening (BuffettV2).
       Hosted, not translated: this scene runs the Remotion component from remotion-video/src/BuffettV2 unchanged
       (bundled below by remotion-video/scripts/buffett2/hf/build_hf.mjs; do not edit the bundle, edit the source and
       rebuild). Its GSAP timeline is the clock: every seek draws frame = time x 30, as ${samples} renders across a
       180-degree shutter averaged together (motion blur). Footage frames and the font live in assets/buffett2. -->
  <div id="root" data-composition-id="film" data-width="1080" data-height="1080" data-start="0" data-duration="8.533333" data-layout-allow-overflow data-layout-allow-overlap>
    <div id="film-stage" class="stage"></div>
  </div>
  <script>
${js}
  </script>
  <script>
    (() => {
      const COMP = "film";
      const FPS = 30;
      const keep = [];
      window.__hf = window.__hf || {};
      window.__hf.buildReady = window.__hf.buildReady || {};
      window.__hf.buildReady[COMP] = (async () => {
        await document.fonts.load('500 20px "Satoshi BV2"');
        // every footage frame decoded once, so a seek draws the right image synchronously
        await Promise.all(window.BV2.images().map((u) => new Promise((res) => { const im = new Image(); im.onload = im.onerror = () => res(); im.src = u; keep.push(im); })));
        await Promise.all(keep.map((im) => (im.decode ? im.decode().catch(() => {}) : null)));
        const draw = window.BV2.mount(document.getElementById("film-stage"), ${samples});
        const tl = gsap.timeline({ paused: true, onUpdate: () => draw(tl.time() * FPS) });
        tl.to({ p: 0 }, { p: 1, duration: window.BV2.frames / FPS, ease: "none" }, 0);
        draw(0); // the state at local 0, so a seek that leaves the timeline at 0 still shows the right frame
        window.__timelines = window.__timelines || {};
        window.__timelines[COMP] = tl;
      })();
    })();
  </script>
</template>
`;
fs.mkdirSync(path.join(project, "compositions"), { recursive: true });
fs.writeFileSync(path.join(project, "compositions/film.html"), html);
console.log(`wrote ${path.join(project, "compositions/film.html")} (${(html.length / 1024).toFixed(0)} KB, ${samples} samples)`);
