# Where everything comes from

- **Voice**: part 1 is the new line's voiceover file (12.12 s) from the user; part 2 is 13.60-22.00 s of the edit's old voiceover file, the same take that is in version 5.
- **Clips and photos**: the Kanye West Drive folder (`kanye-edit/`, names and times in `scripts/prep.py`). No picture that stays in version 5 is used again (checked against every frame of it).
- **The two men on the lawn**: the photo version 5 shows on "street guys"; it is not in the Drive folder, so it is taken from version 5 itself (`guys` in `scripts/prep.py`: frames 954-969 laid over each other, the dot mesh taken out).
- **Grass**: grown blade by blade in Blender (`scripts/grass.py`); no outside material.
- **Type**: TeX Gyre Heros (GUST Font License, `assets/fonts/GUST-FONT-LICENSE.txt`).
- **Effects**: Epidemic Sound (not committed; names in `scripts/mix.py`).
- **Tools**: IS-Net (cut-outs), YuNet (face places), Real-ESRGAN general v3 (the polo portrait enlarged, half mixed with the plain picture).
