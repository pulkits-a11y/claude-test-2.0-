# Wispr Flow × Doorlist v3: what changed

v3 is a rebuild from the Frame.io review of v2 (23 notes). Following note #13, the edit plan was dropped. Every screen is now built from the two references: ref_type for the type, the device reveal, the cards, the node diagram, the editorial page and the logo card; ref_pacing for the hook, the cuts, the mosaic and invert hits, the pinwheel and the counters.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: one tile per cut, found by scene detection on the render |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, card and effect is a named layer |
| Source assets | `source/`: v3 footage selects (`selects_v3/`, 25 fps, 0.4 s handles), hook cutouts, QR image, fonts, VO |
| Generator | `.tesseract-work/tools/`: `clips3.py` cuts the selects, `hook_cutout.py` makes the hook cutouts and QR image, `build3.py` writes the actions, `make.py` assembles the .tsrct |

v2's 1080p render (`export/WisprDoorlist_1080p25.mp4`) and its generator (`build.py`) are kept for comparison.

## Every Frame.io note

| Note | Time in v2 | What v3 does |
|---|---|---|
| #1 Captions | all | One caption engine for the whole video, copied from ref_type. The serif is Newsreader at 60 px with a soft white halo. Each word fades in from 45% with a 3-frame blur. Some lines flicker in letter by letter. Key words get the glowing pill flare, then land with a hard glow. "parties", "Virginia", "racing" and "accurate" get ref_type's frame-filling bloom word before they land. Each line drifts slightly left while it's up and leaves on a hard cut, as in ref_type. |
| #2 Hook | 0:01 | The LinkedIn post is gone. 0:00–0:02 copies ref_pacing's hook: a cutout of Tanay over a giant white Wispr symbol on a violet ground, a scale punch with motion blur, stepped pixel mosaics, a glitch block hopping round a 3×3 grid, the "Wispr Flow" title card with a blue/black card wipe, then two inverted strips. The party footage is next, with a dot-matrix "students" (scramble, outline, solid). |
| #3 Doorlist reveal | 0:04.28 | Copies ref_type 0:00–0:01 as a phone. Glitch shapes over "It's called", then a line-art outline of a device lying flat. It turns into a glowing blue slab, and the Doorlist phone (real home screen) rises out of a box onto a blue-grey ground. "Doorlist" lands with the pill flare. |
| #23 Letterbox | 0:04.69 | The UVA footage starts full screen and the bars slide in slowly (frames 117–141). Bars also slide in over the party footage (54–60) and the Wispr team footage (503–509). |
| #24 Wristbands | 0:07.04 | The car group is gone. "party wristbands" is now a motion graphic: pink, lime and cyan wristbands sweep in over a blurred party. They pixelate in steps and resolve into a Doorlist QR code. |
| #4 Card rise | 0:07.40 | No tilt. The centre card (QR scan) rises from below the frame to its place. Then the left card (green VALID) and the right card (Doorlist app screen) rise one by one, 3 frames apart. |
| #7 US map | 0:10.08 | Kept as it was, with 400+ and "campuses". |
| #9 3M | 0:11.63 | Counts up 0.2M → 3M, then a "+" pops on and the "users" label follows. |
| #10 B20 card | 0:13.40 | Gone. "So why is a dictation company betting on a party app" is now ref_pacing's sequence: a black beat, then the Wispr Flow ad shrinks to a card on grey. It splits into two tilted cards (dictation left, party right) that drift off the edges. |
| #11 B03 crowd | 0:14.12 | Replaced with better party clips: a packed crowd cheering with arms up, a dorm party lit by phone lights, and a huge crowd from above. |
| #12 Still image | 0:15.97 | Every shot is video now. The only stills left are the app screen and the photo cards on the editorial page. |
| #13 Whole video | 0:17.73 | The voice-AI section is a fast video montage (NOVA-3, Scribe, OpenAI audio models, an NVIDIA GPU, two accuracy charts) with negative frames. It ends on a server fan wall with the "accurate" bloom. |
| #14, #5 B27 | 0:18.81, 0:19.38 | Gone. "Or raising money" plays over the Voice Summit stage while a glowing "$180,000,000" counts up above it ("ElevenLabs · Series C"). |
| #6 Shot 28 | 0:20.17 | Gone. "just to keep up with Wispr" is a dot-matrix "Wispr" (scramble, outline, solid with glow) over the Wispr team footage. |
| #15 Wispr tilt | 0:20.68 | Gone. Tanay on stage, letterboxed, then a mosaic frame and a blue negative frame cut to the next idea. |
| #16 Card split | 0:22.48 | Replaced with ref_type's white barrel card: it opens vertically over the blurred stage for "making the smarter move", then widens into a white page. |
| #17 Glass cards | 0:24.21 | Replaced with ref_type's editorial page: six photo cards cascade down the right of a white page while "doubling down on distribution" types on the left. |
| #19 Diagram and page | 0:29.14 | "$2B valuation" over the Wispr office. The growth line draws on a black card on a white page (ref_type's chart card). Then ref_type's node diagram, with labels that follow the VO: "Wispr Flow · PRODUCT" sends packets to "Doorlist · DISTRIBUTION", whose node grid lights up, and the two dock for "complements your product". |
| #20 Burning money | 0:33.24 | Gone. "Raising money" is a Cartesia card with its green $100,000,000 counter, rising over a blurred copy of itself. |
| #21 Fire | 0:34.12 | Gone. "can keep a competitor alive" is The Verge's AI Pin story, then the AI Pin card with a green heartbeat line that blips on "alive". |
| #22 Pinwheel | 0:35.36 | The pinwheel at the end is gone. "for a year or two" is a clock tunnel: three rings of numerals turn while the hands spin and the camera pushes through. The pinwheel moved to "Because the whole" and is rebuilt frame by frame from ref_pacing's. A small square on grey grows thin petals, then thick blurred petals that turn and grow on a curve with motion blur, not a linear zoom. The centre becomes a checker square, then a negative window that widens onto the NOVA-3 shot. The positive shot cuts in on the next word, as in the reference. |
| #25 Overall | 0:39.22 | Transitions are hard cuts with 2-frame glitch cuts, white flashes, negative frames, mosaic hits, card rises and push-ins. The type is redone everywhere (note 1). The B-roll was reselected, and the motion graphics were rebuilt from the references. **This export is 720p.** |

## Other changes

- **Ending.** Graduation footage for "The distribution", then the Wispr team with both logos above them (ref_pacing 0:44) for "Wispr is buying today". Then a drone show for "will keep paying off", and the Lawn at night with a large glowing "for years to come."
- **"That's exactly what Doorlist is."** A fast party montage, then ref_type's logo card: the Doorlist icon on white.
- **Motion blur** on every move (180° shutter), with a light film grain and a vignette on the light screens.

## Where v3 differs from the references, and why

1. **Hook colour.** The hook ground is violet, from Wispr's lilac, not ref_pacing's teal. The accent elsewhere is Doorlist blue, not ref_type's colour.
2. **$2B** is the valuation in the TechCrunch headline (B30).
3. **Cartesia card.** The clip's own headline is cropped off. It's about a different company story and sat on the card's top edge.
4. **Dropped clip.** The Doorlist founder interview (B44) is not used. Its subtitles are burned in and would fight the captions.
5. **Logo.** No logo file was supplied. Every frame still has an empty `LOGO` layer at the top left. Drop the logo PNG into it.
6. **Runtime** is unchanged: 39.52 s (988 frames), following the processed VO.

## Audio

The voiceover is the only audio. It runs through a compressor (−26 dB threshold, 2.5:1) and a true-peak limiter (−1.5 dBTP ceiling).
