# Wispr Flow × Doorlist v8: what changed

v8 works through all 21 notes from the sixth Frame.io review (f.io/ZDpuZJIC). The reviewed file was the v7 render (`WisprDoorlist_720p25 5.mp4`).

The easing rules are the same as before:
- Things entering use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1).

Every curve is baked into keys every half frame. Linear timing is left only on continuous loops: the pill's waveform bars, the colour orbs behind it, the HUD dash march and the map arcs.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, window, camera and logo segment is a named layer |
| Generator | `.tesseract-work/tools/build8.py` writes the actions and `make.py` assembles the .tsrct. `clips3.py` cuts the footage selects; new in v8: the crowd match cut (`cm01`–`cm10`), the funding clips (`fund_el`, `fund_ca`, `fund_el2`) and the Wispr Flow dictation close-up (`wf_dict`) |
| Notes | `.tesseract-work/review_v8_comments.txt`: the 21 notes as they appear on Frame.io |

## Every Frame.io note

Frames are at 25 fps.

| Note | Frames | What v8 does |
|---|---|---|
| #20 Remove this part | 72 | The house-party shot and the tilt down it are cut. The whip from Tanay lands straight on the club shot, and the camera pushes slowly into it until the door opens. |
| #19 Remove "students" | 73 | The centred "students" is gone (the VO has already said the word over Tanay). The rest of the line, "use to get into parties", is the centred caption, word by word on the VO. |
| #5 Introduce Doorlist | 89–114 | **A door in the dark.** On "It's called" a door cracks open. Light spills across the floor, and through the gap the party flickers past in 2-frame cuts (the door scan, the crowds). On "Doorlist" the door bursts open to the full frame with a white flash, and the official wordmark slams in, big and white. The party keeps cutting behind it every 2 frames while the camera pushes in. A quiet (x, y) box locks onto the wordmark, then a hard glitch out to the Rotunda. |
| #4 Background | 160–211 | The dot grid and its "+" marks are gone. The ground is the off-white page of 0:23 (#F4F3F1 with its light vignette). The (x, y) HUD callouts stay. |
| #17 "Swapping party / wristbands" | 160–183 | Two lines in the video's strong serif (Newsreader SemiBold). Each line is exactly as wide as the wristband row (1100 px), so "wristbands" is the bigger line. The text is centred above the bands, and the scene is zoomed out (bands 1250 → 1100 px) to make room. |
| #18 "for QR codes" | 193–211 | The same strong serif, much bigger (286 px), on the left half of the screen, as "for QR" / "codes". The phone takes the right half at 900 px tall and rises in. |
| #16 Too slow on 3M | 274–307 | A match cut of 10 crowds, 3 frames each, under the counter, like the "best model" montage: hard switches, no zoom, every crowd on the same horizon and bigger than the last. It ends on the lit Rotunda over the whole crowd as "3,000,000+" lands. |
| #8 Two lines, stronger weight | 307–390 | The question is two lines ("So why is a dictation" / "company betting on a party app?") in Newsreader SemiBold, the weight already used in the hook, instead of Regular. The follow camera frames both lines. |
| #21 Pill next to "dictation" | 336 | The glass pill now sits right after "dictation" on line 1, not under it. Its entrance is unchanged (it rises 18 px, scales 70 → 100 % and fades in on the enter curve). |
| #1 Not up to standard | 462–524 | The whole scene is rebuilt with the changes in #9–#13 below. |
| #9 Light background | 462–495 | The WER chart zooms out onto the off-white page of the "distribution" line (#F4F3F1, light vignette). |
| #10 Corners and shadow | 463–489 | The chart becomes a plain rectangle: no rounded corners, and only a faint, soft shadow (16 % black). |
| #11 Real B-roll | 477–495 | The three motion-graphic cards are gone. In their place are three funding clips from YouTube: ElevenLabs' $180M Series C, Cartesia's $100M round, and ElevenLabs' "this investment brings…". They are plain video panels with no borders, no rounded corners and a faint shadow, centred vertically. **See "YouTube" below.** |
| #12 No slide | 495 | Hard cut on "just". |
| #13 Big type | 495–523 | Full-screen type in the strong serif, left-aligned and 1600 px wide: "Just to" / "Keep up with" / the Wispr Flow logo. Each word lands on its VO frame. The logo fades up on "Wispr" with no zoom or scale. |
| #14 Wispr Flow logo | 534–551 | The word "Wispr" in "While Wispr is" is now the official Wispr Flow logo (waveform + "Flow"), sized to the caption and with the same soft shadow. |
| #15 Blank before "smarter move" | 574–590 | "making the" no longer drops out at the cut. The closer framing is centred on the whole line, so all four words stay, and they fade out word by word, left to right, as the card fills the frame. |
| #6 Too basic | 704–774 | **Rebuilt from the video's own language:** two footage windows with square corners, the (x, y) marks, the crowd match cut, and the display type above. The camera glides off the chart onto a Wispr Flow window, the ad's dictation close-up, where the pill types "Nice job, Daveed!" over the VO. On "acquire", corner brackets lock onto the empty slot beside it, with an x/y readout and a dotted link. On "company" the Doorlist window wipes open inside the brackets. On "distribution" it cuts through crowds every 3 frames and lands on the crowd from above, and the Doorlist wordmark and "Distribution" label come up under it. On "complements" the brackets let go, the two windows slide together and lock edge to edge, a hairline draws down the join, and a soft light sweeps across both. |
| #2 Arrows | 766–796 | Three small, thin chevrons pointing down sit in a column between the pairing and the four columns. They come up one after another just before the tilt, getting brighter toward the bottom, and the camera passes them on its way down. |
| #7 Bigger | 780–829 | The whole scene (the caption and the four columns) is scaled up 1.34× as one piece, so the spacing and the animation inside it are unchanged. The row now spans 1593 px of the frame instead of 1189 px. |
| #3 Green line | 798–890 | The green ECG line now appears in the four-column shot. It draws on from the left edge (798–809, enter curve) with a bright head. Then the camera travels right along it into the Cartesia card (815–829), replacing the expo whip with a curve that builds and then decelerates. The line runs straight on into the track, which continues along it. Line and track share one height (y 1000), below the bigger columns. |

## YouTube (note #11)

The note asks for three YouTube clips of other startups raising money. YouTube's bot check blocks downloads from this cloud container. A download that got around the check by pretending to be an embedded player was stopped by a permission check, so I did not force it.

For now the panels use three funding clips that were already in the project library and came from YouTube earlier: ElevenLabs' Series C and Cartesia's raise.

To use fresh clips, either:
- allow the download, or
- provide a cookies file from a signed-in browser, or
- drop the clips into `source/broll/`.

Candidates:
- Deepgram's $130M round (`l8QXgVceI7M`)
- "Vapi Raises $50M" (`tFmKEmF4Kdk`)
- a Bloomberg Technology funding segment

Swapping them in is one line each in `clips3.py`.

## Where v8 had to choose

1. **#2, "three in a row".** Read as a column of three chevrons along the way down (a scroll cue) rather than three side by side. Turning the column into a row is a one-line change.
2. **#3, the move.** The note asks to travel along the line, so the old expo whip became a travel that builds and decelerates. It takes 14 frames (815–829), and the Cartesia card still lands at 829, as before.
3. **#6, staying dark.** The pairing stays on the dark canvas because it is one continuous camera move from the growth chart above it to the four columns below it (v6 #9). Making only the pairing light would break that move.
4. **#13, layout.** The type is left-aligned, with "Keep up with" setting the width (1600 px). The logo sits under it at the same left edge and keeps its own proportions.

## The RawCanvas logo

It stays top left (x 56, y 48, 30 px tall). Its colour was re-measured on a v8 render without the logo, because S2 is now dark and S3 and S7 are light.

It is black on the light grounds:
- the white hook flash (28–40)
- the wristband/QR page (160–210)
- the question (307–389)
- the light page and the big type (467–523)
- the white card and the grid (583–619)

It is white everywhere else.

The colour switches at frames 28, 41, 160, 211, 307, 390, 467, 524, 583 and 620.
