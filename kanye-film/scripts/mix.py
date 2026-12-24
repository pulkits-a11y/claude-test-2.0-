#!/usr/bin/env python3
"""The sound of the two new parts, back to back (assets/mix.wav, 48 kHz stereo): the new line's voiceover over part 1, the old voiceover's own take over part 2,
both with the tone and level the voice has in v5 of the film (measured there), and light effects where the reels have theirs. No music, nothing below 110 Hz in the effects.

usage: python3 -I scripts/mix.py <new voiceover> <old voiceover> <sfx dir> [out.wav]
<sfx dir>: tick mouse switch pop paper_drop shutter_click swish_bright whoosh_dark whoosh_rev hit_clicky glitch notes (.wav), Epidemic Sound files, not committed."""
import os, subprocess, sys
import numpy as np
NEW, OLD, SFX = sys.argv[1:4]; OUT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, KA, FB, OLD_AT = 48000, 290, 252, 13.60; TA, TB = KA / 24, FB / 30; db = lambda g: 10 ** (g / 20)
PAD = 1.; O2 = PAD + TA + 2 * PAD; N = round((O2 + TB + PAD) * SR); K = lambda k: PAD + k / 24; F = lambda f: O2 + f / 30      # on the bench the parts lie two seconds apart, so nothing of one spills into the other


def load(path, ss=0., t=None, rate=1.):
    r = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-af", f"aresample={SR},asetrate={int(SR * rate)},aresample={SR}", "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True); return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).astype(np.float64)
def lufs(x): r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True); return float([ln for ln in r.stderr.decode().splitlines() if ln.strip().startswith("I:")][-1].split()[1])


# the voice of v5 against its file: gain in dB by frequency, then a slow levelling of about 1.5 to 1
TONE = ((60, 9.5), (100, 10.6), (150, 10.0), (215, 10.7), (300, 10.3), (425, 9.8), (600, 7.9), (850, 7.2), (1200, 7.3), (1700, 8.3), (2400, 9.3), (3400, 10.2), (4700, 12.2), (6700, 13.0), (9300, 12.6), (16000, 12.4))
def voice(x, extra=()):
    f = np.maximum(np.fft.rfftfreq(len(x) + SR, 1 / SR), 20); g = np.interp(np.log(f), np.log([a for a, _ in TONE]), [b for _, b in TONE])
    if extra: g = g + np.interp(np.log(f), np.log([a for a, _ in extra]), [b for _, b in extra])
    y = np.fft.irfft(np.fft.rfft(np.vstack([x, np.zeros((SR, 2))]), axis=0) * db(g)[:, None], axis=0)[:len(x)]; w = int(.2 * SR); L = 20 * np.log10(np.sqrt(np.convolve((x ** 2).mean(1), np.ones(w) / w, "same")) + 1e-4); return y * db(np.clip(-.36 * (np.maximum(L, -34) + 26.4), -3, 2.6))[:, None]


VO = np.zeros((N, 2)); a = voice(load(NEW), ((400, 0), (620, 1.2), (1500, 0), (2400, -1.6), (3200, -1.2), (4600, 0))); b = voice(load(OLD, OLD_AT, FB / 30 + .3)); a *= db(-15.1 - lufs(a)); i1, i2 = round(PAD * SR), round(O2 * SR); a = a[:round(TA * SR)]; a[-960:] *= np.linspace(1, 0, 960)[:, None]; VO[i1:i1 + len(a)] = a; b = b[:round(TB * SR)]; b[:240] *= np.linspace(0, 1, 240)[:, None]; b[-1440:] *= np.linspace(1, 0, 1440)[:, None]; VO[i2:i2 + len(b)] = b      # the last 30 ms hand over to version 5, where the same take goes on
fx = np.zeros((N, 2)); cache = {}; rng = np.random.default_rng(5); jit = lambda a, b: float(rng.uniform(a, b))


def put(name, t, level, at=0., ss=0., dur=None, rate=1., fade=.03, pan=0., rise=.001):
    """the clip's moment `at` (seconds into it, from ss) on film time t, its loudest 5 ms at `level` dBFS"""
    key = (name, ss, dur, rate)
    if key not in cache: cache[key] = load(os.path.join(SFX, name + ".wav"), ss, dur, rate)
    x = cache[key].copy(); X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); s = np.clip((q - 110) / 90, 0, 1); x = np.fft.irfft(X * (s * s * (3 - 2 * s))[:, None], len(x), axis=0); e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(240) / 240, "same")).max(); x *= db(level) / (e + 1e-9)
    n = min(int(fade * SR), len(x)); x[-n:] *= np.linspace(1, 0, n)[:, None]; m = min(int(rise * SR), len(x)); x[:m] *= np.linspace(0, 1, m)[:, None]; x *= np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2); i = round((t - at / rate) * SR)
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]; fx[i:i + len(x)] += x


tick = lambda t, lv=-25, r=1., pan=0.: put("tick", t, lv, at=.004, rate=r * jit(.95, 1.06), pan=pan); click = lambda t, lv=-26, r=1., pan=0.: put("mouse", t, lv, at=.099, rate=r * jit(.94, 1.08), pan=pan)
swish = lambda t, lv=-22, r=1., pan=0., fade=.2: put("swish_bright", t, lv, at=.511, rate=r, pan=pan, fade=fade); air = lambda t, lv=-19, r=1., fade=.4: put("whoosh_dark", t, lv, at=.365, rate=r, fade=fade); zap = lambda t, lv=-23, d=.10: put("glitch", t, lv, ss=.90, dur=d, fade=.02)
def wipe(k, lv=-21): swish(K(k + 1), lv, 1.15); zap(K(k), lv - 2, 2 / 24)

# ---- part 1
air(K(1), -15, .9, .6); put("shutter_click", K(0), -22, at=.235); wipe(1, -20)
for n, k in enumerate((3, 5, 8, 10, 13, 15, 18, 20, 23, 25, 28, 30, 33, 35)): click(K(k), -30, 1.1 + .03 * n, (-1) ** n * .25)
tick(K(10), -24, 1, .4); zap(K(13), -25, .09); tick(K(15), -24, 1.1, .4); put("hit_clicky", K(24), -20, at=.52, dur=1.4, fade=.6); zap(K(24), -23, .12); tick(K(36), -23, .95)
wipe(41); click(K(43), -27); click(K(45), -27); zap(K(47), -25, .08); tick(K(49), -23); zap(K(59), -25, .08); tick(K(61), -23, .92); wipe(72, -22)
put("hit_clicky", K(73), -22, at=.52, dur=1.3, fade=.6); tick(K(83), -24, 1, -.3); zap(K(92), -24, .08); tick(K(95), -23, 1.1, .3); air(K(95), -19, 1., .45); wipe(115, -21)
air(K(118), -17, .75, .7); put("notes", K(116), -27, ss=.55, dur=1.0, rise=.05, fade=.6); click(K(120), -26); tick(K(131), -24); wipe(141, -22); tick(K(143), -25); zap(K(145), -26, .07); tick(K(147), -25, .95); click(K(149), -27)
swish(K(154), -19, .85); air(K(154), -17, 1.05, .5); tick(K(164), -25); put("hit_clicky", K(178), -20, at=.52, dur=1.3, fade=.7); tick(K(181), -25, .95); put("whoosh_rev", K(197), -20, at=.50, fade=.1); wipe(197, -21)
for n in range(24): t = K(202.6) + n / 34; put("switch" if n % 3 == 0 else "mouse", t, -26.5 - .12 * abs(n - 9) + jit(-1.2, 1.2), at=.071 if n % 3 == 0 else .099, rate=1.35 + jit(-.12, .12), fade=.02, pan=jit(-.6, .6))      # the reel's burst of ticks while the wall sparks in
zap(K(203), -25, .08); wipe(206, -20); zap(K(211), -25, .05); zap(K(213), -25, .1); zap(K(216), -26, .05); tick(K(208), -24, 1, -.4)
for n, k in enumerate((226.5, 227.4, 228.2, 229, 229.8, 230.7, 231.6, 232.8)): click(K(k), -27, 1.3, (-1) ** n * .4)
tick(K(226.6), -24, .95, .4); zap(K(236), -25, .1); wipe(239, -19); air(K(242), -17, .8, .6); tick(K(258), -25); tick(K(266), -24, .92); zap(K(246), -27, .07); swish(K(273.4), -19, .8); air(K(273), -17, 1., .4)
for n, k in enumerate((276, 278, 279, 281, 282, 283, 285)): put("switch", K(k), -21 - .3 * n, at=.071, rate=1.12 - .06 * n, pan=(-.5, 0, .5, -.5, -.5, 0, .4)[n]); click(K(k), -26, .9)
# ---- part 2
swish(F(2), -25, 1.1)
for n, (f, p) in enumerate(((1, -.6), (3, .6), (6, -.6), (9, .1), (14, -.4), (20, .4), (27, 0.), (34, .3))): click(F(f), -23, 1.05 + .05 * n, p); click(F(f + 2), -28, 1.3, p)
for f in (49, 54, 64): tick(F(f), -28, 1.2)
for n, (f, p) in enumerate(((40, -.6), (45, .6), (50, -.6), (55, .1), (60, -.4), (65, 0.))): click(F(f), -26, 1.1 + .05 * n, p); click(F(f + 2), -30, 1.3, p)
swish(F(75), -20, .9); air(F(75), -19, 1.1, .5); swish(F(85), -28, 1.4); put("hit_clicky", F(91), -20, at=.52, dur=1.3, fade=.7); tick(F(91), -22, .9)
for n in range(9): put("shutter_click", F(106 + n), -25 + .25 * n, at=.235, rate=1.25 + .06 * n, fade=.05, pan=(-.6, 0, .6, .6, .6, 0, -.6, -.6, 0)[n])
tick(F(115), -24); swish(F(135), -22, 1.); zap(F(137), -21, .1); zap(F(140), -24, .06); put("hit_clicky", F(142), -21, at=.52, dur=1.2, fade=.6)
for f, p in ((143, -.5), (146, -.4), (152, -.2), (155, -.4), (161, .4)): click(F(f), -21, .95, p); tick(F(f), -26, 1.1, p)
swish(F(166), -23, 1.1); air(F(168), -19, .95, .5); air(F(177), -22, 1.15, .4)
for n in range(20): f = 169 + 40 * (n / 20) ** 1.35; click(F(f), -30, 1.4 - .01 * n, .5)
for f in (170, 176, 182, 197, 203): tick(F(f), -25, 1.05)
put("whoosh_rev", F(221), -20, at=.50, fade=.12); put("pop", F(222), -25, at=.01, rate=1.1)
for f in (227, 231, 233): tick(F(f), -28, 1.2, .3)
tick(F(239), -26, .9); put("whoosh_rev", F(251), -21, at=.50, rate=.8, fade=.05)

ms = SR // 1000; lev = np.abs(VO).max(1)[:N // ms * ms].reshape(-1, ms).max(1); env = np.zeros(len(lev)); q = 0.      # the effects step back while the voice speaks
for i, u in enumerate(np.clip(lev / .12, 0, 1)): q += (u - q) * (.25 if u > q else .012); env[i] = q
fx *= db(1.5 - 5 * np.interp(np.arange(N), np.arange(len(env)) * ms, env))[:, None]; mix = VO + fx
c = db(-1.2); pk = np.abs(mix).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = 240; g = np.array([need[max(0, i - w):i + w].min() for i in range(0, N, 24)]); g = np.interp(np.arange(N), np.arange(len(g)) * 24, np.convolve(np.pad(g, 8, mode="edge"), np.ones(17) / 17, "valid")); mix *= np.minimum(g, need)[:, None]
def wav(p, x): os.makedirs(os.path.dirname(p), exist_ok=True); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", p], input=x.astype(np.float32).tobytes(), check=True)
# for the film: each part with one second before and after it (scripts/assemble.py lays them over the joins); for this project: both, back to back
A, B = mix[:round((PAD + TA + PAD) * SR)], mix[round((O2 - PAD) * SR):]; R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders/parts/"); wav(R + "opening.wav", A); wav(R + "album.wav", B)
M = np.zeros((round((TA + TB + 2 * PAD) * SR), 2)); M[:len(A)] += A; j = round(TA * SR); M[j:j + len(B)] += B[:len(M) - j]; wav(OUT, M[i1:i1 + round((TA + TB) * SR)])
print(f"{OUT}: {TA + TB:.3f} s, mix {lufs(mix):.1f} LUFS, voice 1 {lufs(VO[:i2]):.1f}, voice 2 {lufs(VO[i2:]):.1f}, effects {lufs(fx):.1f}, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, limiter at most {20 * np.log10(g.min()):.1f} dB")
