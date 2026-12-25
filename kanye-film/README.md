# kanye-film: version 8 of the Kanye West film

The film (1920x1080, 60 fps, 82.5 s, no music). It opens straight on the new start:

| film time | what | from |
| --- | --- | --- |
| 0:00-0:14.85 | **"This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed worldwide, until 2022, when he lost all of it."** | new: the first eleven seconds of reel De4q8RtoL29, shot by shot |
| 0:14.85-0:27.7 | "Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So he calls the album The College Dropout and becomes a star overnight. And that's how it went." | version 7: reel DhDtnooTyWW, its TV screens for the album |
| 0:27.7-1:22.5 | "Every time somebody said no" to the end | version 5, untouched ("to the only man who could ever beat him" is cut) |

`renders/kanye-west-film-v8-start.mp4` is the start alone (14.85 s), `renders/kanye-west-film-v8-with-speech.mp4` the film with version 5's Grammy speech in front (95.7 s).

The start, by the reel's shots (times in seconds; everything in it is a moving clip):

| time | words | shot of the reel | clip |
| --- | --- | --- | --- |
| 0.00 | This is the most | A: the camera is already falling, and eases out | the 2009 VMAs, he points |
| 1.04 | hated man | B: soft cut to the same picture closer, black and white; the word flickers in | the same take |
| 1.79 | in the music | C: the clip in a white frame, sliding in over itself, large, blurred, black and white | the BBC studio |
| 2.46, 2.96 | industry | D, E: black and white, then a soft cut to the same closer and in colour | the Fast Company stage |
| 3.50, 4.13 | Kanye West | I: framed on black, burnt out for three pictures, then closer over the whole frame | Forbes, the car park |
| 4.88 | A college dropout | F: he slides twice as far as the wall behind him, which loses its colour; the line stands between them | an early interview in a red cap |
| 5.88 | who built a $2 billion / empire music fashion | G: the white card, five pictures each larger than the last, then the four names slide out from behind it; the picture changes on "music" and "fashion" | Forbes and its shoes, a vocal booth, a Yeezy show |
| 10.04 | stadiums / packed / worldwide | J, K: pull-backs with motion blur, each word a little after its cut | the stadium tour |
| 12.25 | until 2022 | H: a small window on black, two white flashes, the same nearly twice as large | he walks into his empty office |
| 13.71, 14.29 | when he lost / all of it | I again: framed, burnt out, closer | the man in the burning room |

What the user asked for, and what holds for the next one: moving clips, never one photo with a zoom; clips at their own speed; no clip twice; the reel's camera, blur and cuts exactly; no beeps, only shutters,
clicks, ticks and a little air, nothing low or loud; the ring only on "his beats"; "Back In 2002" in the middle of the frame.

`assets/scene.js` draws both parts on one canvas from the time alone (`index.html` plays them back to back in HyperFrames). Measurements: `REFERENCE.md`. Sources: `CREDITS.md`.

    python3 scripts/start_clips.py ../kanye-edit/raw [name ...]        cuts the start's clips and the four logos (assets/seq/s_*); its table is the shot list
    python3 scripts/mattes.py s_f s_i s_i2                             cuts him out of three of them (SAM 2); then once:
    python3 scripts/start_clips.py ../kanye-edit/raw plate wall        the wall without him, and the wall behind his name turned down
    python3 scripts/broll.py ../kanye-edit/raw [group ...]             cuts the clips of "Back in 2002 ..."
    python3 scripts/mattes.py [shot ...]                               cuts the people out who stand in front of its type
    python3 scripts/prep.py ../kanye-edit/raw <models> [group ...]     the records, the polo portrait, the grass
    python scripts/grass.py renders/ground/dusk.png dusk 2240 24       the grass itself, with Blender's bpy
    python3 -I scripts/mix.py <new voiceover> <old voiceover> <sfx>    builds assets/mix.wav, and renders/cues.json for Real SFX's critique
    bash scripts/render.sh [210-293 | sound]                           draws and puts the film together: renders/kanye-west-film-v8.mp4
    python3 -I scripts/check.py                                        every frame against its source, loudness, the joins
    node scripts/stills.mjs <folder> 24 g84 f98                        test pictures
