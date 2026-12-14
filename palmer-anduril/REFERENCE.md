# The reference: reel Db0cUUZhUAE, measured frame by frame

A 60.6 s narrated history of Japanese cinema ("In 1954, Japan was still rebuilding from war ...
It changed in Japan first."). 720x1280 vertical at 29.97 fps (1812 frames), the picture a 16:9
band at y 437-842 (720x406) with black above and below. Every number below was measured on that
band; "at 1080p" scales it by 2.667 to a 1920x1080 frame, which is how this project is built.

## Rhythm

- 54 hard cuts (`hyperframes measure cuts`), median shot 0.83 s, shortest 3 frames (the Kurosawa
  photos at 49.6 s cut every 3 frames), longest 6 s (the clip-in-a-window run at 41-47 s).
- Three "not cuts" the tool flagged as flashes: 4.74 s (the invert strobe), 7.77 s (the white strobe),
  28.56 s (the invert-blur flicker).
- The voiceover runs without a gap; captions carry every word except where a graphic says it
  (the timeline, the name card, the Wikipedia page, the poster wall).

## Captions

| Property | Measured |
| --- | --- |
| Face | Helvetica Bold (straight-tailed y, angled t, spurred a, hooked J); tight tracking |
| Size | "because" ink 99x21 band px = 264x56 at 1080p; "before any of this" 212x27 = 565x72 → about 69 px Helvetica Bold |
| Place | centred; ascender tops at band y 203, baseline 224 → baseline about y 597 at 1080p (just under centre) |
| Word gap | about 0.42 em (wider in the opening: 0.65 em) |
| Colour | pure white #fff, no stroke, no shadow (the pixels beside the letters are brighter, not darker) |
| Grouping | 1-5 words; the whole group is laid out centred first, each word appears in its final slot |
| Group change | a hard cut to the next group, whose first word blurs in; groups often run across picture cuts |

Two word entrances, both measured on clean frames:

- **Blur in, in place** (the opening, the black-screen beat): the word appears at full opacity with a
  Gaussian blur of sigma 1.6 band px (about 4.3 px at 1080p) that falls to 0 over 6 frames (0.2 s),
  close to linear. Its summed light is constant: no fade, no move (frames 1416-1423, "because").
- **Rise** (the Ghibli and Demon Slayer runs): the word appears 17.5 band px low (about 45 px at 1080p),
  holds one frame, then rises over about 9 frames on an ease-out between cubic and quartic
  (remaining offset 1, 0.68, 0.44, 0.28, 0.18, 0.11, 0.05, 0.02 per frame). It blurs while it moves,
  most on the first moving frame (frames 1305-1314, "film"; 907-917, "a").

## Keywords and their colours

| Moment | Look |
| --- | --- |
| "1954" (0.1-1.4 s) | typed a digit at a time, each blurring in; pink #d8ab91 → white over about 1 s |
| "Japan" (1.47 s) | bigger (cap height about 100 px at 1080p), red #f73843 with a red glow → pink #f69ca1 → near white #fededd in 10 frames |
| "Atomic Bombs" (4.8 s) | big red #d20002 (about 140 px), on the white explosion; "Bombs" strobes in (on/off on alternate frames, three times) |
| inverted frames | the red reads cyan #2d9fa3 |
| "radiation" (9.1 s) | caption size, salmon-pink, white after the cut |
| "Japan kept doing this." (16.8 s) | white words on a dark red box #820001 that grows to each new word, one frame before the last word |
| "Katsuhiro Otomo" (19.5 s) | name card: photo on white, the name in red #da080a beside it (about 96 px, two lines), flickering in on alternate frames |
| "30 years" / "70 years" | a huge number (cap height about 166 px) with the word beside it, smaller |
| "whenever storytelling was about to change." (56.4 s) | words scattered over the frame at sizes from 0.5x to 2.5x, each blurring in with a white bloom, kept across the next cut |
| "Japan" (59.1 s) | the opening's pink keyword again, big |

## Graphics

- **Picture in picture** (6.0-7.2 s): a B&W photo about half the frame wide over the burning
  building, red captions inside it, then a cut into the photo full frame.
- **Timeline** (18.1-19.3 s, 38.3-40.1 s): ground #e7e7e7; a black line with ticks; yellow dots
  #fee103; white-bordered polaroids (B&W pictures) fading in above the line; the year in a bold
  Times-like serif typed a digit at a time; a yellow box #fee103 whose italic serif label types a
  letter at a time. The whole board drifts left the whole time.
- **Name card** (19.3-20.4 s): the photo slides in from the right with motion blur over the last frame
  of the timeline, lands on white about 363 px right of its rest, and settles over 0.7 s.
- **Film credit** under the caption ("Akira (1988)"): small white type through a run of clips.
- **Poster wall** (26.5-28.6 s): a collage of posters, the centre one replaced on each title spoken.
- **Wikipedia page** (40.1-41.3 s): torn paper on cork, a yellow marker sweeping across the phrase
  being spoken.
- **Clip in a window** (41.3-47.2 s): the film in a wide window on white with its title in small dark
  type beneath, captions inside the window.
- **Black screen** (47.2-48.9 s): captions alone on pure black.
- **B&W stills with chromatic aberration** (48.9-50.1 s), red/cyan fringes of about 8 px at 1080p, a
  script name ("Akira / Kurosawa", small over big) in a contrast italic serif.
- **Title cards**: "SEVEN SAMURAI" in a heavy red sans with a grunge texture over a huge grey kanji on
  black; "The Hidden Fortress" in a condensed serif with a white glow over B&W footage; the Star Wars logo.

## Frame-level events

| Event | Frames |
| --- | --- |
| Invert strobe | 142 inverted, 143 normal, 144 inverted (the explosion, text cyan), 145 normal (text red), 146 inverted, 147 normal |
| White strobe | 233 white, 234 picture, 235 white, 236 picture, 237 white, 238 picture |
| Invert-blur flicker | 856 inverted + blurred, 857 amber + blurred, 858 inverted + blurred, 859 amber + blurred, 860 next shot inverted, 861 normal |
| Blur-invert-vignette flicker | 1197 blurred + inverted + dark edges, 1198 blurred, 1199 blurred + inverted + dark edges, 1200 sharp, 1201 inverted, 1202 sharp, 1203 cut |
| Strobe-in word | on, off, on, off, on (alternate frames) then held |

## Sound

The voiceover over a pulsing cinematic electronic bed (hats every beat, about 126 BPM; its kick
enters around 33 s), archival crackle under the opening, a deep boom on the atomic flash (sub band
+25 dB at 4.9 s), whooshes on the zoom-blur shot.

## What this project takes from it

| Reference | Here (Palmer Luckey, VO 32.25-79.80 s) |
| --- | --- |
| "1954" typed in pink | "At **21**," the digits typed in pink |
| name card "Katsuhiro Otomo" | name card **Mark Zuckerberg** (the clip on white, the name flickering in) |
| Wikipedia marker sweep | the WSJ card "Facebook Buys Oculus for $2 Billion", marked in yellow |
| invert strobe + "Atomic Bombs" strobing in | inverted frames (red reads cyan) + **2 Billion Dollars.** strobing in over money |
| picture in picture, then into it | the TIME / magazine covers over his boat, then into them |
| white strobe | into **24, rich,** |
| "30 years" | **24,** huge, *rich,* beside it |
| "radiation" pink → white | **Pentagon**, **forged** |
| "Atomic Bombs" red | **weapons.** strobing in over a rocket motor |
| timeline 1988 → 2020 | timeline **2014 / Oculus** → **2017 / Anduril**, typed |
| blur-invert-vignette flicker | out of the timeline |
| "The Hidden Fortress" serif title | **Lord of the Rings** over B&W forging |
| "Akira (1988)" credits | **Anduril Roadrunner / Sentry Tower / Fury (YFQ-44A)** |
| scattered glowing words | **and one brain running all of it.** |
| black screen captions | **but Palmer didn't care.** |
| poster wall | **Lockheed Martin** (F-22), **Boeing** (AH-64), **Northrop Grumman** (B-2) |
| invert-blur flicker | out of the wall into the hangar |
| red box "Japan kept doing this." | **He beats all of them.** over the Fury reveal |
| B&W + chromatic aberration + script name | **Peter Thiel** |
| "SEVEN SAMURAI" card | **FOUNDERS FUND** over a grey "$" |
| the closing "Japan" | **Zuckerberg?** |
| clip in a window with its credit | EagleEye in a window, "EagleEye — Anduril × Meta" |
