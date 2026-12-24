#!/usr/bin/env python3
"""The sound (assets/mix.wav, 48 kHz stereo, 405 frames at 24 fps = 16.875 s): the voiceover's line, 40.90-57.775 s of the file, at -16 LUFS,
and a light effect on every move, as in kanye-yeezy. The effects carry nothing below 110 Hz: no bassy hits. No music, so it drops into the edit.

usage: python3 -I scripts/mix.py <voiceover> <sfx dir> [out.wav]
<sfx dir>: hit_dark hit_clicky whoosh_dark swish_bright glitch tick mouse pencil notes marker_short paper_drop button laptop send pop sign
dominoes chain (.wav), Epidemic Sound files, not committed. The falling zip on the last glitch frame is made here."""
import os, subprocess, sys
import numpy as np

VO, SFX = sys.argv[1:3]
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, FRAMES, VO_AT = 48000, 405, 40.90
N = round(FRAMES / 24 * SR); db = lambda g: 10 ** (g / 20); step = lambda k: int(2 * k / 3 + 1e-6)
CUT = dict(team=0, mail=27, days=78, crowd=137, signed=224, percent=251, outreach=284, game=330, yes=365)


def T(cut, i=0):
    """film time of the first frame that shows a scene's step i"""
    k = CUT[cut]
    while step(k) - step(CUT[cut]) < i: k += 1
    return k / 24


def load(path, ss=0., t=None, rate=1.):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-af", f"aresample={SR},asetrate={int(SR * rate)},aresample={SR}", "-ac", "2", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float([ln for ln in r.stderr.decode().splitlines() if ln.strip().startswith("I:")][-1].split()[1])


voice = np.zeros((N, 2)); v = load(VO, VO_AT, FRAMES / 24)[:N]; v[:240] *= np.linspace(0, 1, 240)[:, None]; v[-960:] *= np.linspace(1, 0, 960)[:, None]
v *= db(-16 - lufs(v)); voice[:len(v)] = v
fx = np.zeros((N, 2)); cache = {}


def put(name, t, level, at=0., ss=0., dur=None, rate=1., fade=.03, pan=0., rise=.001):
    """the clip's moment `at` (seconds into it, from ss) on film time t, its loudest 5 ms at `level` dBFS"""
    key = (name, ss, dur, rate)
    if key not in cache: cache[key] = ZIP if name == "zip" else load(os.path.join(SFX, name + ".wav"), ss, dur, rate)
    x = cache[key].copy(); e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(240) / 240, "same")).max(); x *= db(level) / (e + 1e-9)
    n = min(int(fade * SR), len(x)); x[-n:] *= np.linspace(1, 0, n)[:, None]; m = min(int(rise * SR), len(x)); x[:m] *= np.linspace(0, 1, m)[:, None]
    x *= np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2); i = round((t - at / rate) * SR)
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]; fx[i:i + len(x)] += x


t = np.arange(int(.12 * SR)) / SR; f = 250 + 9800 * np.exp(-t / .016); z = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .05); ZIP = np.stack([z, z], 1)
rng = np.random.default_rng(11); jit = lambda a, b: float(rng.uniform(a, b))
tick = lambda cut, i, lv=-24, r=1., pan=0.: put("tick", T(cut, i), lv, at=.004, rate=r * jit(.95, 1.06), pan=pan)


def glitch(end):      # the three odd frames before a cut
    put("glitch", (end - 3) / 24, -20, ss=.90, dur=.125, fade=.01); put("zip", (end - 1) / 24 - .01, -20, fade=.04)


# 1  the wall of twenty-five, all typing
put("hit_clicky", T("team"), -21, dur=.9, fade=.5); put("whoosh_dark", T("team"), -19, ss=.30, dur=.8, fade=.5); put("laptop", 0, -25, dur=3.3, fade=1.2, rise=.15); put("laptop", 0, -28, ss=2.4, dur=2.2, rate=1.13, fade=.8, pan=.6, rise=.1)
for i, p in ((1, -.4), (2, -.3), (9, -.2), (10, .1), (11, .3), (12, 0.), (13, .2), (14, .35)): tick("team", i, -23, pan=p)
glitch(27)
# 2  a hundred envelopes leave
put("swish_bright", T("mail") + .02, -22, at=.511); put("whoosh_dark", T("mail"), -24, ss=.33, dur=.6, fade=.4); tick("mail", 2, -26, .9)
for i in range(8): put("mouse", T("mail", 6 + i), -31, at=.099, rate=1.2 + .04 * i, pan=-.1 + .05 * i)
for n, i in enumerate((6, 8, 9.5, 11, 12.5, 14, 16, 18.5)): put("send", T("mail", int(i)) + (i % 1) / 16, -21 - .7 * n, at=.24, rate=[1, 1.12, .94, 1.2, 1.05, 1.28, .98, 1.15][n], pan=[-.3, .1, .4, -.1, .5, .2, .6, .3][n])
put("pencil", T("mail", 8), -27, ss=2.12, dur=.95, rate=1.5, fade=.3, pan=.3)
for i in (15, 19): put("swish_bright", T("mail", i + 2), -29, at=.511, rate=1.25, fade=.1)
tick("mail", 26, -23)
# 3  the calendar: three days crossed out, then two years run past
for n, i in enumerate((1, 6, 11)): put("marker_short", T("days", i), -20, at=.03, rate=[1.05, .98, 1.1][n], pan=-.3 + .15 * n)
put("whoosh_dark", T("days", 22), -17, at=.365, rate=.9, fade=.3); put("swish_bright", T("days", 22), -25, at=.511, rate=.85); put("notes", T("days", 17), -22, ss=.62, dur=1.1, rise=.35, fade=.4)
for i in range(18, 30): put("mouse", T("days", i), -31 + (3 if i in (21, 22, 23) else 0), at=.099, rate=1.5 - .3 * abs(i - 23) / 6)
for i in (18, 21, 25): tick("days", i, -25)
put("marker_short", T("days", 30), -18, at=.03, rate=.94, pan=.15)
# 4  one creator, then all of them; a message on every phone
put("hit_clicky", T("crowd"), -23, dur=.6, fade=.4); put("whoosh_dark", T("crowd", 9), -17, at=.365, rate=.8, fade=.4); put("chain", T("crowd", 3), -26, ss=0, dur=1.1, rate=1.35, rise=.2, fade=.4)
for i in range(2, 17): put("tick", T("crowd", i), -27 + .25 * i, at=.004, rate=.9 + .045 * i, pan=(-1) ** i * .25)
put("button", T("crowd", 16), -23, at=.30, rate=1.1); tick("crowd", 22, -24); tick("crowd", 29, -24)
for n in range(13): put("pop", T("crowd", 28) + .045 * n + .012 * n * n / 4 * .5, -19 - (0 if n == 0 else 3 + .75 * n), rate=[1, 1.12, .95, 1.2, 1.06, .9, 1.25, 1.02, 1.15, .97, 1.3, 1.1, 1.05][n], pan=[0, -.4, .4, -.6, .2, .7, -.2, .5, -.7, .3, -.4, .6, 0][n])
# ... and 99 in 100 fall over
tick("crowd", 42, -25); tick("crowd", 44, -25); put("dominoes", T("crowd", 45), -18, ss=1.55, dur=1.2, rise=.01, fade=.35); put("dominoes", T("crowd", 46), -21, ss=4.3, dur=1.0, rate=1.12, rise=.05, fade=.4, pan=.35)
for i in range(45, 52): put("tick", T("crowd", i), -24, at=.004, rate=1.45 - .1 * (i - 45))
put("button", T("crowd", 52), -23, at=.30, rate=.9)
# 5  the signature
put("swish_bright", T("signed") + .02, -22, at=.511); put("whoosh_dark", T("signed"), -24, ss=.33, dur=.6, fade=.4); tick("signed", 2, -26, .9)
for i in range(8): put("mouse", T("signed", 5 + i), -31, at=.099, rate=1.2 + .04 * i, pan=.1 + .05 * i)
put("sign", T("signed", 8), -17, dur=.62, fade=.12, pan=.25)
# 6  one in a hundred
put("hit_clicky", T("percent"), -20, dur=1.1, fade=.7); put("whoosh_dark", T("percent"), -22, ss=.33, dur=.6, fade=.4); tick("percent", 1, -23); put("hit_clicky", T("percent", 7), -20, dur=1., rate=1.08, fade=.7); put("pop", T("percent", 7) + .02, -21, rate=.8); put("button", T("percent", 9), -26, at=.30, rate=1.2)
glitch(284)
# 7  struck out, and down to the heap
put("notes", T("outreach"), -26, ss=.1, dur=1.6, rise=.2, fade=.7, pan=-.2)
for i in (2, 3, 4): tick("outreach", i, -23, 1, -.3 + .2 * (i - 2))
put("marker_short", T("outreach", 10) + .02, -15, at=.03, rate=.82); tick("outreach", 11, -25)
put("whoosh_dark", T("outreach", 16), -18, at=.365, rate=.95, fade=.35); put("swish_bright", T("outreach", 16), -26, at=.511)
for i, g, p in ((18, -21, -.3), (20, -20, .3), (22, -23, 0.), (25, -25, .5)): put("paper_drop", T("outreach", i), g, rate=jit(.85, 1.05), pan=p)
for i in (15, 16, 20): tick("outreach", i, -25)
# 8  a line from each of them to him
put("swish_bright", T("game") + .02, -25, at=.511, rate=.9)
for i, p in ((1, -.5), (3, -.5), (8, -.5), (12, -.5), (14, .5), (16, .5), (18, .5)): tick("game", i, -24, 1, p)
put("pencil", T("game", 9), -20, ss=2.12, dur=.95, rate=1.7, fade=.2); put("button", T("game", 17), -25, at=.30, rate=1.15)
# 9  yes
put("hit_clicky", T("yes"), -20, dur=1.2, fade=.8); put("whoosh_dark", T("yes"), -22, ss=.33, dur=.6, fade=.4)
for i in (1, 2, 6): tick("yes", i, -25, 1, -.4)
put("hit_clicky", T("yes", 6), -22, dur=.8, rate=.95, fade=.5, pan=-.2); put("hit_clicky", T("yes", 11), -18, dur=1.3, rate=1.06, fade=.9); put("pop", T("yes", 11), -18, rate=1.0)
for n, i in enumerate((13, 14.5, 16, 18, 20, 22.5)): put("pop", T("yes", int(i)) + (i % 1) / 16, -24 - .8 * n, rate=[1.2, .9, 1.1, 1.3, .95, 1.15][n], pan=[.4, -.5, .6, -.2, .3, -.6][n])

# nothing below 110 Hz in the effects, a soft slope up to 190
X = np.fft.rfft(fx, axis=0); q = np.fft.rfftfreq(N, 1 / SR); s = np.clip((q - 110) / 80, 0, 1); X *= (s * s * (3 - 2 * s))[:, None]; fx = np.fft.irfft(X, N, axis=0)
fx[-int(.12 * SR):] *= np.linspace(1, 0, int(.12 * SR))[:, None]
# the voice comes first: the effects drop by up to 5 dB while it speaks
ms = SR // 1000; lev = np.abs(voice).max(1)[:N // ms * ms].reshape(-1, ms).max(1); env = np.zeros(len(lev)); q = 0.
for i, u in enumerate(np.clip(lev / .12, 0, 1)): q += (u - q) * (.25 if u > q else .012); env[i] = q
fx *= db(3.5 - 5 * np.interp(np.arange(N), np.arange(len(env)) * ms, env))[:, None]
mix = voice + fx
# a soft look-ahead limiter at -1.5 dBFS
c = db(-1.5); pk = np.abs(mix).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = 240; g = np.array([need[max(0, i - w):i + w].min() for i in range(0, N, 24)]); g = np.interp(np.arange(N), np.arange(len(g)) * 24, np.convolve(np.pad(g, 10, "edge"), np.ones(21) / 21, "valid")); mix *= g[:, None]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", OUT], input=mix.astype(np.float32).tobytes(), check=True)
print(f"{OUT}: {N / SR:.3f} s, mix {lufs(mix):.1f} LUFS, voice {lufs(voice):.1f}, effects {lufs(fx):.1f}, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, limiter at most {20 * np.log10(g.min()):.1f} dB")
