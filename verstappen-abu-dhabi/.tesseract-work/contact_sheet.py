"""Contact sheet: one frame per shot (its middle frame), taken from the exported MP4.

usage: python3 contact_sheet.py <video.mp4> <out.jpg>
Shots come from the picture table in critic-input/reel/words.md; the top-down rows are split
into their framings (T1-T10) from topdown.FRAMINGS.
"""
import os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(__file__))
import topdown

FPS = 30
TW, TH, PER_ROW = 216, 384, 10
FONT = "/usr/share/fonts/opentype/inter/InterDisplay-Regular.otf"


def shots(words_md):
    rows = []
    for line in open(words_md):
        m = re.match(r"\|\s*([\d.]+)\s*\|\s*([\d.]+)\s*\|\s*([^|]+?)\s*\|", line)
        if not m:
            continue
        t0, t1, sid = float(m.group(1)), float(m.group(2)), m.group(3)
        if sid in ("caption", "hero") or sid.startswith("caption"):
            continue
        if "top-down" in sid:
            continue
        rows.append((sid, t0, t1))
    for name, f0, f1, *_ in topdown.FRAMINGS:
        if name != "CUT":
            rows.append((name + " top-down", f0 / FPS, f1 / FPS))
    return sorted(rows, key=lambda r: r[1])


def grab(video, t, path):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1",
                    "-vf", f"scale={TW}:{TH}", path], check=True)


def main(video, out):
    here = os.path.dirname(os.path.abspath(__file__))
    rows = [r for r in shots(os.path.join(here, "critic-input/reel/words.md"))]
    tmp = os.path.join(here, "contact_tmp")
    os.makedirs(tmp, exist_ok=True)
    n = len(rows)
    nrows = (n + PER_ROW - 1) // PER_ROW
    label_h = 34
    sheet = Image.new("RGB", (PER_ROW * TW, nrows * (TH + label_h)), (16, 16, 16))
    font = ImageFont.truetype(FONT, 15)
    for i, (sid, t0, t1) in enumerate(rows):
        mid = (t0 + t1) / 2
        p = os.path.join(tmp, f"{i:03d}.png")
        grab(video, mid, p)
        x, y = (i % PER_ROW) * TW, (i // PER_ROW) * (TH + label_h)
        sheet.paste(Image.open(p), (x, y))
        d = ImageDraw.Draw(sheet)
        d.text((x + 6, y + TH + 4), f"{sid}", fill=(240, 240, 240), font=font)
        d.text((x + 6, y + TH + 18), f"{t0:.2f}-{t1:.2f} s", fill=(170, 170, 170), font=ImageFont.truetype(FONT, 12))
    sheet.save(out, quality=88)
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print(out, n, "shots")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
