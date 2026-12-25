#!/usr/bin/env python3
"""The sound of the two new parts, back to back (assets/mix.wav, 48 kHz stereo): the new line's voiceover and, from "until 2022", the old one over part 1, the old voiceover over part 2,
all with the tone and level the voice has in v5 of the film (measured there), and the references' effects. Part 1 has what reel De4q8RtoL29 has: three dry ticks on its hard cuts (one of them has only a shutter), one for the
negative, one for the new picture, one (quieter) for the dark one, 4 thousandths of a second each and only above 4 kHz, with a quiet shutter under the first; air that swells where the camera runs, and one that rises and is cut
off dead before "until 2022"; and a camera shutter on every other picture change. Part 2: a camera shutter on every flash, a click on every tile, a tick on every word. No music; nothing that
rings (scripts/mix.py prints how long any effect holds one narrow line), nothing below 110 Hz in the effects.

usage: python3 -I scripts/mix.py <new voiceover> <old voiceover> <sfx dir> [out.wav]
<sfx dir> (.wav, not committed): cam_clk (an SLR), cam_eos (Canon EOS 5D), cam_f4b (Nikon F4), cam_zena (Zenit 12XP), mouse, switch, tv_knob from Epidemic Sound; es_key1, es_tick1 made
with earshot (MIT). Chosen by listening tests with earshot: a burst of these four cameras reads as "a camera shutter click" at 4.2-4.8 in every scene, the flashes of the user's Palmer Luckey film
at 4.6. What spoiled it and is out: more cameras, short slices of them, runs of mouse clicks ("a wet squelch"), an airy swish ("a balloon squeak").
Every cue also goes to renders/cues.json, in the form Real SFX's critique reads."""
import json, os, subprocess, sys
import numpy as np
NEW, OLD, SFX = sys.argv[1:4]; OUT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, KA, FB, OLD_AT = 48000, 891, 385, 13.60; TA, TB = KA / 60, FB / 30; db = lambda g: 10 ** (g / 20)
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


VO = np.zeros((N, 2)); a = voice(load(NEW), ((400, 0), (620, 1.2), (1500, 0), (2400, -1.6), (3200, -1.2), (4600, 0))); b = voice(load(OLD, OLD_AT, FB / 30 + .3)); a *= db(-15.1 - lufs(a)); i1, i2 = round(PAD * SR), round(O2 * SR); a = a[:round(12.083 * SR)]; a[-960:] *= np.linspace(1, 0, 960)[:, None]; VO[i1:i1 + len(a)] = a
l = voice(load(OLD, 8.40, 3.2))[:round(2.846 * SR)]; l[:480] *= np.linspace(0, 1, 480)[:, None]; l[-864:] *= np.linspace(1, 0, 864)[:, None]; q = i1 + round((12.083 - .098) * SR); VO[q:q + len(l)] += l      # "until 2022, when he lost all of it", up to the breath before "to the only man"
b = b[:round(TB * SR)]; b[:240] *= np.linspace(0, 1, 240)[:, None]; b[-1440:] *= np.linspace(1, 0, 1440)[:, None]; VO[i2:i2 + len(b)] = b      # the last 30 ms hand over to version 5, where the same take goes on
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

# ---- part 1: g counts the reel's pictures, 24 a second
G = lambda g: PAD + g / 24


def lay(x, t, level, name, pan=0.):
    """a sound made here, its loudest 5 ms at `level` dBFS, from film time t on"""
    e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(240) / 240, "same")).max(); x = x * db(level) / e * np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2); i = round(t * SR); CUES.append(dict(t=t, file=name, level=level, dur=len(x) / SR, at=0., pan=pan)); fx[i:i + len(x)] += x


def band(n, lo, hi, seed):      # noise between lo and hi, its two sides a little different
    R = np.random.default_rng(seed); w = R.standard_normal((n, 1)) * .8 + R.standard_normal((n, 2)) * .6; f = np.maximum(np.fft.rfftfreq(n, 1 / SR), 1.); S = lambda a, b: np.clip((np.log(f) - np.log(a)) / (np.log(b) - np.log(a)), 0, 1); return np.fft.irfft(np.fft.rfft(w, axis=0) * (S(lo * .7, lo * 1.3) * (1 - S(hi * .75, hi * 1.35)) * f ** -.5)[:, None], n, axis=0)


def ticks(g, n=3, lv=-17.5):      # a hard cut of the reel: a tick on each of its pictures, and quietly under the first one a real shutter
    flash(G(g), lv - 6)
    for i in range(n): m = round(.012 * SR); t = np.arange(m) / SR; x = band(m, 4300, 16500, 31 * int(g) + i) * (np.minimum(t / .0004, 1) * np.exp(-t / .00115) + .10 * np.exp(-t / .0032))[:, None]; lay(x, G(g + i), lv - (0, .5, 4.5)[i], "tick", (.0, .06, -.06)[i])


def air(g0, top, g1, lv, lo=260, hi=7000, power=2.2):      # air: it swells from g0 to its height at `top` and is gone at g1, the bright part last to come and first to go
    a, b, c = G(g0), G(top), G(g1); n = round((c - a) * SR); t = np.arange(n) / SR; u, v = np.clip(t / (b - a), 0, 1), np.clip((t - (b - a)) / max(c - b, 1e-3), 0, 1); e = lambda k, m: u ** k * (1 - v ** .8) ** m; x = band(n, lo, 1100, int(g0) + 5) * e(power * .8, 1.6)[:, None] + band(n, 1000, 3200, int(g0) + 6) * e(power, 2.)[:, None] * .9 + band(n, 3000, hi, int(g0) + 7) * e(power * 1.5, 2.6)[:, None] * .8; lay(x, a, lv, "air")


air(-4, 2, 9, -33)      # the film starts inside a move
for g in (42, 83, 116, 140, 293): ticks(g)
ticks(98); ticks(342)      # his name burns out; so does the room
flash(G(25), -24); air(21, 26.5, 31, -34); flash(G(58), -22.5); air(41, 45, 55, -32); air(66, 72.5, 77, -31); flash(G(71), -25); air(112, 118, 127, -34)
for g, p in ((147, -.15), (153, .15), (159, -.1), (165, .1)): shot(G(g), -22.5, p)      # the card: a shutter for every picture
air(134, 141, 147, -31); air(164, 171.5, 178, -29.5, hi=9000); tick(G(167.6), -27)      # it flies in, and the four names slide out from behind it
flash(G(207), -21.5); flash(G(226), -21.5)      # music, fashion
ticks(240); air(237, 242, 252, -32); flash(G(256), -21); flash(G(264), -21); air(253, 257, 262, -34); air(262, 265, 275, -33)
air(271, 292.6, 293, -30.5, 200, 3400, 2.6)      # it gathers, and is cut off
flash(G(308), -20.5); flash(G(310), -22); flash(G(329), -22.5); ticks(355, 1, -20)
# ---- part 2 (its own dice, so that nothing above changes it)
rng = np.random.default_rng(11); turn.update(b=0, s=0)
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
