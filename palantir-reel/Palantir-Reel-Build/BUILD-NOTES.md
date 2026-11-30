# Palantir reel: build notes (preview, revision 3)

Built in Tesseract from `Palantir-Reel-Edit-Plan.md` with the files from your Drive folder, then rebuilt after your notes with `Video-24290.mp4` as the reference for motion, transitions and type.

## Update: revision 3 with your new images

Back on revision 3, with these changes only:

- **New stills:**
  - 0:07, the investors around the map table (replaces A05);
  - 0:22, Karp in the interview (A16);
  - 0:28, the hooded figure over the orb (A21).

  Each has its own camera path and brightness lift. The eye (0:03), the stone in the phone (0:34) and the phone on the bed (0:35) are back to the originals, as you asked.
- **0:10:** your IRS logo, made white, replaces the typed "IRS" on the TV.
- **0:12:** more space between "over" and "$130 MILLION".
- **0:14:** the dashed red box around the tax form has a soft red glow.
- **0:23:** the Reuters page uses revision 4's framing: the whole page width, held on the headline and photo.
- **0:24:** a yellow highlighter draws across the Reuters headline, line by line, as Karp's claim is spoken.

## Sound: music and effects

Everything is native audio layers in the project, built by `.tesseract-work/sound_design.py`. The full cue list (frame, sound, file, level) is in `.tesseract-work/sfx-cue-list.json`.

### Music: "Alchemist (instrumental)", from 1:45

Your pick. Only the part from 1:45 onwards is used. The project holds a lossless trim of 1:45.000–2:36 (`source/audio/music/alchemist-instrumental_from-1m45.wav`), so nothing earlier in the track can be played. From 1:45 it is a steady trap groove at about 157 BPM, with a kick on every bar (every 1.53 s).

The music is edited around the story rather than laid underneath it:

| Time | What the music does |
|---|---|
| 0:00–0:02.8 | The track from 1:45 as a muffled tease: low-passed and quieter, opening up under "Bloomberg described in five words." A riser builds into the next beat. |
| 0:02.8 | Dropout: 0.2 s of silence before the reveal. |
| 0:02.97 | Drop on "PALANTIR": a kick downbeat of the track (1:49.03) lands on the word, with a deep boom. |
| 0:03–0:14 | Full beat under Karp, the CIA and the IRS. A short dip clears space before "MILLION". |
| 0:14.2–0:19.2 | ICE section: the bass is filtered out and the top is dulled. This is the most serious stretch, and the beat steps back. |
| 0:19.2 | US Army: bass back in with a hit. |
| 0:26–0:29.6 | Lord of the Rings: the music slowly closes down to a muffle while a riser builds. |
| 0:29.6 | Dropout, then the start of an 8-bar phrase (2:22.66) lands on "spy". |
| 0:30.8–0:32.1 | "Nobody forced that name on them.": music sinks to a dark muffle over a low drone. |
| 0:32.1–0:33.0 | Silence for "They chose it.", carried only by two hits. |
| 0:33.0 | The beat returns on a downbeat (2:25.72) with the push-up into the ending. The filter closes as the build into a final dropout. |
| 0:36.3 | One bar (2:31.83) slams in on "I'D". It stops dead on "HINT." with a boom and a power-down into the black. |

- **Ducking:** a compressor keyed by the voiceover lowers the music by about 4 dB while Karp's lines are spoken. It comes back up in the pauses.
- **Voice space:** a 3 dB dip around 2.6 kHz on the music keeps the consonants clear.
- **Overall level:** the music sits about 10.5 LU under the voice.

### Effects

There are 62 placed effects, each aligned so its attack or peak lands on the frame of its visual event:

- **Transitions:** whooshes on the zoom-through, both whips, both curved push-downs, both push-ups and the pull-back.
- **Reveals:**
  - a deep boom on PALANTIR, THEY CHOSE and HINT. (the same sound each time, as a callback);
  - heavy impacts on the CIA, "$130 MILLION" (with a build), "spy" and I'D;
  - lighter punches on each word of the type blocks.
- **Graphics:**
  - a lens-lock sound on the red tracking boxes and the brackets;
  - glitches on both silhouette flashes (0:05 and 0:22) and the Maven laptop;
  - a terminal readout on the IRS TV;
  - a scan line, four pin blips and a slide on the ELITE map;
  - screens powering on for the Army wall;
  - paper on the Bloomberg and Reuters pages;
  - a marker squeak on each highlighter;
  - flashes on both red flashes.
- **Captions:** a soft keystroke on each caption, using five different keys in turn and alternating slightly left and right. It sounds like a transcript being logged. A keystroke is skipped where a bigger sound already lands.

All effects come from your Audio Arcade, Botanica v4 and PRISFX packs. The 29 files used are in `source/audio/sfx/`. At your request, the ID card typing blips (0:06) and the riser into "I'D" (0:35) were removed.

## What's here

| File | What it is |
|---|---|
| `Previews/Palantir-Reel_preview_720p.mp4` | The preview: 720 × 1280, 30 fps (the picture steps at 20 fps), 37.17 s, voiceover, music and effects |
| `Previews/Palantir-Reel_contact-sheet.png` | One frame per shot, taken from the MP4 |
| `Palantir-Reel.tsrct` | The editable Tesseract project, every layer named by shot (S1a … S9d) |
| `source/` | Everything the project is built from (images, pages, the Maven clip, voiceover, music, sound effects, fonts, reference) |
| `.tesseract-work/build_reel.py` | The script that builds the project. Every camera path, easing curve, timing and position is in it |
| `.tesseract-work/shaders/` | The custom shaders: text texture (`vox_type.wgsl`) and edge blur (`edge_blur.wgsl`) |
| `Versions/` | The earlier reviewed versions (round 1 project JSON, round 2 build script) |

## What changed in this revision (your notes)

### Camera

Every shot sits on a 3D camera rig. It is as if the picture lies on a table and the camera looks down and travels over it.

- **The rig:** a focus point (the spot held at frame centre), zoom, roll and an X/Y tilt for perspective.
- **Paths:** each shot has 2–4 camera keys and travels between them (for example, Karp's body to his face, the archive floor to the light, the stone to the slit). The camera is already moving on each shot's first frame.
- **Measured against the reference:** it moves 150–1,270 px and rolls 1–8° per shot, with 3–11 px of shake. The camera moves here are in that range.
- **Handheld shake:** on every shot, seeded and stepped, 2–7 px and 0.07–0.25° (strongest on the hook and the eye in the stone, calmest on the article pages).
- **Coverage:** a check keeps the picture covering the frame at every zoom, roll and tilt.

### Frame rate

The whole picture steps at 20 fps (Posterize Time). Every third frame repeats, which is the pattern measured in your reference.

### Easing

Every movement uses one of these cubic-bezier curves; nothing moves linearly.

| Name | Curve | Used for |
|---|---|---|
| DRIFT | cubic-bezier(0.37, 0, 0.63, 1) | camera travel between focus points, progress bars, page scroll |
| PUNCH | cubic-bezier(0.40, 0, 0.10, 1) | camera snapping onto a subject (the zoom into Karp's face) |
| FOCUS | cubic-bezier(0.83, 0, 0.17, 1) | reticle snaps on the wall screens |
| SETTLE | cubic-bezier(0.16, 1, 0.30, 1) | landings after a transition, pull-back into the stone, UI pop-ins, map pulses |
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
| 0:05 | silhouette flicker | Karp's white silhouette flickers over the eye, flashes, then flickers again over him after the cut |
| 0:22.3 | silhouette blip | a two-frame white flash of Karp's silhouette, then a faint echo, a few frames after the cut to the interview |
| 0:07 / 0:21 | whip | velocity blur and a slight roll |
| 0:08 / 0:26 | red flash | red smear into black and white, regaining colour |
| 0:09 / 0:27 | curved push-down | the incoming picture has a lens-curved leading edge |
| 0:12 / 0:33 | push-up | the type rides out with its picture |
| 0:30.8 | pull-back | the eye shrinks into the lobby stone |

### Type

- **Inter is gone:**
  - Anton (heavy condensed) for impact type;
  - Archivo Black for the red type;
  - Archivo for titles and labels;
  - JetBrains Mono for the screens and ID card;
  - Space Mono for captions.
- **Red type is restyled after the reference:**
  - "There's a company", "Alex Karp" and "spy on people." have an inner bevel, a dark-red extrusion, a drop shadow and a red glow;
  - "spy on people." sits on a soft radial dark pad instead of a box.
- **No stacked words:**
  - "PALANTIR KNOWS / EVERYTHING / ABOUT YOU." and "I'D TAKE / THE HINT." are justified blocks in Anton;
  - each word hard-cuts on as it's spoken, and "YOU." and "HINT." are red;
  - "THEY / CHOSE IT." is the same in heavy grunge.
- **Captions:**
  - the Space Mono captions on a dark box now run throughout, for every spoken word that isn't shown as designed type;
  - words shorter than 5 frames share a box with the next word ("It's run", "Nobody forced", "And honestly,"), so nothing flickers;
  - the box is darker on the white article pages.
- **Vox-style texture:** a custom shader on the designed type gives turbulent displace (boiling edges), a displacement map from the A22 grunge texture, and noise inside the letters. The captions stay clean.

### Graphics

- **Bloomberg page:** a flat mobile-style layout of your screenshot (masthead with the Bloomberg logo, then the article block). A yellow highlighter sweeps across "Knows Everything About You" while the camera pans along the headline.
- **ID card**, crafted after the reference:
  - red corner brackets on Karp's face and a connector line, each drawing on with a subtle red glow;
  - a red frame that draws on, a halftone B&W photo with a white border wiping in from the right, and rows typing at 3 characters a frame;
  - the camera punches into his face on the PUNCH curve;
  - "Alex Karp" lands in reference red type on "Alex" and "Karp".
- **IRS TV**, in the style of your example image:
  - a dark desktop with a menu bar and clock, a green terminal window typing an analysis log, and an "IRS / Internal Revenue Service" wordmark;
  - "Analyzing tax returns…" with a progress bar counting up, and a dock;
  - it shows analysis rather than hacking, so it doesn't imply Palantir broke into the IRS.
- **Phone (ICE):**
  - a mobile browser with the 404 Media article (status bar, URL bar, slow scroll);
  - then the ELITE app (the name from the 404 Media headline): header, search field, a street map, a scan line, 4 dots with pulse rings, and a bottom sheet sliding up.
- **Wall of screens (US Army):** six different UIs, each starting a few frames apart:
  - a targeting map with a reticle snapping between grid points;
  - a scrolling feed log, a signal-bar meter and a radar sweep;
  - an imagery tile grid with a jumping selection;
  - a "TARGET ACQUISITION" progress panel.
- **Halo behind the stone:** a wide soft red light, masked off the stone and pedestal.

### Finish

- Blur toward the frame edges (a custom edge-blur shader, sharp centre).
- A hard vignette (clear to 45% of the radius, 85% black at the corners).
- The existing halftone dot screen, grain stepping at 20 fps, a lift and slight bottom darkening.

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
   - "There's a company" is 50 px on the building.
   - The Scene 1 block sits above the eye.
   - The two-tier title is at y 392/520.
   - The CIA label sits higher.
   - Captions move to y 550 on the tax form and y 380 above the phone.
8. **Constant-rate rotation on the radar.** The radar sweep turns at a constant rate, as a radar does. Everything else is eased.
9. **Image resolution.** The AI images are 940 × 1672. That's fine for 720p; a 1080p master would need them upscaled.
