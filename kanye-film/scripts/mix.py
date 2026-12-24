#!/usr/bin/env python3
"""The sound of the two new parts, back to back (assets/mix.wav, 48 kHz stereo): the new line's voiceover over part 1, the old voiceover's own take over part 2,
both with the tone and level the voice has in v5 of the film (measured there), and the references' effects: a camera shutter on every flash, a click on every tile, a tick on
every word, a little air where the camera moves. No music; nothing that rings (scripts/mix.py prints how long any effect holds one narrow line), nothing below 110 Hz in the effects.

usage: python3 -I scripts/mix.py <new voiceover> <old voiceover> <sfx dir> [out.wav]
<sfx dir> (.wav, not committed): cam_clk (an SLR), cam_eos (Canon EOS 5D), cam_f4b (Nikon F4), cam_zena (Zenit 12XP), mouse, switch, tv_knob from Epidemic Sound; es_key1, es_tick1 made
with earshot (MIT). Chosen by listening tests with earshot: a burst of these four cameras reads as "a camera shutter click" at 4.2-4.8 in every scene, the flashes of the user's Palmer Luckey film
at 4.6. What spoiled it and is out: more cameras, short slices of them, runs of mouse clicks ("a wet squelch"), an airy swish ("a balloon squeak").
Every cue also goes to renders/cues.json, in the form Real SFX's critique reads."""
import json, os, subprocess, sys
import numpy as np
NEW, OLD, SFX = sys.argv[1:4]; OUT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, KA, FB, OLD_AT = 48000, 290, 385, 13.60; TA, TB = KA / 24, FB / 30; db = lambda g: 10 ** (g / 20)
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
fx = np.zeros((N, 2)); cache = {}; CUES = []; rng = np.random.default_rng(5); jit = lambda a, b: float(rng.uniform(a, b))


def put(name, t, level, at=0., ss=0., dur=None, rate=1., fade=.03, pan=0., rise=.001):
    """the clip's moment `at` (seconds into it, from ss) on film time t, its loudest 5 ms at `level` dBFS"""
    key = (name, ss, dur, rate)
    if key not in cache: cache[key] = load(os.path.join(SFX, name + ".wav"), ss, dur, rate)
    x = cache[key].copy()
    if at is None: e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(96) / 96, "same")); at = int(np.argmax(e > .45 * e.max())) / SR * rate
    X = np.fft.rfft(x, axis=0); q = np.fft.rfftfreq(len(x), 1 / SR); s = np.clip((q - 110) / 90, 0, 1); x = np.fft.irfft(X * (s * s * (3 - 2 * s))[:, None], len(x), axis=0); e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(240) / 240, "same")).max(); x *= db(level) / (e + 1e-9)
    n = min(int(fade * SR), len(x)); x[-n:] *= np.linspace(1, 0, n)[:, None]; m = min(int(rise * SR), len(x)); x[:m] *= np.linspace(0, 1, m)[:, None]; x *= np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2); i = round((t - at / rate) * SR)
    CUES.append(dict(t=t, file=name, level=level, dur=len(x) / SR, at=at / rate, pan=pan))
    if i < 0: x, i = x[-i:], 0
    x = x[:max(0, N - i)]; fx[i:i + len(x)] += x


# the cameras
CAM = {"clk": (.130, .236, .25), "eos": (.370, .464, .20), "f4b": (.018, .088, .26), "zena": (.180, .195, .22)}      # the recording starts at, its loud tap, seconds played
ALL, turn = ("clk", "eos", "f4b", "zena"), dict(b=0, s=0)
def cam(n, t, lv, pan=0., rate=1.): ss, tap, d = CAM[n]; put("cam_" + n, t, lv, at=tap - ss, ss=ss, dur=d, rate=rate, fade=.05, pan=pan)
def flash(t, lv=-20.5, pan=0.): cam(ALL[turn["b"] % 4], t, lv, pan, jit(.98, 1.03)); turn["b"] += 1      # a cut that burns out: the shutter's loud tap on it, its mirror just before
def shot(t, lv=-22, pan=0.): n = turn["s"]; cam(ALL[n % 4], t, lv - (0, 4, 2, 5, 1, 5, 2, 4)[n % 8], pan, jit(.98, 1.05)); turn["s"] += 1      # one frame of a photographer's burst
click = lambda t, lv=-29, pan=0.: put("mouse", t, lv, at=None, rate=jit(.95, 1.06), pan=pan)
tick = lambda t, lv=-29, pan=0.: put(("es_key1", "es_tick1")[int(jit(0, 2))], t, lv, at=None, rate=jit(.94, 1.06), pan=pan, fade=.01)
wipe = lambda k, lv=-20: flash(K(k), lv)

# ---- part 1
flash(K(0) + .004, -20.5)
for k, p in zip((3, 5, 8, 10, 13, 15, 18, 20, 23, 25, 28, 30, 33, 35), (.2, -.2, .15, -.25) * 4): shot(K(k), -21.5, p)      # the card: a photographer's burst, one shutter for each clip
for k, p in ((12, .4), (25, -.2), (35.5, .3)): tick(K(k), -27, p)
wipe(41); [tick(K(k)) for k in (43, 45, 47)]
for k, lv in ((50, -20), (59, -20), (72, -19.5), (78, -21)): flash(K(k), lv)
# "Kanye West": the grid of the Palmer film; its shutters at the start, in the middle and on the second word, and two more for the tiles between
flash(K(83), -20); shot(K(85), -21, .3); shot(K(87), -21, -.2); shot(K(89), -21, .2); tick(K(84), -27); flash(K(94), -20); wipe(112, -19.5)
tick(K(117), -28); tick(K(120), -27); flash(K(130), -20); wipe(140); [tick(K(k)) for k in (145, 149)]
flash(K(153), -19.5); shot(K(155), -23); shot(K(157), -22); click(K(159), -27)      # the sum running up to $2 billion
for k, lv in ((164, -20), (175, -20.5), (181, -20), (185, -21), (189, -21), (192, -21), (195, -21)): flash(K(k), lv)
wipe(197, -19.5); X = dict(tl=-.5, ml=-.6, bl=-.5, tm=0., c=0., bm=0., tr=.5, mr=.6, br=.5)
for k, p in ((200, 0.), (201.5, .5), (203, -.4), (204.5, 0.)): shot(K(k), -21, p)      # the wall sparks in
wipe(206, -20.5); tick(K(208), -27, -.5)
for k, c in ((210, "bl"), (213, "c"), (216, "tm"), (218, "tm"), (227, "c"), (229.4, "tl"), (231, "br"), (236, "c"), (238, "ml")): shot(K(k), -21.5, X[c])
tick(K(226), -26, .5); wipe(239, -19.5); tick(K(241), -28)
for k in (244, 249, 254, 258, 262, 266, 272): flash(K(k), -20.5)      # the stadiums in the middle square
for n, (k, p) in enumerate(((278, -.5), (281, .5), (283, -.4), (285, .5), (287, 0.))): put("switch", K(k), -24 - .3 * n, at=None, rate=1.1 - .03 * n, pan=p)      # and the tiles go out one by one
# ---- part 2
for f, p in ((1, -.6), (3, .6), (6, -.6), (9, .1), (14, -.4), (20, .6), (27, 0.), (34, .4), (40, -.6), (45, .6), (50, -.6), (55, .1), (60, -.4)): shot(F(f), -21.5, p)      # every tile
for f in (17, 49, 64): tick(F(f), -28)
flash(F(75), -22); tick(F(85), -28, .4); flash(F(91), -20.5, .2)
for f, p in ((106, -.6), (108, .6), (110, .6), (112, -.6), (114, 0.)): shot(F(f), -20.5, p)      # nine cells turn the room into the polo
for f, lv in ((122, -19.5), (132, -20), (142, -19.5), (154, -20), (166, -20)): flash(F(f), lv)
for f, p in ((117, 0.), (124, .4), (146, -.2), (152, .2), (161, .3), (170, .3)): click(F(f), -28.5, p)
flash(F(174), -22); click(F(182), -28)
flash(F(197), -19.5); click(F(203), -27, -.3); flash(F(211), -21)
for f in (226, 231, 233): click(F(f), -28)
shot(F(240), -20)
put("tv_knob", F(251), -23, at=None); tick(F(255), -27, .3); tick(F(258), -27, .3); [flash(F(f), lv) for f, lv in ((263, -21), (271, -21), (280, -21.5))]
put("tv_knob", F(291), -23, at=None); [shot(F(f), -21, -.3) for f in (296, 300, 304, 308, 312, 316, 320, 324, 338)]; [tick(F(f), -28, .4) for f in (293, 302)]
put("tv_knob", F(350), -23, at=None); tick(F(351), -28); tick(F(354), -28); flash(F(360), -20.5); tick(F(365), -28); flash(F(367), -19.5); flash(F(383), -20)

ms = SR // 1000; lev = np.abs(VO).max(1)[:N // ms * ms].reshape(-1, ms).max(1); env = np.zeros(len(lev)); q = 0.      # the effects step back while the voice speaks
for i, u in enumerate(np.clip(lev / .12, 0, 1)): q += (u - q) * (.25 if u > q else .012); env[i] = q
fx *= db(.5 - 3 * np.interp(np.arange(N), np.arange(len(env)) * ms, env))[:, None]; mix = VO + fx
c = db(-1.2); pk = np.abs(mix).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = 240; g = np.array([need[max(0, i - w):i + w].min() for i in range(0, N, 24)]); g = np.interp(np.arange(N), np.arange(len(g)) * 24, np.convolve(np.pad(g, 8, mode="edge"), np.ones(17) / 17, "valid")); mix *= np.minimum(g, need)[:, None]
def wav(p, x): os.makedirs(os.path.dirname(p), exist_ok=True); subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", p], input=x.astype(np.float32).tobytes(), check=True)
# for the film: each part with one second before and after it (scripts/assemble.py lays them over the joins); for this project: both, back to back
A, B = mix[:round((PAD + TA + PAD) * SR)], mix[round((O2 - PAD) * SR):]; R = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "renders/parts/"); wav(R + "opening.wav", A); wav(R + "album.wav", B)
M = np.zeros((round((TA + TB + 2 * PAD) * SR), 2)); M[:len(A)] += A; j = round(TA * SR); M[j:j + len(B)] += B[:len(M) - j]; wav(OUT, M[i1:i1 + round((TA + TB) * SR)])
print(f"{OUT}: {TA + TB:.3f} s, mix {lufs(mix):.1f} LUFS, voice 1 {lufs(VO[:i2]):.1f}, voice 2 {lufs(VO[i2:]):.1f}, effects {lufs(fx):.1f}, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, limiter at most {20 * np.log10(g.min()):.1f} dB")
T0 = lambda t: t - PAD if t < O2 - PAD else TA + t - O2
json.dump(dict(video="", cues=[dict(t=round(T0(c["t"]), 4), label=c["file"], file=os.path.join(SFX, c["file"] + ".wav"), role="click" if c["file"][:3] != "cam" else "hit", source="library", tier="main", seg=round(c["dur"], 3), gain_db=0., pan=c["pan"], peak_after_db=c["level"] + 9) for c in sorted(CUES, key=lambda c: c["t"])]), open(os.path.join(os.path.dirname(R.rstrip("/")), "cues.json"), "w"), indent=0)
fxA, fxB = fx[:round((PAD + TA + PAD) * SR)], fx[round((O2 - PAD) * SR):]; M = np.zeros_like(M); M[:len(fxA)] += fxA; M[j:j + len(fxB)] += fxB[:len(M) - j]; wav(R + "effects.wav", M[i1:i1 + round((TA + TB) * SR)])
n = 1024; x = M[i1:i1 + round((TA + TB) * SR)].mean(1); Q = np.fft.rfftfreq(n, 1 / SR); hot = []      # does anything ring? pictures of 21 ms in which one line of 200 Hz holds most of the effects' sound
for i in range(0, len(x) - n, 512):
    w = x[i:i + n] * np.hanning(n); P = np.abs(np.fft.rfft(w)) ** 2 * (Q > 600); k = int(P.argmax()); e = np.sqrt((w ** 2).mean())
    if e > db(-42) and P[max(0, k - 2):k + 3].sum() > .6 * P.sum(): hot.append((i / SR, round(Q[k])))
run = max([sum(1 for t, f in hot if a <= t < a + .15 and abs(f - g) < 150) for a, g in hot] or [0]); print(f"{len(CUES)} effects; the longest one that holds one narrow line: {run * 512 / SR * 1000:.0f} ms", hot[:6])
