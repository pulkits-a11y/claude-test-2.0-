# kanye-film: version 6 of the Kanye West film

The film (1920x1080, 60 fps, 95.7 s, no music) with two parts rebuilt and one line cut:

| film time | what | from |
| --- | --- | --- |
| 0:00-0:13.2 | the Grammy speech | version 5, untouched |
| 0:13.2-0:25.3 | **"This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed worldwide."** | new, on reel DhOLgC5NHF6; a black-and-white concert clip where the reel has blue |
| 0:25.3-0:28.0 | "until 2022, when he lost all of it." | version 5; "to the only man who could ever beat him" is cut |
| 0:28.0-0:36.4 | **"Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So he calls the album"** | new, on reel DhDtnooTyWW |
| 0:36.4-1:35.7 | "The College Dropout" to the end | version 5, untouched |

`renders/kanye-west-film-v6-straight-in.mp4` is the same film without the Grammy speech: it opens on "This is the most hated man" (82.5 s).

`assets/scene.js` draws both parts on one canvas from the time alone (`index.html` plays them back to back in HyperFrames). Measurements: `REFERENCE.md`. Sources: `CREDITS.md`.

    python3 scripts/prep.py ../kanye-edit/raw <models> [group ...]     cuts the pictures (needs renders/v5.mp4 for the two men, renders/ground for the grass)
    python scripts/grass.py renders/ground/day.png day 2240 24         a ground (day, dusk; lawn at 1920), with Blender's bpy
    python3 -I scripts/mix.py <new voiceover> <old voiceover> <sfx>    builds assets/mix.wav
    bash scripts/render.sh [73-116 | sound]                            draws and puts the film together: renders/kanye-west-film-v6.mp4
    python3 -I scripts/check.py                                        every frame against its source, loudness, the joins
    node scripts/stills.mjs <folder> 24 f98                            test pictures
