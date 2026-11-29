# Palantir Reel Edit Plan

Nov 29, 2026 · @Raw Canvas

A 37.2 s vertical reel (1080 × 1920, 30 fps, 1115 frames) built in Tesseract from AI stills, a few real pages and clips, and a processed voiceover. This doc is the complete brief.

## 1. At a glance

The reel runs 37.2 s after voiceover processing (1115 frames), vertical 1080 × 1920 at 30 fps, built in Tesseract as one editable .tsrct project. The locked script is 130 words over 9 lines, so 9 scenes and 29 shots plus a 5-frame hard stop to black. Shots average 38 frames (38 frames after the first 10 s); the shortest is 20 frames and the longest 72. The main reference is the Lapsus$ / GTA VI reel (Video-24290.mp4), and its look replaces the RawCanvas house look for this video. Allowed elements are Special B-roll (the AI stills), B-roll (real pages and clips), one Half Cover (the ID-card callout) and one Text Centerpiece (the heavy caps card). Music and sound effects are not part of this build. This doc is the complete brief.

## 2. Brief for Claude

- **What it is:** a fast, slightly opinionated story about Palantir and its CEO Alex Karp: a company Bloomberg said "knows everything about you", backed early by the CIA's venture fund, working for the IRS, ICE, the US Army and the NHS, and named after the seeing stones the dark lord used to spy on people. Copy the reference's craft: photoreal AI scenes that never sit still, designed titles in the first 12 s, word-by-word monospace captions after that, red used only for danger (tracked red type, tracking boxes, an ID card, red flashes), halftone and grain over everything, and real pages or clips dropped in for a second or so.
- **Tool:** Tesseract, one .tsrct project. Main composition 1080 × 1920, 30 fps, 1115 frames. Use the Edit Video skill for stills, clips, framing and the voiceover, and the Motion Graphics skill for type, callouts and transitions. Work with layers, precomps, keyframes, masks, adjustment layers and blend modes so every shot stays editable.
- **The house look is off for this video.** The user chose the reference's look instead of the RawCanvas house look, and the reference's fonts instead of the house fonts. Do not apply build18.mjs, grunge.jpg, the CRT scan lines, prism streaks, grade\_lite.json or the cream flash cuts. Section 6 is the look.
- **Order of authority:** this doc, then judgement. A scene's own section beats the global sections.
- **Timing:** frame numbers are estimates from word-level transcription. Re-time every cut and every word to the processed voiceover's actual word timings, keeping each shot's share of its line. Cuts land 3 frames before the word they show; a word on screen appears on the frame it is spoken.
- **Stills:** AI images are files A01–A27 (A21 is the regenerated version). Real items are B01, B08, B11 and B12. If a real item is missing or lacks the moment, use the fallback named in its scene and list the swap.
- **Audio:** the processed voiceover only. No music, no sound effects.
- **When something can't be done:** build the closest version that keeps every Don't, and list it. Never drop a shot or a word silently.
- **Deliver:** the .tsrct project, the MP4 (H.264, 1080 × 1920, 30 fps), a contact sheet with one frame per shot, and a list of anything you changed or couldn't do.

## 3. Voiceover processing

The voiceover is already processed: use `VO_processed_110.wav` as delivered and do not process it again. Its timing table is `VO_timing_110.md` (word timings in `VO_timing_110.json`).

1. **Gaps cut:** 18 pauses removed (4.60 s), about 30 ms kept either side of every word, 5 ms fades at each cut. No cut goes into a word (the stop inside "deport" is untouched).
2. **Speed:** 110%, pitch and formants preserved. This is below the house range of 115–120% by the user's choice, because 115% sounded sped up for this read.
3. **Level:** peaks at −1.4 dBFS.

Raw recording 45.48 s → gaps cut 40.88 s → processed **37.16 s (1115 frames)**.

## 4. Format and frame

- **Canvas:** 1080 × 1920, 30 fps, frames 0–1115 (37.17 s). Coordinates are px on this canvas: x from the left edge, y from the top. "Centred" means the layer's anchor sits at x 540; a centred text line is at most 800 px wide so it stays inside the safe zone.
- **AI stills (A01–A27):** scale to cover the full frame, then add the motion in section 6. Each source should be at least 1440 × 2560 so the push-in stays sharp. A source smaller than 1080 × 1920 (A21 arrived at 940 × 1672) gets a 2× AI upscale before use; note which ones you upscaled.
- **Real pages (B01, B08, B11):** desktop screenshots. Crop to the headline block, scale so the headline line is about 900 px wide, tilt 2°, and let the page fill the frame edge to edge with a soft 40 px edge blur. On B08 the page goes inside A11's phone screen instead (see Scene 4).
- **Real clip (B12):** 1280 × 720, 16:9. It plays only inside A18's laptop screen (corner-pinned), never full-frame.
- **Safe zone:** readable text stays inside x 72–940, y 240–1480, clear of Instagram's header, caption area and buttons. Captions are at least 46 px; labels at least 30 px.
- **Logo:** `logo.png` (white on transparent) at x 72, y 236, 80 px tall, 100% opacity, on every frame including the black end frames, above every other layer. It never animates. Keep-out box: x 60–180, y 224–330; no text or callout enters it.

## 5. Files you'll get

| File | What it is | Used for |
| --- | --- | --- |
| `Inter` (variable, Google Fonts) | Clean grotesk | Two-tier titles, floating labels, stacked words, the number |
| `Archivo Black` (Google Fonts) | Heavy grotesk | Red heavy type, the heavy caps card |
| `Space Mono` Regular (Google Fonts) | Monospace | Captions, ID-card rows |
| `logo.png` | RawCanvas mark, white on transparent | Top-left on every frame |
| `VO_processed_110.wav` | Processed voiceover, 37.16 s | The only audio |
| `VO_timing_110.json` / `.md` | Word and line timings | Re-timing every cut and word |
| `Video-24290.mp4` | The reference reel | Matching the look, type and transitions |
| `reference-stills/01–12` | Key frames from the reference | Side-by-side checks |
| `A01`–`A27` (.png) | The user's AI stills, full size | Every Special B-roll shot |
| `B01.png` | Bloomberg headline screenshot (the user captures it) | Scene 1 |
| `B08.png` | 404 Media headline, byline and summary (captured by Claude; in B-files/) | Scene 4, on the phone screen |
| `B11.png` | Reuters (via Euronews) page: headline, Reuters' photo of Karp, byline and the quote paragraph, with an empty ad box cut out (captured by Claude; in B-files/) | Scene 6 |
| `B12.mp4` | Pentagon CTO demonstrating Maven (the user's download, 1280 × 720, 111.7 s); only 0:24.4–0:25.4 is used | Scene 6, on the laptop screen |
| `R-files/L01-ref1.jpg` … `L09-ref4.jpg` | The user's dashboard reference images (small copies of the A-files) | Checking the user's intent; the A-files are the sources |

The house look files (build18.mjs, grunge.jpg, halftone.png, grain.png, grade\_lite.json, paper.jpg) are not needed. You may use grain.png or halftone.png only as raw textures, set to the values in section 6.

### Cutouts you'll make

Make each in Tesseract (subject mask or background removal), check the edge at 200% on hair, hands and fabric, and list any with rough edges instead of using them. Behind every cutout, keep the full still as the background plate so the parallax never shows a hole.

| ID | Cutout | Made from | Scenes |
| --- | --- | --- | --- |
| C01 | The person on the bed | A02 | 1 |
| C02 | Karp on stage, head and torso | A04 | 2 (also the ID-card photo source) |
| C03 | Karp walking | A05 | 2 |
| C04 | The three soldiers | A13 | 5 |
| C05 | Karp in the interview chair | A16 | 6 |
| C06 | The stone on its pedestal | A19 | 7 |
| C07 | The hooded figure, hands and stone | A21 | 7 |
| C08 | The person looking up | A24 | 9 |

If a cutout comes out rough, ask the user to regenerate that subject with this prompt in an image editor, using the A-file as input: `Keep the subject exactly as it is, same pose, light and framing, and replace everything else with a flat, even, mid-grey background. No shadows on the background, no text, no logos.`

### AI-generated images

The user generated these; the full prompts are in section 14. Rule: never AI-generate a news page, a document meant to be read, a real logo, or a real event involving real people. Karp appears in AI images only in kinds of scenes that really happened (a conference stage, Davos in January 2026, a TV interview), and nothing invented about him.

| ID | Image | Scenes |
| --- | --- | --- |
| A01 | Aerial of a tower block of lit windows | 1 |
| A02 | The "you" on the bed with a phone, seen from a high corner | 1 |
| A03 | Extreme close-up of an eye lit by a phone | 1 |
| A04 | Karp on a dark conference stage | 2 |
| A05 | Karp walking through snow in Davos | 2 |
| A06 | Aerial of a government HQ in the forest | 2 |
| A07 | Endless archive of paper files | 3 |
| A08 | Wall TV in a dark office, blank blue screen | 3 |
| A09 | Tax form under a desk lamp | 3 |
| A10 | Aerial of a quiet street of small houses | 4 |
| A11 | Phone in a hand inside a dark car, blank blue screen | 4 |
| A12 | Empty clinic waiting room at night | 4 |
| A13 | Soldiers at a wall of blank blue screens | 5 |
| A14 | Hospital corridor at night | 5 |
| A15 | Hospital building at night | 5 |
| A16 | Karp in a TV interview chair | 6 |
| A17 | Drone view of an empty snowy field | 6 |
| A18 | Laptop in a dark bunker, blank blue screen | 6 |
| A19 | The black stone on its pedestal | 7 |
| A20 | Extreme close-up of the stone, eye-like fire | 7 |
| A21 | Hooded figure, hands over the stone (regenerated) | 7 |
| A22 | Dark grunge plate | 8 |
| A23 | The stone in a glass HQ lobby | 8 |
| A24 | The "you" looks up from the phone | 9 |
| A25 | Phone face-down, glowing at the edges | 9 |
| A26 | The whole city at night from very high | 9 |
| A27 | The stone reflected in a phone screen | 9 |

## 6. The look

The finish is the reference reel's, not the house look: cinematic photoreal stills that keep moving, a per-scene grade, lifted blacks, soft bloom, and a fine halftone dot screen plus per-frame grain over everything, text included. Match it by eye against `reference-stills/01–12` at 100%.

**Layer order, bottom to top:** still or clip (with its motion) → its cutout layer(s) → shot grade (adjustment layer) → dim layer → callouts (boxes, ID card, map dots, red circle) → text → film-wide finish → logo.

**Film-wide finish** (full-frame layers above every scene and all text, lasting frames 0–1115, in this order):

1. **Lift:** Levels adjustment, output black 12 (the darkest pixels sit at 10–20 on 0–255, never 0).
2. **Vignette:** radial gradient, transparent at the centre to 30% black at the corners (corners end up about 74% as bright as the centre), normal blend.
3. **Bottom darkening:** linear gradient from 0% black at y 1150 to 35% black at y 1920, normal blend.
4. **Halftone screen:** a square grid of round dots, 7 px pitch, axis-aligned (0°), dark dots, multiply, opacity 0.22. It should be just visible on walls, skin and screens and disappear in deep shadow, as in reference still 03.
5. **Grain:** monochrome grain, a new pattern every frame from a fixed seed so every render is identical, overlay, strength set so a flat mid-grey frame changes by about 5 levels (0–255) from frame to frame.

**Every shot:**

- **Grade** (adjustment layer per shot): cold blue-teal for night, aerial and tech shots (shadows toward #0E1A24, highlights neutral-cool); warm tungsten for lamp-lit rooms (A02, A09, A24, A25: highlights toward #FFC58A, shadows staying teal); near-black with saturated red-orange for the stone shots (A19–A23, A27). No other red anywhere in a grade: red is reserved for danger.
- **Bloom:** glow on highlights above 80% luminance, radius 40 px, intensity 0.3, so lamps, screens and the stone's fire bleed softly.
- **Dim layer:** black solid, opacity 0.10–0.35 depending on how bright the shot is, so the text reads (0.35 behind captions on bright pages).
- **Motion:** nothing sits still. The still scales 100% → 108% across its shot with a slow push toward the subject, eased with easeInOutCirc whose keyframes sit 15 frames outside the shot on each side, so the move never stops on screen. With a cutout: the plate goes 100% → 106% and the cutout 100% → 112% plus a 30 px drift, same easing, for a 2.5D parallax.

**Red flashes:** exactly 3, each on a cut onto an image, never onto a text card, a black frame or a restraint scene. Frame 26 (the red zoom-through into A02, Scene 1), frame 243 (into A06, Scene 2) and frame 784 (into A19, Scene 7). Each is 6 frames of the incoming shot tinted #DD112A at 85% (color blend) with 40 px zoom or directional blur, fading out with easeOutExpo.

**Easing rule:** every animation uses easeOutExpo, easeInOutExpo or easeInOutCirc. Nothing linear (grain changing per frame is the only exception).

**Restraint (Scene 4, frames 425–577: deportations; Scene 6, frames 664–784: war):** these scenes touch real tragedies. Their shots stay plain: slow push only, hard cuts in and out, no red flashes, no halos, no red boxes, no B&W tricks, no glows beyond the global bloom. Callouts there are thin white lines only. The film-wide finish still applies, because it is the film's texture, not a treatment of these shots.

## 7. Pace rules

The reference averages 62 frames a shot in its first 10 s and 54 after, but its voiceover runs at 2.3 words/s against ours at 3.5, so this reel cuts proportionally faster.

- **Shot length:** 20–72 frames. Average 40 frames in the first 10 s, 38 after.
- **Longest hold:** 72 frames (Scene 4, shot 2), and only because its screen changes at frame 491. No shot may run past 75 frames.
- **Nothing static for 30 frames or more:** within any 30 frames, something new lands: a cut, a word, a callout, or a screen change.
- **Mix:** 27 of the 29 shots are AI stills (two of them carry real items on their screens, B08 and B12, and one, A22, is the plate behind the text card); 2 are full-frame real pages (B01, B11); plus 5 black frames at the end.
- **Never the same look twice in a row,** and no scene reuses the previous scene's text treatment.
- **No gaps:** frame ranges run 0–1115 with no gaps or overlaps; every frame has a picture under the logo.

## 8. Special B-roll looks

Only the looks this plan uses. Each is applied to a still, a page or a clip, and none uses zoom snaps or stepped motion. Push-ins and push-throughs are allowed here because the reference relies on them.

| Look | How to make it | Scenes (shot) |
| --- | --- | --- |
| Cutout parallax | Cutout over its own still; plate 100% → 106%, cutout 100% → 112% + 30 px drift, easeInOutCirc | 1 (2), 2 (2), 5 (1: the soldiers hold still while the plate and screens push), 6 (1, gentle), 7 (2), 9 (1) |
| Tracked red type | Archivo Black #DD112A with glow, corner-pinned onto a surface in the still so it moves with the push | 1 (1) |
| Red tracking box | Dashed red rectangle (#DD112A, 4 px stroke, 18 px dashes, 10 px gaps) locked onto the subject; it draws on over 8 frames, easeOutExpo, then holds and moves with the push | 1 (2), 3 (3) |
| ID-card callout (Half Cover) | Red corner brackets around the face, a 3 px red line to a card that slides in from the right; card = B&W halftone crop of the subject in a 3 px #DD112A frame on 60% black, with Space Mono rows typing on | 2 (1) |
| Real article page + red circle | Real screenshot, 2° tilt, slow push, soft edges; a hand-drawn #DD112A ellipse (6 px, slightly uneven) strokes on around the key words over 14 frames | 1 (3) |
| Real article page, plain | As above with no circle, no glow: slow push only | 6 (2) |
| Screen insert | Corner-pin footage or built interface onto the blank blue screen in the still, with a 15% screen glare layer and a slight screen glow | 4 (2), 5 (1), 6 (4) |
| Screen-wall build | On the TV in A08: a grid of 6 × 4 unbranded document thumbnails (grey lines and boxes, no readable words) popping in 2 every 2 frames until the grid is full | 3 (1) |
| B&W regaining colour | The shot opens fully desaturated and its colour returns over 40 frames, easeInOutCirc (after the red flash) | 2 (3), 7 (1) |
| Red halo behind the subject | Soft #DD112A radial glow, 520 px wide, 45% opacity, behind the cutout (stone) | 7 (1) |
| Stacked-words card on a still | Words stacked one per line over a darkened still (dim 0.45); each new word pops up from below and the stack re-centres and shrinks | 1 (4), 9 (4) |
| Heavy caps card (Text Centerpiece) | Archivo Black caps on the A22 grunge plate, lines justified to one width, each line blurs in | 8 (2) |

## 9. Typography

The fonts are the reference's own, by the user's choice; they replace the house two-font rule for this video. Every word gets a soft shadow (0 px x, 2 px y, 8 px blur, black 50%). No outlines or gradients; the only box is the caption box, which the reference uses.

| Style | Font and setting | Size (px) | Colour | Where it sits |
| --- | --- | --- | --- | --- |
| Captions | Space Mono Regular, lowercase as spoken, punctuation kept | 54 | #F2F2F2 in a black box at 55%, padding 14 × 6 | Centred, box centre y 1363 |
| Two-tier title | Inter Light (300), small line over big line, 8 px gap | 54 / 105 | #FFFFFF | Centred, baselines y 470 and y 590 |
| Floating label | Inter Regular (400), moves with the still | 64 | #FFFFFF | As set per scene |
| Red heavy type | Archivo Black, glow #DD112A 18 px at 70% | 96 | #DD112A | Tracked onto a surface, or centred under the subject |
| Letter-pop number | Inter Bold (700) | 110 | #FFFFFF | Centred, y 900 |
| Stacked words | Inter Medium (500); newest word 120 px, each older word about 15% smaller | 120 → 60 | #FFFFFF | Centred, the stack centred on y 960 |
| Heavy caps card | Archivo Black caps, A22's texture multiplied in at 30%, lines justified to 760 px | about 250 / 120 (both lines 760 px wide) | #E9E9E9 | Centred on y 900 |
| ID-card rows | Space Mono Regular; the highlighted label in a #DD112A box | 30 | #EEEEEE | Inside the card |

**Entrances:** Hard on (0 frames, captions) · Blur in (6 frames, 24 px → 0) · Pop in (5 frames, 112% → 100%, no overshoot) · Stack pop (6 frames, rises 40 px, easeOutExpo, the stack above re-centres in the same 6 frames) · Type on (ID rows, 1 character a frame) · Line blur in (heavy caps card, 6 frames per line).

**While held:** titles and red type move with their still (they are attached to it); captions and cards hold still.

**Exits:** Cut out with the shot (default) · Clear (a caption vanishes on the frame the next word starts).

**Rules:**

- A word appears on the frame it is spoken.
- Frames 0–372 (Scenes 1–2 and the first two shots of Scene 3) have no captions, as in the reference's first 12 s: designed titles carry the key words, and the words left off screen are listed per scene as deliberately dropped.
- Captions run from frame 372 to the end, except where a big style shows those exact words (Scene 7 shot 4, Scene 8 shot 2, Scene 9 shot 4); a word shown big is never also a caption.
- No scene reuses the previous scene's big-type treatment.
- Never put text over eyes, over Karp's face, or over the detail a shot is about.
- All text stays inside the safe zone and out of the logo's keep-out box.

## 10. Transitions

A hard cut is the default. Every other transition is listed with the exact frames it uses; it always belongs to the incoming shot.

| Name | What happens | Where |
| --- | --- | --- |
| Hard cut | Straight cut, 3 frames before the word | Default everywhere not listed below |
| Red zoom-through | Scale A01 from 110% to 400% into its one warm window over 8 frames (easeInOutExpo) with 40 px zoom blur and the red flash, landing on A02 at 110% easing to 100% | Scene 1, frames 26–34 (A01 → A02) |
| Push up | The incoming shot slides up from the bottom and pushes the old one off the top, 8 frames, easeInOutExpo, 30 px vertical motion blur | Scene 1, frames 52–60 (A02 → B01); Scene 3, frames 372–380 (A07 → A09); Scene 9, frames 989–997 (A22 → A24) |
| Silhouette matte wipe | Karp's silhouette from C02, filled flat white, rises from the bottom over the old shot and grows to fill the frame (frames 149–160), then the white dissolves into A04 (frames 160–166), easeInOutExpo | Scene 2, frames 149–166 (A03 → A04) |
| Whip slide | The incoming shot slides in from the right, 8 frames, easeInOutExpo, 60 px horizontal motion blur | Scene 2, frames 207–215 (A04 → A05); Scene 5, frames 619–627 (A13 → A15) |
| Red flash into B&W | 6 red-tinted, blurred frames of the incoming shot, which then runs in B&W and regains colour over 40 frames | Scene 2, frames 243–249 (A05 → A06); Scene 7, frames 784–790 (A18 → A19) |
| Curved push-down | The incoming shot drops from the top with a bulged, lens-curved leading edge (bulge 12%), 10 frames, easeInOutExpo; the subject lands in the same place as the old one | Scene 3, frames 285–295 (A06 → A08); Scene 7, frames 828–838 (A19 → A21) |
| Pull-back reveal | A20 (the eye in the stone) shrinks into the stone on the pedestal in A23 over 6 frames, easeOutExpo, matched in position so the eye becomes that stone | Scene 8, frames 923–929 (A20 → A23) |
| Cut to black | Hard cut to full black for the last 5 frames; the logo stays | Scene 9, frames 1110–1115 |

Scenes 4 and 6 (restraint) use hard cuts only, in and out. The red flash into Scene 7 at frame 784 sits on the first frame after Scene 6 ends, so no restraint shot is touched.

## 11. Scene by scene

One block per voiceover line. Frame ranges are contiguous from 0 to 1115; re-time them to the word timings, keeping each shot's share of its line.

### Scene 1 · frames 0–149 (0.00–4.96 s)

**Voiceover:** "There's a company Bloomberg described in five words. Palantir knows everything about you."

**From my plan:**

> Use All three AI images for this line. For this line. I'll attach the two images that you need to use in the reference images files.
>
> And of course, just like the reference, try to add movements to the elements in the image itself. Either create the cutouts yourself or ask me for the cutouts (if you're gonna do that, give me the prompt to generate the cut out version of an image).
>
> Use the Bloomberg screenshot as well. That's good.
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L01-ref1.jpg (A03), L01-ref2.jpg (A02), L01-ref3.jpg (A01). Elements: Special B-roll, B-roll.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 0–26 | A01 | Tracked red type | Straight-down aerial of the tower block, the one warm window near frame centre. Push from 100% to 110% toward that window; it is already moving on frame 0. |
| 2 | 26–52 | A02 + C01 | Red tracking box, cutout parallax | Lands from the zoom-through at frame 34. High-corner view of the person on the bed; push toward them. The dashed red box draws on around the person at frames 38–46 and rides the push. |
| 3 | 52–86 | B01 | Real article page + red circle | Bloomberg headline page, tilted 2°, push 100% → 106%. The red ellipse strokes on around "Knows Everything About You" at frames 62–76. |
| 4 | 86–149 | A03 | Stacked-words card on the still | Extreme close-up of the eye, dim 0.45, slow push 100% → 110% toward the iris. |

**Text**

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| There's | Archivo Black 96, #DD112A, glow | Corner-pinned on the facade, line centred near x 540, y 700, moving with the push | Pop in, f0 | Cut out with shot 1, f26 |
| a | as above | same line | Pop in, f7 | f26 |
| company | as above | same line | Pop in, f9 | f26 |
| Bloomberg described | — | Deliberately dropped: the Bloomberg page shows its own masthead and headline next | — | — |
| in five words. | — | Deliberately dropped: the page's headline is the five words, circled at f62–76 | — | — |
| Palantir | Inter Medium, stacked (newest 110, then about 15% smaller each step) | Stack centred on x 540, y 1180, clear of the eye | Stack pop, f89 | Cut out, f149 |
| knows | as above | joins the stack | Stack pop, f101 | f149 |
| everything | as above | joins the stack | Stack pop, f110 | f149 |
| about | as above | joins the stack | Stack pop, f128 | f149 |
| you. | as above | joins the stack | Stack pop, f139 | f149 |

**Into Scene 2:** silhouette matte wipe, frames 149–166.

**Do:** open on frame 0 already moving, with red type landing on the building. The hook has no black frame and no fade-in.

**Don't:** let the stacked words touch the eye or the logo's keep-out box, and don't caption anything in this scene.

### Scene 2 · frames 149–285 (4.96–9.50 s)

**Voiceover:** "It's run by Alex Karp, and one of its first investors was the CIA's venture fund."

**From my plan:**

> I've attached all the images AI generated images needed. Use real footage and pages if you want but I am not super sure right, we need to maintain the story visual kind of style throughout so only keep them if it's really necessary or good.
>
> I've attached all three, A04, A05, A06
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L02-ref1.jpg (A06), L02-ref2.jpg (A04), L02-ref3.jpg (A05). Elements: Special B-roll, Half Cover (the ID card).

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 149–207 | A04 + C02 | ID-card callout | Arrives through the silhouette wipe (white Karp shape fills the frame by f160, resolves into A04 by f166). Karp on the dark stage; push 100% → 108% toward his face. Red corner brackets draw around his face at f166–174; a 3 px red line draws from the brackets' top-right corner to the card at f170–176; the card slides in from the right at f170–178. |
| 2 | 207–243 | A05 + C03 | Cutout parallax | Whip slide in from the right. Karp walking through Davos snow; the cutout drifts 30 px in his walking direction over the plate. |
| 3 | 243–285 | A06 | B&W regaining colour | Red flash at f243–249, then the aerial of the HQ in the forest runs in B&W and regains colour from f249 to f285. Push 100% → 108% toward the building. |

**ID card (shot 1):** fits inside x 590–930, y 290–640, clear of Karp's face, hair and raised hand (adjust to the actual image). 3 px #DD112A frame on 60% black. Photo: a B&W, halftoned crop of Karp's face from A04 (the user chose the AI crop over a real photo). Rows in Space Mono 30 px #EEEEEE: "Name: Alex Karp", "Company: Palantir" (label in a #DD112A box), "Role: CEO".

**Text**

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| It's run by | — | Deliberately dropped: the ID card names him | — | — |
| Alex Karp | Space Mono 30, card row "Name: Alex Karp" | ID card, row 1 | Type on, f178–191 | Cut out, f207 |
| (card) Company: Palantir | Space Mono 30, label on #DD112A | ID card, row 2 | Type on, f192–200 | f207 |
| (card) Role: CEO | Space Mono 30 | ID card, row 3 | Type on, f200–205 | f207 |
| and | — | Deliberately dropped (spoken at the end of shot 1) | — | — |
| one of its | Inter Light 54, two-tier small line | Centred, baseline y 470 | Blur in, f207 | Cut out, f243 |
| first | Inter Light 105, two-tier big line | Centred, baseline y 590 | Blur in, f209 | f243 |
| investors | as above, same line | same line | Blur in, f219 | f243 |
| was | — | Deliberately dropped | — | — |
| the CIA's | Inter Regular 64, floating label line 1 | Centred, y 1060, below the building, moving with the push | Blur in, f246 | Cut out, f285 |
| venture | Inter Regular 64, floating label line 2 | Centred, y 1140 | Blur in, f266 | f285 |
| fund. | as above, same line | same line | Blur in, f272 | f285 |

**Into Scene 3:** curved push-down, frames 285–295.

**Do:** keep Karp's face completely clean: brackets around it, the card beside it.

**Don't:** put the card over his face, mic or hands, and don't caption anything in this scene.

### Scene 3 · frames 285–425 (9.50–14.18 s)

**Voiceover:** "The IRS has paid it over a hundred and thirty million dollars to analyze tax returns."

**From my plan:**

> I've attached all three, A07, A08, A09
>
> I've attached all the images AI generated images needed. Use real footage and pages if you want but I am not super sure right, we need to maintain the story visual kind of style throughout so only keep them if it's really necessary or good.
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L03-ref1.jpg (A07), L03-ref2.jpg (A08), L03-ref3.jpg (A09). Elements: Special B-roll.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 285–317 | A08 | Screen-wall build | Drops in through the curved push-down (f285–295). Wall TV in the dark office; push 100% → 108% toward the screen. On the screen (corner-pinned): "IRS" with the grid of 6 × 4 unbranded document thumbnails filling in behind it, 2 every 2 frames from f291 until full at f315. |
| 2 | 317–372 | A07 | Plain, with the letter-pop number | Hard cut. The archive aisle; push 100% → 110% down the aisle toward the light. |
| 3 | 372–425 | A09 | Red tracking box | Push up in (f372–380). Top-down desk, the form under the lamp; push toward the form. The dashed red box draws around the form at f394–402. |

**Text**

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| The | — | Deliberately dropped | — | — |
| IRS | Inter Bold 140, #FFFFFF | On the TV screen, centred, corner-pinned | Pop in, f289 | Cut out, f317 |
| has paid it | — | Deliberately dropped: the number carries it | — | — |
| over | Inter Light 54 | Centred, y 790 | Blur in, f320 | Cut out, f372 |
| a hundred and thirty million dollars | Inter Bold 110, shown as "$130 MILLION" | Centred, y 900 | Letter pop: "$1" at f328–330 ("hundred"), "30" at f341–343 ("thirty"), "MILLION" one letter every 2 frames from f349 to f361 | f372 |
| to | Space Mono 54 caption | Centred, y 560 in this shot only, so the captions stay off the form | Hard on, f379 | Clear, f387 |
| analyze | caption | same | Hard on, f387 | Clear, f397 |
| tax | caption | same | Hard on, f397 | Clear, f408 |
| returns. | caption | same | Hard on, f408 | Cut out, f425 |

**Into Scene 4:** hard cut at f425 (Scene 4 is a restraint scene).

**Do:** land each part of the number exactly on "hundred", "thirty" and "million".

**Don't:** show any readable tax data, names or real logos on the TV or the form; both stay illegible.

### Scene 4 · frames 425–577 (14.18–19.24 s) · restraint

**Voiceover:** "The ICE uses a Palantir app that finds people to deport, partly through Medicaid data."

**From my plan:**

> I've attached all three, A10, A11, A12
>
> I've attached all the images AI generated images needed. Use real footage and pages if you want but I am not super sure right, we need to maintain the story visual kind of style throughout so only keep them if it's really necessary or good.
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L04-ref1.jpg (A10), L04-ref2.jpg (A11), L04-ref3.jpg (A12). Chosen real item: #8 (B08), used on the phone screen so it stays inside the story's look. Elements: Special B-roll, B-roll (on a screen).

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 425–458 | A10 | Plain | Hard cut. Straight-down aerial of the quiet street, no people; slow push 100% → 106%. |
| 2 | 458–530 | A11 + B08 | Screen insert | Hard cut. Hand holding the phone in the dark car; slow push toward the phone. On the phone screen (corner-pinned, 15% glare): B08, the 404 Media headline page, scrolled slowly upward, from f458; at f491 the screen cuts to a plain unbranded map (dark streets, thin grey lines) and 4 small white dots appear at f500, f503, f506 and f509. |
| 3 | 530–577 | A12 | Plain | Hard cut. Empty clinic waiting room; slow push toward the clipboard on the chair. |

**Text** (captions: Space Mono 54, #F2F2F2 on the 55% black box, centred, box centre y 1363; each word Hard on, cleared when the next word starts)

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| The | caption | Centred, y 1363 | f427 | f429 |
| ICE | caption | same | f429 | f439 |
| uses | caption | same | f439 | f458 |
| a | caption | same | f458 | f464 |
| Palantir | caption | same | f464 | f479 |
| app | caption | same | f479 | f486 |
| that | caption | same | f486 | f491 |
| finds | caption | same | f491 | f500 |
| people | caption | same | f500 | f509 |
| to | caption | same | f509 | f515 |
| deport, | caption | same | f515 | f533 |
| partly | caption | same | f533 | f542 |
| through | caption | same | f542 | f550 |
| Medicaid | caption | same | f550 | f561 |
| data. | caption | same | f561 | f577 |

**Into Scene 5:** hard cut at f577.

**Do:** keep it quiet and factual: still images of places with no people, slow pushes, white map dots.

**Don't:** use red, flashes, halos, B&W, glows or any person's face here, and don't place the map dots on a real address or a recognisable real place.

### Scene 5 · frames 577–664 (19.24–22.14 s)

**Voiceover:** "It also works for the US Army and Britain's NHS."

**From my plan:**

> I've attached all three, A13, A14, A15
>
> I've attached all the images AI generated images needed. Use real footage and pages if you want but I am not super sure right, we need to maintain the story visual kind of style throughout so only keep them if it's really necessary or good.
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L05-ref1.jpg (A13), L05-ref2.jpg (A14), L05-ref3.jpg (A15). The ticked real item #10 (army.mil page) is left out: A13's soldiers carry the line and the user asked to keep real items only where they help. Elements: Special B-roll.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 577–619 | A13 + C04 | Screen insert | Hard cut. Soldiers seen from behind at the wall of screens; push toward the screens. Every screen shows a built, unbranded map interface (dark terrain, thin cyan lines, a few slow-moving dots), each screen 2–4 frames out of sync with the next. The soldiers' cutout holds still while the screens and plate push. |
| 2 | 619–639 | A15 | Plain | Whip slide in from the right (f619–627). The hospital at night across the wet car park; slow push. |
| 3 | 639–664 | A14 | Plain | Hard cut. The empty corridor; push 100% → 108% down the corridor. |

**Text** (captions, as in Scene 4)

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| It | caption | Centred, y 1363 | f578 | f580 |
| also | caption | same | f580 | f589 |
| works | caption | same | f589 | f596 |
| for | caption | same | f596 | f602 |
| the | caption | same | f602 | f605 |
| US | caption | same | f605 | f613 |
| Army | caption | same | f613 | f622 |
| and | caption | same | f622 | f629 |
| Britain's | caption | same | f629 | f642 |
| NHS. | caption | same | f642 | f664 |

**Into Scene 6:** hard cut at f664 (Scene 6 is a restraint scene).

**Do:** make the screens in A13 feel alive; they are what says "Palantir" in this shot.

**Don't:** add flags, insignia, the NHS logo or any readable text to the images.

### Scene 6 · frames 664–784 (22.14–26.15 s) · restraint

**Voiceover:** "And Karp has said Palantir is responsible for most of the targeting in Ukraine."

**From my plan:**

> I've attached all three, A16, A17, A18
>
> I've attached all the images AI generated images needed. Use real footage and pages if you want but I am not super sure right, we need to maintain the story visual kind of style throughout so only keep them if it's really necessary or good. For the youtube video, I'm attaching that along with this plan so use that maybe I have high hopes for that to look good.
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L06-ref1.jpg (A16), L06-ref2.jpg (A17), L06-ref3.jpg (A18). Chosen real items: #11 (B11) and #12 (B12, the YouTube video, which goes on the laptop screen). Elements: Special B-roll, B-roll.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 664–703 | A16 + C05 | Cutout parallax, gentle | Hard cut. Karp in the interview chair; push toward him, the cutout drifting 15 px only. |
| 2 | 703–737 | B11 | Real article page, plain | Hard cut. The Reuters (via Euronews) page with the headline and the first sentence holding Karp's quote; 2° tilt, slow push. No circle, no highlight. |
| 3 | 737–757 | A17 | Plain | Hard cut. Drone view of the empty snowy field; slow push straight down. No grid, no target marks. |
| 4 | 757–784 | A18 + B12 | Screen insert | Hard cut. The laptop in the bunker; slow push toward the screen. On the screen (corner-pinned, 15% glare): B12 from 0:24.4 to 0:25.4, the full-screen satellite view of a facility in the Maven interface (backup: 0:13.5–0:14.5, the full-screen island map). Never use anything from 1:43 on, which shows a strike. |

**Text** (captions, as in Scene 4)

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| And | caption | Centred, y 1363 | f665 | f673 |
| Karp | caption | same | f673 | f677 |
| has | caption | same | f677 | f682 |
| said | caption | same | f682 | f688 |
| Palantir | caption | same | f688 | f706 |
| is | caption | same | f706 | f710 |
| responsible | caption | same | f710 | f721 |
| for | caption | same | f721 | f732 |
| most | caption | same | f732 | f740 |
| of | caption | same | f740 | f746 |
| the | caption | same | f746 | f749 |
| targeting | caption | same | f749 | f760 |
| in | caption | same | f760 | f769 |
| Ukraine. | caption | same | f769 | f784 |

**Into Scene 7:** red flash into B&W at f784, on the first frame after this scene.

**Do:** let the real Reuters page do the proving: it is Karp's own quote, reported.

**Don't:** show any strike, explosion, casualty, or soldier's face; add red, flashes, halos or glows; or caption over Karp's face.

### Scene 7 · frames 784–923 (26.15–30.75 s)

**Voiceover:** "It's named after the seeing stones in Lord of the Rings that the dark lord used to spy on people."

**From my plan:**

> I've attached all three, A19, A20, A21
>
> I've attached all the images AI generated images needed. Use real footage and pages if you want but I am not super sure right, we need to maintain the story visual kind of style throughout so only keep them if it's really necessary or good.
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L07-ref1.jpg (A19), L07-ref2.jpg (A20), L07-ref3.jpg (A21, the regenerated version). The film clip (#13) was dropped at the user's request, so A21 takes its frames. Elements: Special B-roll.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 784–828 | A19 + C06 | B&W regaining colour + red halo | Red flash at f784–790, then the stone on its pedestal runs in B&W and regains colour from f790 to f828; the red halo behind the stone fades up with the colour. Push 100% → 108% toward the stone. |
| 2 | 828–893 | A21 + C07 | Cutout parallax | Curved push-down in (f828–838), the stone landing where A19's stone was. Hooded figure, hands over the stone; the cutout drifts 25 px toward camera while the plate pushes 100% → 106%. A caption word lands about every 6 frames, so the 65-frame hold never sits still. |
| 3 | 893–923 | A20 | Plain, with red heavy type | Hard cut. Extreme close-up of the eye-like fire in the stone; slow push 100% → 110% into the slit. |

**Text**

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| It's | Space Mono 54 caption | Centred, y 1363 | Hard on, f786 | Clear, f791 |
| named | caption | same | f791 | f796 |
| after | caption | same | f796 | f804 |
| the | caption | same | f804 | f811 |
| seeing | caption | same | f811 | f820 |
| stones | caption | same | f820 | f829 |
| in | caption | same | f829 | f838 |
| Lord | caption | same | f838 | f842 |
| of | caption | same | f842 | f847 |
| the | caption | same | f847 | f850 |
| Rings | caption | same | f850 | f856 |
| that | caption | same | f856 | f863 |
| the | caption | same | f863 | f868 |
| dark | caption | same | f868 | f875 |
| lord | caption | same | f875 | f882 |
| used | caption | same | f882 | f890 |
| to | caption | same | f890 | f893 |
| spy | Archivo Black 96, #DD112A, glow (no caption) | Centred line, y 1400, below the slit | Pop in, f896 | Cut out, f923 |
| on | as above, same line | same line | Pop in, f904 | f923 |
| people. | as above, same line | same line | Pop in, f910 | f923 |

**Into Scene 8:** pull-back reveal, frames 923–929 (the eye in A20 shrinks into the stone in A23).

**Do:** keep the stone the same object across A19, A21, A20, A23 and A27: black glass, red-orange fire.

**Don't:** caption "spy on people." as well as showing it in red, and don't let the red type cover the slit.

### Scene 8 · frames 923–989 (30.75–32.96 s)

**Voiceover:** "Nobody forced that name on them. They chose it."

**From my plan:**

> I've attached all two, A22, A23
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L08-ref1.jpg (A22), L08-ref2.jpg (A23). Both are used: A23 carries the first sentence, A22 is the plate for the card. Elements: Special B-roll, Text Centerpiece.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 923–967 | A23 | Plain | Pull-back reveal in (f923–929): A20's eye shrinks into the stone on the lobby pedestal. Then a slow push 100% → 106% toward the stone, symmetrical. |
| 2 | 967–989 | A22 | Heavy caps card | Hard cut. The dark grunge plate, still; only the type moves. |

**Text**

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| Nobody | Space Mono 54 caption | Centred, y 1363 | Hard on, f927 | Clear, f929 |
| forced | caption | same | f929 | f941 |
| that | caption | same | f941 | f949 |
| name | caption | same | f949 | f955 |
| on | caption | same | f955 | f960 |
| them. | caption | same | f960 | f967 |
| They | Archivo Black caps, line 1 "THEY" (no caption) | Centred block on y 900, both lines justified to 760 px wide (line 1 about 250 px tall) | Line blur in, f970 | Cut out, f989 |
| chose | Archivo Black caps, line 2 "CHOSE" (no caption) | Line 2, about 120 px tall, 20 px under line 1 | Line blur in, f971 | f989 |
| it. | as above, appended to line 2 as "CHOSE IT." (line 2 is set full width from the start; "IT." is revealed by its own blur in) | same line | Blur in, f979 | f989 |

**Into Scene 9:** push up, frames 989–997.

**Do:** let "THEY CHOSE IT." hit hard and flat on the grunge plate, like the reference's "DAYS LATER" card.

**Don't:** put a red flash, glow or caption on the card.

### Scene 9 · frames 989–1115 (32.96–37.16 s)

**Voiceover:** "And honestly, when a company that knows everything about you picks that name, I'd take the hint."

**From my plan:**

> I've attached all two, A22, A23
>
> And for the element type, go with whichever necessary / planned. I don't have something specific in mind

Reference images: L09-ref1.jpg (A24), L09-ref2.jpg (A25), L09-ref3.jpg (A26), L09-ref4.jpg (A27). The note repeats Scene 8's wording; the images attached and ticked for this line are A24–A27, and all four are used. Elements: Special B-roll.

| Shot | Frames | Source | Look | Framing and motion |
| --- | --- | --- | --- | --- |
| 1 | 989–1022 | A24 + C08 | Cutout parallax | Push up in (f989–997). The person from Scene 1 looks up from the phone toward the window and the orange glow; push toward the window, the cutout drifting 25 px. |
| 2 | 1022–1055 | A27 | Plain | Hard cut. The stone reflected in the dark phone screen; slow push 100% → 108%. |
| 3 | 1055–1086 | A25 | Plain | Hard cut. The phone face-down on the bed, light leaking at its edges; slow push. |
| 4 | 1086–1110 | A26 | Stacked-words card on the still | Hard cut. The whole city from very high; slow pull back 108% → 100% (the reverse of Scene 1's push), dim 0.45. |
| 5 | 1110–1115 | Black | Hard stop | Hard cut to full black; the logo stays. The video ends on frame 1115. |

**Text**

| Words | Font and size | Position | In | Out |
| --- | --- | --- | --- | --- |
| And | Space Mono 54 caption | Centred, y 1363 | Hard on, f991 | Clear, f992 |
| honestly, | caption | same | f992 | f1007 |
| when | caption | same | f1007 | f1011 |
| a | caption | same | f1011 | f1015 |
| company | caption | same | f1015 | f1021 |
| that | caption | same | f1021 | f1028 |
| knows | caption | same | f1028 | f1034 |
| everything | caption | same | f1034 | f1047 |
| about | caption | same | f1047 | f1058 |
| you | caption | same | f1058 | f1064 |
| picks | caption | same | f1064 | f1069 |
| that | caption | same | f1069 | f1076 |
| name, | caption | same | f1076 | f1086 |
| I'd | Inter Medium, stacked (newest 120, older about 15% smaller each); no caption | Stack centred on x 540, y 960 | Stack pop, f1089 | Cut out, f1110 |
| take | as above | joins the stack | Stack pop, f1093 | f1110 |
| the | as above | joins the stack | Stack pop, f1099 | f1110 |
| hint. | as above | joins the stack | Stack pop, f1103 | f1110 |

**Into the end:** cut to black at f1110; no fade, no end card, no call to action.

**Do:** land "hint." on the city, then cut to black about 7 frames after it ends.

**Don't:** add a CTA, a subscribe card, music or a fade.

## 12. Before you render

- [ ] Every cut and word re-timed to `VO_timing_110.json`; frame ranges run 0–1115 with no gaps.
- [ ] Every shot is 20–72 frames and nothing sits unchanged for 30 frames or more.
- [ ] Exactly 3 red flashes, at frames 26, 243 and 784, none onto a text card, a black frame or a restraint scene.
- [ ] Scenes 4 and 6 are plain: no red, flashes, halos, B&W or glows; no people in Scene 4's images; no strike footage from B12.
- [ ] Every spoken word is on screen, or listed as deliberately dropped in its scene (Scenes 1–3 only).
- [ ] No word is both shown big and captioned.
- [ ] All text inside x 72–940, y 240–1480; captions 54 px, labels at least 30 px; nothing in the logo keep-out box (x 60–180, y 224–330).
- [ ] Logo at x 72, y 236, 80 px tall, on every frame including the 5 black frames, above everything.
- [ ] The film-wide finish (lift, vignette, bottom darkening, halftone, grain) covers every frame, with the text under it.
- [ ] Easing curves only (easeOutExpo, easeInOutExpo, easeInOutCirc); nothing linear except the grain.
- [ ] No look and no big-type treatment repeats back to back.
- [ ] Karp's face is never covered by text or the ID card; the ID card shows the AI crop of A04.
- [ ] Cutouts checked at 200%; any with rough edges listed instead of used.
- [ ] Audio is the processed voiceover only: no music, no sound effects.
- [ ] Contact sheet checked shot by shot against the reference stills.
- [ ] The project stays editable: layers, precomps and keyframes, nothing flattened.

## 13. Read-through

There's a company Bloomberg described in five words. Palantir knows everything about you. It's run by Alex Karp, and one of its first investors was the CIA's venture fund. The IRS has paid it over a hundred and thirty million dollars to analyze tax returns. The ICE uses a Palantir app that finds people to deport, partly through Medicaid data. It also works for the US Army and Britain's NHS. And Karp has said Palantir is responsible for most of the targeting in Ukraine. It's named after the seeing stones in Lord of the Rings that the dark lord used to spy on people. Nobody forced that name on them. They chose it. And honestly, when a company that knows everything about you picks that name, I'd take the hint.

**130 words.**

## 14. B-roll and images

The build uses 4 real assets (1 video, 3 images) and 27 AI images. Real item #n is file Bnn; AI image An is file An.png. B12's timestamps were checked frame by frame from the user's download.

| Line | # | Type | Title | Timestamp | What to grab |
| --- | --- | --- | --- | --- | --- |
| L01 | 1 | Image | [Bloomberg: "Palantir Knows Everything About You" (19 Apr 2018)](https://www.bloomberg.com/news/features/2018-04-19/palantir-knows-everything-about-you) | — | Screenshot of the headline and byline at full width (headline text also on [Benton](https://benton.org/node/207808)) |
| L04 | 8 | Image | [404 Media: "'ELITE': The Palantir App ICE Uses to Find Neighborhoods to Raid" (15 Jan 2026)](https://www.404media.co/elite-the-palantir-app-ice-uses-to-find-neighborhoods-to-raid/) | — | Screenshot of the headline and first paragraph, for the phone screen |
| L06 | 11 | Image | [Reuters via Euronews: "Ukraine is using Palantir's software for 'targeting,' CEO says" (2 Feb 2023)](https://www.euronews.com/next/2023/02/02/ukraine-crisis-palantir) | — | Screenshot of the headline and the first sentence with Karp's quote |
| L06 | 12 | Video | [Pentagon CTO demonstrates Palantir's Maven system](https://www.youtube.com/watch?v=Q5uVckUvGcQ) | 0:24.4–0:25.4 (backup 0:13.5–0:14.5) | About 1 s: the full-screen satellite view of a facility in the Maven interface (backup: the full-screen island map). Never anything from 1:43 on, which shows a strike |

Not used, though found: #2 and #3 (real Karp photos; the ID card uses the AI crop by the user's choice), #4 (CIA HQ aerials), #5 (CNBC Karp interview), #6 (The Intercept page), #7 (Gotham demo), #9 (Fortune page), #10 (army.mil page, ticked but left out) and #13 (the film's palantír scene, dropped at the user's request).

**Images to get by hand:** B08 and B11 are already captured, in palantir-reel/B-files/. Only B01 is left: open the Bloomberg link in a desktop browser at 100% zoom and capture the headline and byline as PNG (it's paywalled, but the headline shows before the wall).

### AI image prompts

Each prompt is the text below followed by its style line.

- **COLD:** Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, cold blue-teal night palette, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.
- **WARM:** Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film with a 35mm lens, shallow depth of field, low-key moody lighting, warm tungsten practical lights against teal shadows, deep but slightly lifted blacks, soft bloom on every light source, subtle natural film grain, realistic textures, no text, no letters, no numbers, no logos, no watermarks.
- **DARK:** Photorealistic cinematic film still, vertical 9:16 composition, shot on 35mm film, shallow depth of field, almost black frame, a single source of red-orange inner light, deep but slightly lifted blacks, soft bloom, subtle natural film grain, realistic textures, no text, no letters, no logos, no watermarks.

| ID | Prompt | Style | Scene |
| --- | --- | --- | --- |
| A01 | Aerial drone shot looking straight down at night onto a dense modern apartment block, hundreds of identical lit windows in a tight grid, most cold blue, one single window warm orange near the centre, light haze between the buildings, wet rooftops. | COLD | 1 |
| A02 | Inside a small apartment at night, a young adult seen from behind and slightly to the side, sitting on the edge of an unmade bed, face lit only by the cold glow of a phone held in both hands, city lights through a large window beyond, camera placed high in the corner of the room like a security camera looking down. | WARM | 1 |
| A03 | Extreme macro close-up of a single human eye in a dark room, the cold white-blue glow of a phone screen reflected as a small rectangle in the iris, eyelashes sharp, skin texture visible, everything else falling to black. | COLD | 1 |
| A04 | Use a real photo of Alex Karp (B02 or B03) as the face and character reference so the likeness is accurate. Alex Karp speaking on a dark conference stage under one hard white spotlight, mid-gesture, wild curly grey hair catching the light, dark casual jacket, the backs of audience heads as soft black silhouettes in the foreground, large dark screen behind him. A scene of the kind he has done many times; nothing invented. | COLD | 2 |
| A05 | Use a real photo of Alex Karp (B02 or B03) as the face and character reference so the likeness is accurate. Alex Karp walking alone along a snowy street in Davos, Switzerland at night during the World Economic Forum in January, dark winter coat, light snow falling, warm hotel windows and street lamps blurred behind him, shot from a low angle at medium distance. He attended Davos in January 2026; nothing invented. | COLD | 2 |
| A06 | Aerial shot at dusk of a large, plain modernist government headquarters building surrounded by dense dark forest, wet access roads, cold mist hanging in the trees, a few lit office windows, no identifiable signs or seals. | COLD | 2 |
| A07 | A vast dim archive hall with endless rows of tall metal shelves packed with paper files, folders and boxes up to the ceiling, receding into fog, a single cold overhead light in the middle aisle, dust in the air, no readable labels. | COLD | 3 |
| A08 | A large flat TV mounted on a plain wall in a dark government office at night, the screen evenly glowing a flat dark blue with nothing on it, a long desk with a closed laptop below, a desk lamp off to one side, the screen kept flat and front-on so footage can be placed onto it. | COLD | 3 |
| A09 | Top-down close-up of a wooden desk at night, a single printed government form lying under a warm desk lamp, its lines and boxes made of tiny illegible grey marks with no readable words or numbers, a pen and a calculator beside it, the edges of the frame falling into darkness. | WARM | 3 |
| A10 | Aerial drone shot looking straight down at night onto a quiet suburban street of small single-storey houses, porch lights on, parked cars, wet asphalt reflecting streetlights, no people anywhere, calm and ordinary. | COLD | 4 |
| A11 | Close-up of a hand holding a smartphone inside a dark parked car at night, the phone screen glowing an even flat blue with nothing on it, held front-on so a map can be placed onto it, raindrops on the windscreen, streetlights as soft bokeh, no face visible. | COLD | 4 |
| A12 | An empty public health clinic waiting room at night, rows of plastic chairs, one clipboard with a blank form resting on a chair, harsh flickering fluorescent light, a dark window, no people, no signage. | COLD | 4 |
| A13 | Inside a dark military command tent, three soldiers in plain camouflage seen from behind, faces not visible, standing in front of a wall of large screens that glow an even flat blue with nothing on them, cables on the floor, no insignia, no flags, no readable patches. | COLD | 5 |
| A14 | A long empty hospital corridor at night, pale blue and white walls, an empty trolley bed against the wall, overhead fluorescent lights receding into the distance, polished floor reflections, no signs, no logos, no people. | COLD | 5 |
| A15 | Exterior of a large modern public hospital at night seen from across a wet car park, many lit windows, two ambulances parked at the entrance with no markings, light rain, no signs or logos. | COLD | 5 |
| A16 | Use a real photo of Alex Karp (B02 or B03) as the face and character reference so the likeness is accurate. Alex Karp seated in a TV interview chair in a dark studio, mid-sentence, leaning slightly forward, wild curly grey hair, dark sweater, soft key light from one side, studio lights and a camera out of focus in the background. He has given many such interviews; nothing invented. | WARM | 6 |
| A17 | Drone camera view looking straight down onto an empty snowy field in winter, dark lines of bare trees along the edges, faint vehicle tracks crossing the snow, flat overcast light, muted and quiet, no people, no vehicles, no smoke, no damage. | COLD | 6 |
| A18 | A rugged laptop open on a metal table in a dark underground concrete bunker, the screen glowing an even flat blue with nothing on it, held front-on so a map can be placed onto it, a single bare bulb overhead, cables, no people, no hands. | COLD | 6 |
| A19 | A smooth black glass orb the size of a football resting on a carved dark stone pedestal in a round stone tower chamber, a faint swirl of red-orange fire deep inside the glass, thin cold moonlight falling through a narrow window behind, ancient and ominous. Original design; do not copy any film's prop. | DARK | 7 |
| A20 | Extreme close-up filling the frame with the curved surface of a black glass orb, molten red-orange fire swirling deep inside it and gathering into a vague vertical slit like a watching eye, tiny embers, reflections on the glass, everything else black. Original design; do not copy any film's prop. | DARK | 7 |
| A21 | A hooded figure leaning over the black glass orb, only long pale hands visible hovering just above it, the face lost in shadow under the hood, the orb's red-orange light glowing up onto the fingers, dark stone chamber behind. Regenerated by the user after the first try came out off-model; use the regenerated image. | DARK | 7 |
| A22 | A flat, almost black textured surface filling the whole frame: scratched dark concrete with fine dust, specks and faint scuffs, evenly lit, no objects, made to sit behind large white type. | DARK | 8 |
| A23 | A modern glass corporate headquarters lobby at night, empty, polished black stone floor, tall glass walls with city lights outside, and on a plain pedestal in the centre of the lobby the black glass orb glowing faintly red from within, symmetrical and still. | COLD | 8 |
| A24 | Using A02 as the character and room reference: the same person in the same small apartment at night now looking up from the phone toward the window, face mostly in shadow, the phone's cold light under the chin, a faint unexplained orange glow in the night sky beyond the window. | WARM | 9 |
| A25 | Using A02 as the character and room reference: the phone lying face-down on the same unmade bed in the dark apartment, a thin line of cold light leaking out around its edges onto the sheets, the window and city lights soft in the background. | WARM | 9 |
| A26 | Very high aerial shot of an entire city at night, an endless grid of lights fading into haze to the horizon, cold blue, one tiny warm window just visible in the centre of the frame. | COLD | 9 |
| A27 | Close-up of a dark phone screen lying on a bed in a black room, and reflected faintly in its glass the black orb with its red-orange inner fire, as if the phone were looking back. | DARK | 9 |

## 15. Fact check and sources

Every source below was opened and read, not taken from a search snippet.

| Claim | What's confirmed | Source |
| --- | --- | --- |
| Bloomberg described Palantir as "Palantir knows everything about you" (L01) | The headline of the Bloomberg feature by Peter Waldman, Lizette Chapman and Jordan Robertson, 19 Apr 2018 | [Benton](https://benton.org/node/207808) (Bloomberg's own page refuses automated readers) |
| The CIA's venture fund was one of its first investors (L02) | In-Q-Tel, the CIA-affiliated venture firm, invested about $2 million at launch (citing the WSJ); Thiel's fund put in about $30 million | [Wikipedia: Palantir](https://en.wikipedia.org/wiki/Palantir_Technologies) |
| The IRS has paid it over $130 million to analyze tax returns (L03) | "Palantir has been paid more than $130 million by the IRS to analyze sensitive federal databases"; the data includes individual tax returns, ACA data and bank statements | [The Intercept, 24 Apr 2026](https://theintercept.com/2026/04/24/palantir-irs-contract-data/) |
| ICE uses a Palantir app that finds people to deport, partly through Medicaid data (L04) | ELITE maps potential deportation targets, builds a dossier on each person and scores their current address; addresses come from HHS among other sources. Fortune: it "ingests data from Medicaid's and other government databases". Court filings say Medicaid data went to ICE and then to Palantir; Palantir says that dataset was purged | [404 Media, 15 Jan 2026](https://www.404media.co/elite-the-palantir-app-ice-uses-to-find-neighborhoods-to-raid/) · [Fortune, 26 Jan 2026](https://fortune.com/2026/01/26/ice-allegedly-uses-palantir-tool-tracking-medicaid-data/) · [NPR via WUSF, 17 Jul 2026](https://www.wusf.org/2026-07-17/ice-shared-medicaid-data-it-wasnt-supposed-to-have-with-palantir) |
| It works for the US Army (L05) | A 10-year Enterprise Agreement, "not to exceed the $10 billion cap", 31 Jul 2025 | [army.mil](https://www.army.mil/article/287506/) |
| It works for Britain's NHS (L05) | The NHS Federated Data Platform contract, seven years, £330 million, Nov 2023 | [The Register](https://www.theregister.com/2023/11/22/palantir_wins_nhs_contract/) |
| Karp has said Palantir is responsible for most of the targeting in Ukraine (L06) | Reuters: Palantir is "responsible for most of the targeting in Ukraine," Karp said | [Reuters via Euronews, 2 Feb 2023](https://www.euronews.com/next/2023/02/02/ukraine-crisis-palantir) |
| It's named after the seeing stones the dark lord used to spy on people (L07) | Thiel named the company after the "seeing stone" in Tolkien's legendarium; a palantír lets its user see far-off places, and Sauron held one and dominated Saruman and Pippin through it | [Wikipedia: Palantir](https://en.wikipedia.org/wiki/Palantir_Technologies) · [Wikipedia: Palantír](https://en.wikipedia.org/wiki/Palant%C3%ADr) |
| Nobody forced that name on them; they chose it (L08) | Follows from L07: Thiel picked the name | As L07 |
| I'd take the hint (L09) | Opinion, not a factual claim | — |
| ID card: "Role: CEO" (on screen, Scene 2) | Karp is Palantir's chief executive | [Reuters via Euronews](https://www.euronews.com/next/2023/02/02/ukraine-crisis-palantir) ("Chief Executive Alex Karp") |
