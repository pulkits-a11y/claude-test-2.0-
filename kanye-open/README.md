# kanye-open

The opening of the Kanye West edit (1920x1080, 60 fps, 14.1 s): "From rapping with his jaw wired shut, to beating Jay-Z for a
Grammy, to a $1.7 billion sneaker line, Kanye West had it all, until 2022, when he lost all of it to the only man who could
ever beat him." It is built on the openings of three reels, frame for frame where the words allow (`REFERENCE.md`).

| Time (s) | Words | Picture | Reel |
| --- | --- | --- | --- |
| 0.00-0.75 | From / rapping | Ye at the mic slides in as white tiles build the wall, two negative frames, then the sticker outline | A: "this is Raj Shamani" |
| 0.75-0.96 | with | the hooded, bent-over stage shot pulls back into a dark screen wall | A: "he" |
| 0.96-1.33 | his / jaw | the teeth close-up, pulled back the same way | A: "runs the" |
| 1.33-2.21 | wired / shut | stepped, blurred zoom out to a cork board: his own X-ray and hospital photos | A: "most subscribed podcast" |
| 2.21-3.33 | to beating / Jay-Z / for a | the duo cutout on purple, the 2005 Grammys on red, the white wall, Jay-Z on stage | A: "on YouTube with" |
| 3.33-4.04 | Grammy | a dark page scrolls in: Best Rap Album, five albums, one winner | A: the YouTube channel page |
| 4.04-4.38 | to / a | black words on paper | A: "but the" |
| 4.38-5.33 | $1.7 billion | nine documents, one every 2-3 frames, "$1.7 billion" highlighted in the same place | A: "podcast" |
| 5.33-5.96 | billion dollar | an eye made of Yeezy prototypes, closing | A: "million subscribers" |
| 5.96-7.04 | sneaker line | sneakers drift on black | A: the eyes |
| 7.04-7.83 | Kanye / West | the huge thin serif over four hard-cut shots | A: "2020" |
| 7.83-8.71 | had / it / all | a 4-up fills tile by tile, then pulls back to the wall of screens | A: the 4-up and "flooded" |
| 8.71-11.07 | until / 2022 / when he lost | he stands with his back to us in the empty office (November 2022) while his pictures pop up and go; 2021 rolls to 2022; everything is gone on "lost". Captions in reel A's type | B |
| 11.07-13.04 | all of it / to the only man / Kanye West | black-and-white contact sheets step up in two columns, a white flash, then the tile grid opens on the colour portrait | C: "In 1982 Steve Jobs" |
| 13.04-14.10 | beat / him | the white flash to him, eyes down, "him" sliding in | C: "was 27" |

"who could ever" is the one part of the line with no caption: the name "Kanye West" stands there, as "Steve Jobs" does in reel C.

Everything is one canvas drawn from the time alone by `assets/scene.js` (`KanyeOpen.renderAt(t)`): the picture and the type are
two layers, and a WebGL pass finishes them (grade, the reels' halftone mesh, colour fringing, soft edges, vignette, grain).
Cuts, words and steps sit on the reels' own grids (24 fps for A, 30 fps for B and C); camera moves and their motion blur run at 60.

## Render

```bash
bash scripts/render.sh renders/kanye_open_1080p60.mp4
```

About 10 minutes on 4 cores, in three parts that are joined without re-encoding. `bash scripts/render.sh out.mp4 "3"` renders
only part 3 again (parts: 0-4.7, 4.7-9.4, 9.4-14.1 s); `""` only joins, for a new mix.

## Sound

`python3 -I scripts/mix.py <voiceover> <Maybe Not.wav> <sfx dir>` builds `assets/mix.wav`: the voiceover at -16 LUFS from 0.25 s,
"Maybe Not" (Dylan Sitts, Epidemic Sound), and an effect on every cut, word burst and card. The full beat stops on the cut to
"until 2022"; the track's own breakdown carries "when he lost all of it", and its drop lands on "beat". The Epidemic files are
not committed.

## Assets

- `python3 -I scripts/prep.py <kanye-edit/raw> <isnet-general-use.onnx> [groups]`: every clip, cutout, board photo and portrait,
  cut from the raw clips (`bash ../kanye-edit/scripts/fetch_raw.sh` downloads them; the times are in the script).
- `python3 scripts/fonts.py <fontsource dir>`: Inter Display, Fraunces (two static cuts), Instrument Serif, Space Mono, Courier Prime
  and Liberation, all SIL OFL.

The pictures are the user's Drive folder's: concert and tour clips, the documentaries and the edits in it. They hold other
people's footage and photos, so clear them before a commercial release.

## Facts on screen

- The College Dropout won Best Rap Album at the 47th Grammys, 13 February 2005, over The Black Album (Jay-Z), Suit (Nelly),
  To the 5 Boroughs (Beastie Boys) and The DEFinition (LL Cool J): <https://www.grammy.com/awards/categories/best-rap-album/2005/>.
- Yeezy sneaker sales were nearly $1.7 billion in 2020, up 31 %, with $191 million in royalties; UBS valued the business at
  $3.2-4.7 billion: <https://www.sgieurope.com/corporate-and-manda/yeezy-is-valued-at-over-32-bn/88172.article>.
  The $1.7 billion is one year's sales, not the line's value.
