// HyperFrames bridge for BuffettV2: bundled by build_hf.mjs and inlined into buffett-v2/compositions/film.html.
// window.BV2.mount(el, samples) returns draw(frame): it renders the composition at that frame, synchronously. With
// samples > 1 it stacks that many renders across a 180-degree shutter (centred), each at opacity 1/(j+1), which
// averages them: the same motion blur as the Remotion render script, in the browser.
// Built only by esbuild, where `remotion` resolves to remotion-shim.tsx; tsconfig excludes this folder.
import React from "react";
import { createRoot } from "react-dom/client";
import { flushSync } from "react-dom";
import { __setFrame } from "remotion";
import { BuffettV2 } from "../../../src/BuffettV2";
import { SEQ, V2_FRAMES } from "../../../src/BuffettV2/timing";

const mount = (el: HTMLElement, samples = 1, shutter = 0.5) => {
  const layers = Array.from({ length: samples }, (_, j) => {
    const d = document.createElement("div");
    d.style.cssText = `position:absolute;left:0;top:0;width:1080px;height:1080px;overflow:hidden;opacity:${(1 / (j + 1)).toFixed(4)}`;
    el.appendChild(d);
    return createRoot(d);
  });
  return (time: number) => {
    const frame = Math.round(time); // whole frames, as in Remotion (a seek lands on n/30 s give or take a rounding error)
    layers.forEach((root, j) => {
      const off = samples > 1 ? ((j + 0.5) / samples - 0.5) * shutter : 0;
      __setFrame(frame);
      flushSync(() => root.render(<BuffettV2 withAudio={false} subOffset={off} />));
    });
  };
};

// every footage frame the composition can show, to preload before the first draw
const images = () =>
  Object.entries(SEQ).flatMap(([name, n]) => Array.from({ length: n }, (_, i) => `assets/buffett2/seq/${name}/f${String(i).padStart(3, "0")}.jpg`));

(window as unknown as { BV2: unknown }).BV2 = { mount, images, frames: V2_FRAMES };
