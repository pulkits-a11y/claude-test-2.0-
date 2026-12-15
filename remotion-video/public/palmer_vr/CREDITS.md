# PalmerVR assets: sources and licences

Built by `scripts/palmer_vr/prep_assets.py` (see its header for how to rebuild them). Since v6 every photo is a faded
colour print (it was black and white).

## The opening: the user's own edit

- `v12/f550.jpg` … `v12/f592.jpg` (`scripts/palmer_vr/prep_v12.py`): frames 550-592 of the user's edit
  `palmer-luckey-v12.mp4` (22.917-24.708 s), its "His name is Palmer Luckey" section, shown as it is.

## From the user's Drive (palmer-edit, see `palmer-edit/CATALOGUE.md`)

- `card1.jpg`: the official headshot (`photos/closeups/01`), matted with ISNet (Apache-2.0) onto a grey studio backdrop.
- `card2.jpg`, `bench_wide.jpg`, `wear_dk1.jpg`: frames of `60min_autonomous_weapons.mp4`.
- `dk1_smile.jpg`, `dk1_on.jpg`, `desk.jpg`, `dk1_macro.jpg`: frames of `circuit_war_king.mp4`.
- `sketch.jpg`, `solder.jpg`: frames of `wsj_reinvent_defense.mp4`.
- `forehead.jpg`, `wear_dk1_b.jpg`: Drive photos (`closeups/07`, `final_palmer/46`).
- `portrait_11.jpg` (since v7): a studio portrait of Palmer in a tan jacket that the user supplied in chat (saved as `palmer-edit/photos/user/01_Palmer_Luckey_studio_portrait_tan_jacket.png`), matted and aligned like the others.
- `portrait_1.jpg` … `portrait_10.jpg` (card 1's "click" portraits, `scripts/palmer_vr/prep_portraits.py`; v7 shows 1-4 and 9): Drive photos `closeups/05` (SVVR 2014), `closeups/07` (Oculus era, Rift on his forehead), `closeups/02` (Oculus era, holding Touch), `closeups/06` (Web Summit 2015), `closeups/08` and `closeups/09` (Web Summit 2018), `final_palmer/10` (Web Summit 2018, profile), `final_palmer/16` (Collision 2019), `closeups/03` and `closeups/10` (CES 2026), matted with ISNet onto card 1's backdrop and aligned by their eyes with OpenCV's YuNet face detector (MIT, used as a tool, not shipped).
- `vo.wav`: 22.75 to 32.25 s of the Palmer voiceover.
- `audio/mix.wav` (`scripts/palmer_vr/mix_audio.py`): `vo.wav` (from 22.92 s, in sync with v12's picture, then with its pause after "Luckey" cut) with a shutter click on each portrait and a glitch on the cut from v12 (and, with the optional headset pile, a paper drop per headset and a marker on the X). The effects are Epidemic Sound's "Camera, Digital SLR, Sony Alpha, Take Photo, Shutter Click Only", "User Interface, Glitch, Digital Jumpy, Error", "Paper, Impact, Letter, Drop On Table 01" and "Objects, Writing, Marker Pen, Scribble On Cardboard Sheet, Short" (licensed through the user's Epidemic account; the effect files are not committed).

## Wikimedia Commons

| File | Source | Author | Licence |
|---|---|---|---|
| `dk1_front.jpg` | Oculus_Rift_-_Developer_Version_-_Front.jpg | Sebastian Stabinger | CC BY 3.0 (credit required) |
| `vb_set.jpg` | Virtual-Boy-Set.png | Evan-Amos | Public domain |
| `vb_visor.jpg` | Nintendo-Virtual-Boy-Visor-FL.jpg | Evan-Amos | Public domain |
| `vb_leds.jpg` | Nintendo-Virtual-Boy-Eye-LEDs.jpg | Evan-Amos | Public domain |
| `vb_ctrl.jpg` | Virtual-Boy-wController.jpg | Evan-Amos | Public domain |
| `famicom3d.jpg`, `famicom_b.jpg` | Famicom-3D-System.jpg | Evan-Amos | Public domain |
| `nasa_view.jpg` | AC89-0437-20_a.jpeg | NASA | Public domain |
| `vr_helm.jpg`, `vr_helm_b.jpg` | VR-Helm.jpg | US Army | Public domain |

## Made here

- `window_light.png`, `window_mul.jpg`: a generated window-light pattern.
- `paper_mul.jpg`: the repo's `public/dist/tex/paper_wide.jpg`, normalised.
- Clippings, notebook and slate are drawn in the composition. The mastheads are fictional and the facts are real.

## Fonts

Inter Display Regular, Inter Regular, Inter Bold (`fonts/`): SIL Open Font License 1.1 (`fonts/Inter-OFL.txt`).
