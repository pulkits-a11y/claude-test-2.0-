# Prompt: "Insider trading" polaroid camera move (Ashton Kutcher), 1080×1920, 30 fps, 8.0 s

**Goal.** Recreate the opening motion graphic of the "you can't connect the dots" reel for this VO line:
"He's been so early to generational companies, it almost feels like insider trading. Skype, Spotify, Uber, Airbnb."

The structure has four parts:
1. A talking-head clip plays in a rounded card with white word-by-word captions.
2. The camera whips back through 3D space into a white wall of tilted polaroids, and dark-red type lands word by word.
3. The camera swoops onto a Skype polaroid, which un-tilts until it is flat and level.
4. It swoops three more times, to Spotify, Uber and Airbnb, each landing as the brand is spoken.

It is a real 3D camera move, not a 2D zoom. Everything is a function of time, with no randomness.

## 1. Canvas and audio
- 1080×1920, 30 fps, 240 frames (8.000 s), pure white background `#FFFFFF`.
- Audio: `vo_scene.wav` from 0.000 s (the whole clip).

## 2. Look
- No shadows, no vignette, no grain.
- Polaroids:
  - Use the supplied aged-paper polaroid frame (PNG with a transparent window), straightened so the window is axis-aligned.
  - Put a grey four-leaf clover stamp in the bottom margin, right side: RGB(134,131,126), soft edge, about 100 px.
  - The photo sits behind the frame and fills the window (object-fit: cover).
- Card: the video only, with corner radius 46 px at full size, no border and no shadow.
- Fonts and colours:
  - Captions: white `#FFFFFF`.
  - Headline and brand words: dark red `#8F1B17`.
  - All type is **Inter ExtraBold (800)**, lowercase, tight letter-spacing.

## 3. Camera model
- Pinhole camera: focal length **F = 2626.88 px**, principal point **(540, 960)**.
- World axes: x right, y down, z forward (away from the viewer). All lengths are in px.
- Camera pose = position **C** plus rotation **R** (camera-to-world), written as Euler XYZ degrees (R = Rz·Ry·Rx, fixed axes).
- A world point X projects as: Xc = Rᵀ(X − C), then u = 540 + F·Xc.x/Xc.z and v = 960 + F·Xc.y/Xc.z.
- Each polaroid is a flat plane:
  - Pose = window-centre position plus Euler rotation (local x right, y down).
  - Local geometry: photo window 632×645.5 centred on the origin; frame PNG rect at x −368.5, y −370.4, size 735.5×887.6; clover rect at (201.9, 366.1), size 100×99.
- Render each flat layer with a per-layer homography (CSS `matrix3d`).
- Paint order: polaroids far-to-near by centre depth. Inside a polaroid: photo, then frame, then clover, then text.
- Hide a polaroid while any of its corners is less than 50 px in front of the camera (it is off-screen then).

## 4. Objects (world)

| id | window centre (x, y, z) | rotation XYZ ° | fill |
|---|---|---|---|
| card (928.71×796.02, r 46) | (0, 0, 0) | (0, 0, 0) | Ashton clip, muted |
| pTL | (−491.6, −379.4, −2955.3) | (19.86, −21.19, −2.11) | p_disrupt_closeup |
| pTR | (417.1, −992.8, −2173.0) | (35.48, 31.83, 16.66) | p_plaid_jacket |
| pR | (506.9, 222.1, −2850.2) | (35.74, 24.31, 7.29) | p_yc_stage |
| pBR | (646.0, 1416.3, −369.9) | (−16.92, 18.86, −2.08) | p_with_arrington |
| **skype** | (−367.7, 1117.6, −3666.8) | (−24.44, −24.88, 9.69) | Skype logo tile |
| **spotify** | (−388.2, 3239.1, −3664.3) | (−47.94, −5.16, −11.40) | Spotify logo tile |
| **uber** | (−199.7, 5180.8, −4721.9) | (−80.83, −11.73, 15.11) | Uber logo tile |
| **airbnb** | (191.6, 6384.5, −6544.7) | (−102.53, −17.67, −13.49) | Airbnb logo tile |
| pass1 | (−1562.0, 4266.4, −3461.2) | (−23.80, 2.33, −22.93) | p_fedora |
| pass2 | (755.5, 6291.3, −4630.2) | (−85.18, −9.89, 30.68) | p_with_oseary |
| pass3 | (−603.7, 7331.4, −7335.3) | (−83.17, −10.11, −25.32) | p_omr_stage |

- The card and the five collage polaroids are the reference's measured layout. Its 3D solve matches the reference frames to within about 1 px.
- The three "pass" polaroids only streak past a frame edge in the middle of the brand-to-brand pans. They are never visible in a landed frame.

## 5. Type
Positions are in local px in the plane of each polaroid; x = left edge of the first glyph unless stated; y = baseline.

- In the **Skype** plane:
  - `it almost feels like`: 76 px, letter-spacing −0.0298 em, x −326.3, y −617.95.
  - `insider`: 124.9 px, −0.0254 em, x −326.3, y −511.4.
  - `trading`: 128.1 px, −0.0321 em, x −154.6, y −412.6 (second line indented to the right, like "the dots").
- Brand labels `skype.` `spotify.` `uber.` `airbnb.`: 165.9 px, −0.0248 em, centred at x −8.55, y 710.3, each in its own polaroid's plane.
- Card captions (card plane, z = 0): 87 px, −0.03 em, white.
  - Each chunk is laid out as one full line centred at x 0, baseline y +198.9.
  - Words switch on in place (the line never re-centres).

## 6. Timing
Times are in seconds. Every word is a hard cut-on, with no fade or scale.

- Captions, in four chunks:
  - `he's` 0.14 · `been` 0.28 · `so` 0.55
  - `early` 0.66 · `to` 0.96
  - `generational` 1.10
  - `companies` 1.80
- The caption fades out over 2.367 → 2.533 s, during the whip.
- Red kicker: `it` 2.40 · `almost` 2.64 · `feels` 3.00 · `like` 3.16. Then `insider` 3.32 and `trading` 3.74.
- Labels: `skype.` 4.65 · `spotify.` 5.37 · `uber.` 6.36 · `airbnb.` 7.01.

## 7. Camera choreography (frames at 30 fps)
- **f0 → f62, card:**
  - C = (0, 0, −d), R = identity.
  - d eases (sine in-out) from 2626.88 to 2562.8, a slow 2.5% push-in. At f0 the card is exactly 928.7×796 px, centred.
- **f62 → f83, whip / dolly-out** (the reference's f13→f34):
  - u = cubic-bezier(0.7079, 0.083, 0.1884, 1.0816) of (f − 62)/21.
  - Distance d = exp(lerp(ln 2562.8, ln 7050.1, u)).
  - R = slerp(identity, Euler(5.05, 1.166, 0.152), u).
  - Look-at point T = u·(0.2, 6.07, 0), and C = T − d·(R·ẑ).
  - The card stays centred while it shrinks from 100% to 37%. The polaroids start behind the camera and rush in from the edges, heavily blurred. Fastest frames: f69–f73.
- **f83 → f127.5, collage hold:** the camera distance closes by 2.2% (sine in-out) while the red words land.
- **Four swoops:**
  - Progress p = cubic-bezier(0.7526, 0.0349, 0.196, 0.9821) of (f − start)/duration.
  - Swoop 1 starts at f127.5 and lasts 28 frames (the reference's f34→f62).
  - Swoops 2–4 start at f150.8, 180.5 and 200.0 and last 24 frames each.
  - The brand word lands at 43% of each swoop's duration (12 frames into the 28-frame one), while the swoop is about 30% done.
  - Camera position lerps and rotation slerps between consecutive poses. Take s = sum of the four progresses, segment = floor(s), so the pans can overlap smoothly.
- Landing poses (C ; Euler):

  | target | C | Euler |
  |---|---|---|
  | Skype | (720.7, 251.8, −5741.6) | (−25.88, −24.18, 9.44) |
  | Spotify | (−618.3, 1463.1, −5408.5) | (−49.44, −4.60, −11.89) |
  | Uber | (506.6, 2834.3, −5216.2) | (−82.22, −11.53, 14.39) |
  | Airbnb | (−542.3, 4030.6, −6132.6) | (−103.83, −17.75, −14.25) |

- Each landing is the reference's: the camera sits 2497.6 px in front of the polaroid and looks straight at it. The window renders about 667 px wide, flat and level.
  - Skype: headline above, label below (window centre ≈ (540, 893)).
  - Spotify, Uber and Airbnb sit 105 local px higher, so polaroid plus label are centred.
- During each swoop:
  - The outgoing polaroid tilts away and leaves through the top.
  - The incoming one rises from below, un-tilting by about 39°.
- **f216 → f240:** a final slow push, 1.2% closer (sine in-out).

## 8. Motion blur
True motion blur with a **180° shutter** (the reference's smear at its fastest frames) and 16 sub-frame samples per frame, centred on each frame. The whip and every swoop smear; the landed holds are sharp.

## 9. Checks
- f0: card at 75–1004 × 562–1358.
- f83: collage settled; the card is about 349×299 at the centre; Skype sits at the bottom-left, tilted, with the red headline above it.
- f152 / f177 / f203 / f239: one brand polaroid flat and centred, its label below, with nothing else in frame.

## Luma (Ray) version
This is generative, so it won't hold the exact type; add the text in post.

> Vertical 9:16, clean white studio void. Start: a rounded-corner video card of a man speaking, centred. The camera holds, then whips backward in a fast eased dolly-out with motion blur. Vintage aged-paper polaroids scattered at different depths rush past the lens from the edges and settle into a loose 3D collage around the small card. The camera drifts slowly, then swoops down and to the left onto one tilted polaroid, rotating until it faces it flat and level, filling 70% of the frame. It repeats the same swoop three more times down the wall to three more polaroids. Smooth cinematic ease-in-out, no shake, no cuts.

Use the f0 card frame as the start keyframe and the Airbnb landing as the end keyframe, and generate one swoop per clip.
