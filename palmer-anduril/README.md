# palmer-anduril

The Palmer Luckey edit's later part, from VO 32.25 s (where PalmerVR ends) to the end:
"At 21, Zuckerberg buys the whole thing for two billion dollars ... He came back to build military
headsets with him." 1920x1080, 48.2 s, rendered at 60 fps. Cut in the style of reel Db0cUUZhUAE (a
narrated history of Japanese cinema): white word-by-word captions that blur or rise into place,
red and pink keywords, inverted and white strobe frames, a name card on white, a typed timeline, a
poster wall, a red caption box, a B&W chromatic-aberration name, title cards, and a clip window on
white. `REFERENCE.md` holds the reel measured frame by frame and maps each of its devices to the
line it carries here.

## Layout

- `index.html`: the root. Scenes `sA1`..`sO` (pictures and their graphics), `caps` (every caption,
  one captions track), `fx` (the white strobe frames), and three sound tracks (`vo`, `music`, `sfx`).
- `compositions/*.html`: one file per scene, written by `scripts/build.py`.
- `scripts/edl.py`: the edit itself: every shot (source, in-point, crop, frames), every caption
  group with each word's frame, the credits. Frames are on the reel's 30 fps grid.
- `assets/clips/`: the 72 shots, cut by `scripts/prep.py`. `assets/audio/`: the three sound tracks.
  `assets/fonts/`, `assets/tex/`: faces and paper textures.

## Rebuild

```bash
bash ../palmer-edit/scripts/fetch_raw.sh            # the Palmer clips and the VO, into palmer-edit/raw
bash scripts/fetch_drive.sh /tmp/pa_dl               # money, cinematic and texture files (sources.tsv)
python3 -I scripts/prep.py ../palmer-edit /tmp/pa_dl # clips, vo_raw.wav, textures
python3 -I scripts/mix_audio.py <Frozen Thunder.wav> <sfx dir>   # vo/music/sfx .m4a (Epidemic files not committed)
python3 -I scripts/build.py                          # index.html and compositions/
npx hyperframes render --fps 60 --quality delivery -o out.mp4
```

Word timings come from the voiceover's waveform: after every pause whisper's word times were
early (it put "At" in the silence before it), so each pause's first word starts where the sound
does (`scripts/edl.py`). The music's drop (62.155 s into the track) lands on "He beats all of them".

Frame-level effects are built inside each scene, because a layer above a scene can't see into it:
inverted frames are a white layer in difference mode, the defocus flickers blur the scene's own
wrapper, and captions on an inverted frame switch to their inverse colour (red reads cyan, as in the reel).
B&W shots that also carry chromatic aberration are desaturated in `prep.py` (the treatment
desaturates after it splits the channels, which would erase the fringes).

This footage is brighter than the reel's, so the white captions get help where it shows: the
brightest daylight shots under captions (sea spray, desert, pale sky) carry a darkening grade
(`DIM` in `build.py`), the captions and credits carry a faint wide shadow that disappears on dark
footage, and the protest sign under "hated" plays as a negative close-up with the word between the
sign's lines. The Iron Man clips are HDR (BT.2020 PQ) and are tone-mapped to BT.709 in `prep.py`;
`delogo` boxes in the EDL paint out burned-in corner marks and titles.
