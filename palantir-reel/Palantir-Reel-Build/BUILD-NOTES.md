# Palantir reel: build notes (preview, revision 5)

Built in Tesseract from `Palantir-Reel-Edit-Plan.md` with the files from your Drive folder, then rebuilt after your notes with `Video-24290.mp4` as the reference for motion, transitions and type.

## What's here

| File | What it is |
|---|---|
| `Previews/Palantir-Reel_preview_720p.mp4` | The preview: 720 × 1280, 30 fps (the picture steps at 20 fps), 37.17 s, voiceover only |
| `Previews/Palantir-Reel_contact-sheet.png` | One frame per shot, taken from the MP4 |
| `Palantir-Reel.tsrct` | The editable Tesseract project, every layer named by shot (S1a … S9d) |
| `source/` | Everything the project is built from (images, pages, the Maven clip, voiceover, fonts, reference) |
| `.tesseract-work/build_reel.py` | The script that builds the project. Every camera path, easing curve, timing and position is in it |
| `.tesseract-work/shaders/` | The custom shaders: text texture (`vox_type.wgsl`) and edge blur (`edge_blur.wgsl`) |
| `Versions/` | The reviewed versions: `Palantir-Reel-revision-round-1.json` (revision 3), `-round-2.json` (revision 4) and `-round-3.json` (revision 5 as scored, before the post-review fixes), with their build scripts |

## What changed in this revision (your notes)

### Camera

Every shot sits on a 3D camera rig. It is as if the picture lies on a table and the camera looks down and travels over it.

- **The rig:** a focus point (the spot held at frame centre), zoom, roll and an X/Y tilt with real perspective, so the far side of the picture recedes.
- **Paths:** every shot travels between two named focus points, 300–560 px on screen, while the tilt swings 4–8° (for example: the lit doorway to the car, the stone to the lobby windows, the tyre tracks to the target, Karp's hands to his face). The camera is already moving on each shot's first frame.
- **Measured against the reference:** it moves 150–1,270 px and rolls 1–8° per shot, with 3–11 px of shake. The camera moves here are in that range.
- **Handheld shake:** on every shot, seeded and stepped, 2–7 px and 0.07–0.25° (strongest on the hook and the eye in the stone, calmest on the article pages).
- **How the rig is built:** a 2D camera group (focus, zoom, roll, shake) holds the picture, which tilts itself in 3D about the focus point, and a sibling group of overlays (the ID card, screens, boxes, type on the picture) that carries exactly the same tilt, so they stay locked to the picture.
- **Coverage:** Tesseract's perspective was measured with a marker plate. A tilted *group* is clipped to the screen before it tilts (its far edge pulls into the frame), but a tilted picture layer is not, so the tilt lives on the picture. Every frame is checked so the picture covers the frame, shake included, and a debug build with a magenta background was scanned across the reel: no exposed edges.
- **Pages:** the two article pages stay flat (no tilt), like paper under a camera that only drifts and pushes.

### Frame rate

The whole picture steps at 20 fps (Posterize Time). Every third frame repeats, which is the pattern measured in your reference.

### Easing

Every movement uses one of these cubic-bezier curves; nothing moves linearly.

| Name | Curve | Used for |
|---|---|---|
| DRIFT | cubic-bezier(0.37, 0, 0.63, 1) | camera travel between focus points, progress bars, page scroll |
| PUNCH | cubic-bezier(0.40, 0, 0.10, 1) | camera snapping onto a subject (the zoom into Karp's face) |
| FOCUS | cubic-bezier(0.83, 0, 0.17, 1) | snap moves |
| SETTLE | cubic-bezier(0.16, 1, 0.30, 1) | landings after a transition, pull-back into the stone, the ID card and UI pop-ins, map pulses |
| LAUNCH | cubic-bezier(0.70, 0, 0.84, 0) | the zoom-through out of the tower block |
| WHIP | cubic-bezier(0.87, 0, 0.13, 1) | whips, push-ups and curved push-downs |
| DRAW | cubic-bezier(0.65, 0, 0.35, 1) | brackets, connector lines, tracking boxes, the highlighter |
| SLIDE | cubic-bezier(0.22, 1, 0.36, 1) | the ID-card photo wipe, the phone's bottom sheet |

- **Display type and captions** hard-cut on the spoken frame, with no animation.
- **Motion blur** on whips and pushes follows the curve's velocity, so it peaks mid-move.

### Avoid list (followed throughout)

No linear moves, no fade-ins on type, no uniform slow pushes, no bounce or overshoot, no cross-dissolves, no rising or stacking word animations, and no Inter.

### Transitions

| Time | Transition | What it does |
|---|---|---|
| 0:01 | zoom-through | accelerates into the warm window and lands on the bedroom with a red radial smear |
| 0:02 | punch cut | cut to the article, with a small zoom-out landing |
| 0:05 | silhouette flicker | Karp's white silhouette (cut from A04 itself, curly hair included) flickers over the eye at exactly the place he lands, flashes across the cut, then ghosts once over him. Three flashes in all, the most allowed in any second for photosensitive viewers |
| 0:07 / 0:21 | whip | velocity blur and a slight roll; each shot moves as a card clipped to its own frame, edge to edge |
| 0:08 / 0:26 | red flash | red smear into black and white, regaining colour |
| 0:09 / 0:27 | curved push-down | the incoming picture has a lens-curved leading edge |
| 0:12 / 0:33 | push-up | the type rides out with its picture |
| 0:30.8 | pull-back | the eye shrinks into the lobby stone |

### Type

- **Fonts (no Inter, and no Inter look-alike):**
  - Outfit (a geometric sans): ExtraBold for "first investors" and "the CIA's venture fund.", SemiBold and Regular for smaller lines and interface text;
  - Archivo Black for the red type and the heavy blocks;
  - Anton for THEY CHOSE IT.;
  - JetBrains Mono for the screens, the ID card, "over" and "$130 MILLION" (ExtraBold);
  - Space Mono for captions.
- **Red type is restyled after the reference:**
  - "There's a company" and "spy on people." have an inner bevel, a dark-red extrusion, a drop shadow and a red glow;
  - "spy on people." is brighter, with a heavier black shadow and a wider glow, on a near-black soft band.
- **No stacked words:**
  - "PALANTIR KNOWS / EVERYTHING / ABOUT YOU." and "I'D TAKE / THE HINT." are justified blocks in Archivo Black;
  - the Scene 1 block hard-cuts on word by word as it's spoken; the ending cuts on by line ("I'D TAKE" on "I'd", "THE HINT." on "the") so the full line holds before the black; "YOU." and "HINT." are red;
  - the Scene 1 block carries a dark edge so it stays readable when the white silhouette flickers behind it;
  - "THEY / CHOSE IT." is a heavy grunge block in Anton, so the last two big lines look different;
  - "$130 MILLION" is a heavy mono readout: "$130" lands on "hundred" and "MILLION" on "million", so no partial figure shows;
  - "one of its / first investors" and "the CIA's / venture fund." are heavy Outfit lines with the same texture; the label sits over the dark forest.
- **Captions:**
  - the Space Mono captions on a dark box run throughout, for every spoken word that isn't shown as designed type, on one line (y 1363 of 1920) from start to end;
  - words shorter than 5 frames share a box with the next word ("It's run", "Nobody forced", "And honestly,"), so nothing flickers;
  - the box is darker on the white article pages.
- **Vox-style texture:** a custom shader on the designed type gives turbulent displace (boiling edges), a displacement map from the A22 grunge texture, and noise inside the letters. The captions stay clean.

### Graphics

- **Bloomberg page:** your screenshot recomposed as a mobile article page from crops of it (masthead and section bar, "EXCLUSIVE", the headline in three big lines, the dek and byline reflowed at their word gaps; every word is the article's own). A yellow highlighter marks "Palantir Knows / Everything / About You" line by line, and the whole marked headline holds to the cut.
- **Reuters page:** recomposed the same way: the headline in three lines, the photo of Karp, then the quote itself, '"responsible for most of the / targeting in Ukraine,"' cut large from the article's own text and highlighted as the voice says it.
- **Snowy field:** the camera follows the tyre tracks to a red targeting box that draws on with "targeting".
- **ID card**, crafted after the reference frame:
  - red corner brackets on Karp's face and a connector line up to the card, each drawing on with a subtle red glow;
  - the card pops from its corner as its red frame draws on, then a black-and-white head-and-shoulders photo wipes in;
  - "Name: Alex Karp", "Company: Palantir" and "Role: CEO" type on at 3 characters a frame, with a red box behind "Company:";
  - the camera punches into his face on the PUNCH curve.
- **IRS TV**, in the style of your example image:
  - a dark desktop with a menu bar and clock, a green terminal window typing an analysis log, and an "IRS / Internal Revenue Service" wordmark;
  - "Analyzing tax returns…" with a progress bar counting up, and a dock;
  - it shows analysis rather than hacking, so it doesn't imply Palantir broke into the IRS.
- **Phone (ICE):**
  - a mobile browser with the 404 Media article (status bar, URL bar, slow scroll);
  - then a dark-mode map app ("Locations"): city blocks, wider main roads, a river, a park, a highway and street labels;
  - four red pins drop on the words ("people … to deport,"), each with a red pulse and a small camera nudge;
  - a results card slides up ("4 locations in this area") with redacted house numbers, street names and distances, clear of the captions.
- **Wall of screens (US Army):** six different desktops in the style of your example image:
  - each has a menu bar, a terminal printing its own log, a window with a plain wordmark and a task with a progress bar, and a dock;
  - the wordmarks are U.S. ARMY, MAVEN, TITAN, VANTAGE, GOTHAM and AIP (Palantir's Army programmes and platforms), as plain text with no insignia;
  - every screen has its own task, log, progress and start frame.
- **Halo behind the stone:** a wide soft red light, masked off the stone and pedestal.

### Finish

- Blur toward the frame edges (a custom edge-blur shader, sharp centre).
- A hard vignette (clear to 45% of the radius, 85% black at the corners).
- The existing halftone dot screen, grain stepping at 20 fps, a lift and slight bottom darkening.
- On the two white article pages the halftone, vignette and edge blur ease off, so the paper stays clean.

## Critic review

Two independent critics (an art director and an Instagram Reels strategist) scored each version from stills, crops and measurements, with a pass mark of 8.5 from both and at most three rounds.

| Round | Art director | Reels strategist | Panel (lower score) |
|---|---|---|---|
| 1 (revision 3) | 7.0 | 7.8 | 7.0 |
| 2 (revision 4) | 7.5 | 8.4 | 7.5 |
| 3 (revision 5) | 7.6 | 8.2 | 7.6 |

The panel did not reach 8.5. Revision 5 scored highest, so it is the one delivered.

**Changed after the final round** (the scores above apply to the reviewed version, not to these fixes):

- Black wedges at some frame edges (from the camera tilt) are gone: the rig was rebuilt so the picture tilts itself, and a full-reel scan found no exposed edges.
- The two whips and two push-ups no longer show the next shot early; both shots move edge to edge.
- "the CIA's venture fund." now ends when the IRS screen pushes in.
- The silhouette flicker was cut from four flashes to three, within the photosensitivity limit.
- The article pages are flat and framed so the captions land in clear space; the Reuters quote is set large enough to read.

**Remaining notes from the critics, not acted on:**

- The art director would set "first investors" and the CIA label in a heavier grotesque instead of Outfit, regrade the snowy field darker, and make the whip start moving on its first frame.
- The strategist would add display type for "MEDICAID DATA." and "UKRAINE." (not in the plan), master to −14 LUFS (now −15.1; the plan sets no target), and hold "I'D TAKE THE HINT." longer (the runtime is fixed).
- The art director suggested 15 fps on twos; the 20 fps stepping stays because it matches your reference.

## Changed after the second critic review

- The camera now travels between real focus points with a visible perspective tilt on every shot (it had read as flat push-ins).
- The phone map was rebuilt (it had read as a wireframe).
- "first investors", the CIA label and "over" got heavier type; "$130 MILLION" lands in two cuts.
- The Bloomberg and Reuters pages were recomposed to fill the frame; the highlighter now marks all five words.
- The silhouette is cut from Karp himself, with his hair, and lands exactly on him.
- The snowy field got a subject (the targeting box).
- The ending cuts on by line so "I'D TAKE THE HINT." holds about twice as long.

## Changed after the first critic review of this revision

- Outfit replaces Archivo for titles and labels (light Archivo read like Inter).
- The wall screens were rebuilt as the six desktops above (they had been cyan HUD panels).
- "spy on people." got the brighter red, heavier shadow and dark band.
- The ID card was rebuilt larger, closer to the reference; the red "Alex Karp" name was removed and "Alex Karp," is captioned instead.
- Big type is set inside the safe area, centred on it (x 506); the Scene 1 and ending blocks moved from Anton to Archivo Black.
- Captions stay on one line for the whole reel (they used to jump up on the tax form and the phone); the tax form and phone shots were reframed for it.
- The Reuters page holds on the headline and photo.
- "There's a company" is bigger on the first frame.
- "ELITE" was removed from the phone.

## Still different from the plan

1. **720p, not 480p.** Tesseract's exporter only offers 720p, 1080p and 4K.
2. **No logo.** `logo.png` isn't in the Drive folder. The logo corner is kept clear.
3. **A01–A06 were renamed.** The Drive numbering differs from the plan, so they were matched by picture:

   | Plan | Picture | Drive file |
   |---|---|---|
   | A01 | tower block | `A04.png` |
   | A02 | bed | `A02.png` |
   | A03 | eye | `A01.png` |
   | A04 | Karp on stage | `A03.png` |
   | A05 | Karp in the snow | `A06.png` |
   | A06 | HQ | `A05.png` |

4. **B01 and B12 swapped names.** Drive's `B01.mp4` is the Maven video, used as B12. The Bloomberg PNG is B01.
5. **No cutout parallax.** Tesseract's person-cutout model can't be downloaded in this environment, so the silhouette is a traced vector outline of Karp. The 3D camera tilt stands in for the parallax depth.
6. **Brighter plates.** Your AI images are darker than the reference, so each shot gets its own levels lift.
7. **Layout moves to fit the pictures and the safe area:**
   - "There's a company" is 52 px on the building; the camera pans with the words so the line stays inside the safe area.
   - The Scene 1 block sits above the eye.
   - The two-tier title is at y 410/548.
   - The CIA label is fixed on screen over the forest (y 1150/1288), not tracked on the building.
   - The ID card's red name was dropped; the name is on the card and in the captions.
   - The two article pages are recomposed from crops of the real screenshots, not shown whole.
8. **Constant-rate rotation:** none left; the radar was removed with the old wall screens.
9. **Image resolution.** The AI images are 940 × 1672. That's fine for 720p; a 1080p master would need them upscaled.
10. **Wall wordmarks.** The six screens name real Palantir programmes and platforms used with the US Army (Army Vantage, TITAN, Maven Smart System, Gotham, AIP). Swap them for generic labels in `WALL` in the build script if you'd rather not name them.
