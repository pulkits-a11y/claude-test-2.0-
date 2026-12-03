# Wispr Flow × Doorlist v10: what changed

v10 works through all 25 notes from the eighth Frame.io review (f.io/QKsmxITw). The reviewed file was the v9 render.

The easing rules are the same as before:
- Things entering use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1).

Two v10 moves have their own curves, as the notes asked for non-linear speed:
- The zoom into the Doorlist wordmark uses (0.7, 0, 0.2, 1): it builds, rushes, then lands.
- The dive into the pill uses (0.6, 0, 0.12, 1): a long tail with no dead stop.

Every curve is baked into keys every half frame. Linear timing is left only on continuous loops: the pill's live waveform, the colour orbs, the HUD dash march and the map arcs.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, window, camera and logo segment is a named layer |
| Generator | `.tesseract-work/tools/build10.py` writes the actions and `make.py` assembles the .tsrct. `clips3.py` cuts the footage selects; v10 adds `grads_lawn` (B49 at 79.2 s) |
| Backgrounds | `source/backgrounds/`: `hookbg.png`, `QRcode.png`, `dictation.png` and `distribution.png`, the four images supplied with this review, at 1920×1080 |
| Mattes | `source/mattes/`: the two person mattes for the hook flicker, made by `.tesseract-work/tools/person_matte.py` |
| Notes | `.tesseract-work/review_v10_comments.txt`: the 25 notes as they appear on Frame.io |

## The four backgrounds

They arrived as four images without names. I matched them to the notes in the order the notes name them:

| Image | Used as | Where |
|---|---|---|
| Window-frame shadows on a warm wall | `hookbg.png` | Hook, behind the card (30–66) |
| Dappled leaf shadows on warm beige | `QRcode.png` | Wristband/phone insert (157–210) |
| Soft diagonal light on a warm wall | `dictation.png` | The question (307–389) and the three-video page (469–523) |
| Blind-slat shadows | `distribution.png` | The barrel card and the page under the grid (553–619) |

If any of them is in the wrong place, swapping it is one file rename in `source/backgrounds/`.

## Every Frame.io note

Frames are at 25 fps. Notes on the same moment are grouped together.

| Note | Frames | What v10 does |
|---|---|---|
| #23 Hook background → hookbg.png | 30–66 | The light page behind the card is now `hookbg.png`, full frame. The card, Tanay's cut-out and "students" sit on it unchanged. |
| #1 No slide; the white silhouette flicker from the end | 64–70 | The whip from the card to the party is gone. It is now the same idea as the end flicker: one frame (64) of the party's people as a pure white silhouette on black, then the card for two more frames, a hard cut to the party on 67, and one more frame (69) where the club's people flash white over their own shot. The silhouettes are real person mattes of the next shot's exact frames, not drawn shapes (see "Where v10 had to choose", 7). The letterbox bars now cut in with the party instead of sliding. |
| #2 Zoom into Doorlist, motion blur, non-linear | 104–114 | After the wordmark pops, the camera zooms into it: 100 → 300 % over 104–115 on cubic-bezier(0.7, 0, 0.2, 1). The wordmark slides to the centre as the camera closes in, with motion blur all the way. The room and the type ride the same camera, so the door shot and the wordmark move as one. |
| #5 The old slide transition into the graphic | 157–161 | The lawn shot and "of Virginia," whip out left while the wristband insert whips in from the right: the same 4-frame expo whip as before, with motion blur. |
| #24 Background → QRcode.png | 157–210 | The insert's ground is now `QRcode.png`. |
| #16 Cinematic insert | 157–210 | The insert is now graded as a shot from the same film. Black letterbox bars at the top and bottom. The three bands are unchanged in colour, texture, type, icons and serials, level and evenly spaced. Each band casts two real shadows onto the ground: a tight contact shadow and a soft long one, falling down-right from warm light at the top left. A subtle fisheye, fine film grain, a slight desaturation, a warm grade and a light edge darkening (30 % at the very corners). The title stays black and centred, one step smaller (92 → 80 px, emphasis 120 → 104 px). Nothing decorative is added, and the small HUD callouts that sat beside the bands and the phone in v9 are gone, so it reads as a shot, not a slide. |
| #15 Black bars + subtle fisheye through the whole graphic | 157–210 | The bars and the fisheye run from the whip-in to the cut at 211, phone included. |
| #3 Only the bands glitch | 188–192 | The glitch is now on the bands and the phone only. The caption is outside the glitch and swaps to "for **QR codes**" word by word with its normal animation. |
| #25 Box flare, no rounded corners, much faster (whole video) | all captions | Every emphasis flare is now a square-cornered box and lasts one frame, on the word's first frame. |
| #4 Remove the line over the QR | 200–210 | The scan beam is gone. |
| #19 Warmer B-roll behind the counter | 264–306 | The crowd shots behind the 3M counter have a warmer grade: Primary Grade temperature +0.4, tint −0.06. |
| #14 The opening animation from 0:22 | 305–322 | The cut into the question now uses the 0:22 opening. A mosaic frame (305), a blue-negative frame with an orange tint (306), then over the blurred, warm last crowd shot the barrel card opens from a thin band (307–313, enter curve). It then grows past the edges of the frame (315–322, state curve), so the question's page fills the screen. |
| #20 Background → dictation.png | 307–389 | The question's page is now `dictation.png`, locked to the camera so it moves with it. |
| #7 Bars start before the camera stops | 372–389 | The dive into the pill no longer stops. It is one long move to the cut (372–390, zoom in log space on cubic-bezier(0.6, 0, 0.12, 1)). The bars start growing at 380.5, while the camera is still rushing in, so there is no pause between the camera and the bars. |
| #6 Faster, non-linear bars with glow | 380–389 | The bars grow on a fast pop curve (0.16, 1, 0.3, 1) in 3.5 frames, staggered out from the centre. Then they close the gaps on a snap curve (0.65, 0, 0.35, 1) in 3.5 frames. Each bar has its own glow: a tight white core and a wider lilac glow. The frame darkens into the cut on the exit curve. |
| #21 Background → dictation.png | 469–523 | The three-video page is now `dictation.png`. It scrolls up with the page at 30 % of the page's speed (parallax), with motion blur. |
| #22 The white part → distribution.png | 553–619 | The barrel card's white is now `distribution.png`, masked to the barrel shape, and it stays on as the card zooms to fill the frame, so the grid sits on it. The image grows with the card, so the texture never jumps. |
| #10 Remove the dotted lines | 643–716 | The dotted background and the two dotted tracking lines (the drop and reach lines to the axes) are gone. The pin and its x, y readout still ride the head of the line. |
| #11 Remove the dotted pattern | 716–829 | The dotted pattern is gone from the pairing and from the four columns below it. **Added beyond the note:** the same faint dot grid on the clock track (823–889) is gone too, so the canvas, the columns and the track are one plain ground. |
| #17 Warm grade on both B-rolls | 700–779 | The Wispr Flow window and every clip in the Doorlist window have the same warm grade as #19. |
| #12 Remove the arrow and its end dots | 716–753 | The HUD link between the two windows is gone: the dotted arrow, its chevrons and the pins with dots at both ends. What stays is the x, y readout and the corner-only brackets of the target lock. |
| #18 Not black and white | 780–828 | The black-and-white filter is gone from all four columns. They play in colour. |
| #8 "a year or two" fills the gap between the line and the clock | 881–889 | The caption is one line from the end of the green line (x 245) to just short of the clock's outer ring (x 1108). It is 150 px, with "year" at 190 px, and sits on the line's level (baseline y 1000). The line runs into the words and the words run into the clock. Nothing sits around the clock any more. |
| #9 Dots form before the shot; the US forms as it arrives | 924–948 | Both white flashes are gone. Over the team shot, white dots start to appear one by one across the frame from 924. From 929 they fly in on the state curve, each drawn as a short streak of its last quarter frame (motion blur). They land 937–944, so the US takes shape as the map shot arrives at 938. The rest of the grid then fills in under them as they dim into it. The campuses light up from 942, the UVA node pops at 943 and the arcs fan out from 944. |
| #13 A relevant last B-roll | 963–987 | "for years to come" is now UVA's graduating class walking down the Lawn toward the camera (B49 at 79.2 s, Final Exercises). The night shot of the Lawn is gone. It comes from the same commencement as the shot that opens this scene (890), so the scene starts and ends with the graduates. |

## Where v10 had to choose

1. **The four images.** They came without file names, so I matched them to the notes in the order the notes name them (see the table above).
2. **#1, which flicker.** "The same white flicker silhouette glitch transition … at the end" is the v9 map flicker: a one-frame white silhouette, a cut, then one more white frame. #9 removes that flicker from the end. The hook keeps the same rhythm, but its silhouettes are the party's people, since the next shot there is the party.
3. **#14, "the opening animation which is on 0:22".** At 0:22 (frames 551–559) the cut has a mosaic frame, a blue-negative frame with an orange tint, and then the barrel card opening over the blurred last shot. I used all three. Because the question needs the full screen, the card then keeps growing until it fills the frame.
4. **#10, which dotted lines.** At frame 698 there were two kinds: the dotted background and the two dotted tracking lines. Both are gone.
5. **#8, the caption's height.** "Fill the distance between the clock and the line" is read as filling it horizontally, on the line's own level, so the line, the words and the clock read left to right as one row.
6. **#13, the B-roll.** The graduating class on the Lawn fits "for years to come": the next students, on the campus the story is about. The other options were the Rotunda drone shot (already used earlier) and more party crowds (off-message for the line).
7. **#1, how the silhouettes are made.** Tesseract's own Person Matte effect downloads its segmentation model the first time it renders. This container's HTTPS proxy blocks that download, because the CLI only trusts its own certificate list. So the two mattes, one per flicker frame, were made with MediaPipe's selfie segmentation model from the same source frames and imported as images. On a machine where the CLI can reach its model server, `NATIVE_MATTE=1 python3 build10.py` switches both flickers back to the native effect.

## The RawCanvas logo

It stays top left (x 56, y 48, 30 px tall). Its colour was re-measured on a v10 render without the logo, because several grounds changed: the hook is on `hookbg.png`, S3 is darker with bars, S5 opens on footage, and S8's card is `distribution.png`.

It is white on the dark grounds and footage. That includes:
- the hook card, where the corner behind the logo falls in the window-frame shadow of `hookbg.png`
- the wristband insert, where the logo sits on the black letterbox bar

It is black on the light grounds:
- the question on `dictation.png` once its page fills the frame (318–386)
- the three-video page on `dictation.png` (467–523)
- the grid on `distribution.png` (584–619)

The colour switches at frames 318, 387, 467, 524, 584 and 620.

One switch is set by hand. The grid's ground measures 0.46 luminance, just under the script's 0.5 threshold, so the script picked white, but black has about five times the contrast there. The override is in `logo_schedule.py`.

## YouTube (v9 note #2, still open)

YouTube's bot check still blocks downloads from this cloud container ("Sign in to confirm you're not a bot"). I did not try to get around it.

To use the funding videos below, attach the files or drop them into `source/broll/`. Swapping each one in is one line in `clips3.py`.

These three would fit best:
- **Deepgram:** "Deepgram Raises $130M Series C" — https://www.youtube.com/watch?v=iminWJmFiEU (79 s, a voice company)
- **ElevenLabs:** "We raised $500M at an $11B valuation" (Series D) — https://www.youtube.com/watch?v=6s4Ab_8SCaQ (106 s)
- **Solve Intelligence:** "$40M Series B" — https://www.youtube.com/watch?v=QlATkbNXWAE (114 s)

Alternatives:
- Vizcom, "$27M Series B" — https://www.youtube.com/watch?v=icDdNswZn7Y (62 s)
- Corgi, "Raises $108M" — https://www.youtube.com/watch?v=0cqoT-ZyVGA (46 s)
- Letter AI, "$40M Series B" — https://www.youtube.com/watch?v=Do2P-KfD-0M
- CNBC, "AI startup Sierra raises at $4.5 billion valuation" — https://www.youtube.com/watch?v=ZRPtjagxBS0
- Bloomberg Technology, "AI Startup Cognition Raises $1 Billion" — https://www.youtube.com/watch?v=VuyOy5WN980
