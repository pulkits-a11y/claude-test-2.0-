"""BuffettOracle sound: the voiceover (0-8.53 s of audio.mp3) with a sound on every visible action, timed to the frame.
Built from the reference reel's sound (its 4.7-9.0 s): a boom on the card zoom, a high tick on every word, a glitch
burst with a low hit as the tiles build, clicks on the tile and flash cards, a thin rising sine under the collage,
a hit as it curves away; then the set's paint spills and TV static.
Epidemic Sound effects (sfx dir) for booms, whooshes, glitches and splats; ticks, clicks, the sine, the CRT sounds and
the static are synthesised here so they land exactly.
usage: python3 -I mix_audio.py <vo.mp3> <sfx_dir> <out.wav>
"""
import sys, subprocess
import numpy as np

vo_path, sfx_dir, out_path = sys.argv[1:4]
SR = 48000
FPS = 30
DUR = 256 / FPS
N = int(round(DUR * SR))
rng = np.random.default_rng(7)


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


SFX = {k: load(f"{sfx_dir}/{k}.wav") for k in ("boom_deep", "boom_low", "glitch_burst", "glitch_data", "splat_wall", "splat_wet", "whoosh_dark", "swish_bright")}
PEAK = {"boom_deep": 0.092, "boom_low": 0.243, "glitch_burst": 0.019, "glitch_data": 0.0, "splat_wall": 0.043, "splat_wet": 0.067, "whoosh_dark": 0.365, "swish_bright": 0.511}
for k in SFX:
    SFX[k] /= max(1e-6, np.abs(SFX[k]).max())  # each effect peak-normalised; gains below are relative to that

mix = np.zeros((N, 2), np.float32)


def db(g):
    return 10 ** (g / 20)


def put(x, t, gain_db, pan=0.0):
    """add stereo or mono x starting at t seconds"""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    x = x * db(gain_db) * np.array([min(1, 1 - pan), min(1, 1 + pan)], np.float32)
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    j = min(N, i + len(x))
    if j > i:
        mix[i:j] += x[: j - i]


def hit(name, frame, gain_db, pan=0.0, length=None):
    """an effect with its peak on a frame"""
    x = SFX[name] if length is None else SFX[name][: int(length * SR)] * np.linspace(1, 0, int(length * SR))[:, None] ** 0.5
    put(x, frame / FPS - PEAK[name], gain_db, pan)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-5)) * np.exp(-t / decay)


def tick(freq=5600, dur=0.05):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = np.sin(2 * np.pi * freq * t) * env(n, 0.0008, 0.012) + 0.35 * rng.standard_normal(n) * env(n, 0.0002, 0.002)
    return s.astype(np.float32)


def click(dur=0.03, bright=1.0):
    n = int(dur * SR)
    x = rng.standard_normal(n)
    x = np.diff(np.concatenate([[0], x])) if bright > 0.5 else x  # differentiated noise: a crisp, high click
    return (x * env(n, 0.0002, 0.004)).astype(np.float32)


def thump(freq=55, dur=0.25):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 1.5 * np.exp(-t / 0.02))  # quick pitch drop
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.07)).astype(np.float32)


def sweep(f0, f1, dur, decay):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.001, decay)).astype(np.float32)


def noise_band(dur, lo, hi):
    n = int(dur * SR)
    spec = np.fft.rfft(rng.standard_normal(n))
    fr = np.fft.rfftfreq(n, 1 / SR)
    spec[(fr < lo) | (fr > hi)] = 0
    x = np.fft.irfft(spec, n)
    return (x / np.abs(x).max()).astype(np.float32)


# ---- voiceover ----
vo = load(vo_path)[:N]
vo /= np.abs(vo).max()
put(vo, 0.0, -2.0)

# ---- A: the card on the canvas, the zoom, the flickering name ----
put(click(0.03), 3 / FPS, -24)  # "Warren" label pops
hit("whoosh_dark", 16, -11)  # the zoom past full screen
hit("boom_deep", 15, -9, length=1.8)  # the reference's boom on the zoom
for k, f in enumerate((14, 15.5, 17, 18.5, 20, 22, 24.5)):  # letters flickering in
    put(tick(8800 + 700 * (k % 3), 0.03), f / FPS, -27, pan=0.3 * ((k % 2) * 2 - 1))

# ---- B: three interviews under the write-on ----
put(thump(50, 0.3), 33 / FPS, -9)  # hard cut
hit("swish_bright", 33, -17)
for f in (60, 84):  # the next cuts' punch-ins
    hit("swish_bright", f, -21)
    put(thump(60, 0.2), f / FPS, -17)
for f in (38, 45, 64, 84, 88, 95):  # a high tick on every word
    put(tick(5600), f / FPS, -19)

# ---- C: the tile build, the collage, the curve-away ----
put(thump(45, 0.35), 111 / FPS, -10)  # hard cut to black
for f in (111, 112, 113):  # one cell, a T, a block
    put(click(0.03), f / FPS, -16)
hit("glitch_burst", 114, -13, length=0.2)  # dark-glass frame
hit("glitch_data", 115, -14, length=0.32)  # a short glitch-static burst as the tiles land (the reference's 203-210)
hit("boom_low", 116, -10, length=1.4)  # with a low hit under it
for f in (120, 121, 125, 127, 130, 131, 135, 138, 139, 140, 144, 145):  # tile cards and footage landing
    put(click(0.025), f / FPS, -20, pan=0.25 * np.sin(f))
for f in (120, 126):  # whole-frame inverts
    hit("glitch_burst", f, -12, length=0.18)
for f in (129, 133, 137, 140):  # inverted strip and cards
    hit("glitch_burst", f, -17, length=0.08)
for f in (113, 118, 139, 146):  # "The Oracle of Omaha"
    put(tick(5600), f / FPS, -19)
# the thin rising sine under the collage (the reference's 7 -> 9 kHz from 7.1 to 8.0 s)
n = int((153 - 126) / FPS * SR)
tt = np.arange(n) / SR
fsw = 7000 * (9000 / 7000) ** (tt / tt[-1])
sine = np.sin(2 * np.pi * np.cumsum(fsw) / SR) * np.minimum(1, tt / 0.15) * np.minimum(1, (tt[-1] - tt) / 0.1)
put(sine.astype(np.float32), 126 / FPS, -33)
put(thump(90, 0.12), 146 / FPS, -17)  # the bezel switches on
put(click(0.02), 146 / FPS, -22)
put(sweep(1400, 70, 0.16, 0.08), 159.5 / FPS, -15)  # CRT pull-back
hit("whoosh_dark", 160.5, -12)
hit("boom_low", 162, -8, length=1.6)  # the reference's hit as the collage goes

# ---- D: the set looms up, the label, the flash, the colour, the paint ----
hit("whoosh_dark", 167, -15)  # the fast pull-back out of the dark
hit("swish_bright", 173, -19)  # label box
for f in (177, 195):
    put(tick(5200), f / FPS, -18)
put(tick(4800, 0.06), 231 / FPS, -15)  # "Billion" punch
hit("boom_deep", 231, -15)
hit("glitch_burst", 180, -20, length=0.12)  # he flashes white
put(noise_band(0.18, 6000, 14000) * env(int(0.18 * SR), 0.003, 0.05), 180 / FPS, -22)
hit("splat_wall", 180, -9, pan=0.2)  # blue spill behind the label
hit("splat_wet", 184, -9, pan=-0.25)  # orange on the desk
hit("splat_wall", 184.5, -17, pan=-0.2)
hit("splat_wet", 199, -12, pan=0.1)  # red streak
# TV static out
n = N - int(251 / FPS * SR)
put(noise_band(n / SR, 900, 11000) * np.minimum(1, np.arange(n) / (0.01 * SR)), 251 / FPS, -13)
hit("glitch_burst", 251, -11, length=0.15)

# ---- master: -14 LUFS integrated (measured with ffmpeg's ebur128), soft-limited to -1 dBFS peaks ----
def lufs(x):
    pcm = (np.clip(x, -1, 1) * 32767).astype("<i2").tobytes()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=pcm, capture_output=True).stderr.decode()
    return float(r.rsplit("I:", 1)[1].split("LUFS")[0])


mix *= 0.5 / max(1e-6, np.abs(mix).max())
for _ in range(3):
    mix *= db(-14 - lufs(np.tanh(mix * 1.6) / 1.6))
mix = np.tanh(mix * 1.6) / 1.6
mix *= min(1.0, db(-1) / max(1e-6, np.abs(mix).max()))
pcm = (np.clip(mix, -1, 1) * 32767).astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", out_path], input=pcm.tobytes(), check=True)
print("mix", out_path, f"{N / SR:.3f}s")
