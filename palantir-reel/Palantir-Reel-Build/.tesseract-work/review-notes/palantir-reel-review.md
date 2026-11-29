# Critic review: Palantir reel (user request: build the reel from Palantir-Reel-Edit-Plan.md, 720p preview)

Panel: art director + Instagram Reels strategist (short-form video), separate agents, same evidence.
Pass: both at least 8.5/10. At most three rounds.

## Round 1
Version reviewed: Palantir-Reel.tsrct built by build_reel.py with the master limiter (1014 actions, 434 layers).
Export: Previews/Palantir-Reel_preview_720p.mp4.

Scores: art director 6.8/10, Instagram Reels strategist 7.2/10. Panel score 6.8 (below 8.5).
Checkpoint of the reviewed version: Versions/Palantir-Reel-build-round-1.json

Art director, main issues:
1. Grade far darker than the reference (median luma 13-27 against 42-73).
2. Missing silhouette wipe; flat curved push-downs; the card cuts out about 3 frames before A24 arrives.
3. ID-card brackets touch the face; the card is mostly empty.
4. Weak red glow; the halo is a flat plateau that sits over the pedestal.
5. Captions on the phone screen; the built maps look like placeholders.

Reels strategist, main issues:
1. Too dark (median 23.4 against 57.5).
2. "Nobody" is on screen for only 2 frames.
3. Red type below 3:1 contrast; the Scene 1 stack's top word sits outside the 4:5 crop.
4. Missing silhouette wipe; the ID card is complete for only about 2 frames.
5. The ending sags: the card vanishes, A24/A25 are dark, the final stack is small (that last point needs the user).

Needs the user (from the critics): caption pace (one word at a time is the chosen style); the final stack's size and hold (runtime is fixed); re-timing "Nobody" against the alignment file; the missing logo.

Changes for round 2:
- Per-plate levels lift (white point at p99.5, gamma to a median target of about 56 for photographic shots and about 45 for stones). Cool grade eased. Dims mostly 0-0.05. Vignette 0.20, bottom darkening 0.22, halftone strength 0.20.
- Silhouette wipe f149-166, traced from A04. Curved leading edge on both push-downs. Card type and the $130M type ride out with their push-ups.
- Brackets re-tracked on the face. Card moved up (y 244-594) with a 312 x 220 photo. Rows typed at ~3 characters a frame (complete at f193). The card whips out with the plate and fades.
- Red type: stronger glow, soft shadow, and a blurred black underlay behind both red lines.
- Halo: disc the size of the stone with a heavy blur; both the stone and the pedestal masked out.
- Phone-shot captions at y 560. Maps rebuilt: street grid, blocks, a river and a park on the phone; contours, grid, UI frame and ticks on the wall.
- "Nobody forced" in one caption box. Scene 1 stack centred on y 550.
