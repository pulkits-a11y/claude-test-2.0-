# buffett-berkshire

"The same man took Berkshire Hathaway, a failing textile": 35.000-38.783 s of the user's Buffett video
(`buffett_v3a_60fps_r3.mp4`, 1920x1080, 60 fps, 227 frames), rebuilt frame for frame on the opening of reel
DgiKYN7IpUS ("You Posted about" / "The value of" / MATHEMATICS / "As the Foundation for Everything"). Time 0 here is
35.000 there; the render drops straight into the user's timeline.

| Time (s) | Frames | What | Reel frames |
| --- | --- | --- | --- |
| 0.000-0.750 | 0-44 | The car shot (caption removed) slides in under the cut's white flash; "The", the white box, "Same" glitching grey/pink/red in stair-stepped copies, "man", then the dots overlay | f0-f26 |
| 0.750-1.000 | 45-59 | "took" in black on the linen, entering at 1.36x with a defocus blur; the dots go black and thin out | f27-f31 |
| 1.000-2.350 | 60-140 | BERKSHIRE HATHAWAY in red (scale 1.61 to 1, then a slow drift) behind black cards: the tall card, the plus with the dot-matrix hands, the stepped circle (three cards) with the fresco hands, the finance formulas, a spinner, an orbit diagram, then 14 pictures every 4 frames (big cards replace each other, medium and small ones land on the last big one); the red glitch; faint TV lines | f40-f63 |
| 2.350-3.367 | 141-201 | The vertical cutout of the textile footage drifting in under a black bar and the red glitch's spill; "a" and "failing" above it, a black bar then red "textile" under it; the words fade | f64-f104 |
| 3.367-3.783 | 202-226 | The user's own spools shot, unchanged | |

Everything is one canvas drawn by `renderAt(t)` in `compositions/berkshire.html`; cuts, words and pictures change on
the 1/60 s grid, motion is continuous. The words are variables in `index.html`.

## Render

```bash
bash scripts/render.sh renders/berkshire_60fps.mp4
```

Four 240 fps passes offset by j/960 s (the render-only `timeOffset` variable), averaged 8 samples per frame across a
180-degree shutter, with `assets/mix.wav` muxed in. `WORK=<dir>` keeps the passes between runs.

## Sound

`assets/mix.wav` is the voice without the background music, plus a click on every picture of the Berkshire Hathaway
section (frames 60-128, one every 4 frames, quieter than the voice):

- `vo_clean.py <user video> <remotion-video/public/buffett/audio/vo_full.mp3> assets/vo.wav`: the line taken from the
  clean voiceover recording, found by cross-correlation (it sits at 15.550 s of it, correlation 0.96 with the user's
  mix) at the gain it has in the user's mix (+8.9 dB), peaks held at -1 dBFS.
- `mix_sfx.py <click.wav> assets/mix.wav`: the clicks, from Epidemic Sound's "Mechanical, Click, Heater Fan, Small,
  Thermostat, Click On Or Off" (not committed), one sharp transient per picture, small fixed variations in level and
  pitch.

## Assets

Built by the scripts in `scripts/` (run from this folder, each with `python3 -I`):

- `car_clean.py <user video> <car.mp4>`: the car shot without its burned caption (each word rebuilt from the
  frames before it appeared, aligned by homographies; "The" filled from the seat around it).
- `prep_assets.py <user video> <car.mp4> <untold.mp4> <dots overlay> <hands video> <44.webp> <Creation of Adam scan>
  <remotion-video/public> <@fontsource/poor-story dir> <Inter OFL.txt>`: the footage sequences (`car/`, `rect/`,
  `tail/`), the audio, the linen, the dots data (`dots.js`), the dot-matrix hands, the two forearms, the tall card,
  the fonts.
- `prep_photos.py <photo folder> <yunet.onnx>`: the 14 picture cards in `pics/`.
- `tex2svg.mjs '<TeX>' <out.svg>` (mathjax-full): `eq_left.svg` (discounted cash flow) and `eq_right.svg`
  (compound interest).

Sources: the car, textile and spools shots, the audio, the linen, the dots overlay and the dot-matrix hands are the
user's (their video and Drive). The textile cutout is the same footage from its clean source (`untold.mp4`). The
forearms are cut from the public-domain Wikimedia Commons scan of The Creation of Adam. The pictures come from the
user's Drive folders, whose `sources.txt` lists each one: public domain (the 1947 yearbook photo, the 2015 SelectUSA
portrait, Hathaway Mills), CC BY 4.0 (the 2010 premiere portrait; attribution on Wikimedia Commons), the 1955/1965/1966
Berkshire Hathaway annual report covers, and editorial photos found on Instagram (the mill sign, the 1970s office, the
1980s portrait, the suspenders, the dollar, the seated portrait, the certificate). Fonts: Inter Display and Poor Story,
both SIL OFL (licences in `assets/fonts/`).
