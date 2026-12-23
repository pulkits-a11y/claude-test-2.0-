# kanye-comeback

"But while the whole world stopped believing in Kanye West, Kanye never stopped believing in himself. So in January 2026, he takes out a
full-page apology. Then he fills SoFi, goes home to Chicago, sells out Soldier Field twice, and breaks Beyoncé's record. That's what Kanye
does when he doesn't win." (1920x1080, 60 fps, 16.667 s, voice and effects, no music.) It is 63.75-80.417 s of the voiceover, ready to
drop into the Kanye West edit. A fast montage cut from the Drive's own montages, slowed down in the middle for a motion graphic of the
apology in the style of `kanye-yeezy/`. The type is the edit's own opening (`REFERENCE.md`), the city names are set like "YE IN JAKARTA": each blinks once or twice as it lands, then stands still.

| Time (s) | Words (voice) | Picture |
| --- | --- | --- |
| 0.00-0.92 | But while the whole world | the globe show: lights, lasers, the crowd, the lit Earth |
| 0.92-1.67 | stopped believing in | the planet is switched off: the same dome from the same place, unlit; it catches twice more and dies |
| 1.67-2.71 | Kanye West | alone on the globe, his name projected in the sky of his own show: KANYE, then WEST, as the voice says it |
| 2.71-4.00 | Kanye never stopped believing in | he walks through eight shows, a dot on the horizon first and bigger at every cut; the words stay, black on white and white on black |
| 4.00-4.71 | himself | the opening's "beat / him" layout, answered: "him / self" |
| 4.71-6.33 | So in January 2026 | slower, on paper: the camera runs along the page's own printed date, "Monday, January 26, 2026", and a red pencil rings the year |
| 6.33-7.79 | he takes out a full-page | out to the headline, "To Those I've Hurt", then to the whole sheet; the black label is pulled out from behind it |
| 7.79-8.71 | apology | the word, his portrait from the page as its first o, the page falling in copies until one covers the lens |
| 8.71-10.04 | Then he fills SOFI | slower from here: one take, the dark stadium lights up and is full |
| 10.04-11.04 | goes home to CHICAGO | the "Homecoming" video: at the Bean, then throwing out his arms |
| 11.04-12.92 | sells out SOLDIER FIELD TWICE | he walks out through the crowd; the real Soldier Field with the globe on its pitch; two nights of the show under one still word |
| 12.92-14.54 | and breaks Beyoncé's record | the 2009 VMAs in one take, the glass over it cracks on "breaks"; her face; three shots of fireworks; lights out |
| 14.67-16.67 | That's what Kanye does when he doesn't win | the Grammy going up in 2005, cut on the same raised arm to now; alone in the spotlight, "doesn't / win"; lights off |

One canvas draws every picture from the time alone (`assets/scene.js`): 400 pictures at 24 a second, the apology's motion stepped at 16.
From "Then he fills" on, and on "himself", every clip plays at its own speed with its camera held still (`hold`, `patch` and `even` in
`scripts/shots.py`), and nowhere does the scene add a zoom or a slide: the user asked for that after two versions that had both. (SoFi's
shot is 0.8 s long, so it runs a little slowed.) The table `CUT` is the edit, `montage()` what each shot does, `compose()` the apology's camera.

## Render

```bash
bash scripts/render.sh
```

About 8 minutes on 4 cores, two ranges at a time. The pictures stay in `renders/frames`, so a change redraws only its own (here Chicago) and leaves the rest:

```bash
bash scripts/render.sh 241-265
```

After a change to the sound only, this puts the new mix under the same picture in seconds:

```bash
bash scripts/render.sh sound
```

`npx --yes hyperframes@0.10.15 check` passes with no errors or warnings.

## Sound

`python3 -I scripts/mix.py <voiceover> <sfx dir>` builds `assets/mix.wav`: the voice at -16 LUFS, an effect on every cut except under
"Kanye never stopped believing in himself", where the voice is alone (the user found the bass hits there too loud), and a crowd that roars,
dies on "stopped" and comes back only twice, on "fills SoFi" and on "record" (four cheers were too many). The effects drop up to 6 dB under the voice.
The Epidemic Sound files are not committed; the script lists their names.

## Assets

- `python3 -I scripts/shots.py ../kanye-edit/raw [shot ...]`: the 34 clips (`assets/seq`), all from the user's Drive (`../kanye-edit/sources.tsv`).
- `python3 -I scripts/page.py ../kanye-edit/raw`: the page, its falling copies, the halftone portrait and the newsprint (`assets/img`). The
  page is the real one, fused from 75 frames of `doc_incredible_story.mp4`. Its top line is set again so that it stays sharp in close-up.
  A private person's name and address at the foot of the ad are left out.
- `python3 scripts/fonts.py <folder>`: TeX Gyre Heros (GUST licence) and Wittgenstein (OFL), the opening's two faces.

## Facts and rights

- The ad ran on Monday, January 26, 2026 in The Wall Street Journal ([NBC News](https://www.nbcnews.com/pop-culture/music/ye-formerly-kanye-west-apologizes-reckless-antisemitic-comments-rcna255938)); the page itself shows A18.
- Soldier Field, 3 and 4 September 2026: $29.8 million over two nights, $15.76 million on the second, the venue's highest single night
  ([Pollstar](https://news.pollstar.com/2026/09/10/homecoming-blockbuster-yes-soldier-field-concerts-set-pollstar-boxoffice-records-with-29-8m-grossed-over-two-nights/)); the mark it passed was Beyoncé's ([The Source](https://thesource.com/2026/09/10/ye-breaks-soldier-field-single-night-revenue-record-after-massive-chi-town-homecoming/)).
  Her three nights in 2025 took more in total, so the record is for one night.
- The Drive has no clip of SoFi: the same globe stage in another stadium stands in. The Soldier Field pictures are real (ABC 7, from the air);
  there is none of it at night with a crowd, so the walk-out is Tampa and the two nights under TWICE are Spain and Jakarta.
- In the first version the red words strobed twelve times a second, as in the clip they copy. The user found it too much, so they hold still now.
  "Kanye never stopped" still cuts between black and white pictures eight times in a second.
- Every clip belongs to someone else (concert films, MTV, the Recording Academy, ABC 7, the documentary): clear them before paid use.
