# Critic review: Palantir reel (user request: rebuild after the user's notes, reference Video-24290.mp4 "is everything")

Panel: art director + Instagram Reels strategist (short-form video), separate agents, same evidence.
Pass: both at least 8.5/10. At most three rounds.

## Round 1
Version reviewed: revision 3 (commit bdaea2b), Palantir-Reel.tsrct built by build_reel.py v3.
Export: Previews/Palantir-Reel_preview_720p.mp4 (720 x 1280, 1,115 frames, -15.1 LUFS, -1.3 dBTP).

Scores: art director 7.0/10, Instagram Reels strategist 7.8/10. Panel score 7.0 (below 8.5).
Checkpoint of the reviewed version: Versions/Palantir-Reel-revision-round-1.json

Art director, main issues:
1. Titles and labels read as Inter (light Archivo), which the user banned.
2. The wall screens ignore the user's example style (they were cyan HUD panels, not desktops).
3. "spy on people." lacks contrast against the stone.
4. The ID card is further from the reference than it should be (small rows, red box across the whole row, red name doubling the card).
5. The same big-type treatment runs back to back (Anton blocks at 0:32 and 0:36); "ELITE" on the phone should go. "the CIA's" label shows a streak through "the".

Reels strategist, main issues:
1. "spy on people." contrast.
2. Captions jump between three heights (y 1363, 550, 380).
3. Big type crowds the safe area and the logo keep-out.
4. The Reuters headline leaves frame too soon.
5. The first frame's type ("There's") is too small for a hook.

Changes for round 2:
- Outfit (Light, Regular, SemiBold) replaces Archivo for titles, labels, "over" and the phone/TV UI text. Archivo Black stays for heavy type.
- Wall: six different desktops in the example's style (menu bar, terminal printing a log, a plain wordmark with a task and a progress bar, dock), green on near-black; wordmarks U.S. ARMY, MAVEN, TITAN, VANTAGE, GOTHAM, AIP, each window facing the middle of the wall.
- "spy on people.": brighter red, heavier black shadow, wider glow, on a near-black soft band (0.86), centred on the safe area.
- ID card: 360 x 372 px on screen, head-and-shoulders photo centred on the face, 30 px mono rows ("Name: Alex Karp", "Company: Palantir", "Role: CEO"), red box behind "Company:" only, pops from its corner (SETTLE); photo wipe clipped to its frame; red name removed, "Alex" / "Karp," captioned instead.
- Big type: Scene 1 and the ending in Archivo Black justified blocks (780 px, centred on x 506); "$130 MILLION" in JetBrains Mono Bold (800 px); THEY CHOSE IT. stays Anton grunge (760 px, centred on x 506).
- One caption line (y 1363) for the whole reel; S3c and S4b reframed; the phone's bottom sheet moved up.
- Reuters page held on the headline and photo, full width in frame.
- Hook type 60 px on the tower; the camera's zoom kept so the line stays inside the safe area.
- CIA label in Outfit SemiBold with a heavier shadow, lighter texture and a soft dark pad.
- "ELITE" replaced by a generic "Locations" header.

## Round 2
Version reviewed: commit eea47cc (revision 4), Palantir-Reel.tsrct built by build_reel.py (1356 actions, 673 layers).
Export: Previews/Palantir-Reel_preview_720p.mp4 (-15.1 LUFS, -1.3 dBTP).

Scores: art director 7.5/10, Instagram Reels strategist 8.4/10. Panel score 7.5 (below 8.5).
Checkpoint of the reviewed version: Versions/Palantir-Reel-revision-round-2.json (script: Versions/build_reel_revision_round2.py)

Art director, main issues:
1. The camera reads as flat 2D push-ins (lobby orb grows 10% with a fixed centre; the street drifts under 5%); no visible plane tilt. Also asked for 15 fps on twos.
2. The phone map still looks like a wireframe (equal-weight grid, faint squares, skeleton rows, caption on the sheet).
3. Thin geometric sans on "one of its / first investors", "the CIA's venture fund." and "over" is weak next to the heavy type.
4. Near-empty frames: the Bloomberg page (headline never whole, blank white bands), the Reuters page, and A17 as grey texture.
5. The silhouette before the cut is a generic blob without Karp's hair.

Reels strategist, main issues:
1. "I'D TAKE THE HINT." is complete for only 6 frames (needs the user: runtime and black are fixed).
2. Bloomberg: the highlighter skips "Palantir"; the headline is never whole; a blank band at the top.
3. The silhouette flicker blanks the white Scene 1 type (white on white).
4. "$130 MILLION" reads light, and the letter build shows a partial "$1" for 13 frames.
5. No display type for 17 s (asks for "MEDICAID DATA." and "UKRAINE." hits; needs the user's OK, not in the plan).

Changes for round 3:
- Camera: every shot travels between two named focus points (300-560 px on screen) with a 4-8 deg animated tilt. The coverage check now uses Tesseract's measured perspective (distance 1480 px, X tilt then Y tilt then roll, projected from the frame centre), and tracked graphics use the matching inverse mapping.
- Phone map rebuilt: blocks, wider main roads, a river, a park, a highway, street labels; red pins drop on the words with pulses and small camera nudges; a results card with redacted house numbers and distances, clear of the caption line.
- Titles: Outfit ExtraBold for "first investors" and the CIA label (now screen-fixed over the dark forest, about twice the size); "over" in mono; "$130" on "hundred" and "MILLION" on "million" in JetBrains Mono ExtraBold.
- Pages: Bloomberg recomposed as a mobile page from crops of the screenshot (three-line headline, highlighter over all five words line by line, held to the cut); Reuters recomposed (three-line headline, the photo, the quote highlighted as it is spoken); halftone, vignette and edge blur eased on white pages.
- A17: the camera follows the tyre tracks to a red targeting box drawn on "targeting".
- Silhouette: keyed from A04 (hair, face, hands) with a solid head and the traced jacket, placed with an exact copy of the S2a camera at f150; flickers on the 20 fps slots at f144 (offset), f149 (with a flash), f150, f153 (offset) and f157. The Scene 1 type has a dark edge so it reads over white.
- Ending: "I'D TAKE" cuts on "I'd", "THE HINT." on "the", so the full line holds 11 frames (the black at 1110 is fixed by the plan).
- Not changed: 20 fps stepping (it matches the reference's measured pattern, every third frame repeats); the extra display hits for Medicaid and Ukraine (not in the plan; a question for the user); the logo (not supplied).

## Round 3 (final round)
Version reviewed: commit 684069e (revision 5), Palantir-Reel.tsrct built by build_reel.py (1464 actions, 732 layers).
Export: Previews/Palantir-Reel_preview_720p.mp4 (-15.1 LUFS, -1.3 dBTP).

Scores: art director 7.6/10, Instagram Reels strategist 8.2/10. Panel score 7.6 (below 8.5). Highest panel score of the
three rounds (7.0, 7.5, 7.6), so this version is the one delivered. Reviewed build script kept at
Versions/build_reel_revision_round3_reviewed.py.

Art director, main issues:
1. Whip 1 (207-211) sits as a static diagonal split with the incoming plate covering ~40% for five frames; whip 2 creeps in.
2. Plate edges show as black wedges (2.0-2.9 s Bloomberg, ~5.0 s, 23.4-24.6 s Reuters); the Bloomberg caption lands on the byline.
3. "the CIA's venture fund." stays over the IRS push-down (285-294).
4. Five type treatments; the rounded geometric Outfit lines look soft next to the heavy faces.
5. The Reuters quote is too small (18 px cap); the snowy field is flat milky grey.

Reels strategist, main issues:
1. The silhouette flicker strobes 4 times in 0.53 s, over the 3-flashes-per-second limit (WCAG 2.3.1 / Harding).
2. The Reuters quote is unreadable on a phone.
3. The CIA label over the IRS screen.
4. The Bloomberg page sits low (caption on the byline; black band on the bottom edge; slivers on the Reuters page).
5. -15.1 LUFS is about 1 LU under the common -14 LUFS.

Changes made after the final round (technical defects, the flash limit, and the quote both critics flagged; not re-scored):
- Root cause of the black edges: Tesseract clips a 3D-tilted group to the screen before tilting it, so receding edges
  pull into the frame. The rig is now a 2D camera group with the picture layer tilting itself (an image layer is not
  clipped) and the overlays in a sibling group with the same tilt. A magenta-background debug build was scanned on every
  second frame of the reel and every frame of each whip and push: no exposed edges.
- Whips and push-ups: each moving shot is clipped to its own frame, so the cards move edge to edge with no early sliver;
  both shots in a whip share one roll curve.
- The CIA label ends at 285, when the IRS push-down starts.
- The flicker has three flashes (f144, f149-151 across the cut, f153); the f157 ghost is gone.
- Pages are flat (no tilt); the Bloomberg page is tightened so the byline ends above the caption line; the Reuters quote
  is set large (two lines cut from the article text, 1.55x) under a smaller photo and highlighted as it is spoken.
- Not changed (suggestions): the type system (Outfit vs. a heavy grotesque), the snowy field's grade, the whip easing,
  20 fps stepping (matches the reference), loudness (-15.1 LUFS; no target in the plan), extra display type for
  Medicaid/Ukraine (not in the plan), the logo (not supplied), the ending hold (runtime fixed).
