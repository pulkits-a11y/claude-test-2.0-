# kanye-yeezy

"The 350s. The 700s. People camping outside stores for days, until almost a tenth of everything Adidas sold was Yeezy."
(1920x1080, 60 fps, 7.917 s, voice and effects, no music.) It is 34.80-42.72 s of the voiceover, ready to drop into the Kanye
West edit, and is built frame for frame on the white-paper part of reel DhQRUnbK9u_ (`REFERENCE.md`), with Yeezys standing where
the reel's characters stand.

| Time (s) | Words (voice) | Picture | Reel frames |
| --- | --- | --- | --- |
| 0.00-1.13 | The 350s | the camera falls back from a wall of thumbnails, two rows sliding against each other; the letters come up out of order; red, burnt-out and blue frame | 45-61 "our show" |
| 1.13-2.33 | The 700s | the same, mirrored, with 700s | 45-61 |
| 2.33-3.46 | People camping outside stores | the pan along ten Yeezys (five 350s, five 700s), smeared where it is fastest; the words are written on the board under them | 62-88 "give ten clippers the exact" |
| 3.46-4.58 | for days | cut wide: the ten above a clip of the crowd outside a Foot Locker, ten lines running from the shoes to it | 89-115 "same podcast" |
| 4.58-5.71 | until almost / a tenth of | one shoe slides in, the words rise under it, the black label opens | 116-154 "one finds controversy" |
| 5.71-6.75 | everything / adidas sold | the same with five adidas shoes changing in place | 155-186 "one finds a story" |
| 6.75-7.92 | was yeezy | the Zebra on a "350" box, the words behind it, one-dollar notes falling | 225-252 "billion dollar idea" |

One canvas draws every frame from the time alone (`assets/scene.js`). The picture changes 24 times a second and its motion 16 times,
as in the reel. The smears (each scene's own shutter), the circle blur of the wall, the lens blur, the glitch frames, the colour
fringe, the flicker and the grain are WebGL passes; their numbers are measurements of the reel.

## Render

```bash
bash scripts/render.sh
```

About 6 minutes on 4 cores. To change one scene only, and leave every other frame and the sound bit for bit as they are:

```bash
bash scripts/patch.sh 83 110
```

(first picture and the one after the last, on the 24 fps grid, at two cuts: 0 27 56 83 110 137 162 190).

## Sound

`python3 -I scripts/mix.py <voiceover> <sfx dir>` builds `assets/mix.wav`: the voice at -16 LUFS and an effect on every move (a hit
and air on each fall-back, a tick per letter step, a glitch and a falling zip on the colour frames, a whoosh loudest where the pan is
fastest, a mouse click before the clip, a pencil for the lines, a camera click per adidas shoe, a cash register and paper for the notes),
up to 5 dB lower while the voice speaks. The effects are Epidemic Sound files and are not committed.

## Assets

- `bash scripts/fetch.sh <raw dir>` downloads the shoes (StockX's 360-degree product shots) and the one-dollar note (public domain,
  Wikimedia Commons).
- `python3 -I scripts/prep.py <raw dir> <kanye-edit/raw> <isnet-general-use.onnx> [groups]` cuts them out and takes the clip and the two
  faces from the clips (`bash ../kanye-edit/scripts/fetch_raw.sh` downloads those).
- `node scripts/wall.mjs` draws the two walls of thumbnails (Montserrat, SIL OFL).
- `python3 -I scripts/font.py <TeX Gyre Heros folder>` makes the two faces: Heros Bold as it is, and Yeezy Curl, the caption face: the same
  letters set almost touching, with a curled t and a u-shaped y drawn for this piece (GUST Font License, `assets/fonts/`). The reel's own
  caption font is Coolvetica, whose free licence does not cover servers, so it is not used here.

The clip is CNBC Make It's "How Kanye built Yeezy" (0:05.5), the faces are from the Forbes film and a documentary in the user's Drive folder,
and the shoe pictures are StockX's: clear them before a commercial release.

## Facts on screen

- The first Yeezy Boost 350 came out on 27 June 2015 at $200: <https://www.highsnobiety.com/p/adidas-yeezy-guide/>
- 350 V2s sold at $220 and the 700 Wave Runner (November 2017) at $300: <https://stockx.com/news/en-us/yeezy-day-2022-restocks-and-drops/>
- "Almost a tenth" is the top of the published estimates: about 7 % of Adidas's revenue (Telsey, 2021,
  <https://www.thefashionlaw.com/kanye-wests-yeezy-venture-is-worth-1-billion-and-growing/>) to 10 %
  (<https://www.fastcompany.com/90800575/why-cant-adidas-quit-yeezy-and-kanye-west>), most often 8 %.
