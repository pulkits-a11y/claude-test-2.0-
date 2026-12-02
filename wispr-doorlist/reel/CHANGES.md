# Wispr Flow × Doorlist v6: what changed

v6 works through all 23 notes from the fourth Frame.io review. The reviewed file was the v5 render.

The motion follows the same easing rules as v5:
- Things entering the screen use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1).

Three camera moves have curves of their own:
- The vertical tilt into the four columns: cubic-bezier(0.62, 0, 0.18, 1).
- The track glides: cubic-bezier(0.45, 0, 0.12, 1).
- The clock rings: cubic-bezier(0.55, 0, 0.25, 1).

Every curve is baked into keys every half frame. Linear timing is left only on continuous loops: the HUD dash march and the campus-map arcs.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, card, axis, HUD mark and camera is a named layer |
| Source assets | `source/`. New in v6: `textures/paper.png` (the paper ground behind "So why is a…") and `cutouts/hook6_frames/` (the new Tanay cutout, made by `hook_cutout6.py`) |
| Generator | `.tesseract-work/tools/`: `build6.py` writes the actions, `make.py` assembles the .tsrct, `hook_cutout6.py` cuts Tanay out, `make_paper.py` makes the texture |
| Notes | `.tesseract-work/review_v6_comments.txt`: the 23 notes as they appear on Frame.io |

## Every Frame.io note

Frames are at 25 fps.

| Note | Frames | What v6 does |
|---|---|---|
| #4 Hook footage and text | 0–38 | **Footage:** Tanay now comes from the Voice Summit stage camera (B32, 89.0 s). That shot is sharp, evenly lit and has no burned-in subtitles. He is cut out over Wispr lilac, in front of the giant Wispr symbol. **Text:** every line is centred and set in its final place. Each word appears on its VO frame and stays there. |
| #2 Camera motion | 39–89 | The type no longer moves; the camera does. The two party shots sit in one world, one above the other. The camera pushes in slowly on the first shot, then tilts down onto the second with motion blur, then pushes in slowly again. "students" builds from dots in the centre and stays put. |
| #20 "It's called" | 90–114 | "It's called" now sits as close to the phone on the left as "doorlist" does on the right (138 px from the phone's edge). |
| #21 HUD on the bands | 167–195 | Each band carries two quiet (x, y) pins in dark ink (58 %), joined by a dotted link. The marks arrive point by point and leave with their band. |
| #16 Band exits | 179–195 | The bands leave one by one, 4 frames apart, in the order they came in, on the exit curve. |
| #17 HUD on the phone | 200–210 | A box locks onto the QR code as it glitches in. Then a pin appears on the phone's top corner, with a dotted link between them (dark ink, 60 %). The HUD moves with the phone. |
| #5 400+ counter | 234–264 | "400+" counts up from 0 on "four hundred" and lands on "400+". The pop, glow, drift and collapse are unchanged. |
| #18 3,000,000 | 277–306 | The number sits on the vertical centre of the frame. "users" is bigger (84 px) and sits 40 px under the number. |
| #3 Flat frame | 307–373 | Both suggestions are in. **Texture:** a quiet paper texture replaces the flat white and slowly pushes in and drifts right. **Text animation:** a thin underline draws on under "dictation" (Wispr purple) and under "party app?" (Doorlist blue). |
| #6 Caption | 390–468 | The "voice AI industry" caption is gone. |
| #1 Card design | 469–506 | The v4 design is back: frosted dark glass cards over the blurred summit stage, white type, the thin border and the highlighted Series C card with its glow and sheen. The v5 changes you didn't take back stay: the cards rise slowly one after another with no bounce, every amount counts up from $0, the company reads "XYZ COMPANY", and the giant "Raising" stays out. |
| #7 Captions with the camera | 469–523 | Both captions are now part of the picture. "Or raising money" leaves with the cards. "just to keep up with" sits above the Wispr Flow logo and arrives with it as the camera moves right (495–507, motion blur). The logo sits on the blurred Wispr team. |
| #22 Axes and (x, y) lines | 643–715 | The card is gone. An X axis and a Y axis draw out of the start dot, which is now their origin. Small ticks land as each axis passes them, with arrowheads and small x and y labels at the ends. The (x, y) lines ride the head of the growth line: a dotted line drops to the X axis, a dotted line reaches back to the Y axis, and a pin carries an "x: … y: …" readout measured from the origin. They sit at 60 % and fade in on the enter curve. |
| #8 "Growth" | 643–715 | Inter SemiBold, tracked tight (−45), dimmer (32 %). |
| #23 HUD on the pairing | 756–797 | A pin over each logo, then a dotted arc between them that draws on above the pair (55 %). The marks move with the logos. |
| #9 Vertical camera | 774–800 | There is no cut any more. The pairing and the four columns share one dark ground, one screen apart vertically. The camera tilts down (774–796) on a smooth ease-in-out with a long settle, with motion blur. The logos and their caption leave upward. The caption and the four columns come up from below. Each column settles 2 frames after the one before it (follow-through). |
| #10 Doorlist flash | 806–808 | On "Doorlist", a one-frame white flash (75 %) and a cut to a closer framing (110 %). A lighter flicker (30 %) follows two frames later, then a slow push. |
| #11 Transition | 817–829 | One whip right (ease-in-out expo, motion blur). The four columns leave to the left and the track arrives from the right in the same move. The track keeps moving right, so the two shots read as one move. "Raising money" arrives with the whip. |
| #12 Track speed | 831–876 | Each glide takes 13–14 frames instead of 6–7, on a curve with a long deceleration tail, so the slowing-down part lasts longer. The slow constant drift underneath stays. |
| #13 Line and circle | 856–889 | The ECG line stops just after the AI Pin; it no longer runs on to the clock. The green ring around the clock is gone. |
| #19 Clock | 870–889 | **Hands:** thin arrows (2.6 px minute, 4.2 px hour), each with a notched arrowhead, a short counterweight tail and a soft shadow, on a small hub. **Tunnel:** the three numeral rings now push out at their own speeds, one after another, outermost first (+26 %, +16 % and +8 %), each with a slight counter-turn of its own. This rides on the clock's single push. The curve is ease-in-out (nothing linear), and the effect stays subtle. |
| #14 "for a year or two" | 870–889 | Four spots on the corners of a square (660 px a side) around the clock. The words appear top left ("for a"), top right ("year"), bottom left ("or"), bottom right ("two"), each on its VO word. |
| #15 Map flicker | 932–940 | On "today", the white silhouette of the US (the next shot's map with every dot lit) flashes for one frame over the team. The shot returns to the team, cuts to the map at 938, and the white silhouette flickers once more over the map at 940 before it settles. |

## Where v6 differs from the notes, or had to choose

1. **#1, what "revert" covers.** The note takes back the style and the plain background, so the cards, glass, white type, border, highlight and blurred stage are back. The motion and content changes from v5 stay: the slower rise with no bounce, the counters from $0 and "XYZ COMPANY". The giant "Raising" stays out, because v5 removed it on its own note.
2. **#15 flicker order.** Read as: flicker, back to the team, switch to the map, flicker again.
3. **#14 overlap.** As the tunnel pushes in, the Roman numerals pass behind the corner words for a few frames. The words stay on top with a soft shadow.
4. **#9 timing.** The tilt starts at 774, just after "product", so the cards are in place before "Doorlist" (806). "That's exactly" is spoken while the caption is still rising into frame.
5. **#4 framing.** Tanay is seated in the new footage, so his knee and the hand resting on it are in frame at the bottom of the hook.
