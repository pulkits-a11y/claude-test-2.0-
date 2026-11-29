#!/usr/bin/env python3
"""Write the critics' words.md (text on screen, spoken lines, picture) from the built action batch."""
import json, sys

ROOT = '/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build'
OUT = sys.argv[1] if len(sys.argv) > 1 else f'{ROOT}/.tesseract-work/critic-input/reel/words.md'
acts = json.load(open(f'{ROOT}/.tesseract-work/build-actions.json'))
layers = {a['layerId']: a for a in acts if a['type'].startswith('createFx') and 'layerId' in a}


def abs_ms(a):
    t = a['activeRange']['start']
    p = a.get('parentLayerId')
    while p:
        t += layers[p]['activeRange']['start']
        p = layers[p].get('parentLayerId')
    return t, t + a['activeRange']['duration']


def fr(ms):
    return round(ms * 30 / 1000)


DISPLAY = ("S1a red type", "S1d block", "ID card row", "S2b title", "S2c label", "TV 'IRS' wordmark", "S3b ", "S7c red",
           "S8b card", "S9d block")
rows = []
for a in layers.values():
    if a['type'] != 'createFxTextLayer':
        continue
    parent = layers.get(a.get('parentLayerId'), {})
    s, e = abs_ms(a)
    name = a['name']
    if parent.get('name', '').startswith('caption box'):
        rows.append((fr(s), fr(e), 'caption', a['sourceText']['text']))
    elif name.startswith(DISPLAY) or (name.startswith('Wall ') and ' wordmark ' in name):
        # typed rows carry their full text in keyframes; show the finished row
        full = name.split("'")[1] if name.startswith('ID card row') else None
        txt = {'Name': 'Name: Alex Karp', 'Company': 'Company: Palantir', 'Role': 'Role: CEO'}.get(full, a['sourceText']['text'])
        kind = 'screen' if name.startswith(('Wall ', 'TV ')) else 'display'
        rows.append((fr(s), fr(e), kind, txt))
rows.sort(key=lambda r: (r[0], r[2], r[3]))

out = ["# Words and structure", "",
       "Voiceover: the supplied processed VO (VO_processed_110.wav), 37.16 s. Word times come from the supplied alignment file "
       "VO_timing_110.json and were not re-verified by ear.",
       "Video: 1,115 frames at 30 fps (0-37.17 s); frame N starts at N/30 s. The picture steps at 20 fps (every third frame repeats).",
       "Captions sit on one line (centre y 1363 on the 1080 x 1920 frame) throughout.", "",
       "## Text on screen (frames, as built)", "", "| From | To | Kind | Text |", "|---|---|---|---|"]
out += [f"| {s} | {e} | {k} | {t} |" for s, e, k, t in rows]
out += ["", "## Spoken lines (start-end seconds)", ""]
W = json.load(open(f'{ROOT}/source/audio/VO_timing_110.json'))['words']
lines = {}
for w in W:
    lines.setdefault(w['line'], []).append(w)
for k, ws in lines.items():
    out.append(f"- {k} {ws[0]['start']:.2f}-{ws[-1]['end']:.2f}: " + " ".join(w['word'] for w in ws))
out += ["", "## Picture (frames, including transition overlaps)", "", "| Shot | Frames | Source |", "|---|---|---|",
        "| S1a | 0-30 | A01 tower block aerial with the red type; red zoom-through out at 22-30 |",
        "| S1b | 30-52 | A02 person on the bed; red tracking box |",
        "| S1c | 52-86 | B01 Bloomberg article (real screenshot) recomposed as a mobile page from crops of the screenshot; yellow highlighter on the five-word headline, line by line (58-73) |",
        "| S1d | 86-150 | A03 eye; white silhouette of Karp (keyed from A04) flickers at 144 and 149, with a white flash at 149 |",
        "| S2a | 150-215 | A04 Karp on stage: silhouette flicker after the cut (150, 153, 157), brackets, connector line, ID card; whip out 207-215 |",
        "| S2b | 207-243 | A05 Karp in the snow |",
        "| S2c | 243-295 | A06 HQ in the forest; red flash in at 243, black and white regaining colour |",
        "| S3a | 285-317 | A08 wall TV with an IRS analysis desktop; curved push-down in |",
        "| S3b | 317-380 | A07 archive aisle; push-up out 372-380 |",
        "| S3c | 372-425 | A09 tax form; red tracking box |",
        "| S4a | 425-458 | A10 street aerial |",
        "| S4b | 458-530 | A11 phone in a car: 404 Media article, then a dark-mode map app ('Locations'): 4 red pins drop at 500, 504, 509, 515; a results card with redacted addresses slides up at 512 |",
        "| S4c | 530-577 | A12 clinic waiting room |",
        "| S5a | 577-627 | A13 soldiers at a wall of six screens, each a different desktop (menu bar, terminal, wordmark with progress, dock); whip out 619-627 |",
        "| S5b | 619-639 | A15 hospital at night |",
        "| S5c | 639-664 | A14 hospital corridor |",
        "| S6a | 664-703 | A16 Karp interview |",
        "| S6b | 703-737 | B11 Reuters/Euronews page (real screenshot) recomposed from crops: headline, photo, the article's first lines with the quote highlighted (710-724) |",
        "| S6c | 737-757 | A17 snowy field; red targeting box on 'targeting' (749-755) |",
        "| S6d | 757-784 | A18 laptop playing B12 (Maven demo, 0:24.4-0:25.3) |",
        "| S7a | 784-838 | A19 stone; red flash in, red light behind the stone |",
        "| S7b | 828-893 | A21 hooded figure over the stone; curved push-down in |",
        "| S7c | 893-931 | A20 eye in the stone; pull-back into A23 at 923-931 |",
        "| S8a | 923-967 | A23 stone in the lobby |",
        "| S8b | 967-997 | A22 grunge plate with THEY CHOSE IT.; push-up out 989-997 |",
        "| S9a | 989-1022 | A24 person by the window |",
        "| S9b | 1022-1055 | A27 stone reflected in a phone |",
        "| S9c | 1055-1086 | A25 phone face-down on the bed |",
        "| S9d | 1086-1110 | A26 the city from high above |",
        "| END | 1110-1115 | black |", "",
        "Audio: the voiceover only (no music, no sound effects), with a true-peak limiter on the master.", ""]
open(OUT, 'w').write("\n".join(out))
print(OUT, len(rows), 'text rows')
