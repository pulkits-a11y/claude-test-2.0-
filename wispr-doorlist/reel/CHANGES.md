# Wispr Flow × Doorlist v4: what changed

v4 is a rebuild from the second Frame.io review (15 notes), plus two requests made during the work. First, the HUD pattern from ref_type (dotted orbits with arrowheads, corner brackets, square markers, "x: 0  y: 742" labels) appears across the video. Second, fast pacing everywhere, above all in the hook.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: one tile per cut, found by scene detection on the render |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, card, HUD mark and camera is a named layer |
| Source assets | `source/`: footage selects (`selects_v3/`, 25 fps, 0.4 s handles), hook cutouts, QR image, fonts (Inter, Newsreader, Anton, Bebas Neue), VO |
| Generator | `.tesseract-work/tools/`: `clips3.py` cuts the selects, `build4.py` writes the actions, `make.py` assembles the .tsrct |

## Motion

Every important move has a baked motion curve: keys every half frame, computed from the curve. The curves are:
- overshoot twice;
- anticipation;
- squash and stretch (the width and height trade so the area stays the same);
- expo in-out camera whips that pull out mid-move.

Nothing important moves on a linear or stock ease. The camera moves (the wristband shot, the 25.7–31.2 s canvas, the 33 s track) run on one camera group, with motion blur.

## Every Frame.io note

| Note | Frames (25 fps) | What v4 does |
|---|---|---|
| #3 Hook | 0–45 | **Zoom:** the zoom-out on Tanay is rebuilt as a stretch zoom, non-linear and much faster. It starts at 262 % squashed wide, then stretches tall. It overshoots twice and settles by frame 12, with a hard punch on "just". **No gap:** Tanay's layer is masked to the card, so his video never pulls away from the edge of the background. **Type:** "Wispr" and "Flow" are 230 px and land on their words. The sub-lines are 100 px. The title turns blue on the card and black off it as the card shrinks. **Pace:** the mosaic steps are cut to 2 frames each, the glitch blocks hop every 2 frames, and the party montage cuts every 4–8 frames with flashes. "use to get into parties" is set large at the bottom left. |
| #4 Doorlist reveal | 90–115 | **Phone:** it's 140 % larger and rises to the centre of the frame. **Captions:** "It's called" comes in word by word from the left as the VO says it. **Logo:** the Doorlist app icon, not typed text, lands on the right with a flare and a halo ring. |
| #1, #2 Wristbands → QR | 160–211 | One continuous 3D graphic with no cuts. The camera moves over the three wristbands as they sweep in on 3D arcs, then dives into them. They tilt flat and a Doorlist QR code flips up out of them. The QR shrinks into the phone's scan screen, while the green VALID card and the app screen swing in on either side. |
| #14 Users | 277–306 | The counter shows the full number, 0 → 3,000,000, then a "+" pops on. The note says "3,000,000M+", read here as three million. |
| #5 "So why is a" | 307–328 | **Font:** Anton, a heavy condensed sans, in near-black. **Background:** the light grey hook ground with its white oval. **Timing:** each word slams in on its VO frame with an overshoot. |
| #6 Voice-AI B-roll | 390–469 | A match-cut montage. Fourteen centred titles from the voice-AI ads are aligned to the same centre and size, and cut every 3 frames. Subtle flashes alternate on the cuts. Then come a GPU, a server fan wall and two accuracy charts. |
| #7 Funding | 469–524 | One continuous graphic taken from ref_type's card shots. ElevenLabs' three funding cards rise from below in 3D with frosted glass: Series A $19,000,000 (2023), Series B $80,000,000 (2024), Series C $180,000,000 (2025). The Series C card counts up under a glowing "Raising". The whole stage then swings out left as the Wispr team swings in from the right, and a dot-matrix "Wispr" resolves over them. |
| #15 Distribution | 579–620 | The polaroids are gone. A grid of fast video tiles doubles on the plain page: 1 → 2 → 4 → 8 → 16 → 32 tiles. The tiles are Doorlist's own world: parties, door scans, VALID screens, campuses, aerials. |
| #8 $2B | 620–643 | **Background:** a moving shot of the Wispr office with a slow push. **Type:** "$2B" holds from the first frame with no opening animation, and "valuation" is bigger. **Captions:** "At Wispr's size" is deleted. |
| #9 Canvas | 643–780 | One canvas with no cuts. **Chart:** the camera starts tight on the growth line and rides its head up the chart as it draws, then pulls out to the whole card. **Moves:** it whips to the Wispr Flow node (product), then down the link to the Doorlist node (distribution), where the node grid lights up. Then it pulls out as the two nodes dock together. Each move uses motion blur, an expo curve, a mid-move zoom-out and an overshoot-twice landing. |
| #10 Doorlist logo | 801–823 | Taken from ref_pacing 0:25. Light streaks trace the Doorlist glyph stroke by stroke. Then the real icon resolves with a light sweep, a halo ring and a HUD orbit. |
| #11 Competitor B-roll | 823–870 | The B-roll no longer plays one clip after another. It's one tracking shot along a heartbeat line: the camera travels past the Cartesia card, The Verge story and the Humane AI Pin card. The line spikes at the Pin on "alive", then the camera pushes into the clock tunnel. |
| #12 Team and logos | 908–938 | The Wispr symbol and the Doorlist icon fly in from opposite sides in 3D. They're bigger, with anticipation and motion blur. They lock together with a flash, a "×" and two halo rings, while HUD brackets track the team. The shot opens with two mosaic hits. |
| #13 Drones | 938–963 | The drone show is replaced with a callback to the US campus map. Dotted arcs fan out from UVA to campuses across the country, and each campus pings as its arc lands, for "will keep paying off". |

## HUD pattern (request during the work)

Dotted elliptical orbits with arrowheads, dotted links that draw on, corner brackets with a centre dot, square markers, and ticking "x: N  y: N" labels. They appear on:
- the UVA aerials;
- the campus aerials and crowds;
- the GPU shot;
- Tanay on stage;
- the $2B office;
- the growth chart and both canvas nodes;
- the Doorlist icon;
- the Humane AI Pin and the track;
- the graduates;
- the team (brackets tracking faces).

## Where v4 differs from the notes or references, and why

1. **"3,000,000M+"** is shown as "3,000,000+". "M" after the full number would read as three trillion.
2. **Logo.** No Wispr or Doorlist logo file was supplied. The Wispr symbol is redrawn from the B05 footage, and the Doorlist icon is redrawn from the app (B06). Every frame still has an empty `LOGO` layer at the top left.
3. **Runtime** is unchanged: 39.52 s (988 frames), following the processed VO.

## Audio

The voiceover is the only audio. It runs through a compressor (−26 dB threshold, 2.5:1) and a true-peak limiter (−1.5 dBTP ceiling).
