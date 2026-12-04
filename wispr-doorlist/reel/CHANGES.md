# Wispr Flow × Doorlist v12: what changed

v12 covers five requests:
1. A new hook.
2. More letterbox bars.
3. The 0:31 arrows repeated at 0:19.
4. One dark ground for every motion graphic.
5. Background music and sound effects, mixed properly.

The easing rules have not changed:
- Things entering use cubic-bezier(0.22, 1, 0.36, 1).
- Things leaving use cubic-bezier(0.32, 0, 0.67, 0).
- On-screen moves and camera moves use cubic-bezier(0.4, 0, 0.2, 1).

Linear timing is still used only on continuous loops.

This version was not reviewed by critics.

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_1080p25.mp4`: the v12 final. 1920×1080, 25 fps, 39.52 s (988 frames), H.264 with 256 kb/s AAC. Loudness: see [the mix](#the-mix) |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: 16 frames from the final, from the hook wall to the payoff bars |
| Export log | `export/export_log_1080p.json`: the export's progress and its measured audio |
| Editable project | `WisprDoorlist.tsrct`. Every scene, wall tile, caption word, logo segment, music edit and sound effect is a named layer. The music's cuts, dims and filter sweeps are native mixer automation, so they can be moved by hand |
| Generator | `.tesseract-work/tools/build12.py` writes the actions, and `make.py` assembles the .tsrct. `clips3.py` cuts the footage selects; v12 adds the 14 hook-wall selects (`w_*`) |
| Sound sources | `source/audio/`: the music and effects from the three Drive folders, kept on disk but not in git. `source/audio/sfx/_manifest.tsv` maps each effect to its Drive file |
| Mattes | `source/mattes/w_open_f20/f21/f22_person_matte.png`: Tanay's person mattes for the white silhouette flash on "Flow" |

## 1. The hook (0:00 to 0:02.7): the reference's 0:02–0:05, rebuilt with our footage and Tanay

I read "Tanmay" as Tanay Kothari, Wispr Flow's CEO.

The reference's 0:02–0:05 is a video wall: one person in the centre, a 3 × 2 wall of tiles around them that keeps changing, white blocks that flash in before each new tile, and large white captions word by word. v12 rebuilds that layout with our footage. Tanay is the one person, as Larry Fink is in the reference. It replaces the v11 match-cut montage (frames 0–66). The party on "use to get into parties" (67) and everything after it are unchanged.

Frames are at 25 fps:

| Frames | Picture | Caption |
|---|---|---|
| 0–16 | Tanay, full frame on the lilac wall, pointing into the lens (B35). A slow push from 100 % to 103 %. On "Flow" (10–12), a white silhouette of Tanay flashes three times and fades, cut from real person mattes | "Wispr Flow", top centre |
| 17 | A white block in the centre | |
| 18–31 | Tanay at the mic in the centre (B17). The wall builds around Tanay, one tile at a time, each tile flashing white first: Tanay on stage twice (B32), at the event, with a lanyard, in the tee and in close-up (B34), and under the name chyron (B17). A 60 % white flash at 21 | "just acquired" (serif, with white bars standing in for each word until it is spoken) |
| 32–44 | The topic switches with a white centre. The Rotunda takes the centre on "college", and the tiles turn white one by one and become the college: the Lawn, grads on the steps, the drone over the grounds, grads in FOUNDER stoles, a porch and the grads | "a college". "a" lands on the white block, so it is near-black there and turns white when the Rotunda arrives |
| 45–53 | "app": the Doorlist app scanning a QR ticket in the centre (B12), and the QR pass on a tile | "app" |
| 54–66 | "students": a grad pointing into the lens in the centre. The tiles turn into the parties: beer pong, a cheering crowd, the block and the street at night (B10), and two crowd shots. From 62 the wall whites out tile by tile into a full white frame at 66 | "that students" |
| 67 | The cut to the party | "use to get into parties" |

Details:
- Like the reference, the wall is flat. There is no vignette over it, the gaps between tiles are the film's dark ground (#060608), and the white blocks are pure white.
- The tiles are cropped to their subjects. Burned-in subtitles and news chyrons in the sources are cropped out.
- The RawCanvas logo switches between black and white across the hook, so it stays readable over the white blocks (see [the logo](#the-rawcanvas-logo)).

New footage selects (`clips3.py`):
- B35: Tanay on the lilac wall.
- B17: at the mic, and the name chyron.
- B32: on stage.
- B34: at the event.
- B12: the Doorlist app.
- B10: the street shots.

The earlier `hk_*`, campus and party selects fill the remaining tiles.

## 2. Letterbox bars

The bars at 0:11 (the crowd under the counter) are in, as asked. I also added them to the other full-frame footage that has the same cinematic feel:

| Frames | Time | Shot |
|---|---|---|
| 211–234 | 0:08.4–0:09.4 | The aerials. S3's bars now run on through them instead of stopping at 211 |
| 264–305 | 0:10.6–0:12.2 | The 0:11 crowd under the counter (the request) |
| 620–643 | 0:24.8–0:25.7 | The Wispr office under the $2B |
| 890–938 | 0:35.6–0:37.5 | The payoff: grads and the Wispr team |
| 963–987 | 0:38.5–0:39.5 | The class walking down the Lawn |

The bars from earlier versions stay: the party and the door (67–118), the wristband scene (117–211) and the fundraising stage (524–553).

The bars stay off the motion graphics (the map, the question, the three-video page, the grid, the graph and the clock) and off the hook wall. Each of those is framed to the full screen already.

## 3. Arrows at 0:19

0:19 now has three down-chevrons like the ones at 0:31. They come in at 470, 472 and 474, under the zoomed-out WER panel, and point down the page to the row of three funding videos.

They are built the same way as 0:31's:
- Each one drops 10 px and fades in on the enter curve, two frames after the last.
- Their opacities are 45, 70 and 95 %.
- They are the same size on screen.

They sit on the page, so they scroll up and away with it (477–488).

## 4. One dark ground: the 0:26 graph's #060608

Every motion graphic with a dark ground now uses the graph's flat #060608. The soft lifts of lighter grey behind subjects are gone.

| Frames | Graphic | Before |
|---|---|---|
| 0–66 | The hook wall's gaps | (new) |
| 90–115 | The room around the door | A radial, a little lighter near the door |
| 157–210 | The wristband insert | #26252C at the centre to #060608 |
| 234–264 | The US dot map | Its own dark ground |
| 307–389 | The question page | #1B1A21 to #060608 |
| 458–523 | The three-video page | #1B1A21 to #060608 |
| 553–619 | The barrel card and the grid | #0E0E12 |
| 823–889 | The clock | Kept its green glow around the dial; the ground is #060608 |
| 938–962 | The campus map | Had a lilac wash, now removed |

## 5. Music and sound effects

All the sound is in the project as native Audio layers, with native EQ, compression and automation, so everything can be edited:
- 1 music bed
- 1 ambience layer
- 131 sound effects
- the voiceover

### The music: "Conundrums" (Epidemic Sound)

I chose Conundrums from the Drive's music folder. It is a dark, tense track at 87 bpm with a hard drop, which fits a story about a deal nobody saw coming. Most of the other tracks in the folder are instrumentals of commercial rap songs (see [licensing](#licensing)).

The track starts 8.38 s in, so its drop lands on the cut to the party at frame 67.

The music is edited to the story rather than laid under it. Every move below is volume or filter automation on the music's own channel:

| Frames | Moment | What the music does |
|---|---|---|
| 0–64 | The hook | It starts filtered (a low-pass at 1.8 kHz) and slightly lifted, and the filter opens over the whole hook, so it builds towards the drop. A riser runs under the last tiles |
| 64–67 | The white-out | The music drops out for a beat of silence before the drop |
| 67 | The party | The drop lands, 1.5 dB hot, then settles |
| 90–101 | The door | It is muffled while the door is shut (the low-pass falls to 420 Hz, as if heard through a wall). It opens up as the door opens, with a hit |
| 301–308 | "So why…" | The music cuts out under a power-down, so the question is asked in silence |
| 336–374 | The question | It creeps back in, quiet and filtered, rising under the line |
| 377 | "Because…" | A riser, then the music returns in full on the answer |
| 796–806 | The punchline | It dips 12 dB and darkens, then comes back on "Doorlist" |
| 823–889 | The serious line (the clock) | It dims 7 dB and is filtered under a ticking clock, then slowly opens back up |
| 889–890 | "The distribution…" | A breath of silence, then a riser into the full return |
| 972–987 | The end | It fades out under the final hit |

The music also ducks under the voice by itself: a gentle compressor on the music listens to the voice (2:1, 400 ms release). A presence dip (−3.5 dB at 2.8 kHz) clears room for the voice.

### The sound effects

The effects come from the two SFX folders. Each one is placed so that its peak, not its start, lands on the frame it belongs to.

| Element | Sound |
|---|---|
| The hook wall | A soft pop for each tile, a camera flash for each white block, the silhouette flash on "Flow", hits on the topic switches, glitch text accents on the caption words, rising pops as the wall whites out, then two risers into the drop |
| The drop (67) | A cinematic hit and a sub drop |
| The party and the door | Crowd ambience from the party (it follows the door, muffled and opening up), a whoosh as the door swings, and an impact and a sparkle as it opens |
| Transitions | A whoosh matched to each whip, push and wipe: fast, deep, smooth, data or whip types, depending on the move |
| UI moments | A click on the app scan and on the chevrons, a select tone on the phone, a confirmation chime on approvals, beeps on the grid's HUD, and a transmit sound on the graph |
| Counters and data | A count-up under the numbers rolling, a slide on the stack, a flip on the card flips |
| Emphasis | Hits and impacts on the big reveals ($2B, "Because", "Doorlist", "The distribution") |
| Captions | A quiet tick on each caption line that has no other sound within three frames (10 in all). Ticks on every word were distracting |

### The mix

- **Levels.** The voice leads. Before the master, the music sits 8–14 dB under the voice and the effects about 12 dB under it, except on the big hits.
- **Master.** A gentle compressor (2.5:1), then a true-peak limiter with its ceiling at −2 dBFS.
- **The delivered file (AAC 256 kb/s), as measured by the export:** −14.2 LUFS integrated (−14.16), with a −1.9 dBTP true peak (−1.91). The target was −16 to −14 LUFS with a true peak of −1 dBTP or lower.

I cannot listen to audio from this machine. I checked the timing and balance by measuring, not by ear. That means:
- Every cue's place was checked against its frame.
- The voice, music and effects levels were measured per section by muting each part in turn.

Please listen through once on headphones and on a phone speaker.

### Licensing

- Conundrums and the other `es_*` files are from Epidemic Sound. They need an Epidemic Sound subscription that covers the channel posting the reel.
- Most of the other music in the Drive folder is instrumentals of commercial songs: Kanye West, Metro Boomin and Don Toliver among them. Those carry copyright risk on a commercial post, so I did not use them.
- I have not checked the licences of the SFX folders' files.

## The RawCanvas logo

It stays top left. Its colour was measured again on a v12 render without the logo, because the hook is now white blocks and footage:

| Frames | Colour |
|---|---|
| 0–16 | Black (over the lilac wall) |
| 17–28 | White |
| 29–34 | Black |
| 35–55 | White |
| 56–66 | Black |
| 67–987 | White |

The schedule is in `.tesseract-work/build/logo_schedule.json`.

## Where v12 had to choose

1. **"Tanmay."** I took this to mean Tanay Kothari, Wispr Flow's CEO, who is the person in our footage.
2. **"Copy the timestamp."** Per the clarification, I copied the reference's layout, timing and style: the video wall with one subject, the white blocks and the word-by-word captions. The reference's own footage is not used.
3. **"Wherever else you deem necessary" (the bars).** The bars go on cinematic full-frame footage only, never on the motion graphics or the hook wall.
4. **The music.** Conundrums is the only track in the folder that is both cleared and right in tone. Its drop is placed on the party, the first big cut.
