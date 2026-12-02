# Wispr Flow × Doorlist: build notes and changes

## What's here

| | Path (in `wispr-doorlist/reel/`) |
|---|---|
| Render | `export/WisprDoorlist_1080p25.mp4`: 1920×1080, 25 fps, 39.52 s (988 frames), H.264 + AAC |
| Contact sheet | `export/WisprDoorlist_contact_sheet.jpg`: one frame per shot (51 shots) |
| Editable project | `WisprDoorlist.tsrct`: every scene, shot, caption line and effect is a named layer. No flattened precomps. |
| Source assets | `source/`: footage selects (25 fps, 0.4 s handles), cutouts, fonts, processed VO |
| Generator | `.tesseract-work/tools/`: `build.py` writes the action batch and `make.py` assembles the .tsrct. Re-run both after editing. |

## Changes from the plan

Wherever the plan couldn't be followed, the closest version that keeps every Don't is built instead and listed here. No shot or word was dropped.

### Missing or unusable sources

1. **Logo.** No logo file was supplied. Every frame has an empty `LOGO` layer at the top left, on top of everything and not animated. Drop the logo PNG into that layer.
2. **B16 isn't in the Drive folder** (students crowding a hallway). Two places used it:
   - Shot 15 uses B09 at 17:00.56 instead: a busy student walkway and patio on the Corner.
   - The second shot 40 photo card uses a B09 still at 16:53.
3. **B29 isn't in the folder** (the Gradium $70M funding frame). Shot 28 uses B27 at 0:08.5 instead: a voice-AI funding news frame reading "tripling its valuation to $3.3 billion". No other clip has a voice-AI funding headline.
4. **B47 isn't in the folder** (sand timer). Shot 45 uses B31, a fire close-up from 0:01, in the same sepia print look.
5. **B23 shows no bars.** Shot 24 uses the plan's backup, B25 (the before/after error-rate chart), with a detail crop on the bars and their Before/After labels. B25's transparent background is flattened onto white.
6. **B39's phone is cut off** at the image edge and partly covered by graphics. The shot 33 glass card uses the plan's backup, B43, instead.
7. **B24 never shows transcription output.** Shot 22 uses OpenAI's "New speech-to-text models" page (gpt-4o-transcribe), tight on the text.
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
    - Shots 22, 24 and 44 are framed so the caption lands in a clear row of the page.
11. **Shot 35 (B30 headline).** The headline sat on the caption line. I lifted it 265 px and extended the TechCrunch green beneath it.
12. **Burned-in marks cropped out:**
    - Barstool watermark (B01, shot 4)
    - WNEP bug (B10, shot 8)
    - Watermark and letterbox bars (B15, shot 14)
    - Burned-in subtitles (B34, shots 31–32)

    B04's burned-in subtitles stay under the post card's blur (shot 1).
13. **Shot 17 (B20).** I used a portrait crop on the phone so the 560 px card shows the Flow keyboard rather than the white studio.

### Timing

14. **Runtime is 39.52 s, not about 41.5 s.** The VO was processed as the plan specifies: 21 pauses cut (4.1 s), then 118% with pitch kept, so 50.7 s became 39.5 s. Every cut and word was re-timed onto the processed VO's word onsets.
15. **Some footage shots fall outside 12–20 frames** because cuts must land on the first frame of a word:
    - Short: shot 12 (10 f), shot 26 (11 f), shot 45 (9 f)
    - Long: shot 30 (27 f), shot 38 (24 f), shot 50 (21 f)

    Shot 6 runs 31 f; the plan itself has it at 36. Nothing holds 64 frames or more.

### Built assets

16. **C01 (post card)** is rebuilt from B51 with only Tanay's header and first line. The full B51 screenshot is not packaged in the project because it includes a personal sidebar.
17. **C04–C06 (app screens) and C07 (headline detail)** were cut from the supplied screenshots in Python (PIL).
18. **A01 and A02 are stills.** Their motion is animated in Tesseract: the orbit on A01, the pushes on both.

### Interpretations where the plan leaves room

19. **Light pill.** Over the 4 frames before a word lights, a rounded bar sweeps in from the left, then retracts to the right to uncover the word.
    - Other words ghost at 35% for 4 frames, then light 35→100% over 3 frames on glide.
    - The ghost-only words follow the scene sections: "acquired" and "Virginia,".
20. **Blur values.** The plan's CSS-style blur σ values are converted to Tesseract blur radii with radius = σ / 0.32 + 8. That mapping was matched by measurement.
21. **Pinwheel (shot 46).** Petals grow 55→300% and turn 0→70° on swing over B31.
    - The centre square (420 px → 480%) is a white window with the beat words in black.
    - A checker fringe runs around the square.
    - The positive beat cuts in at the end.
22. **"complements".** Captions follow the script's spelling.

## Audio

The voiceover is the only audio, per the plan. It runs through a compressor (−26 dB threshold, 2.5:1) and a true-peak limiter (−1.5 dBTP ceiling).
