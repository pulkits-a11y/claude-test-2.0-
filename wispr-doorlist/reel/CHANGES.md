# Wispr Flow × Doorlist v13: what changed

v13 is a sound pass. The picture is the same as v12.

It covers two requests:
1. Thunderstruck as the background music, edited with breaks, risers, dims and fades instead of laid under the video.
2. Better sound effects. Every effect you flagged is fixed, and the effects across the rest of the video were redone the same way.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_1080p25.mp4`: the v13 final. 1920×1080, 25 fps, 39.52 s (988 frames), H.264 with 256 kb/s AAC |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: one frame per shot from the final (51 shots) |
| Export log | `export/export_log_1080p.json`: the export's progress and its measured audio |
| Editable project | `WisprDoorlist.tsrct`. Each piece of the song and each sound effect is a named Audio layer. The cuts, dims, filter sweeps and fades are mixer automation on each layer, so they can be moved by hand |
| Generator | `.tesseract-work/tools/build13.py` (the sound is at the end of the file), assembled by `make.py` |
| Sound sources | `source/audio/music/thunderstruck_instr.wav` (your upload, decoded) and `source/audio/sfx_es/` (the new effects). Both stay on disk and out of git. `.tesseract-work/sfx_es_manifest.tsv` lists each effect with its Epidemic Sound ID |

## 1. The music: Thunderstruck, edited to the story

The song is cut into five pieces. Each join sits inside a moment of silence, so no join can be heard. Like the reference reel, the video has four drops, and each comes after a short break with a riser.

I measured where the song's hits fall and placed the pieces so that they land on the picture. Frames are at 25 fps.

| Frames | Time | Moment | What the music does |
|---|---|---|---|
| 0–63 | 0:00–0:02.5 | The hook wall | The intro riff, brought up in level and filtered at first. The filter opens over the wall, so it builds |
| 64–66 | 0:02.6 | The white-out | **Break.** The music stops for a tenth of a second, and a riser fills the gap |
| 67 | 0:02.7 | The party | **Drop 1.** The song's first "thunder" hit lands on the cut, with a boom and a sub drop |
| 90–100 | 0:03.6–0:04 | The door | The music is muffled while the door is shut, as if heard through a wall |
| 101 | 0:04 | "Doorlist" | The door opens on the song's next hit, and the music opens up |
| 146, 213, 236 | 0:05.8, 0:08.5, 0:09.4 | The whip to the wristbands, the aerials, the US map | Each lands on one of the song's own hits |
| 303–309 | 0:12.1–0:12.4 | "So why…" | The last hit rings out and the music stops. The question starts in silence |
| 330–374 | 0:13.2–0:15 | The question | The riff creeps back in, quiet and filtered, opening as the question goes on. It stops a breath before "Because" |
| 377 | 0:15.1 | "Because" | **Drop 2.** The full band comes in (the verse), with a riser, a boom and a sub |
| 551–571 | 0:22–0:22.8 | "making the smarter" | Dimmed under a filter inside the barrel card. It opens fully on the white flash at "move" |
| 611–619 | 0:24.4–0:24.8 | "…distribution" | **Break.** Silence, with a riser |
| 620 | 0:24.8 | "$2B" | **Drop 3.** The loudest part of the song before the solo comes in |
| 796–805 | 0:31.8–0:32.2 | "what" | Dips 12 dB and goes muffled |
| 806 | 0:32.2 | "Doorlist" | The music slams back with the flash |
| 822–888 | 0:32.9–0:35.5 | The competitor line (the clock) | Dimmed 8 dB and darkened under the ticking clock. It slowly opens towards the end |
| 888–889 | 0:35.5 | Before "The distribution" | **Break.** Silence, with a riser |
| 890 | 0:35.6 | "The distribution" | **Drop 4.** The slam that ends the song's stop-start section |
| 978–979 | 0:39.1 | Before "come" | A two-frame break |
| 980 | 0:39.2 | "come" | The song's own final chord, with a boom, to the end |

The music also ducks under the voice by itself, through a compressor on each piece that listens to the voice. A presence dip (−4 dB at 2.8 kHz) makes room for the voice.

## 2. Your notes, one by one

Each v12 sound you named is gone. Nothing new reuses the v12 sounds.

| Your note | What was there in v12 | v13 |
|---|---|---|
| 0:01: want a camera shutter | A pop for each tile, glitch text sounds and camera-flash zaps | A real camera shutter on every white block, tile and flash on the wall. The runs of tiles (the college at 35–40, the parties at 55–60) are fast shutter runs, like a camera on motor drive. A heavier shutter marks each topic switch |
| 0:07: the glitch is bad | A glitch where the wristbands turn into the phone, a glitch on the QR, a select tone | A heavier shutter as the bands turn into the phone, a short one as the screen wakes, a single shutter as the QR flashes in |
| 0:08: remove the checkmark, don't replace it | A tick on the check badge | Removed. Nothing plays there |
| 0:12: a shutter for each word | One hit on "So" | A shutter on every word of the question as it pops up. "dictation" gets a two-part shutter, and "app?" a heavier one. The negative flash into the question is a big SLR shutter |
| 0:16: want a camera shutter for the switching | Glitch text sounds on the title cuts | A shutter on every title switch: a motor-drive run through the 13 quick cuts, then a fuller shutter on each of the three flash cuts (the GPU rack, the fan wall, "accurate") |
| 0:18: the whoosh is bad | A deep whoosh on the WER card | A shutter on the hard cut to the card, and a soft, short swish as it zooms out |
| 0:21: horrendous, replace it | A glitch and a whip | A clean shutter on the hard cut to the stage, and another on the cut to the team |
| 0:22: fix it | A spinning sound on the barrel card and a flash sound on "smarter" | A big SLR shutter on the negative flash into the barrel card (as at 0:12), a shutter on each word, and a heavier shutter on the white flash at "move" |
| 0:23: remove it | A whoosh on the grid and HUD beeps | Removed. 0:23 has no effects |
| The switch to 0:28 | A transmit sound under the graph and a tone on the brackets | A fast, bright swish on the whip to "acquire", and a shutter as the green brackets lock on Wispr Flow, like a viewfinder. Another shutter plays as the brackets take Doorlist |

## 3. The rest of the video, done the same way

I measured each v12 sound for how tonal it is, meaning how much of it is beep rather than noise. The ones you flagged were almost all tonal and beepy, and real camera shutters are not. So v13 uses one consistent set of sounds, the one the reference reel uses:

- **Camera shutters** on cuts, flashes and words popping up. There are eight recordings from six real cameras, rotated so that a run never sounds like a loop.
- **A few clean whooshes**, only on the big camera moves and whips.
- **A boom and a sub drop** under each of the four drops.
- **A riser** into each drop.
- **Tiny clicks**, only on the down arrows and the campus lights.

Removed everywhere:
- Every glitch, beep, chime, pop, select tone and UI sound.
- The ticks on caption lines.
- The power-down before the question.
- The sparkle on the wordmark.

The other v12 effects were replaced:

| Frames | Moment | v13 |
|---|---|---|
| 0 | The first frame | A shutter |
| 10 | "Flow": the white silhouette | A two-part DSLR shutter across its three flashes |
| 89 | The white frame into the door | A big SLR shutter |
| 96 | The camera trucks past the door | A soft swish |
| 101 | The Doorlist wordmark | A hard boom on the song's hit |
| 114 | The glitch to the Rotunda | A bright swish (no glitch sound) |
| 130, 146 | The whips | Short dry swishes |
| 165, 171, 177 | The wristbands rise in | A soft swish each |
| 219, 227, 234 | The aerial cuts, the US map | Shutters |
| 274–301 | The crowd match cuts under the counter | A motor-drive shutter run, with a fuller shutter as "3,000,000+" lands |
| 389 | The dive through the waveform | A bright swish |
| 459–481 | The WER card, the arrows, the scroll | A shutter, a soft swish, tiny clicks, a swish |
| 513 | The Wispr Flow logo | A shutter |
| 643, 730, 781 | The camera moves on the canvas | Swishes |
| 787–802 | "That's exactly": the cards switch pictures | A motor-drive shutter run, which stops for the "Doorlist" flash |
| 806 | "Doorlist": the punch-in flash | A boom and a shutter |
| 829 | The clock | The clock tick (kept) |
| 908, 963 | The cuts to the team and the Lawn | Shutters |
| 938 | The particles gather into the map | A deep reversed whoosh |
| 980 | "come" | A boom under the song's final chord |

The party crowd ambience under the party and through the door is kept, a little quieter.

## 4. The mix

- **Levels.** The voice leads. Before the master, the music sits 8–16 dB under the voice. It sits lower in the dims, which is on purpose. Most shutters peak 7–17 dB under the voice, so they are felt more than heard. The drops are the only sounds that come up to the voice's level.
- **Master.** A gentle compressor (2.5:1), then a true-peak limiter with its ceiling at −2 dBFS.
- **The delivered file (AAC 256 kb/s), as measured by the export:** −14.3 LUFS integrated (−14.28), with a −2.0 dBTP true peak (−1.96). The target was −16 to −14 LUFS with a true peak of −1 dBTP or lower.

I cannot listen to audio from this machine. I checked the sound in three ways:
- **Timing.** I measured every hit of the song in the decoded file and checked the rendered music against its frame. Each lands within a frame.
- **Joins.** I checked that each join between the pieces of the song falls in true silence.
- **Balance.** I measured the voice, music and effects levels per section by muting each part in turn. A sound classifier confirmed that the shutters and booms are what they say they are. It also found no vocals or guitar solo in the parts of the song I used, though it is only a coarse check.

Please listen through once on headphones and on a phone speaker.

## 5. Licensing

- **Thunderstruck is a commercial AC/DC recording, so posting it carries copyright risk.** It may be muted or blocked, or the post taken down, on Instagram, TikTok or YouTube, especially on a branded or commercial account. I used it because you asked for it. The music is separate layers in the project, so it can be swapped for a licensed track without touching the effects.
- The new effects are from Epidemic Sound. They need an Epidemic Sound subscription that covers the channel posting the reel.

## Where v13 had to choose

1. **"Fix more other stuff too."** I read this as the rest of the sound, since the message is about the music and the effects. Every effect in the video was redone, not only the ones at your timestamps. The picture is unchanged from v12.
2. **The checkmark at 0:08.** You said to remove it and not replace it, so 0:08 has no effect on the check badge. The cut to the aerials just after it (0:08.5) carries only the song's own hit.
3. **The song's structure.** A 40-second reel cannot use the song in order. I took the riff and the "thunder" hits for the first 12 seconds, the verse for "Because", the loudest part before the solo for "$2B", the slam that ends the stop-start section for "The distribution", and the song's real ending for the last word. The guitar solo is left out, so it does not fight the voice.
