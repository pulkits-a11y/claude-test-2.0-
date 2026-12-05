"""Prepare the BuffettOracle assets in public/buffett/ from the Drive clips.
usage: python3 -I prep_assets.py <clips_dir> <public_buffett_dir>
- clips/: the three moving shots (short GOP so Remotion seeks fast), burned-in year labels removed
- tiles/: collage stills, cropped clear of channel bugs, subtitles and chyrons
- tex/speckle.png: the worn-print holes punched through the glowing words (white = keep, clear = hole)
"""
import sys, os, subprocess
import numpy as np, cv2

src, out = sys.argv[1:3]
for d in ("clips", "tiles", "tex"):
    os.makedirs(os.path.join(out, d), exist_ok=True)


def run(*a):
    subprocess.run(list(a), check=True)


ENC = ["-c:v", "libx264", "-preset", "slow", "-crf", "13", "-g", "6", "-pix_fmt", "yuv420p", "-an", "-movflags", "+faststart"]

# 2012 interview on black: the "2012" label sits on black, so paint it out
run("ffmpeg", "-v", "error", "-y", "-ss", "1.2", "-t", "2.4", "-i", f"{src}/words_archives.mp4",
    "-vf", "drawbox=x=92:y=118:w=160:h=76:color=black:t=fill", *ENC, f"{out}/clips/h2012.mp4")
# Rubenstein 2016 close-up on warm bokeh: delogo the "2016" label
run("ffmpeg", "-v", "error", "-y", "-ss", "104.0", "-t", "3.6", "-i", f"{src}/words_archives.mp4",
    "-vf", "delogo=x=96:y=122:w=146:h=68", *ENC, f"{out}/clips/hero_rub.mp4")
# red-jacket shareholder meeting (collage backdrop): crop off the burned-in subtitles, back to 16:9
run("ffmpeg", "-v", "error", "-y", "-ss", "434.0", "-t", "3.0", "-i", f"{src}/funniest.mp4",
    "-vf", "crop=1024:576:128:0,scale=1920:1080:flags=lanczos", *ENC, f"{out}/clips/bg_red.mp4")

# collage stills: (clip, time, crop x0,y0,x1,y1 as fractions, name)
TILES = [
    ("hbo_becoming", "13.9", (0.00, 0.00, 0.88, 0.88), "young_desk"),
    ("hbo_becoming", "26.3", (0.18, 0.00, 0.86, 0.88), "baby"),
    ("hbo_becoming", "38.9", (0.00, 0.04, 0.88, 0.90), "ticker"),
    ("advisoranalyst", "67.6", (0.00, 0.00, 0.86, 0.86), "medal"),
    ("mauryakurunji", "27.0", (0.00, 0.00, 1.00, 1.00), "news_sun"),
    ("mauryakurunji", "35.9", (0.00, 0.00, 1.00, 1.00), "news_coke"),
    ("mauryakurunji", "22.4", (0.00, 0.00, 1.00, 1.00), "news_genre"),
    ("mauryakurunji", "10.4", (0.00, 0.00, 0.80, 1.00), "oracle_midas"),
    ("mauryakurunji", "64.8", (0.00, 0.00, 1.00, 1.00), "coke_drink"),
    ("advisoranalyst", "97.4", (0.14, 0.00, 1.00, 0.84), "crowd"),
    ("hbo_becoming", "48.9", (0.00, 0.00, 0.90, 0.90), "wife"),
    ("advisoranalyst", "48.8", (0.00, 0.00, 1.00, 1.00), "ukulele"),
    ("funniest", "138.5", (0.00, 0.00, 1.00, 0.80), "gates"),
    ("hbo_becoming", "40.2", (0.00, 0.00, 0.90, 0.90), "amex"),
    ("hbo_becoming", "9.0", (0.00, 0.00, 0.90, 0.90), "office_coke"),
    ("hbo_becoming", "1.3", (0.00, 0.00, 0.90, 0.90), "drive_thru"),
    ("hbo_becoming", "29.0", (0.00, 0.00, 0.90, 0.90), "young_car"),
    ("rebeccajarvis", "39.9", (0.00, 0.00, 0.88, 0.88), "mcdonalds"),
    ("advisoranalyst", "13.6", (0.00, 0.00, 1.00, 1.00), "house_bw"),
    ("funniest", "19.9", (0.00, 0.00, 1.00, 0.72), "munger"),
    ("hbo_becoming", "16.3", (0.00, 0.00, 0.90, 0.90), "office_door"),
    ("advisoranalyst", "27.2", (0.00, 0.00, 1.00, 1.00), "family_bw"),
]
for clip, t, (x0, y0, x1, y1), name in TILES:
    tmp = f"{out}/tiles/_{name}.png"
    run("ffmpeg", "-v", "error", "-y", "-ss", t, "-i", f"{src}/{clip}.mp4", "-frames:v", "1", tmp)
    im = cv2.imread(tmp)
    h, w = im.shape[:2]
    im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]
    if im.shape[1] < 960:  # small sources: clean 2x upscale so tiles hold up at 1080p
        im = cv2.resize(im, (im.shape[1] * 2, im.shape[0] * 2), interpolation=cv2.INTER_LANCZOS4)
        bl = cv2.GaussianBlur(im, (0, 0), 1.2)
        im = cv2.addWeighted(im, 1.35, bl, -0.35, 0)
    cv2.imwrite(f"{out}/tiles/{name}.jpg", im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    os.remove(tmp)
    print("tile", name, im.shape[1], im.shape[0])

# speckle holes: small irregular dots, tileable 640x640
rng = np.random.default_rng(7)
S = 640
m = np.full((S, S), 255, np.uint8)
for _ in range(330):
    x, y = rng.integers(0, S, 2)
    r = rng.uniform(1.4, 3.6)
    ax, ay = r * rng.uniform(0.7, 1.4), r * rng.uniform(0.7, 1.4)
    for dx in (-S, 0, S):
        for dy in (-S, 0, S):
            cv2.ellipse(m, (int(x + dx), int(y + dy)), (max(1, int(round(ax))), max(1, int(round(ay)))), float(rng.uniform(0, 180)), 0, 360, 0, -1, cv2.LINE_AA)
rgba = np.dstack([np.full((S, S, 3), 255, np.uint8), m])
cv2.imwrite(f"{out}/tex/speckle.png", rgba)
print("speckle mask written")
