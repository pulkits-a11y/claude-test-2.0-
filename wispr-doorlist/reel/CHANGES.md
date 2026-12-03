# Wispr Flow × Doorlist v11: what changed

v11 works through all 11 notes from the ninth Frame.io review (f.io/pY1BxqWt). The reviewed file was the v10 render.

The easing rules are the same as before:
- Things entering use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1). The hook's whip pans use this curve too.

Every curve is baked into keys every half frame. Linear timing is left only on continuous loops: the pill's live waveform, the colour orbs, the HUD dash march and the map arcs.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_720p25.mp4`: the v11 preview, 1280×720, 25 fps, 39.52 s (988 frames), H.264 + AAC. The audio as exported measures −14.5 LUFS integrated with a −1.4 dBTP true peak. `export/WisprDoorlist_1080p25.mp4` is still the v10 final; it gets re-exported once v11 is approved |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: 16 frames from the v11 preview, one or two per note |
| Editable project | `WisprDoorlist.tsrct`: every scene, caption word, window, camera and logo segment is a named layer |
| Generator | `.tesseract-work/tools/build11.py` writes the actions and `make.py` assembles the .tsrct. `clips3.py` cuts the footage selects; v11 adds the eight hook shots (`hk_*`), `door_party` and the three interim funding clips (`fund_pitch`, `fund_room`, `fund_deal`) |
| New footage | `source/stock_mixkit/`: 46884 (the party behind the door), and 42649, 42643 and 30010 (the interim funding clips). All four are under Mixkit's Free licence. Like the other footage, they are kept on disk, not in git; each can be downloaded again from mixkit.co by its number |
| Notes | `.tesseract-work/review_v11_comments.txt`: the 11 notes as they appear on Frame.io |

The four v10 backgrounds in `source/backgrounds/` are no longer used. They stay in the folder in case one is wanted back.

## Every Frame.io note

Frames are at 25 fps. Notes on the same moment are grouped together.

| Note | Frames | What v11 does |
|---|---|---|
| #6 The hook: a fast match-cut montage, the camera moving right, no zoom or mosaic, type left and right word by word, subtle (x, y) lines | 0–67 | The hook is now a montage of eight shots: the Wispr Flow pill, Flow listening on a phone, the gong at Wispr, grads on the Rotunda steps, grads in FOUNDER stoles, a phone scanning a QR entry pass, a UVA house party, and a grad pointing into the lens. The shots sit side by side on one strip, and the camera only moves right. It whips from one shot to the next in 3 frames, with motion blur and a 10 px arc, and keeps drifting 30 px right between whips. There is no zoom and no mosaic. Every shot is framed so its subject sits on the same point of the screen (960, 520), so each whip lands the new subject where the last one was: the match cut. The holds get shorter towards "students" (6, 5, 11, 4, 3, 2 and 2 frames, then 9), and the whips land on the VO's words: Flow 9, just 17, a 31, app 44, that 49, students 54, and the party on 67. The type comes in word by word on the VO, in pairs either side of the subject: right-aligned to x 596 on the left and starting at x 1324 on the right ("Wispr / Flow", "just / acquired", "a college / app", "that / students"). Each pair leaves with the camera on the whip that ends its phrase. The (x, y) lines come back once, subtly: one tracking box on the match point, at 85 % opacity. It follows its subject's drift, opens towards the next subject on each whip and tightens onto it on the landing. Its label reads the camera's x as it travels right. |
| #4 Dark, not beige, in the whole graphic | 0–67 | There is no light page in the hook any more. The one shot that is not full-frame footage, the phone scanning the QR pass (41–48), sits on the film's dark ground, #060608, like the other motion graphics. |
| #7 Not this text animation for "students" | 54–66 | "students" is a plain word on the right, with the same word-by-word entrance as the rest of the type. The dot-matrix animation is gone. |
| #5 A real party behind the door | 90–114 | The shot seen through the door is now one continuous house-party shot instead of the 2-frame cut-ins: a dancer in pink light with friends all round (Mixkit 46884, Free licence). It is shifted so the dancer stands in the gap as the door opens. The door's light is tinted to the party's pink and is softer over the gap, so the shot keeps its colour. The door, the camera move and the Doorlist wordmark are as in v10. |
| #3 Dark, not beige (the wristband insert) | 157–210 | The insert's ground is now the film's dark ground with a soft lift of light behind the bands (#26252C at the centre to #060608), instead of `QRcode.png`. The title is white. Everything else in the insert is as in v10: the letterbox bars, the fisheye, the grade and grain, and the glitch into the phone. |
| #2 Dark, not beige (the question) | 307–389 | The question's page is now dark, with a soft lift towards the centre (#1B1A21 to #060608), instead of `dictation.png`. It still moves with the camera. The question is white, with a soft glow behind each word. The glass pill is restyled for the dark ground: a frosted body, a white rim, a sheen along the top and a lilac glow, with its waveform bars in light lilac (#C7A6FF). The barrel card that opens the scene has a thin white rim, so its edge reads on the dark. |
| #8 Real footage of people raising money, from YouTube | 469–523 | YouTube refused the download from this cloud machine: the video data came back 403 Forbidden. I did not try to get around it. The videos are listed at the end of this file. Until the files arrive, the three panels show interim stock of people raising money (Mixkit, Free licence): a founder pitching their numbers (42649), the pitch room with an investor's laptop (42643), and the term sheet, then the handshake (30010). The handshake lands on "just to keep up with". Each panel is a named layer marked INTERIM, and swapping in a YouTube file is one line in `clips3.py`. |
| #1 Dark, not beige (the barrel card and the grid) | 553–619 | The barrel card is now dark (#0E0E12) with a thin white rim. It stays dark as it zooms to fill the frame, so the grid sits on a dark page instead of `distribution.png`. "making the smarter move" is white. |
| #10 (x, y) lines on the grid, very minimal | 598–619 | Three small marks from the film's HUD set: a corner-bracket box that locks onto a grid crossing (it snaps from 125 % to 100 %), a pin on another crossing, and a dotted link that draws from the box to the pin. Each has a small x, y label, and the labels count along as the camera pans the grid. They fade in at 85 % opacity and leave with the scene. |
| #9 Only the borders, in the heartrate green | 711–757 | The x, y readout and the centre dot are gone from the target lock on "acquire". Only the corner brackets are left, in the same green as the heartrate line under them (#46FF8C), with a soft green glow. |
| #11 Better clock hands and centre; slightly thicker rings | 829–889 | The arrow hands are replaced by faceted dauphine hands: each is a tapered blade with a lit half and a shaded half, a soft green glow and a drop shadow. The centre is now a white metal cap with a small green jewel in the middle and its own shadow, and it sits on top of the hands. The three ring lines are 3 px instead of 2. |

## Added beyond the notes

- **The three-video page is dark too (458–523).** Notes #4, #3, #2 and #1 ask for dark grounds "like the other motion graphics", and this page was on the same beige `dictation.png`. It is now dark as well (#1B1A21 to #060608) and keeps its parallax scroll. The caption and the logo there are white, and the WER card has a thin white edge so it reads on the dark.
- **The wipe into NOVA-3 (380–389).** On the dark page the wipe's lilac bars would have disappeared. They are now light lilac (#C7A6FF), so when they close up the frame turns lilac for about two frames, then darkens into the cut.

## Where v11 had to choose

1. **#8, the YouTube footage.** The download was blocked (see the note above), so the panels use interim stock until the files arrive. Most of Mixkit's fundraising clips are under its Restricted licence, which does not allow commercial use, so I used only clips under its Free licence.
2. **#6, "the camera to move to the right to transition onto the next b-roll".** I read this as whip pans to the right along one strip of shots, with every subject on the same point of the screen, so each whip is also a match cut.
3. **#10, how the (x, y) lines move.** The grid pans at about 52 px a frame with motion blur. Thin HUD lines riding on the grid smeared until they nearly disappeared. So the marks are locked to the screen, and their labels count with the camera, which keeps them reading as tracking the grid.
4. **The dark grounds.** All of them are the film's dark ground (#060608), with at most a soft lift of light behind the subject. The barrel card is one step lighter (#0E0E12) so it separates from the footage behind it.

## The RawCanvas logo

It stays top left (x 56, y 48, 30 px tall). Its colour was re-measured on a v11 render without the logo, because every ground that was light in v10 is dark now.

It is white for the whole film (0–987). Two stretches come near the switch point:
- the lilac opening (0–8), where the hook's type is white too
- the voice AI product footage (409–457), which measures just under the threshold and was white in v10 as well

One-frame flashes do not flip it. The hand-set override from v10 (black over the grid) is gone, because the grid's page is dark now.

## YouTube (#8)

YouTube still refuses downloads from this cloud machine. In v10 it asked to "Sign in to confirm you're not a bot"; in v11 the video data came back 403 Forbidden. I did not try to get around it.

To use the funding videos below, attach the files or drop them into `source/broll/`. Swapping each one in is one line in `clips3.py`.

These three would fit best:
- **ElevenLabs:** "We raised $500M at an $11B valuation" (Series D) — https://www.youtube.com/watch?v=6s4Ab_8SCaQ (106 s)
- **Solve Intelligence:** "$40M Series B" — https://www.youtube.com/watch?v=QlATkbNXWAE (114 s)
- **Deepgram:** the Series C announcement, now titled "Trillion-Dollar Voice Economy—Powered by Deepgram" — https://www.youtube.com/watch?v=iminWJmFiEU (79 s, a voice company)

Alternatives:
- Vizcom, "$27M Series B" — https://www.youtube.com/watch?v=icDdNswZn7Y (62 s)
- Corgi, "Raises $108M" — https://www.youtube.com/watch?v=0cqoT-ZyVGA (46 s)
- Letter AI, "$40M Series B" — https://www.youtube.com/watch?v=Do2P-KfD-0M
- CNBC, "AI startup Sierra raises at $4.5 billion valuation" — https://www.youtube.com/watch?v=ZRPtjagxBS0
- Bloomberg Technology, "AI Startup Cognition Raises $1 Billion" — https://www.youtube.com/watch?v=VuyOy5WN980
