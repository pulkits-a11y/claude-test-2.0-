#!/usr/bin/env python3
"""Contact sheet: one frame per shot, pulled from the exported MP4, labelled with shot, source and time."""
import subprocess, sys, os
from PIL import Image, ImageDraw, ImageFont

ROOT = '/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build'
MP4 = f'{ROOT}/Previews/Palantir-Reel_preview_720p.mp4'
OUT = f'{ROOT}/Previews/Palantir-Reel_contact-sheet.png'
TMP = f'{ROOT}/.tesseract-work/contact'
os.makedirs(TMP, exist_ok=True)

# (shot, source, frame shown, what it is)
SHOTS = [
    ('S1a', 'A01', 20, 'red type on the tower'), ('S1b', 'A02', 47, 'tracking box'), ('S1c', 'B01', 80, 'Bloomberg, highlighter'),
    ('S1d', 'A03', 140, 'block type, hard cuts'), ('Flicker', 'A04 key', 144, 'silhouette flicker'), ('S2a', 'A04', 200, 'brackets + ID card'), ('S2b', 'A05', 230, 'two-tier title'),
    ('S2c', 'A06', 280, 'B&W to colour, label'), ('S3a', 'A08', 312, 'IRS desktop on the TV'), ('S3b', 'A07', 365, '$130 MILLION'),
    ('S3c', 'A09', 415, 'tracking box, captions'), ('S4a', 'A10', 445, 'street aerial'), ('S4b', 'A11+B08', 520, 'phone: article, map app'),
    ('S4c', 'A12', 560, 'clinic'), ('S5a', 'A13', 612, 'six desktops'),
    ('S5b', 'A15', 632, 'hospital'), ('S5c', 'A14', 655, 'corridor'), ('S6a', 'A16', 690, 'Karp interview'),
    ('S6b', 'B11', 728, 'Reuters page, quote'), ('S6c', 'A17', 755, 'snow, targeting box'), ('S6d', 'A18+B12', 775, 'laptop: Maven clip'),
    ('S7a', 'A19', 820, 'stone + red halo'), ('S7b', 'A21', 870, 'hooded figure'), ('S7c', 'A20', 915, 'spy on people.'),
    ('S8a', 'A23', 950, 'stone in the lobby'), ('S8b', 'A22', 985, 'THEY CHOSE IT.'), ('S9a', 'A24', 1010, 'window'),
    ('S9b', 'A27', 1045, 'stone in the phone'), ('S9c', 'A25', 1075, 'phone on the bed'), ('S9d', 'A26', 1107, "I'd take the hint."),
]

SHOTS = sorted(SHOTS, key=lambda r: r[2])   # ffmpeg returns selected frames in time order
sel = '+'.join(f'eq(n\\,{f})' for _, _, f, _ in SHOTS)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MP4, '-vf', f"select='{sel}'", '-vsync', 'vfr',
                f'{TMP}/s%02d.png'], check=True)

TW, TH, LB, PAD, COLS = 240, 427, 52, 10, 6
rows = (len(SHOTS) + COLS - 1) // COLS
HEAD = 70
W = COLS * TW + (COLS + 1) * PAD
Hh = HEAD + rows * (TH + LB) + (rows + 1) * PAD
sheet = Image.new('RGB', (W, Hh), (14, 14, 16))
d = ImageDraw.Draw(sheet)
try:
    fb = ImageFont.truetype(f'{ROOT}/source/fonts/Outfit-SemiBold.ttf', 17)
    fr = ImageFont.truetype(f'{ROOT}/source/fonts/Outfit-Regular.ttf', 14)
    fh = ImageFont.truetype(f'{ROOT}/source/fonts/Outfit-SemiBold.ttf', 26)
except OSError:
    fb = fr = fh = ImageFont.load_default()
d.text((PAD, 18), 'Palantir reel, revision 5: one frame per shot (from the 720p export)', font=fh, fill=(240, 240, 240))
for i, (shot, src, f, what) in enumerate(SHOTS):
    im = Image.open(f'{TMP}/s{i+1:02d}.png').convert('RGB').resize((TW, TH), Image.LANCZOS)
    r, c = divmod(i, COLS)
    x = PAD + c * (TW + PAD)
    y = HEAD + PAD + r * (TH + LB + PAD)
    sheet.paste(im, (x, y))
    t = f / 30
    d.text((x + 2, y + TH + 6), f'{shot}  {src}', font=fb, fill=(240, 240, 240))
    d.text((x + 2, y + TH + 28), f'{int(t // 60)}:{t % 60:05.2f}  f{f}  {what}', font=fr, fill=(170, 170, 175))
sheet.save(OUT)
print(OUT, sheet.size)
