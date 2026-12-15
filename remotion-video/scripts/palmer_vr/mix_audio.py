"""PalmerVR's sound: the voiceover, its long pause after "Luckey" cut, with a camera shutter click on every portrait the
card clicks through and a glitch on the cut from v12.

Since v6 the piece opens on v12's "His name is Palmer Luckey" (camera.json "v12"): its first 1.8 s are the voice from
VO second v12.vo, in sync with v12's picture (its own voice is this recording, at 0 offset), then the board's cut voice
from times.CUT (silence on both sides of the join), trimmed to v12.dur.

The cuts (CUTS, seconds of vo.wav) fall in silence, each edge faded over 12 ms: most of the pause between "Palmer
Luckey." and "At 17" ("Luckey" fades out by ~1.80 s, "At" starts at 2.29 s), and part of the silence between "sucks" and "so".
The composition's length (camera.json "times" DUR) is vo.wav's 9.5 s less the cuts; the script checks it.

The click is Epidemic Sound's "Communications, Camera, Digital SLR, Sony Alpha, Take Photo, Shutter Click Only" and the
glitch its "User Interface, Glitch, Digital Jumpy, Error" (both kept out of the repo). Only the click's shutter transient
(190-290 ms into the file) is used, its peak on the 60 fps frame the photo changes on (the pull-back's 15 fps steps), so
the eleven clicks 1/15 s apart stay distinct; the last (back to the official headshot) is a little louder. The glitch is
one burst of its file (130-260 ms), its peak on the board's first frame after the white one. The swap times come from
camera.json ("clicks"), as the composition's do. The voice's level is left as it is.
usage (from remotion-video/): python3 -I scripts/palmer_vr/mix_audio.py <shutter click .wav> <glitch .wav> [out.wav]
"""
import argparse, json, math, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument("click")
ap.add_argument("glitch")
ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "public/palmer_vr/audio/mix.wav"))
a = ap.parse_args()

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


CAM = json.load(open(os.path.join(ROOT, "src/PalmerVR/camera.json")))
CUTS = [(1.83, 2.25), (5.82, 5.98)]


def cut(x):
    keep, prev = [], 0.0
    for a0, b0 in CUTS:
        keep.append((prev, a0))
        prev = b0
    keep.append((prev, len(x) / SR))
    f = int(0.012 * SR)
    parts = []
    for i, (a0, b0) in enumerate(keep):
        seg = x[int(round(a0 * SR)):int(round(b0 * SR))].copy()
        if i > 0:
            seg[:f] *= np.linspace(0, 1, f)[:, None]
        if i < len(keep) - 1:
            seg[-f:] *= np.linspace(1, 0, f)[:, None]
        parts.append(seg)
    return np.concatenate(parts)


raw = load(os.path.join(ROOT, "public/palmer_vr/vo.wav"))  # VO 22.75-32.25 s
board = cut(raw)
if abs(len(board) / SR - CAM["times"]["DUR"]) > 0.01:
    raise SystemExit(f"the cut voice is {len(board) / SR:.3f} s but camera.json says DUR {CAM['times']['DUR']}")
V12, TM = CAM["v12"], CAM["times"]
SHIFT = TM["CUT"] - V12["len"]  # the board's time = the piece's + SHIFT
f12 = int(0.012 * SR)
a0 = int(round((V12["vo"] - 22.75) * SR))
head = raw[a0:a0 + int(round(V12["len"] * SR))].copy()
head[-f12:] *= np.linspace(1, 0, f12)[:, None]
tail = board[int(round(TM["CUT"] * SR)):].copy()
tail[:f12] *= np.linspace(0, 1, f12)[:, None]
vo = np.concatenate([head, tail])[:int(round(V12["dur"] * SR))]
click = load(a.click)
snip = click[int(0.19 * SR):int(0.29 * SR)].copy()
n = len(snip)
env = np.ones(n)
fi, fo = int(0.003 * SR), int(0.03 * SR)
env[:fi] = np.linspace(0, 1, fi)
env[-fo:] = np.linspace(1, 0, fo) ** 2
snip *= env[:, None]
peak_at = int(np.argmax(np.abs(snip).max(1)))

CL = CAM["clicks"]
# ten portraits, then the headshot again: each on the first 60 fps frame of the piece at or after its swap
SWAPS = [math.ceil((CL["t0"] + i * CL["every"] - SHIFT) * 60 - 1e-6) / 60 for i in range(CL["n"] + 1)]
GAINS_DB = [-14, -15.5, -14.5, -16, -14.5, -15.5, -14, -16, -15, -14.5, -12.5]
mix = vo.copy()
for t, g in zip(SWAPS, GAINS_DB):
    s = int(round(t * SR)) - peak_at
    mix[s:s + n] += snip * 10 ** (g / 20)
g = load(a.glitch)[int(0.13 * SR):int(0.26 * SR)].copy()
ge = np.ones(len(g))
ge[:int(0.004 * SR)] = np.linspace(0, 1, int(0.004 * SR))
ge[-int(0.04 * SR):] = np.linspace(1, 0, int(0.04 * SR)) ** 2
g *= ge[:, None]
gp = int(np.argmax(np.abs(g).max(1)))
s = int(round((V12["len"] + 1 / 60) * SR)) - gp  # its peak on the board's first frame after the white one
mix[s:s + len(g)] += g * 10 ** (-12 / 20)
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
pcm = (np.clip(mix, -1, 1) * 32767).round().astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", a.out],
               input=pcm.tobytes(), check=True)
print("wrote", a.out, f"({len(mix) / SR:.2f} s, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS)")
