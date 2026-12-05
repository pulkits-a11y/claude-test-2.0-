# Translation notes: BuffettV2 (Remotion) to buffett-v2 (HyperFrames)

| Part | Level | What Studio can change |
|---|---|---|
| The film: all 256 frames (footage sequences, glow type, light clouds, flashes, negatives, archive, big type) | Hosted | Its slot (start, length, track), and anything added over or around it. The pixels inside come from `remotion-video/src/BuffettV2` |
| Voiceover | Media (`<audio id="vo">`) | Move, trim, volume |
| Grain, halation, highlight roll-off | After the render (`finish_hf.py`, run by `scripts/render.sh`) | Not in Studio |

## Why hosted

The component works out its CSS every frame from curves fitted to the reel:
- **Hot-word light clouds:** a box convolved with a Gaussian, drawn as 33-stop gradients with erf-shaped masks.
- **Glow:** five screen-blended blur layers whose radii and opacities follow measured hold and fall times.
- **Streaking word:** an SVG blur whose deviation follows the same curves.

GSAP tweens could only approximate those measured curves. Hosting runs the same code, so both tools draw the same frames (see the diff below).

## How

`remotion-video/scripts/buffett2/hf/build_hf.mjs` bundles the component with esbuild:
- `remotion` and `@remotion/media` resolve to `remotion-shim.tsx`. It covers `useCurrentFrame`, `useVideoConfig`, `AbsoluteFill`, `Img`, `staticFile` (`assets/…`), `delayRender` and `continueRender`. `Audio` renders nothing, because the voiceover is the root's `<audio>`.
- The bundle is inlined into `compositions/film.html`.

The scene sets up in `window.__hf.buildReady`, in this order:
1. Loads the font.
2. Decodes every footage frame.
3. Registers a paused GSAP timeline as long as the film. Its `onUpdate` calls `draw(round(time × 30))`, which renders that frame synchronously with React's `flushSync`.

## What differs from the Remotion render

- **Motion blur:**
  - `render_v2.py` averages exact sub-frames in float: 1 on flat frames, 4 on the busiest, 3 elsewhere.
  - The scene stacks `SAMPLES` renders (3) across the same 180-degree shutter, at opacity 1/(j+1). That averages them in the browser's 8-bit compositing.
- **The finish** (shoulder, halation, grain) is a numpy pass on rendered frames (`post_v2.py`). It appears in `scripts/render.sh`'s output, not in the Studio preview.
- **Voiceover:**
  - The Remotion composition plays `public/buffett/audio/vo_full.mp3` through its own `<Audio>`.
  - Here, `assets/vo.m4a` is the finished voiceover: compressed, limited to -16 LUFS and faded. It is the same file `render_v2.py` muxes (`<work>/vo.wav`).
- **Build-time fix:** React DOM names its private DOM properties with a `Math.random()` suffix. The build pins that suffix to a fixed string, because HyperFrames' determinism lint rejects it. It never changes what is drawn.
- **Font:** Satoshi Medium loads from `assets/buffett2/fonts/Satoshi-Medium.woff2`, which is not committed (ITF Free Font License). Without it, the type falls back and the comparison below fails.

## Frame-by-frame comparison

Each test compares this project with a Remotion render of `BuffettV2`.

**1. The project at 24 moments, without rendering.** Reference: a plain Remotion render (1 sample, PNG frames, bt709). The 24 moments cover every scene and both sides of the cuts.
- SSIM mean 0.9972, p05 0.9926, min 0.9915.
- Worst-cell p05: 0.9837.

**2. A 1-sample HyperFrames render, all 256 frames.** Same reference, with the same voiceover added.
- SSIM mean 0.9965, p05 0.9916, min 0.9896.
- Worst-cell p05: 0.9827.
- Cuts: all 18 on the same frames.
- Duration: equal. Voiceover offset: 0 ms.
- Worst moment: frame 108 ("of all Time" over the hands). It differs only at the glow's edges.

**3. The finals.** `scripts/render.sh` (3 samples plus the finish) against the delivered Remotion final (`render_v2.py`).
- SSIM mean 0.9907, p05 0.9839, min 0.9815.
- Cuts, duration and sound pass.
