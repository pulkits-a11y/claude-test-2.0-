"""PalmerVR's sound: the voiceover, its long pause after "Luckey" cut, with a camera shutter click on every portrait the
card clicks through, a glitch on the cut from v12, a paper drop as each headset lands on the pile ("every VR headset on
the market") and a marker on each stroke of the X ("sucks").

Since v6 the piece opens on v12's "His name is Palmer Luckey" (camera.json "v12"): its first 1.8 s are the voice from
VO second v12.vo, in sync with v12's picture (its own voice is this recording, at 0 offset), then the board's cut voice
from times.CUT (silence on both sides of the join), trimmed to v12.dur.

The cuts (CUTS, seconds of vo.wav) fall in silence, each edge faded over 12 ms: most of the pause between "Palmer
Luckey." and "At 17" ("Luckey" fades out by ~1.80 s, "At" starts at 2.29 s), and part of the silence between "sucks" and "so".
The composition's length (camera.json "times" DUR) is vo.wav's 9.5 s less the cuts; the script checks it.

The effects are Epidemic Sound's (kept out of the repo): "Communications, Camera, Digital SLR, Sony Alpha, Take Photo,
Shutter Click Only", "User Interface, Glitch, Digital Jumpy, Error", "Paper, Impact, Letter, Drop On Table 01" and
"Objects, Writing, Marker Pen, Scribble On Cardboard Sheet, Short". Only the click's shutter transient (190-290 ms into
the file) is used, its peak on the 60 fps frame the photo changes on; the last (back to the official headshot) is a
little louder. The glitch is one burst of its file (130-260 ms), its peak on the board's first frame after the white
one. Each drop lands on the frame its photo lands (a little pitch and level variation so the six are not identical);
the marker's first and second scribbles go with the X's two strokes (drops and marker only with camera.json "gather".on;
the two files are still named on the command line). Every time comes from camera.json ("clicks",
"gather"), as the composition's do. The voice's level is left as it is.
usage (from remotion-video/):
  python3 -I scripts/palmer_vr/mix_audio.py <shutter click .wav> <glitch .wav> <paper drop .wav> <marker .wav> [out.wav]
"""
import argparse, json, math, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument("click")
ap.add_argument("glitch")
ap.add_argument("drop")
ap.add_argument("marker")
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
# the board's time -> the first 60 fps frame of the piece at or after it
def frame_of(tb):
    return math.ceil((tb - SHIFT) * 60 - 1e-6) / 60

# four portraits, then the headshot again
SWAPS = [frame_of(CL["t0"] + i * CL["every"]) for i in range(len(CL["pick"]) + 1)]
GAINS_DB = [-14, -15, -14.5, -15, -14.5, -15, -12.5]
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


def place(x, t, gain_db, peak_on=True):
    """add x at piece time t (its peak there, or its start), gain in dB"""
    p = int(np.argmax(np.abs(x).max(1))) if peak_on else 0
    s0 = int(round(t * SR)) - p
    a0 = max(0, s0)
    seg = x[a0 - s0:]
    seg = seg[:max(0, len(mix) - a0)]
    mix[a0:a0 + len(seg)] += seg * 10 ** (gain_db / 20)


def repitch(x, k):
    """play x k times faster (resampled)"""
    n = int(len(x) / k)
    idx = np.linspace(0, len(x) - 1, n)
    return np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1)


G = CAM["gather"]
drop = load(a.drop)
drop[-int(0.03 * SR):] *= np.linspace(1, 0, int(0.03 * SR))[:, None]
for k, (tg, pitch, gdb) in enumerate(zip(G["t"] if G["on"] else [], [1.0, 1.06, 0.95, 1.03, 0.97, 1.08], [-15, -16.5, -15.5, -17, -16, -15])):
    place(repitch(drop, pitch), frame_of(tg + 2 / 15), gdb)  # the landing step (camera.json "gather" steps)
marker = load(a.marker)
for k, (a0, b0) in enumerate([(0.02, 0.26), (0.26, 0.50)] if G["on"] else []):
    m = marker[int(a0 * SR):int(b0 * SR)].copy()
    f = int(0.01 * SR)
    m[:f] *= np.linspace(0, 1, f)[:, None]
    m[-int(0.05 * SR):] *= np.linspace(1, 0, int(0.05 * SR))[:, None]
    place(m, frame_of(G["x"][k]), -13, peak_on=False)
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
pcm = (np.clip(mix, -1, 1) * 32767).round().astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", a.out],
               input=pcm.tobytes(), check=True)
print("wrote", a.out, f"({len(mix) / SR:.2f} s, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS)")
