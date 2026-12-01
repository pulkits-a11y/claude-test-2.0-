# Palmer Luckey title sequence ("Parasyte: The Grey" style)

Two Remotion compositions, 1920x1080, 30 fps, 1025 frames (34.17 s), no sound:

- `PalmerTitles`: the Palmer-only version.
- `PalmerStark`: Palmer turns into Tony Stark, then Iron Man, then back ("the real-life Tony Stark"). Palmer stays in the teal look. Every Tony Stark and Iron Man piece, and the Iron Man suit he turns into, stays in the portrait's original colour (`col` images, `copy.ts` → `color`).

Both recreate the reference title sequence beat for beat (`1 sence referece.mp4` in the user's Drive "Palmer Lucky" folder; 23.976 fps, 34.16 s). Each reference time is placed at the same second at 30 fps.

## How it works

**Face space.** Every face image is aligned to one canonical 1000x1250 "face space":
- eyes at (370, 520) and (630, 520)
- nose tip at (501, 669)
- mouth corners at (394, 821) and (609, 821)

A mosaic is a list of rectangular windows. Each window shows the same face-space region of a different photo or treatment, so the eyes, nose and mouth line up but the pieces don't match. That is the reference's collage. The camera lives in face space too, as centre plus zoom, so a whip from the full face into the eyes is a real push into the same face. The layout swaps mid-whip.

**Files.**

| File | What it holds |
|---|---|
| `engine.ts` | Seeded RNG. Layout generators: `genFull` (name shots), `genEyes`, `genMouth` (close-ups), `genHalf` (half-face close-ups). `mutate` (glitch swaps, blank white "flash" strips) and `mixSet` (morph from one person to the next). |
| `timeline.ts` | The shot list in frames, measured from the reference. Camera keys with eased whips that overshoot in zoom, mosaic states (pops, swaps, morphs, the 2-frame montage), name cards, handwriting, background sketches, the transformation, the collapse to a square and the title. |
| `copy.ts` | Per version: face sets, card and credit text, handwriting, title, the transformation image. |
| `Mosaic.tsx` | Renders a layout. Every window clips an image placed in face space (faces, close-up regions, hardware, the "hero" image, textures). |
| `index.tsx` | The frame, layered as below. |

Layers in `index.tsx`, bottom to top:
1. Paper, drifting with the camera
2. White-hot glow (open and title)
3. World: sketches, handwriting, file header, mosaic, cards
4. Title (letters assembled from pieces)
5. Dark vignette
6. Scratches and dust
7. Grain

**Measured from the reference.**
- **Camera:** drift or zoom per shot, from ECC.
- **Face scale:** about 300 px between the eyes on name shots, from YuNet.
- **Whips:** 3–9 frames, with the layout switching at the blurriest frame.
- **Glitch swaps:** 1–3 pieces every 1–3 frames, speeding up into each morph.
- **Montage:** a new face every 2 frames while zooming out.
- **Transformation:** warp, then break into one big image, collapse to a square, title.

## Assets (`public/palmer/`)

Built in the scratchpad with Python and OpenCV; the scripts are kept under `scripts/palmer/`. Sources are the user's Drive folders:
- Palmer interview videos (60 Minutes, Bloomberg's The Circuit, TED, WSJ, CNBC, BlueChip and others).
- Palmer photos and close-ups.
- Tony Stark / Iron Man posters, stills and close-ups.

Processing steps:
- Faces found with YuNet and identified with SFace.
- Aligned to face space.
- Cut out with MODNet (BiRefNet for the helmets).
- Out-of-frame areas masked.
- Upscaled with Real-ESRGAN where small (and for the eye and mouth close-up regions at 4 px per unit).

Each face comes in four looks, all graded to the reference's teal (R−G ≈ −18 in the mid-tones). The Stark and Iron Man faces also have a fifth, `col`, their original colour (`scripts/palmer/prep_color.py`).
For small sources, `scripts/palmer/col_detail.py` makes the `col` face in seconds instead of a new Real-ESRGAN pass:
- Colour and broad light come from the colour photo.
- Fine detail comes from the face's upscaled teal version, with its tone curve matched back.
- Checked against four full Real-ESRGAN colour faces: mean difference 4–6 levels out of 255.
- `ph`: photo
- `sk`: pencil sketch
- `ink`: engraving
- `ht`: halftone

`hw/` holds:
- Anduril hardware frames
- Iron Man armour pieces
- The two transformation images: `hero_fury`, the Fury jet in its hangar, and `hero_im19`, the Iron Man suit aligned on the eyes

`tex/` holds procedural paper, scratches, crumple, ribbed and dot textures, and grain.

## 5.5 s single-shot versions (`Short.tsx`)

`PalmerStarkShort` and `PalmerShort` are 165 frames (5.5 s) each. Each is one full-screen face and one camera move.
- **Camera:** zoom out from the eyes (2.4x) to the whole face (0.96x). It runs in log space on a 33% / 90% easy-ease curve: the speed ramps up for about 1 s, peaks at about 1.3 s, then settles until 5 s.
- **Pieces:** they start slightly spread apart and settle into place with the camera.
- **Glitch bursts:** three short bursts with calm holds between them.
  - `PalmerStarkShort`: Palmer (teal) → Tony Stark → Iron Man (original colour). It ends half Palmer / half Iron Man, with Tony Stark pieces along the seam.
  - `PalmerShort`: Palmer now → young Palmer → later photos. It ends with young Palmer (left) and Palmer today (right).
- **Iron Man faces:** only `h16`, `h16f` and `r09`. `h19` is a theatrical-poster crop with the credit under the chin.

```bash
COMP=PalmerStarkShort N=165 PLAN='[[0,10,2],[10,90,6],[90,125,3]]' WORKERS=3 POST="split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.14,gblur=sigma=1.0" bash scripts/render_palmer.sh out/palmer_stark_5s.mp4
```

`PLAN` sets the sub-frame samples: 6 per frame through the fast part of the zoom, 3 while it settles, 1 on the hold. A render takes about 8 minutes on 4 cores.

## Render

```bash
COMP=PalmerTitles WORKERS=3 POST="split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.14,gblur=sigma=1.0" bash scripts/render_palmer.sh out/palmer_titles.mp4
```

```bash
COMP=PalmerStark WORKERS=3 POST="..." bash scripts/render_palmer.sh out/palmer_stark.mp4
```

Every frame is the 16-bit average of exact sub-frames across a centred 216° shutter:
- 16 samples on whips
- 8 on the transformation pull-back
- 4 on the montage
- 1 on holds

`POST` adds the reference's softness, a 14% glow and a 1 px blur, so the reference's sharpness score of 23 matches ours at about 28.
