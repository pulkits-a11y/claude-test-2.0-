# palmer-titles (HyperFrames)

The Palmer Luckey "Parasyte: The Grey"-style title sequence as a HyperFrames project. It holds both versions back to back:

| Time | Scene | What it is |
|---|---|---|
| 0–34.17 s | `compositions/palmer.html` | Palmer only, in the reference's teal monochrome |
| 34.17–68.33 s | `compositions/stark.html` | Palmer glitches into Tony Stark, then Iron Man. Palmer stays teal; Stark and Iron Man pieces keep their original colour, and he ends as the Iron Man suit |

Format: 1920x1080, 30 fps, no sound.

## How it is built

Both scenes are generated from the Remotion build in `../remotion-video/src/PalmerTitles`, so the two tools draw the same frames.

- `remotion-video/scripts/palmer/export_timeline.mjs` exports the computed timeline for each version as data:
  - camera keys
  - every mosaic state and its windows
  - cards, handwriting, sketches and the title
- `tools/build_project.py` writes that data into `tools/scene_template.html` (one scene per version) and writes the root `index.html`.
- Each scene's `renderAt(t)` rebuilds the frame for timeline time `t`:
  - camera in face space
  - the mosaic state
  - cards, handwriting, background sketches
  - title pieces
  - glow, vignette, scratches and grain
- **Motion blur:** during whips the scene draws up to 8 copies of itself at sub-frame times across a 216° shutter and averages them. The blur shows in preview and in a single render pass.
- **Images:** `assets/palmer` is a link to `../remotion-video/public/palmer`, which holds the faces in four teal looks plus colour, the close-up regions, hardware and armour, textures and fonts.

## Edit

- **Words** (name cards, credits, handwriting, title) live in `../remotion-video/src/PalmerTitles/copy.ts`.
- **Shot timing** lives in `timeline.ts`.

After an edit, re-export and rebuild:

```bash
cd ../remotion-video && node scripts/palmer/export_timeline.mjs ../palmer-titles/tools/data
```

```bash
cd ../palmer-titles && python3 tools/build_project.py tools/data
```

## Pack

`python3 tools/pack.py palmer-titles-hyperframes.zip` writes a self-contained copy (about 106 MB):
- the scenes, root, scripts and tools;
- only the 299 images and fonts the two scenes load, copied in place of the `assets/palmer` link.

Unzip it anywhere and run `npx hyperframes preview`.

## Commands (from this folder)

```bash
npx hyperframes preview --background
```

```bash
npx hyperframes check
```

```bash
bash scripts/render.sh renders/palmer_titles_combined.mp4
```

`scripts/render.sh` renders with HyperFrames, then adds the reference's softness: a 14% glow and a 1 px blur.

In a Claude Code cloud container, set the browser first:

```bash
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
```

`check` reports `canvas_covered`. That is expected: each scene draws its own full-frame paper layer.
