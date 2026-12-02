# Wispr Flow × Doorlist v5: what changed

v5 is a rebuild from the third Frame.io review (22 notes) and the four images you attached: three wristbands and a phone with a QR code.

The motion follows your easing rules:
- Things entering the screen use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1).
- The few small pops use a slight overshoot.
- Each curve is baked into keys every half frame.

Linear timing is left only on continuous loops: the HUD's dotted-line march and the campus-map arcs.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, card, HUD mark and camera is a named layer |
| Source assets | `source/`. New in v5: `logos/` (the official Wispr Flow logo and Doorlist wordmark), `wristbands/` (your three bands and the phone, plus cleaned, cropped copies in `prepared/`) and `stock_mixkit/` (the two new party clips) |
| Generator | `.tesseract-work/tools/`: `clips3.py` cuts the selects, `build5.py` writes the actions, `make.py` assembles the .tsrct |

## Every Frame.io note

Frames are at 25 fps.

| Note | Frames | What v5 does |
|---|---|---|
| #22 Hook | 0–114 | **Pacing:** the hook follows ref_pacing 0:00–0:03.8. From frame 39 (1.6 s) to frame 89 it's rebuilt one to one from ref_pacing 0:01.6–0:03.8. One party shot sits under the title with no montage. A dotted "students" builds under it, then the shot whips out to the right. A second shot rises in while "students" glides to the centre with "use to get into parties" under it. A negative frame and a white frame cut to the reveal. **Footage:** both party shots are new: a house party (Mixkit 46884) and friends in a club (Mixkit 42292). **Text:** it sits in the centre of the frame. **Phone:** back to its original size, with no 140 % zoom. **Logo:** the Doorlist text logo (the official wordmark), not the icon, lands on "Doorlist". |
| #17 Wristbands → QR | 160–210 | Your design, on the light ground. The three supplied bands rise from the bottom one by one, 6 frames apart, each on the enter curve with a small rotation settle. The camera then moves right (182–191, state curve, motion blur) and the bands leave through the left. Once the move ends, the supplied phone rises the same way, and the QR glitches in over its screen: slices, a mosaic frame, then clean. |
| #1 Counter font | 277–306 | The counter now uses the same serif and glow as the big "400+" stat. The note says "300+"; "400+" is the only stat like that in the video. |
| #18 "So why is a…" | 307–373 | Copied from ref_type 1:02. A hard cut to flat white with one line of near-black serif at the ref's size. Each word arrives pale and soft on its VO frame and darkens and sharpens over 8 frames. The line drifts slowly left and ends on a hard cut. |
| #2 Voice-AI match cut | 390–468 | Straight fast switches, with no zoom and no flashes. |
| #3 Glass cards | 469–502 | The cards rise slower, one after another, with no bounce. They have no white border, and the big "Raising" is gone. |
| #4 Counters | 480–502 | All three amounts count up from $0. |
| #5 Company name | 469–502 | "ElevenLabs" now reads "XYZ COMPANY". |
| #6 Background | 469–523 | Plain white, with no blurred B-roll. |
| #19 Wispr | 503–523 | The dot-matrix animation and its font are gone everywhere. The camera moves right to the full official Wispr Flow logo (the bars plus "Flow"). |
| #8 Barrel to grid | 553–587 | "making the smarter move" fades out word by word. The card then zooms to fill the frame while its fisheye bulge flattens to nothing, and continues straight into the grid. |
| #7 Grid | 580–619 | The grid starts in its final state, with nothing popping, flashing or doubling. The camera travels right along an endless stream of clips while the caption above slides out to the left. |
| #9 $2B zoom | 620–642 | The zoom on the text is gone. |
| #10, #16 $2B type | 620–642 | Copied from ref_type 0:50, with sizes measured on the reference. The number scrambles through glyphs that step down into "$2B" under a heavy bloom, rising into place as it slows. The bloom then eases off. "valuation" blurs in tight under the number (its baseline is 92 px below the number's, as in the ref). The block keeps drifting up slowly and ends on a hard cut. |
| #11 HUD | everywhere | Every (x, y) HUD is slower and built point by point. A mark appears every 8 frames and fades in and settles over 6 frames on the enter curve. A link draws on (state curve) only once both of its points are there. Labels tick by a few units at a time. Nothing is linear except the slow dash march. |
| #12 Graph | 643–715 | The dot pattern and the dotted lines are gone, from the card and from the background. "Growth" is set in the caption serif and muted. The card is wider and the line runs close to its sides. The only dot is at the start of the line. The line is thinner (3.2 px at its widest) and tapers to a point at both ends; it's drawn as a tapered shape on every frame, not as a uniform stroke. |
| #13 Zoom jitter | 684–700 | The camera rides the head of the line, then pulls out to the whole card in one smooth move on the state curve. Nothing zooms back in after that. |
| #14 Canvas section | 700–779 | Replaced with a much simpler beat. The camera glides right once. The official Wispr Flow logo is waiting there. On "distribution" it moves left and the Doorlist wordmark joins it. On "complements" a thin hairline draws between them. Small muted "Distribution" and "Product" labels appear on their words. There are no nodes, packets or docking. |
| #20 Doorlist cards | 780–822 | Copied from ref_type 0:51 with four columns: a row of portrait cards on #111 rises into place on a long ease-out. Inside each card the picture switches every 2–3 frames, each card on its own beats, with one card holding still as in the ref. A small white star sits at the centre of each card, and it's black and white like the ref. The pictures are Doorlist's App Store screens, door scans, VALID screens, parties and campus crowds. The caption "That's exactly what [doorlist] is." sits above the cards, with the Doorlist text logo in place of the word. There's no big icon. |
| #15 Track | 823–889 | Same idea, new camera. It only ever moves right: each move is a state-curve glide with motion blur on top of a slow constant drift, so it never stops dead or jumps. There are no zoom bumps and no card flips. The clock now sits further along the same line, so the camera glides onto it instead of cutting, and then the tunnel pushes in. |
| #21 Team | 908–937 | The B-roll stays. The "Wispr × Doorlist" logo lock and all its impact (flash, halo rings, mosaic hits) are gone. The HUD tracks the team slowly, point by point. The caption "That Wispr is buying today?" is centred and copied from ref_type 1:24: serif at the ref's size, each word rising out of a blur as it's spoken, and the two halves drifting apart, faster and faster, until a hard cut. |

## Where v5 differs from the notes or references, and why

1. **#21 caption colour.** The 1:24 caption is white with a soft shadow. In the ref it's near-black on flat white, but here it sits on the team B-roll as the note allows, and dark text would disappear there. The font, size, entry, drift and hard cut follow the ref.
2. **#21 wording.** The VO says "the distribution Wispr is buying today". The caption reads "That Wispr is buying today?" as the note asks.
3. **#20 colour.** The cards are black and white to match the ref, so Doorlist's app screens lose their colour there.
4. **#12 "gap in the sides of the card".** Read two ways and both fixed: the card is wider (100 px from the frame edges, was 290), and the line runs closer to the card's sides.
5. **#14** is a new, minimal proposal. The note asked for something simpler but didn't specify it.
6. **Hard cuts.** The $2B shot, the card switch and the team caption now cut hard in and out, as the references do. The glitch exits and negative frames that were on those cuts (frames 642, 778–780, 800, 936–938) are gone.

## Sources

- **Logos:** the official Wispr Flow logo and Doorlist wordmark, rendered from the SVGs on the companies' own sites (wisprflow.ai, doorlist.app).
- **Wristbands, phone and QR:** your attached images. The haze on the ALL ACCESS band was removed and the QR was separated from the phone so it can glitch in.
- **Party clips:** Mixkit stock under the free Mixkit licence.

## Audio

The voiceover is the only audio. It runs through a compressor (−26 dB threshold, 2.5:1) and a true-peak limiter (−1.5 dBTP ceiling).
