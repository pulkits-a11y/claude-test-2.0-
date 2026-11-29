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
