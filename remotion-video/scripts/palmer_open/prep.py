"""Rebuild PalmerOpen's footage and voice from the palmer-edit raw clips.

Footage: each shot becomes a 30 fps JPG sequence in public/palmer_open/seq/<name>/f000.jpg ... at 1920x1080 (crops below).
Voice: public/palmer_open/audio/vo.wav, Palmer's line cut from raw/orgn_competing.mp4 (Drive file "Video by orgn.media
[0-60s].mp4", a Sean Ryan Show clip with captions burned in on the right; the crops stay left of them):
  "we were competing against" (0.12-1.10 s) + "Northrop Grumman, Lockheed Martin, and Boeing" (1.30-3.93 s; 0.20 s
  of the pause after "against" removed) + straight to "we beat all of them" (7.35-8.62 s), each joint faded over 15 ms,
  the last 70 ms faded out (the clip's own music comes in under "them"). The piece starts the voice at 1.00 s.
usage (from remotion-video/): python3 -I scripts/palmer_open/prep.py <palmer-edit dir>
"""
import os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
PE = sys.argv[1]
RAW = os.path.join(PE, "raw")
OUT = os.path.join(ROOT, "public/palmer_open")

# name, file, start (s), frames at 30 fps, crop "w:h:x:y" in source px (None = whole frame)
SHOTS = [
    ("m1_deck", "circuit_war_king.mp4", 1619.55, 10, None),            # Palmer on his boat, eyes closed, wind (Bloomberg)
    ("m2_fury", "secret_tech_lab.mp4", 179.45, 10, "1708:961:106:0"),  # Fury taking off into the sun (burned subtitle cropped off)
    ("m3_mcu", "circuit_war_king.mp4", 47.55, 3, None),                # Palmer MCU, before his name super
    ("m4_boat", "circuit_war_king.mp4", 31.5, 3, None),                # his boat at full speed
    ("m5_red", "anduril_fight_unfair.mp4", 5.2, 2, None),              # Anduril "Fight Unfair": operator in red light
    ("m6_arms", "jake_paul_day.mp4", 54.9, 2, None),                   # Palmer, arms up, Anduril HQ
    ("q1", "orgn_competing.mp4", 0.12, 30, "1060:596:0:190"),          # "we were competing against"
    ("bg", "video_by_anduril_16s.mp4", 0.2, 80, None),                 # the Fury hangar's door opening: a slit of light
    ("q3", "orgn_competing.mp4", 7.35, 24, "1060:596:0:190"),          # "we beat" (the clip cuts away at 8.17 s)
    ("bg2", "video_by_anduril_16s.mp4", 8.0, 26, None),                # the Fury nose-on in its hangar, under the strikes
]

for name, src, ss, n, crop in SHOTS:
    d = os.path.join(OUT, "seq", name)
    os.makedirs(d, exist_ok=True)
    for f in os.listdir(d):
        os.remove(os.path.join(d, f))
    vf = (f"crop={crop}," if crop else "") + "fps=30,scale=1920:1080:flags=lanczos,unsharp=5:5:0.6"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(ss), "-i", os.path.join(RAW, src), "-vf", vf, "-frames:v", str(n),
                    "-q:v", "3", "-start_number", "0", os.path.join(d, "f%03d.jpg")], check=True)
    print(name, len(os.listdir(d)), "frames")

SR = 48000
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", os.path.join(RAW, "orgn_competing.mp4"), "-t", "9", "-ar", str(SR), "-ac", "2",
                      "-f", "f32le", "-"], capture_output=True, check=True).stdout
x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
PIECES = [(0.12, 1.10), (1.30, 3.93), (7.35, 8.62)]
parts = []
for i, (a, b) in enumerate(PIECES):
    seg = x[int(round(a * SR)):int(round(b * SR))].copy()
    f = int(0.015 * SR)
    if i > 0:
        seg[:f] *= np.linspace(0, 1, f)[:, None]
    if i < len(PIECES) - 1:
        seg[-f:] *= np.linspace(1, 0, f)[:, None]
    else:
        g = int(0.07 * SR)
        seg[-g:] *= np.linspace(1, 0, g)[:, None] ** 2
    parts.append(seg)
vo = np.concatenate(parts)
os.makedirs(os.path.join(OUT, "audio"), exist_ok=True)
pcm = (np.clip(vo, -1, 1) * 32767).round().astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", os.path.join(OUT, "audio/vo.wav")],
               input=pcm.tobytes(), check=True)
print("vo.wav", f"{len(vo) / SR:.3f} s")

# ---------------------------------------------------------------------------------------------- the shutter blur
# Baked as the carousel (DgKRwiTCJlQ) builds it in Premiere: the 10 frames before the cut (Palmer on his boat) and the 10
# after (the Fury) nested; Luma Key threshold 100 / cutoff 35 (alpha ramps from 35% luma to white); Directional Blur at
# angle 0 (vertical, a straight smear) with its amount held every 2 frames at 0, 20, 10, 20, 5 | 100 (the cut), 20, 30,
# 10, 20 (an amount of 100 smears ~35% of the frame height); chromatic aberration 30 (red and blue pulled apart along
# the smear); Brightness & Contrast +50; composited over the clips.  -> seq/sb/f000.jpg ... f019.jpg
import cv2  # noqa: E402

AMOUNTS = [0, 0, 20, 20, 10, 10, 20, 20, 5, 5, 100, 100, 20, 20, 30, 30, 10, 10, 20, 20]
rng = np.random.default_rng(7)


def shift_rows(ch, n):  # move a channel n rows down (up if negative), edges held, no wrap
    if n == 0:
        return ch
    out = np.empty_like(ch)
    if n > 0:
        out[n:], out[:n] = ch[:-n], ch[:1]
    else:
        out[:n], out[n:] = ch[-n:], ch[-1:]
    return out


d = os.path.join(OUT, "seq", "sb")
os.makedirs(d, exist_ok=True)
for k, amt in enumerate(AMOUNTS):
    src = os.path.join(OUT, "seq", "m1_deck" if k < 10 else "m2_fury", f"f{k % 10:03d}.jpg")
    base = cv2.imread(src).astype(np.float32) / 255.0
    lum = 0.0722 * base[..., 0] + 0.7152 * base[..., 1] + 0.2126 * base[..., 2]
    a = np.clip((lum - 0.35) / 0.65, 0, 1) ** 0.8
    length = int(round(amt * 8))  # an amount of 100 smears ~75% of the frame height
    if length >= 3:
        pre = np.dstack([base * a[..., None], a])
        pre = cv2.blur(pre, (1, length), borderType=cv2.BORDER_REPLICATE)
        col, a = pre[..., :3] / np.maximum(pre[..., 3:], 1e-4), pre[..., 3]
        if k % 2 == 0:  # the smear's striations (Premiere's straight smear on fine detail), new on each held keyframe
            stria = cv2.GaussianBlur(rng.random((1, base.shape[1])).astype(np.float32), (0, 0), 3)[0]
        col = col * (1 + 0.22 * (stria - 0.5) * min(1.0, amt / 30))[None, :, None]
    else:
        col = base.copy()
    col = np.clip((col - 0.5) * 1.5 + 0.5 + 0.15, 0, 1)  # brightness and contrast +50
    sh = int(round(length * 0.03))  # chromatic aberration 30, along the smear
    col[..., 2] = shift_rows(col[..., 2], sh)
    col[..., 0] = shift_rows(col[..., 0], -sh)
    a = np.clip(a * 1.25, 0, 1)
    out = col * a[..., None] + base * (1 - a[..., None])
    cv2.imwrite(os.path.join(d, f"f{k:03d}.jpg"), np.clip(out * 255, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
print("sb", len(AMOUNTS), "frames")
