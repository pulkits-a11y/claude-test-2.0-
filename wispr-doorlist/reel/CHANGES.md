# Wispr Flow × Doorlist: build notes and changes

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_1080p25.mp4`: 1920×1080, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: one frame per shot (51 shots) |
| Editable project | `WisprDoorlist.tsrct`: every scene, shot, caption line and effect is a named layer. No flattened precomps. |
| Source assets | `source/`: footage selects (25 fps, 0.4 s handles), cutouts, fonts, processed VO |
| Generator | `.tesseract-work/tools/`: `build.py` writes the action batch and `make.py` assembles the .tsrct. Re-run both after editing. |

The film finish (grain and vignette) and the 24 glitch micro-cuts are adjustment layers at the top level of the project, in the plan's order: logo, white flashes, film finish, type, glitch micro-cuts, scenes. They can't go in folders of their own, because an adjustment layer only changes the layers below it in its own folder.

## Changes from the plan

Wherever the plan couldn't be followed, the closest version that keeps every Don't is built instead and listed here. No shot or word was dropped.

### Missing or unusable sources

1. **Logo.** No logo file was supplied. Every frame has an empty `LOGO` layer at the top left, on top of everything and not animated. Drop the logo PNG into that layer.
2. **B16 isn't in the Drive folder** (students crowding a hallway). Two places used it:
   - Shot 15 uses B09 at 17:00.56 instead: a busy student walkway and patio on the Corner.
   - The second shot 40 photo card uses a B09 still at 16:53.
3. **B29 isn't in the folder** (the Gradium $70M funding frame). Shot 28 uses B27 at 0:08.5 instead: a voice-AI funding news frame reading "tripling its valuation to $3.3 billion". No other clip has a voice-AI funding headline.
4. **B47 isn't in the folder** (sand timer). Shot 45 uses B31, a fire close-up from 0:01, in the same sepia print look.
5. **B23 shows no bars.** Shot 24 uses the plan's backup, B25, a before/after word-error-rate chart.
   - It shows the whole chart, cards and bars, rather than a detail crop. Cropped tight on the bars, it read as a black slab with no labels.
   - B25's transparent background is flattened onto white.
6. **B39's phone is cut off** at the image edge and partly covered by graphics. The shot 33 glass card uses the plan's backup, B43, instead.
7. **B24 never shows transcription output.** Shot 22 uses the top of OpenAI's launch page instead. It's framed tight on the heading, "Introducing next-generation audio models in the API", with "Try on openai.fm" below it, so the company reads.
8. **Moments the footage doesn't contain.** The closest moment is used each time:
   - B01 has no doorway. Shot 4 is a packed indoor crowd.
   - B02 has no students on the porches. Shot 2 is the columned houses.
   - B10 has no legible wristbands. Shot 8 is the party tent behind the fence.

### Framing and readability

9. **Shot 9 (B11).** In the QR close-up the phone screen fills the card's centre, so the centred caption would sit on the screen (a plan Don't).
   - I used B11 at 0:03.8 instead: hands holding the phone up, with the phone in the top half. The caption crosses the hands.
   - The plan lists this line as a plain caption, so it stays white over the card.
10. **Light screens** (shots 16, 20, 22, 24, 26, 36, 44). White captions didn't read on white UI, even at the maximum 0.35 dim.
    - These captions use the plan's grey/white rule (#111111, no shadow) for as long as these shots are on screen. The dim on these shots drops to the plan's minimum of 0.15.
    - The light pill turns #111111 with them. Elsewhere, dark caption lines (the grey cards and the white editorial page) also get a #111111 pill.
    - Shots 20, 22, 24 and 44 are framed so the caption lands in a clear row or patch of the screen (items 11–13).
11. **Shot 20 (B21).** The live transcription UI is pushed in to 130%. This puts the caption on the clear part of the panel, right of the transcript bubbles, instead of on a bubble.
12. **Shot 44 (B48).** The shot is framed inside The Verge page: logo, then a clear row for the caption, then the headline.
    - The plan allows "tight on the product or headline".
    - The presenter's sweater no longer shows as bars at the sides.
13. **Shot 24 (B25).** The caption sits between the 30% and 25% grid lines, in the space between the two bars.
14. **Logos in scene 6.** The plan asks for B21's live transcription UI in shot 20, and that UI carries no ElevenLabs logo. Logos read on shot 21 (Deepgram), shot 22 (OpenAI page) and shot 23 (NVIDIA).
15. **Shot 35 (B30 headline).** The headline sat on the caption line. I lifted it 265 px and extended the TechCrunch green beneath it.
16. **Burned-in marks cropped out:**
    - Barstool watermark (B01, shot 4)
    - WNEP bug (B10, shot 8)
    - Watermark and letterbox bars (B15, shot 14)
    - Burned-in subtitles (B34, shots 31–32)

    B04's burned-in subtitles stay under the post card's blur (shot 1).
17. **Shot 17 (B20).** I used a portrait crop on the phone so the 560 px card shows the Flow keyboard rather than the white studio. The card fades in from 60%, not 0%, so the shot's first frame isn't empty.

### Timing

18. **Runtime is 39.52 s, not about 41.5 s.** The VO was processed as the plan specifies: 21 pauses cut (4.1 s), then 118% with pitch kept, so 50.7 s became 39.5 s.
19. **Every shot starts on the same word as in the plan's scene tables**, so each caption line lands with its shot. Shot lengths then follow the processed VO.
20. **Footage shots outside 12–20 frames.** The VO speeds through some lines, so these lengths are set by the words:
    - Short: shot 12 (10 f), shot 18 (9 f), shot 23 (8 f), shot 24 (8 f), shot 27 (7 f), shot 28 (7 f), shot 44 (10 f)
    - Long: shot 6 (29 f), shot 21 (25 f), shot 26 (26 f), shot 30 (27 f), shot 37 (25 f), shot 45 (22 f), shot 50 (21 f)

    The plan's own tables put shot 6 at 36 frames, and shots 21, 26, 30, 37 and 50 at 22. No graphic holds more than 33 frames, and nothing holds 64 or more.
21. **Shot 46 (pinwheel and black beat).** The pinwheel runs 8 frames, the plan's 14 of 37 scaled to the 20-frame shot. The black beat then holds 11 frames.

### Built assets

22. **C01 (post card)** is rebuilt from B51 with only Tanay's header and first line. The full B51 screenshot is not packaged in the project because it includes a personal sidebar.
23. **C04–C06 (app screens) and C07 (headline detail)** were cut from the supplied screenshots in Python (PIL).
24. **A01 and A02 are stills.** Their motion is animated in Tesseract: the orbit on A01, the pushes on both.

### Interpretations where the plan leaves room

25. **Light pill.** Over the 4 frames before a word lights, a rounded bar sweeps in from the left, then retracts to the right to uncover the word.
    - Other words ghost at 35% for 4 frames, then light 35→100% over 3 frames on glide.
    - The ghost-only words follow the scene sections: "acquired" and "Virginia,".
26. **Caption handover.** When one caption line follows another on the same row, the outgoing line clears on the frame the incoming line starts.
    - The incoming 4-frame pre-roll is shortened when needed, so the outgoing last word stays lit for at least 3 frames. Two lines never share the row.
    - A line followed by a big word or a black-beat line stays up until that word.
    - Captions wait for a big stat to clear: "with nearly" waits for 400+, and "the fastest way" waits for $2B.
    - "$2B" and "At Wispr's size" leave with shot 34.
27. **Blur values.** The plan's CSS-style blur σ values are converted to Tesseract blur radii with radius = σ / 0.32 + 8. That mapping was matched by measurement.
28. **Pinwheel (shot 46).** Six black petals grow 80→330% and turn 0→70° on swing over B31.
    - The centre square is a window onto the black beat in negative (white, black words), with a checker fringe.
    - It grows from 420 px to 300%. That's full height but short of the frame's width, so the shot never goes all white.
    - The positive beat cuts in after 8 frames and ends with the black frame, one frame before the glitch into shot 47.
29. **"complements".** Captions follow the script's spelling.

## Audio

The voiceover is the only audio, per the plan. It runs through a compressor (−26 dB threshold, 2.5:1) and a true-peak limiter (−1.5 dBTP ceiling).
