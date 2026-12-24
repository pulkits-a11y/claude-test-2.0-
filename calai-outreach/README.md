# calai-outreach

"25 assistants sending 100 cold emails each, every single day, for two years. 220,000 creators contacted, and only 2,000 actually signed. 1%.
But the outreach wasn't the real game. The real game was what he did with the ones who said yes." (1920x1080, 60 fps, 16.875 s, voice and
effects, no music.) It is 40.90-57.775 s of the voiceover, ready to drop into the Cal AI edit. The style is `kanye-yeezy/`'s, which the user
called perfect: white paper, its measured camera curves, smears, circle and lens blur, flicker and grain, the black label, the caption face.
What stands on the paper is new: toy figures and objects made in Blender, and a crowd of phones in real 3D space.

| Time (s) | Words (voice) | Picture |
| --- | --- | --- |
| 0.00-1.13 | 25 assistants | the wall: all 25 on a video call, numbered, in hoodies behind laptops with the Cal AI apple; the letters come out of order |
| 1.13-3.25 | sending 100 cold emails each | one of them slides in; a hundred envelopes leave along fourteen thin lines while the black label counts to 100 |
| 3.25-5.71 | every single day for two years | the camera along a calendar: 1, 2, 3 July 2024 crossed out on the words, then a run to 30 June 2026 |
| 5.71-8.29 | 220,000 creators contacted | one creator's phone; the camera pulls back and up and phones stand up to the horizon, each playing a reel; a Cal AI message lands on every one |
| 8.29-9.33 | and only 2,000 | 99 in 100 fall over like dominoes and fade into the paper, the number runs down |
| 9.33-10.46 | actually signed | the first creator's phone, now with Cal AI on it; the label is a dotted line and "signed" is written on it |
| 10.46-11.83 | 1% | a hundred creators in white plaster, one in colour: the bodybuilder |
| 11.83-13.75 | But the outreach wasn't the real game | "the outreach" struck out in red under falling envelopes; the camera goes down to the heap they end in |
| 13.75-15.21 | The real game was what he did | the seven who signed, a line from each running up to Alfie Dickens talking (his podcast, 8:12) |
| 15.21-16.88 | with the ones who said yes | the bodybuilder flexes on the Cal AI box, the others around him, "yes" falling as speech bubbles |

One canvas draws every picture from the time alone (`assets/scene.js`): 405 pictures at 24 a second, the motion stepped at 16. `CUTS` is the edit,
the tables above the scenes are the camera, `SC` says for each scene what draws it and how it blurs. The words' times were read off a spectrogram
(whisper's were up to 0.7 s off). The crowd is `crowd()`: about 6,700 phones in one draw call, 1 in 100 of them stays.
The user asked for creators' reels inside phones, and for one or two bodybuilders among the influencers (there are two, and assistant 15 lifts too).

## Render

```bash
bash scripts/render.sh
```

About 5 minutes on 4 cores. The pictures stay in `renders/frames`, so a change redraws only its own (here the signature) and leaves the rest:

```bash
bash scripts/render.sh 224-251
```

After a change to the sound only, this puts the new mix under the same picture in seconds:

```bash
bash scripts/render.sh sound
```

`scripts/frames.mjs` takes the pictures from the canvas itself. `npx --yes hyperframes@0.10.15 render --fps 24 --format png-sequence` draws the
same ones bit for bit, about four times slower. `npx --yes hyperframes@0.10.15 check` passes with no errors.

## Sound

`python3 -I scripts/mix.py ../calai-edit/raw/vo_elevenlabs.mp3 <sfx dir>` builds `assets/mix.wav`: the voice at -16 LUFS and a light effect on
every move, about 11 dB under it, with nothing below 110 Hz (the user does not want loud, bassy hits). The Epidemic Sound files are not
committed; the script lists their names.

## Assets

- `python3 -I scripts/logo.py ../calai-edit/raw/reel09*.mp4`: the logo as outlines (`assets/logo.json`), traced from the app's own title card.
- `scripts/blender/` (Blender 5.3 as the Python module `bpy`, plus pillow): `assistant.py` (25 looks, six typing poses), `creator.py` (the seven
  influencers), `objects.py` (envelope, calendar, phone, box); `render_all.sh` runs them all. `python3 -I scripts/cutouts.py <render dir>`
  trims the renders into `assets/img`, then `node scripts/wall.mjs` lays out the wall.
- `bash scripts/fetch_stock.sh <dir>` and `python3 -I scripts/clips.py ../calai-edit/raw <dir>`: the reels in the phones and Alfie's clip (`assets/seq`).
- `python3 -I scripts/font.py <folder with texgyreheros-bold.otf>`: the type. Sources and licences are in `CREDITS.md`.
