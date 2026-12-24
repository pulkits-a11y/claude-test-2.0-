# kanye-film: version 7 of the Kanye West film

The film (1920x1080, 60 fps, 95.7 s, no music) with two parts made new:

| film time | what | from |
| --- | --- | --- |
| 0:00-0:13.2 | the Grammy speech | version 5, untouched |
| 0:13.2-0:25.3 | **"This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed worldwide."** | new: reel DhOLgC5NHF6; "Kanye West" is the grid of the Palmer Luckey film (reel DhA7TGuux7-, its "dressed like") |
| 0:25.3-0:28.0 | "until 2022, when he lost all of it." | version 5; "to the only man who could ever beat him" is cut |
| 0:28.0-0:40.9 | **"Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So he calls the album The College Dropout and becomes a star overnight. And that's how it went."** | new: reel DhDtnooTyWW, its TV screens for the album |
| 0:40.9-1:35.7 | "Every time somebody said no" to the end | version 5, untouched |

`renders/kanye-west-film-v7-straight-in.mp4` is the same film without the Grammy speech: it opens on "This is the most hated man" (82.5 s).

What the user asked for after version 6, and what holds for the next one: moving clips, never one photo with a zoom; clips at their own speed, the camera still; no beeps, only shutters, clicks and ticks;
one caption at a time; the ring only on "his beats"; "Back In 2002" in the middle of the frame.

`assets/scene.js` draws both parts on one canvas from the time alone (`index.html` plays them back to back in HyperFrames). Measurements: `REFERENCE.md`. Sources: `CREDITS.md`.

    python3 scripts/broll.py ../kanye-edit/raw [group ...]             cuts the 88 clips (assets/seq); its table is the shot list
    python3 scripts/mattes.py [shot ...]                               cuts the people out who stand in front of the type (SAM 2)
    python3 scripts/prep.py ../kanye-edit/raw <models> [group ...]     the wall, the video page, the records, the polo portrait, the grass
    python scripts/grass.py renders/ground/dusk.png dusk 2240 24       the grass itself, with Blender's bpy
    python3 -I scripts/mix.py <new voiceover> <old voiceover> <sfx>    builds assets/mix.wav, and renders/cues.json for Real SFX's critique
    bash scripts/render.sh [73-116 | sound]                            draws and puts the film together: renders/kanye-west-film-v7.mp4
    python3 -I scripts/check.py                                        every frame against its source, loudness, the joins
    node scripts/stills.mjs <folder> 24 f98                            test pictures
