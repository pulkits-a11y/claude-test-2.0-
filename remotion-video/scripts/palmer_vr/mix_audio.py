"""PalmerVR's sound: the voiceover with a camera shutter click on every portrait the first card clicks through.

The click is Epidemic Sound's "Communications, Camera, Digital SLR, Sony Alpha, Take Photo, Shutter Click Only" (kept
out of the repo). Only its shutter transient (190-290 ms into the file) is used, its peak on the frame the photo
changes, so the eleven clicks 0.1 s apart stay distinct; the last (back to the official headshot) is a little louder.
The swap times mirror CLICKS / CLICK_END in src/PalmerVR/index.tsx. The voice is left as it is in vo.wav.
usage (from remotion-video/): python3 -I scripts/palmer_vr/mix_audio.py <shutter click .wav> [out.wav]
"""
import argparse, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument("click")
ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "public/palmer_vr/audio/mix.wav"))
a = ap.parse_args()

SR = 48000


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


vo = load(os.path.join(ROOT, "public/palmer_vr/vo.wav"))
click = load(a.click)
snip = click[int(0.19 * SR):int(0.29 * SR)].copy()
n = len(snip)
env = np.ones(n)
fi, fo = int(0.003 * SR), int(0.03 * SR)
env[:fi] = np.linspace(0, 1, fi)
env[-fo:] = np.linspace(1, 0, fo) ** 2
snip *= env[:, None]
peak_at = int(np.argmax(np.abs(snip).max(1)))

SWAPS = [(31 + 3 * i) / 30 for i in range(10)] + [61 / 30]  # frames 31, 34, ... 58, then 61 (30 fps)
GAINS_DB = [-14, -15.5, -14.5, -16, -14.5, -15.5, -14, -16, -15, -14.5, -12.5]
mix = vo.copy()
for t, g in zip(SWAPS, GAINS_DB):
    s = int(round(t * SR)) - peak_at
    mix[s:s + n] += snip * 10 ** (g / 20)
peak = np.abs(mix).max()
if peak > 0.97:
    mix *= 0.97 / peak
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
pcm = (np.clip(mix, -1, 1) * 32767).round().astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", a.out],
               input=pcm.tobytes(), check=True)
print("wrote", a.out, f"({len(mix) / SR:.2f} s, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS)")
