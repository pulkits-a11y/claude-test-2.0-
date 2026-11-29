# Palantir reel: build notes (preview)

Built in Tesseract from `Palantir-Reel-Edit-Plan.md` with the files from your Drive folder.

## What's here

| File | What it is |
|---|---|
| `Previews/Palantir-Reel_preview_720p.mp4` | The preview: 720 × 1280, 30 fps, 37.17 s (1,115 frames), voiceover in AAC 128 kb/s at −15.1 LUFS |
| `Previews/Palantir-Reel_contact-sheet.png` | One frame per shot, taken from the MP4 |
| `Palantir-Reel.tsrct` | The editable Tesseract project: every layer, effect and keyframe is native and named by shot (S1a … S9d) |
| `source/` | Everything the project was built from: A01–A27, B01/B08/B11/B12, the voiceover and its timings, the fonts, and the reference stills |
| `.tesseract-work/build_reel.py` | The script that builds the project from the plan. Every timing, position and effect value is in it, and running it rebuilds the project from scratch |
| `Versions/` | A saved copy of the first reviewed version |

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

**Cutouts**

6. **No cutout parallax.** Tesseract's person-cutout model couldn't be downloaded here: the download failed a security check through this environment's network proxy. The parallax shots (C01–C08) run as plate-only pushes, and can be added in Tesseract on a machine where the model downloads.
7. **The silhouette wipe is hand-traced.** The plan's wipe (f149–166) normally uses that cutout, so instead Karp's outline is traced from A04 as a vector shape. It rises white over the eye shot, fills the frame by f160 and dissolves into A04 by f166.

**Look**

8. **Brighter than the plan's raw plates.** Your AI images are much darker than the reference, so on a phone many shots read as near-black. Each shot gets its own levels curve: highlights stretched, midtones lifted to a median brightness of about 56 (stone shots about 40). The vignette, bottom darkening and halftone are a little lighter than first built. It's all adjustable per shot in the project.
9. **Red type sits on a soft dark pad.** "There's a company" and "spy on people." were under 3:1 contrast against the facade and the fire, so each now has a blurred black underlay, a stronger red glow and a soft shadow.

**Layout changes to fit the pictures and the safe area**

10. **"There's a company" is 74 px, not 96 px.** At 96 px the line is 996 px wide and breaks the plan's text area (x 72–940). It is still corner-pinned to the facade's perspective and rides the push.
11. **Scene 1 stacked words are centred on y 550, not y 1180.** At 1180 they would sit on the eye in A03. At 550 the top word also stays inside a 4:5 feed crop.
12. **Two-tier title baselines are 400 / 520, not 470 / 590.** This clears Karp's head in A05.
13. **ID card.** It moved up to y 244–594 (still x 590–930) so it clears Karp's hair, and it now leads with a large B&W photo. The rows type at about 3 characters a frame (complete at f193 instead of f205), so the full card holds before the whip, then leaves with the whip. The brackets are re-tracked on his face with about 25 px clearance.
14. **Bloomberg page (B01).** The headline is 900 px wide and tilted 2° as planned. At that size the Bloomberg logo falls off the left edge, so the masthead strip is shown at 90% above the article to keep the logo in frame. The promo box cut off at the bottom edge of your screenshot is masked out. The red circle is hand-drawn (slightly uneven, overshooting its start) around "Knows Everything About You".
15. **404 Media page (B08) on the phone.** Your screenshot is a wide desktop page, so on the phone it's laid out like a mobile page: the headline block on top, the summary under it, scrolling slowly up. The map after it is an unbranded street map (grid, blocks, a river, a park), with the 4 white dots in rings.
16. **Reuters page (B11).** The headline is about 870 px wide, not 900, so Karp's quote sits just above the caption.
17. **Caption positions.** Captions are at y 1363 except on two shots:
    - On the tax form (A09) they sit at y 550, and the red tracking box follows the form's tilt.
    - On the phone shot (A11) they sit at y 560, above the phone, so they don't read as phone UI.
18. **"Nobody forced" shares one caption box.** The alignment gives "Nobody" only 2 frames before "forced", so sound-off viewers would miss it. The voice timing itself is unchanged.

**How effects were built**

19. **"$130 MILLION".** Each piece pops in as its own layer: "$1" at f328, "30" at f341, then M-I-L-L-I-O-N one letter every 2 frames, f349–361. With "over", it leaves with the push-up instead of cutting out.
20. **THEY CHOSE IT.** The card's type rides off with its plate on the push-up (f989–997), so there are no empty frames before A24.
21. **Curved push-downs (into A08 and A21).** The incoming picture's leading edge is a convex lens-like curve (a mask), as in the reference.
22. **Halftone.** It's a small custom shader (a fine dot screen, 7 px pitch), since Tesseract has no built-in halftone. Grain, lift, vignette and bottom darkening are native, and all of it sits over the text, as planned.
23. **Screen inserts (phone, wall of screens, laptop).** Each is corner-pinned to the screen.
    - The phone and the wall are matted by their own blue screen pixels, so hands and soldiers stay in front.
    - The wall has six screens. Each shows an unbranded terrain interface (contours, grid, frame, side bars, drifting dots) and starts 2–3 frames after its neighbour.
    - The phone and laptop carry a 15% glare.
24. **Pull-back from A20 into A23.** The eye is masked to a circle as it shrinks, so it lands inside the lobby stone.
25. **Red halo on A19.** It's masked off the stone and the pedestal, so it glows behind them.
26. **Red flashes.** There are three, at f26, f243 and f784. The B&W is applied to the picture only, so the flash stays red.
27. **Loudness.** A master true-peak limiter (+2 dB in, −1.5 dBTP ceiling) brings the voice to −15.1 LUFS with a −1.3 dBTP true peak. Without it the mix measured −16.9 LUFS.
28. **Image resolution.** The AI images are 940 × 1672. That's fine for 720p; a 1080p master would need them upscaled.

## Left for you to decide

- **Caption pace.** One word at a time is the reference style you chose. Two- or three-word chunks would read more easily with the sound off.
- **The last line.** "I'd take the hint." is complete for only about 7 frames before the cut to black, because the runtime is fixed at 1,115 frames. Holding it longer, or setting it larger than the plan's 120 px, would need your OK.
- **The logo.** Send `logo.png` and it goes in the clear corner.
