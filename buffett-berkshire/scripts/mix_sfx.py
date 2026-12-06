"""The segment's sound: the clean voice (assets/vo.wav, from scripts/vo_clean.py) and a click on every picture of the
Berkshire Hathaway section, quieter than the voice, one every 4 frames (67 ms) like the pictures: the tall card, the
plus, the stepped circle, the diagram and the 14 photos (frames 60-128).

  python3 -I scripts/mix_sfx.py <click.wav> [assets/mix.wav]

The click is Epidemic Sound's "Mechanical, Click, Heater Fan, Small, Thermostat, Click On Or Off" (not committed):
one sharp transient, gone in about 20 ms, so the run stays a crisp click-click-click. Each hit is trimmed to 70 ms and
varies a little in level and pitch (fixed pattern) so the run doesn't sound like one sample looped.
"""
import subprocess, sys
import numpy as np

CLICK = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else "assets/mix.wav"
SR = 48000
FRAMES = list(range(60, 129, 4))         # the picture changes, at 60 fps
PEAK_DB = -16.0                           # the clicks' peak level: well under the voice (limited at -1 dBFS)


def pcm(path, ch):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64).reshape(-1, ch)


vo = pcm("assets/vo.wav", 2)
c = pcm(CLICK, 1)[:, 0]
start = max(0, int(np.argmax(np.abs(c) > np.abs(c).max() * 0.05)) - int(0.001 * SR))
c = c[start:start + int(0.07 * SR)].copy()
c[-int(0.03 * SR):] *= np.exp(-np.linspace(0, 6, int(0.03 * SR)))   # no tail into the next click
c /= np.abs(c).max()
lead = int(np.argmax(np.abs(c)))          # the transient lands on the frame

mix = vo.copy()
for k, n in enumerate(FRAMES):
    pitch = 1 + 0.025 * np.sin(k * 1.9)                               # small, fixed variations
    level = PEAK_DB + (-1.5, 0.0, -0.8, -2.0, -0.4, -1.2)[k % 6]
    hit = np.interp(np.arange(0, len(c) - 1, pitch), np.arange(len(c)), c) * 10 ** (level / 20)
    at = int(round(n / 60 * SR)) - lead
    seg = hit[: max(0, len(mix) - at)]
    mix[at:at + len(seg)] += seg[:, None]
peak = np.abs(mix).max()
print("%d clicks, mix peak %.2f dBFS" % (len(FRAMES), 20 * np.log10(peak)))
if peak > 0.98:
    mix *= 0.98 / peak
pcm16 = (np.clip(mix, -1, 1) * 32767).astype(np.int16)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", OUT],
               input=pcm16.tobytes(), check=True)
print("wrote", OUT)
