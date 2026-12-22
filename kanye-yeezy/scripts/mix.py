#!/usr/bin/env python3
"""The sound (assets/mix.wav, 48 kHz stereo, 190 frames at 24 fps = 7.917 s): the voiceover's line, 34.80-42.65 s of the file, at
-16 LUFS, and an effect on every move, laid out like the reel's own (REFERENCE.md). No music, so it drops into the edit.

usage: python3 -I scripts/mix.py <voiceover> <sfx dir> [out.wav]
<sfx dir>: hit_dark hit_clicky boom_deep sub_drop whoosh_dark swish_bright glitch shutter_click tick mouse pencil notes register (.wav),
Epidemic Sound files, not committed. The falling zip on the last glitch frame is made here."""
import glob, os, subprocess, sys
import numpy as np

VO, SFX = sys.argv[1:3]
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, FRAMES, VO_AT = 48000, 190, 34.80
N = round(FRAMES / 24 * SR); T = lambda k: k / 24; db = lambda g: 10 ** (g / 20)
step = lambda k: int(2 * k / 3 + 1e-6)


def k_of(cut, i):
    """first frame of a scene's step i"""
    k = cut
    while step(k) - step(cut) < i: k += 1
    return k


def load(path, ss=0., t=None, rate=1.):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-af", f"aresample={SR},asetrate={int(SR * rate)},aresample={SR}", "-ac", "2", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float([ln for ln in r.stderr.decode().splitlines() if ln.strip().startswith("I:")][-1].split()[1])


voice = np.zeros((N, 2)); v = load(VO, VO_AT, 7.85); v[:240] *= np.linspace(0, 1, 240)[:, None]; v[-960:] *= np.linspace(1, 0, 960)[:, None]
v *= db(-16 - lufs(v)); voice[:len(v)] = v[:N]

fx = np.zeros((N, 2)); cache = {}


def put(name, t, level, at=0., ss=0., dur=None, rate=1., fade=.03, pan=0.):
    """the clip's moment `at` (seconds into it, from ss) on film time t, its loudest 5 ms at `level` dBFS"""
    key = (name, ss, dur, rate)
    if key not in cache: cache[key] = ZIP if name == "zip" else load(os.path.join(SFX, name + ".wav"), ss, dur, rate)
    x = cache[key].copy(); e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(240) / 240, "same")).max(); x *= db(level) / (e + 1e-9)
    n = min(int(fade * SR), len(x)); x[-n:] *= np.linspace(1, 0, n)[:, None]; m = min(48, len(x)); x[:m] *= np.linspace(0, 1, m)[:, None]
    x *= np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2); i = round((t - at / rate) * SR)
    if i < 0: x, i = x[-i:], 0
    fx[i:i + len(x)] += x[:max(0, N - i)]


t = np.arange(int(.12 * SR)) / SR; f = 250 + 9800 * np.exp(-t / .016); z = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .05); ZIP = np.stack([z, z], 1)

rng = np.random.default_rng(3)
for cut, side in ((0, -1), (27, 1)):                                                  # the two walls: a hit and the air of the pull-back, a tick per letter step, the glitch
    put("hit_dark", T(cut), -15, at=.071, dur=1.1, fade=.5); put("whoosh_dark", T(cut), -20, ss=.30, dur=.8, fade=.5)
    for i in range(1, 9): put("tick", T(k_of(cut, i)), -23 + (i == 8) * 3, at=.004, rate=float(rng.uniform(.92, 1.12)), pan=side * (-.45 + .12 * i))
    e = 24 if cut == 0 else 53; put("glitch", T(e), -18, ss=.90, dur=.125, fade=.01); put("zip", T(e + 2) - .01, -17, fade=.04)
put("whoosh_dark", T(56), -23, ss=.30, dur=.5, fade=.3); put("whoosh_dark", T(k_of(56, 9)), -15, at=.365, rate=.92, fade=.3); put("swish_bright", T(k_of(56, 9)), -24, at=.511)   # the pan, loudest where it is fastest
put("mouse", T(82) - .012, -15, at=.099); put("boom_deep", T(83), -24, dur=.9, fade=.6)                 # the click before the cut to the clip
put("tick", T(k_of(83, 4)), -20, at=.004, pan=-.5); put("tick", T(k_of(83, 9)), -20, at=.004, pan=.5)   # "for", "days"
put("pencil", T(k_of(83, 5)), -19, ss=2.12, dur=.95, rate=1.7, fade=.2); put("sub_drop", T(k_of(83, 7)), -20, at=.40, dur=1.1, fade=.5)   # the ten lines run to the clip
for cut, frm, n, w in ((110, 8, 8, (2, 4)), (137, 6, 8, (2,))):                        # one shoe slides in, its words come up, the label opens
    put("swish_bright", T(cut) + .02, -19, at=.511); put("whoosh_dark", T(cut), -22, ss=.33, dur=.6, fade=.4)
    for j in w: put("tick", T(k_of(cut, j + 2)), -26, at=.004, rate=.9)
    put("swish_bright", T(k_of(cut, frm + 4)), -26, at=.511, rate=.8, fade=.1)
    for i in range(n): put("mouse", T(k_of(cut, frm + i)), -31, at=.099, rate=1.25 + .03 * i, pan=-.2 + .08 * i)
for i in (5, 8, 11, 14): put("shutter_click", T(k_of(137, i)), -25, at=.238, pan=-.35)    # the adidas shoes change
put("register", T(163), -17, at=.371, fade=.4); put("notes", T(162) - .06, -26, ss=.12, dur=1.35, fade=.5, pan=-.2); put("notes", T(171), -25, ss=.55, dur=1.0, fade=.6, rate=.9, pan=.3)
put("hit_clicky", T(162), -18, at=.063, dur=1.3, fade=.8); put("sub_drop", T(162), -19, at=.40, dur=1.4, fade=.7); put("hit_dark", T(k_of(162, 3)), -19, at=.071, dur=1., fade=.6)   # "was", "yeezy"

fx[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
# the voice comes first: the effects drop by up to 5 dB while it speaks
ms = SR // 1000; lev = np.abs(voice).max(1)[:N // ms * ms].reshape(-1, ms).max(1); env = np.zeros(len(lev)); q = 0.
for i, u in enumerate(np.clip(lev / .12, 0, 1)): q += (u - q) * (.25 if u > q else .012); env[i] = q
fx *= db(2 - 5 * np.interp(np.arange(N), np.arange(len(env)) * ms, env))[:, None]
mix = voice + fx
# a soft look-ahead limiter at -1.5 dBFS
c = db(-1.5); pk = np.abs(mix).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = 240; g = np.array([need[max(0, i - w):i + w].min() for i in range(0, N, 24)]); g = np.interp(np.arange(N), np.arange(len(g)) * 24, np.convolve(np.pad(g, 10, "edge"), np.ones(21) / 21, "valid")); mix *= g[:, None]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", OUT], input=mix.astype(np.float32).tobytes(), check=True)
print(f"{OUT}: {N / SR:.3f} s, mix {lufs(mix):.1f} LUFS, voice {lufs(voice):.1f}, effects {lufs(fx):.1f}, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, limiter at most {20 * np.log10(g.min()):.1f} dB")
