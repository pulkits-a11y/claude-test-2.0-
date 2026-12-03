# Wispr Flow × Doorlist v9: what changed

v9 works through all 17 notes from the seventh Frame.io review (f.io/1f42MgFc). The reviewed file was the v8 render (`WisprDoorlist_720p25 6.mp4`).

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
| Generator | `.tesseract-work/tools/build9.py` writes the actions and `make.py` assembles the .tsrct. `clips3.py` cuts the footage selects; in v9 the three funding clips are 52 frames long, so they play to 524. `hook_cutout6.py` now cuts 67 frames of Tanay (it was 41) |
| Notes | `.tesseract-work/review_v9_comments.txt`: the 17 notes as they appear on Frame.io |

## Every Frame.io note

Frames are at 25 fps. Notes on the same moment are grouped together.

| Note | Frames | What v9 does |
|---|---|---|
| #10 Keep the previous part going, remove the Tanay footage | 30–71 | The card on the light page no longer cuts to the interview at 41. It runs on to the whip at 67, and Tanay's cut-out keeps playing on it until his shot ends. The card keeps shrinking a touch (55 → 52.5 %, state curve), so the shot never freezes. The interview footage, the dust and the push-in on it are gone, along with the negative strip that cut into it. "students" now forms on the page: orange dots, the target ring, then letters that turn solid left to right. The letters are white where they cross the card and black on the page. The page, the card and the word whip out together onto the party. The letterbox bars now arrive with the party. |
| #17 Stay in the door shot, move the camera right, the logo pops on "Doorlist" | 90–114 | The door opening is unchanged up to "Doorlist". There is no burst and no B-roll behind the logo any more. The camera trucks right by 230 px (96–110, state curve), so the whole room, the door and "It's called" slide left and open space beside the door. On "Doorlist" (101) the official wordmark (the word only, no icon) pops up there: it fades in, scales 84 → 100 % and rises 28 px on the enter curve, with a soft glow from the door light. It is part of the room, so it settles with the camera. Through the gap the party cuts every 2 frames until "Doorlist", then every 4 frames as the camera settles. The glitch out to the Rotunda is unchanged. |
| #1 Amateur / basic | 88–114 | Covered by #17: the B-roll-and-logo shot it marked is gone. |
| #16 Font of "Swapping party wristbands" | 160–189 | The line is now set exactly like "making the smarter move": Newsreader Regular, 92 px, with the emphasis word ("wristbands") at 120 px and the same pill flare. It is one centred line above the bands, word by word on the VO. |
| #15 The bands glitch into a landscape phone with the QR glitch inside | 188–210 | On "for" the bands twitch (188), slice apart with an RGB split (189), and flicker-swap frame by frame with the phone: phone 190, bands in coarse pixels 191, phone 192. From 192 the phone stays. It lies in landscape where the bands were (1000 × 500 px; the bands spanned 1100 × ~450), lands a touch big and settles on the enter curve. The caption swaps with it to "for **QR codes**" in the same style. **Inside the phone:** on "QR" the screen wakes to Doorlist blue and the QR card glitches in (slices, a dropped frame, coarse pixels, slices), then lands with a flash of screen light. A quiet (x, y) box locks onto it. **Added beyond the note:** the Doorlist wordmark sits on the left of the screen, and on "codes" a blue scan beam sweeps down the QR. Then a white check badge pops on the right and its tick draws on. |
| #14 Remove the camera move | 189–210 | The camera move to the "for QR / codes" screen is gone, and so is that screen. Nothing in the scene moves the camera. |
| #4 Amateur | 160–209 | The scene is rebuilt as in #16, #15 and #14. |
| #11 The question's previous weight | 307–389 | The question is back to Newsreader Regular (400) from SemiBold (600). Nothing else about the type changed: same size, the same two lines, the same pill. |
| #8 Replace the transition | 372–389 | The pinwheel is gone. The new transition comes from the product. The camera dives into the glass Wispr pill beside "dictation" (372–382, zoom in log space so the dive is even), and the sentence flies out of the frame. From 382 the camera is still and the pill's own live waveform bars break out of the glass into a waveform as tall as the frame. They appear on "Because", staggered outward from the centre, and more bars join outside the pill. Then the bars widen until the gaps close while the frame darkens (386–389), and the cut lands on the dark NOVA-3 shot (390). |
| #5 Amateur | 311–380 | Covered by #11 and #8. |
| #6 Caption locked under the 3 videos | 469–523 | The caption is part of the page now. It sits under the three videos (screen y 905 once the page has scrolled), locked to the page with no drift. It rides the scroll in with the videos and never moves on its own. It pops up word by word on the VO: "Or **raising** money", then "just to keep up with [Wispr Flow logo]" in the same place. "Or" and "raising" pop while the page is still scrolling, as the note allows. |
| #9 Remove the big type; hold the 3-video screen | 495–523 | The full-screen "Just to / Keep up with / Wispr Flow" shot is gone. The three-video screen holds still to the cut at 524 (its slow push-in was removed too). The clips play through: each is now 52 frames long. |
| #3 Amateur | 497–520 | Covered by #9. |
| #2 Different funding videos | 477–523 | **See "YouTube" below.** The ElevenLabs panel now starts at 5.0 s of its source, so it shows the "$180 million Series C" and "tripling its valuation" captions instead of a title card. |
| #12 Stop the camera at 868; no clock zoom | 862–889 | The last glide of the track now comes to rest where the camera was on frame 868: the end of the green line on the left, the clock on the right. It lands on the long-tail curve by 872, the slow drift stops with it, and the camera stays still until the cut, so there is no motion blur. There is no push into the clock, no spin and no ring tunnel: the clock stays at 70 %, and only its hands keep turning slowly. |
| #13 "a year or two" in the drawn box | 874–889 | "a **year** or two" sits in the box drawn on the note (bottom centre, x ≈ 1080, y 945), word by word on the VO, once the camera has stopped. The four-corner layout is gone. "for" (870) is not captioned, as the note asks for "a year or two". |
| #7 Remove the map tilt | 932–962 | The map's rotation (−1.5° → 1°) is gone, and so is the matching tilt on its two flicker frames. The slow push-in stays. |

## YouTube (note #2)

YouTube's bot check still blocks downloads from this cloud container ("Sign in to confirm you're not a bot"). I did not try to get around it.

The note allows links instead, so here are funding videos to download. To use them, attach the files or drop them into `source/broll/`. Swapping each one in is one line in `clips3.py`.

These three would fit best:
- **Deepgram:** "Deepgram Raises $130M Series C" — https://www.youtube.com/watch?v=iminWJmFiEU (79 s, a voice company)
- **ElevenLabs:** "We raised $500M at an $11B valuation" (Series D) — https://www.youtube.com/watch?v=6s4Ab_8SCaQ (106 s). This is a newer round, not the Series C clip used now.
- **Solve Intelligence:** "$40M Series B" — https://www.youtube.com/watch?v=QlATkbNXWAE (114 s)

Alternatives:
- Vizcom, "$27M Series B" — https://www.youtube.com/watch?v=icDdNswZn7Y (62 s)
- Corgi, "Raises $108M" — https://www.youtube.com/watch?v=0cqoT-ZyVGA (46 s)
- Letter AI, "$40M Series B" — https://www.youtube.com/watch?v=Do2P-KfD-0M
- CNBC, "AI startup Sierra raises at $4.5 billion valuation" — https://www.youtube.com/watch?v=ZRPtjagxBS0
- Bloomberg Technology, "AI Startup Cognition Raises $1 Billion" — https://www.youtube.com/watch?v=VuyOy5WN980

Until the new files arrive, the panels keep the three clips from the project library (ElevenLabs' Series C and Cartesia's raise), now cut longer.

## Where v9 had to choose

1. **#15, the phone's size.** The bands span 1100 px across and about 450 px down the stack. The landscape phone is 1000 × 500 px, the closest fit for the supplied phone's proportions (1 : 2). It is centred where the middle band sat.
2. **#15, "better in any other way".** I added the blue screen, the Doorlist wordmark, the scan beam and the check badge. The QR glitch itself is the one from v8 (slices, a dropped frame, coarse pixels), now on a QR card on the phone's screen.
3. **#17, how far the camera moves.** 230 px is as far as it can go while "It's called" stays inside the frame. The wordmark pops on frame 101, one frame into "Doorlist", once the camera has opened enough room for it to land fully inside the frame.
4. **#13, "for".** The caption is "a year or two" as written, so "for" goes uncaptioned. Adding it is a one-word change.
5. **#12, the clock's hands.** The camera, the clock's size and its rings are all still. The hands keep turning, more slowly than before, so the clock does not look frozen. Stopping them is a one-line change.

## The RawCanvas logo

It stays top left (x 56, y 48, 30 px tall). Its colour was re-measured on a v9 render without the logo, because the hook card now runs to 67, S3 has no second screen, S5 ends in the dark waveform, and S7 ends on the light page.

It is black on the light grounds:
- the white hook flash and the card on the light page (28–67)
- the wristband/phone page (160–210)
- the question (307–388)
- the light page under the three videos (467–523)
- the white card and the grid (583–619)

It is white everywhere else, including the dark end of the waveform wipe (389).

The colour switches at frames 28, 68, 160, 211, 307, 389, 467, 524, 583 and 620.
