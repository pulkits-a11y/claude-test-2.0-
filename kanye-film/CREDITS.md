# Where everything comes from

- **Voice**: part 1 is the new line's voiceover file (12.12 s) from the user, then 8.50-11.25 s of the edit's old voiceover file ("until 2022, when he lost all of it"); part 2 is 13.60-26.43 s of the edit's old voiceover file, the same take that is in version 5.
- **Clips and photos**: the Kanye West Drive folder (`kanye-edit/`); names and times in `scripts/start_clips.py`, `scripts/broll.py` and `scripts/prep.py`. Logos and captions are cropped out.
- **Logos on the white card**: adidas, Nike, YZY Gap and Roc-A-Fella as they appear in the folder's documentaries (`logos` in `scripts/start_clips.py`); trademarks of their owners.
- **Grass**: grown blade by blade in Blender (`scripts/grass.py`); no outside material.
- **Type**: TeX Gyre Heros (GUST Font License, `assets/fonts/GUST-FONT-LICENSE.txt`).
- **Effects** (none committed, names in `scripts/mix.py`): four real cameras (an SLR, Canon EOS 5D, Nikon F4, Zenit 12XP), a mouse, a switch and a TV knob from Epidemic Sound; two ticks made with
  [earshot](https://github.com/Leonxlnx/earshot) (MIT); the start's dry ticks and its air are made in `scripts/mix.py`. Chosen and checked with earshot (what does it sound like) and [Real SFX](https://clipwing.pro/skills/real-sfx) (its critique of the cue list).
- **Tools**: SAM 2.1 tiny (Apache-2.0: the people in front of the type), IS-Net (the polo portrait cut out), Real-ESRGAN general v3 (that portrait enlarged, half mixed with the plain picture).
