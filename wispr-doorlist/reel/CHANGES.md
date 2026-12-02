# Wispr Flow × Doorlist v7: what changed

v7 works through all 15 notes from the fifth Frame.io review (f.io/Snt-18ci). The reviewed file was the v6 render. It also adds the RawCanvas logo in the top-left corner, switching between white and black depending on the screen.

The easing rules are the same as before:
- Things entering use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1).

Every curve is baked into keys every half frame. Linear timing is left only on continuous loops: the pinwheel spin, the waveform bars in the glass pill, the drifting colour orbs behind it, the HUD dash march and the map arcs.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, card, camera and logo segment is a named layer |
| Source assets | `source/`. New in v7: `logos/rawcanvas_wordmark_white.png` and `_black.png`; `textures/dotgrid_*.png` (the world-locked dot grids); `selects_v3/tanay_talk.mp4` (the hook's interview shot); 42 cut-out frames in `cutouts/hook6_frames/` |
| Generator | `.tesseract-work/tools/`: `build7.py` writes the actions and `make.py` assembles the .tsrct. Also: `make_dotgrid.py` (the textures), `vo_env.py` (the VO loudness that drives the pill's waveform) and `logo_schedule.py` (picks the logo colour per screen) |
| Notes | `.tesseract-work/review_v7_comments.txt`: the 15 notes as they appear on Frame.io |

## Every Frame.io note

Frames are at 25 fps.

| Note | Frames | What v7 does |
|---|---|---|
| #14 First two seconds | 0–56 | **A copy of ref_pacing 0:00–0:02.24, with our founder and in the serif (Newsreader SemiBold):** the mosaic resolves in steps (whole frame, then the person, then the jacket). White blocks hit the frame in the ref's order and positions, 2 frames on and 1 off. The name stacks top left ("Wispr" / "Flow") with the small line under it, which re-centres on every word. At 28–29 there is a white oval flash with ghost type. At 30–41 the card shrinks (88 % → 55 %, decelerating) while the type flips colour: black off the card, blue on it. At 39–41 a negative strip crosses the thirds, one frame each. At 41 there is a cut to Tanay's interview with dust specks drifting down. At 48 "that" replaces the line and orange dots scatter. At 54 an orange target ring locks onto the first letter of "students", and the letters turn solid left to right at 63–66 during a push-in. At 67–71 a whip carries us to the party shots. |
| #15 "It's called Doorlist" | 90–114 | **ref_type 0:53, one to one:** flat white, small serif words, the first ones grey and the last one dark, each arriving pale and soft and sharpening. B-roll cards slide in from beyond the right edge and decelerate into an overlapping two-column stack that keeps drifting up and to the left. The cards show the dorm party, the crowd with arms up, a house party on a balcony, a party under phone lights and the crowd from above. As the note suggested, the Doorlist phone preview sits on the left instead of text alone. The stack stays clear of the line of type. |
| #6 Background + bands | 160–211 | **Texture:** a dot grid in dark ink (20 %, 40 px apart, with a "+" mark every 200 px) is locked to the world. When the camera moves right, the grid travels with the bands and the phone, so the camera reads as moving, not the elements. The grey ground stays still. **Bands:** v6's one-by-one exit is reverted. All three bands now leave together with the camera move (183–193). |
| #7 Camera on the question | 307–373 | The screen starts zoomed in (150 %) on "So" and the camera follows the words to the right as they appear, easing back to a gentle 130 %. The follow is smoothed so the camera glides at an even pace instead of jumping word to word. The paper texture rides the same camera. |
| #1 Glass pill | 327–389 | The underlines are gone. On "dictation" a glassmorphic pill rises in under the word: frosted white glass with a white rim, a top sheen and a soft shadow, over drifting lilac and blue colour behind it. Inside, a 17-bar waveform moves with the VO's actual loudness, so it reacts to the voice. |
| #8 Transition | 371–389 | Rebuilt as a real transition, following ref_pacing 0:05.6–0:07 at about twice the speed. The sentence and the camera keep moving underneath, and the camera pushes in on the exit curve, so the outgoing shot never stops. A small square comes first, then a spinning star that opens into thin wavy petals, then thick petals spinning past the frame. A checker square opens at the centre. The next shot (NOVA-3) appears in negative through a window that grows from the checker into a band, then to full width, while the blades keep spinning over it and fade. The frame fills, and the cut at 390 flips it to positive. The vignette no longer pops at the start of the transition. |
| #2 Fisheye | 390–473 | A fisheye lens (native Fisheye, strength 45 of 100) sits over the whole match-cut montage. The captions stay flat. The WER chart that ends the montage carries the same lens and flattens it as it zooms out (#12). |
| #12 Zoom out to the cards | 458–494 | No hard cut. The WER chart zooms smoothly out into a rounded card on a plain dark page (463–476, as in ref_type 0:36). The camera then goes down the page (477–488, motion blur) to the three funding cards. The blurred stage behind them is gone; the cards keep their own frosted glass. Each card trails the scroll slightly (2 frames apart) and settles. The amounts count up as the cards land, on "money". The move right to the Wispr Flow logo is unchanged. |
| #5 Background B-roll | 553–589 | The blurred stage behind the white card no longer zooms. It is still. |
| #3 "smarter move" | 572–589 | A quick white flicker (85 % at 572, 30 % at 573). At 574 there is a cut to a closer framing (132 %) centred on "smarter move", which keeps pushing in a little (to 141 %). "making the" is left behind at the cut. "smarter" and "move" fade out as the card opens to the grid. |
| #4 Display captions | 643–797 | Every caption on the graph canvas is now display type: 112 px (emphasis 134 px), across the top of the frame. "Bold" here means presence, not weight, as the note said: same serif, same weight. |
| #9 #10 Dotted background | 643–797 | A very subtle white dot grid (13 %, 40 px apart) is locked to the canvas. It rides the ride, the pull-out, the glide and the tilt as part of the place. |
| #11 Dotted background | 780–828 | The same grid sits under the four columns. It arrives with the tilt, in the same phase as the grid above (no seam), and takes the punch-in and the whip. |
| #13 Clock colour | 857–889 | The clock is no longer golden. Its glow, numerals and rings take the ECG line's green (#46FF8C). The hands stay white for contrast. |

## The RawCanvas logo

- **Position:** the RawCanvas wordmark sits top left at x 56, y 48, above every layer, with no animation.
- **Size:** it is 30 px tall (226 px wide), not the house 60 px. The wordmark is 7.5 times wider than it is tall, so at 60 px it would be about 450 px wide and fight the type.
- **Colour:** white or black depending on the screen. `logo_schedule.py` measured the area behind it on a render without the logo, and picks black on light grounds (the white "It's called" page, the wristband ground, the paper question, the white card) and white elsewhere. A lone frame (a white flash or a negative) takes its neighbours' colour, and stretches shorter than 4 frames merge into the next one, so it never flickers. The switches are at frames 28, 41, 88, 115, 160, 211, 307, 390, 577 and 620.

## Where v7 differs from the notes, or had to choose

1. **#14, the founder.** The hook uses Tanay, as the earlier versions did: his cut-out on the card (0–41), then his interview close-up against the Wispr lilac wall (B35, 41–71).
2. **#15, the QR-scan card.** The phone-scan screen recording is a tall graphic on dark blue. Cropped to a landscape card it read as a dark slab, so party B-roll replaces it in the stack.
3. **#7, how far in.** The camera starts at 150 % and eases back to 130 %. The note said not to zoom too much, so it stays in the ref's sentence scale range.
4. **#1, where the pill sits.** It sits under "dictation", where the underline was, like Wispr Flow's own floating dictation bubble. The word stays in the sentence.
5. **#8, speed.** The ref's pinwheel takes about 30 frames. Here there are 18 between the end of the question and "voice", so it runs about twice as fast.
6. **#12, page colour.** The ref's page is white. Ours is near-black (#101012), because the glass cards are built for a dark ground and the shots on either side are dark. On white the cut in and out would flash.
7. **#4, "bold".** Read as bold in presence (large display type), since the note says "not the font weight". The weight is unchanged.
8. **#13, the hands.** The clock hands stay white so they still read against the green numerals.
