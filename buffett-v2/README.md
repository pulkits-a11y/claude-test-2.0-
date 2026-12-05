# buffett-v2 (HyperFrames)

Warren Buffett v2 as a HyperFrames project: 8.53 s, 1080x1080, 30 fps, with the voiceover. It is cut frame for frame on the opening of a WIIVE reel:
- the faint cursive loops card;
- glowing Satoshi type;
- launch-style footage and the circle punch-ins;
- negatives and cream flashes;
- the cross-processed archive;
- the edge-blurred big type ("$150 billion").

It is the `BuffettV2` composition from `../remotion-video`. The Remotion component runs inside HyperFrames unchanged, so both tools draw the same frames. `TRANSLATION_NOTES.md` has the details and the frame-by-frame comparison.

## Files

| File | What it is |
|---|---|
| `index.html` | The root (1080x1080, 8.533333 s): the `film` scene and the `vo` voiceover track |
| `compositions/film.html` | The scene. It is built: edit `../remotion-video/src/BuffettV2`, then rebuild |
| `assets/vo.m4a` | The voiceover: the first 8.53 s of the Buffett VO, at -16 LUFS, faded over the last 10 frames |
| `assets/buffett2` | A link to `../remotion-video/public/buffett2`: the footage sequences and the font |
| `scripts/render.sh` | Renders with motion blur and the reel's finish |

## Edit

The pieces live in `../remotion-video`:
- **Scenes, words and the cut list:** `src/BuffettV2/index.tsx` and `timing.ts`.
- **The glow type and its light:** `src/BuffettV2/Type.tsx`.
- **Footage choice and grades:** `scripts/buffett2/prep_v2.py`. It rewrites `public/buffett2/seq`.

After an edit, rebuild the scene:

```bash
cd ../remotion-video && node scripts/buffett2/hf/build_hf.mjs ../buffett-v2
```

`SAMPLES=1` in front of that command builds a scene without motion blur, which is quicker to scrub in Studio. The default is 3 renders per frame across a 180-degree shutter.

In Studio you can move, trim or re-time the scene and the voiceover, and add tracks around them. The pixels inside the scene come from the Remotion source.

## Font

The type is Satoshi Medium (Indian Type Foundry, ITF Free Font License). It is not committed. Put `Satoshi-Medium.woff2` in `../remotion-video/public/buffett2/fonts/`, or the type falls back to a system sans.

## Commands (from this folder)

In a Claude Code cloud container, set the browser first:

```bash
export HYPERFRAMES_BROWSER_PATH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
```

```bash
npx hyperframes preview --background
```

```bash
npx hyperframes check
```

```bash
bash scripts/render.sh renders/buffett_v2.mp4
```

`scripts/render.sh` works in three steps:
1. Rebuilds the scene with motion blur.
2. Renders it with HyperFrames.
3. Runs `../remotion-video/scripts/buffett2/finish_hf.py`, which adds the same finish as the Remotion render: a highlight roll-off to the reel's cream, halation, and grain on the reel's 24p cadence.

`check` passes with warnings that are expected:
- `first_frame_empty`: the reel opens on black.
- `line_unread`: the reel's words are on screen for a few frames. Each glow layer also repeats its word's text, so the audit reads "Warren Buffett Warren Buffett ...".
