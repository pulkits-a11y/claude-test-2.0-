# Palantir reel: build notes (preview)

Built in Tesseract from `Palantir-Reel-Edit-Plan.md` with the files from your Drive folder.

## What's here

| File | What it is |
|---|---|
| `Previews/Palantir-Reel_preview_720p.mp4` | The preview: 720 × 1280, 30 fps, 37.17 s (1,115 frames), voiceover in AAC 128 kb/s |
| `Previews/Palantir-Reel_contact-sheet.png` | One frame per shot, taken from the MP4 |
| `Palantir-Reel.tsrct` | The editable Tesseract project: every layer, effect and keyframe is native and named by shot (S1a … S9d) |
| `source/` | Everything the project was built from: A01–A27, B01/B08/B11/B12, the voiceover and its timings, the fonts, and the reference |
| `.tesseract-work/build_reel.py` | The script that builds the project from the plan. Every timing, position and effect value is in it, and running it rebuilds the project from scratch |

## Changes from the plan, and why

**Delivery**

1. **720p, not 480p.** Tesseract's exporter only offers 720p, 1080p and 4K, so the preview is 720 × 1280.
2. **No logo.** `logo.png` isn't in the Drive folder. The logo's corner (x 60–180, y 224–330) is kept clear so it can go straight in.

**Files**

3. **A01–A06 were renamed.** The Drive files are numbered differently from the plan, so I matched them by picture:

   | Plan | Picture | Drive file |
   |---|---|---|
   | A01 | tower block | `A04.png` |
   | A02 | person on the bed | `A02.png` |
   | A03 | eye | `A01.png` |
   | A04 | Karp on stage | `A03.png` |
   | A05 | Karp in the snow | `A06.png` |
   | A06 | HQ in the forest | `A05.png` |

   A07–A27 match the plan.
4. **B01 and B12 swapped names.** Drive's `B01.mp4` is the Maven video, so it's used as B12 (0:24.4–0:25.3 on the laptop). The Bloomberg screenshot PNG is B01.
5. **Voiceover from the WAV.** I used `VO_processed_110.wav` rather than the MP3; it's the same recording.

**Not possible in this environment**

6. **No cutouts.** Tesseract's person-cutout model couldn't be downloaded here: the download failed a security check through this environment's network proxy. As a result:
   - The cutout-parallax shots (C01–C08) run as plate-only pushes.
   - The silhouette matte wipe into Scene 2 (f149–166) is a hard cut at f149.

   Both can be added in Tesseract on a machine where the model downloads.

**Layout changes to fit the pictures and the safe area**

7. **"There's a company" is 74 px, not 96 px.** At 96 px the line is 996 px wide and breaks the plan's text area (x 72–940). It is still corner-pinned to the facade's perspective and rides the push.
8. **Scene 1 stacked words are centred on y 490, not y 1180.** At 1180 they would sit on the eye in A03, which the plan says they mustn't touch.
9. **Two-tier title baselines are 400 / 520, not 470 / 590.** This clears Karp's head in A05.
10. **Bloomberg page (B01).** The headline is 900 px wide and tilted 2° as planned. At that size the Bloomberg logo falls off the left edge, so the masthead strip is shown at 90% above the article to keep the logo in frame. The promo box cut off at the bottom edge of your screenshot is masked out. The red circle is hand-drawn (slightly uneven, overshooting its start) around "Knows Everything About You".
11. **404 Media page (B08) on the phone.** Your screenshot is a wide desktop page, so on the phone it's laid out like a mobile page: the headline block on top, the summary paragraph under it, scrolling slowly up. Both parts come from the same screenshot.
12. **Reuters page (B11).** The headline is about 870 px wide, not 900, so Karp's quote sits just above the caption.
13. **Tax form (A09).** The red tracking box follows the form's tilt instead of a straight rectangle. The captions in that shot sit at y 550 (planned 560) so the two don't touch.

**How effects were built**

14. **ID card.** It sits inside x 590–930, y 290–634. The face crop uses a mask, because Tesseract ignores crop rectangles on images.
15. **"$130 MILLION".** Each piece pops in as its own layer: "$1" at f328, "30" at f341, then M-I-L-L-I-O-N one letter every 2 frames, f349–361.
16. **Halftone.** It's a small custom shader (a fine dot screen, 7 px pitch), since Tesseract has no built-in halftone. Grain, lift, vignette and bottom darkening are native, and all of it sits over the text, as planned.
17. **Screen inserts (phone, wall of screens, laptop).** Each is corner-pinned to the screen. The phone and the wall are matted by their own blue screen pixels, so hands and soldiers stay in front. The wall has six screens, all filled, each starting 2–3 frames after the last. The phone and laptop carry a 15% glare.
18. **Pull-back from A20 into A23.** The eye is masked to a circle as it shrinks, so it lands inside the lobby stone instead of as a rectangle.
19. **Red halo on A19.** It's masked off the stone, so it reads as a glow behind it.
20. **Red flashes.** There are three, at f26, f243 and f784. The B&W is applied to the picture only, so the flash stays red.
21. **Loudness.** A master true-peak limiter (+2 dB in, −1.5 dBTP ceiling) brings the voice to about −15 LUFS. Without it the mix measured −16.9 LUFS.
22. **Image resolution.** The AI images are 940 × 1672. That's fine for 720p; a 1080p master would need them upscaled.
