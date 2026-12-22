#!/usr/bin/env python3
"""The sound (assets/mix.wav, 48 kHz stereo, 400 pictures at 24 a second = 16.667 s): the voiceover from 63.75 s at -16 LUFS, and an
effect on every cut and move. No music, so it drops into the edit. The crowd tells the story too: it roars, dies when the world
"stopped", comes back when he "fills" the stadium, and is switched off before the last line.

usage: python3 -I scripts/mix.py <voiceover> <sfx dir> [out.wav]
<sfx dir> (.wav, Epidemic Sound files, not committed): crowd glass switch buzz newspaper firework hit_dark hit_clicky boom_deep sub_drop
whoosh_dark whoosh_rev swish_bright shutter_click tick mouse notes riser paper_drop marker_short"""
import os, subprocess, sys
import numpy as np

VO, SFX = sys.argv[1:3]
OUT = sys.argv[3] if len(sys.argv) > 3 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, FRAMES, VO_AT = 48000, 400, 63.75
N = round(FRAMES / 24 * SR); T = lambda k: k / 24; db = lambda g: 10 ** (g / 20)


def load(path, ss=0., t=None, rate=1.):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-af", f"aresample={SR},asetrate={int(SR * rate)},aresample={SR}", "-ac", "2", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float([ln for ln in r.stderr.decode().splitlines() if ln.strip().startswith("I:")][-1].split()[1])


voice = np.zeros((N, 2)); v = load(VO, VO_AT, FRAMES / 24 - .04); v[:480] *= np.linspace(0, 1, 480)[:, None]; v[-4800:] *= np.linspace(1, 0, 4800)[:, None]
v *= db(-16 - lufs(v)); voice[:len(v)] = v[:N]
fx = np.zeros((N, 2)); cache = {}


def put(name, k, level, at=0., ss=0., dur=None, rate=1., fade=.03, pan=0.):
    """the clip's moment `at` (seconds into it, from ss) on picture k, its loudest 5 ms at `level` dBFS"""
    key = (name, ss, dur, rate)
    if key not in cache: cache[key] = load(os.path.join(SFX, name + ".wav"), ss, dur, rate)
    x = cache[key].copy(); e = np.sqrt(np.convolve((x ** 2).mean(1), np.ones(240) / 240, "same")).max(); x *= db(level) / (e + 1e-9)
    n = min(int(fade * SR), len(x)); x[-n:] *= np.linspace(1, 0, n)[:, None]; m = min(48, len(x)); x[:m] *= np.linspace(0, 1, m)[:, None]
    x *= np.array([np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)]) * np.sqrt(2); i = round((T(k) - at / rate) * SR)
    if i < 0: x, i = x[-i:], 0
    fx[i:i + len(x)] += x[:max(0, N - i)]


def crowd(K, ss):
    """the stadium, its level drawn by (picture, dB) points"""
    x = load(os.path.join(SFX, "crowd.wav"), ss, FRAMES / 24)[:N]; ref = np.sqrt((x ** 2).mean()); k = np.arange(len(x)) / SR * 24
    fx[:len(x)] += x / ref * db(np.interp(k, [a for a, _ in K], [b for _, b in K]))[:, None]


rng = np.random.default_rng(7); cut = lambda k, level=-23, pan=0.: put("shutter_click", k, level, at=.235, rate=float(rng.uniform(.95, 1.25)), pan=pan)
hit = lambda k, level=-15, **o: put("hit_dark", k, level, at=.071, dur=1.0, fade=.5, **o)
crowd([(0, -70), (4, -70), (6, -31), (15, -28), (21.6, -27), (22.2, -75), (208, -75), (211, -38), (220, -33), (223, -26), (238, -28), (243, -40), (264, -38), (270, -30), (294, -27), (310, -31), (321, -40), (331, -36), (334, -24), (348.6, -25), (349, -90), (366, -90), (369, -38), (379, -43), (384, -90), (400, -90)], 4.2)
# the whole world ... switched off
hit(5, -16); cut(5, -20); cut(9, -21, -.3); cut(12, -21, .3); hit(15, -17); cut(15, -22); put("sub_drop", 15, -22, at=.40, dur=1.2, fade=.6)
put("switch", 22, -12, at=.075); put("boom_deep", 22, -17, at=.105, dur=1.3, fade=.9, rate=.8)
for k, g in ((23, -21), (25, -26)): put("buzz", k, g, ss=.40, dur=.07, fade=.02); put("switch", k + 1, g + 2, at=.075, rate=1.15)
cut(30, -25); put("swish_bright", 32, -29, at=.511, rate=.7, fade=.2); cut(36, -27)
put("boom_deep", 40, -20, at=.105, dur=1.4, fade=1., rate=.85); put("boom_deep", 48, -19, at=.105, dur=1.2, fade=.9, rate=.78); put("riser", 65, -19, at=.82, fade=.02)
# he never stopped: a step on every cut, each one closer
put("hit_clicky", 65, -15, at=.063, dur=.9, fade=.6); cut(65, -19); hit(70, -17, rate=1.1); cut(70, -22)
for i, k in enumerate((74, 77, 80, 83, 86, 88, 91, 94)): hit(k, -25 + 1.35 * i, rate=1.3 - .05 * i, pan=(-.3, .3)[i % 2]); put("paper_drop", k, -30 + i, at=.012, rate=.9)
put("whoosh_dark", 96, -20, at=.365, fade=.4); hit(97, -16); put("boom_deep", 100, -16, at=.105, dur=1.2, fade=.9)
for i in range(6): put("mouse", 96 + i, -29, at=.1, rate=1.2 + .04 * i); put("mouse", 107 + i, -28, at=.1, rate=1.4 - .04 * i)
put("whoosh_rev", 112, -21, at=.50)
# the apology: paper under a lens, two whips, the pencil, out to the page
put("paper_drop", 113, -24, at=.012, rate=.8); put("tick", 119, -25, at=.004); put("tick", 123, -25, at=.004, rate=1.1)
put("whoosh_dark", 123, -17, at=.365, fade=.3); put("swish_bright", 123, -26, at=.511); put("whoosh_dark", 137, -16, at=.365, rate=.94, fade=.3); put("swish_bright", 137, -25, at=.511)
put("marker_short", 141, -19, at=.045, rate=1.15, fade=.1); put("whoosh_dark", 155, -14, at=.365, rate=.86, fade=.4); put("newspaper", 154, -20, ss=1.02, dur=1.1, fade=.4, pan=.2); put("paper_drop", 161, -22, at=.012)
put("whoosh_dark", 168, -19, at=.365, rate=1.1, fade=.3); put("newspaper", 170, -15, at=.205, ss=5.93, dur=.75, fade=.3, pan=-.3)
for k in (168, 170): put("tick", k, -25, at=.004)
put("swish_bright", 176, -23, at=.511, rate=.9)
for i in range(8): put("mouse", 172 + 1.5 * i, -31, at=.1, rate=1.25 + .03 * i, pan=.1 + .05 * i)
put("hit_clicky", 187, -15, at=.063, dur=1.3, fade=.8); put("boom_deep", 187, -17, at=.105, dur=1.5, fade=1.); hit(190, -19); put("notes", 188, -27, ss=.12, dur=1.0, fade=.4, pan=.3); put("newspaper", 190, -23, ss=1.4, dur=1.2, fade=.5, pan=-.3)
put("whoosh_dark", 204, -13, at=.365, rate=.8, fade=.3); put("newspaper", 206, -16, at=.205, ss=5.93, dur=.5, fade=.2)
# the cities, red: a hit as each word lands, a crackle each time it blinks back on
put("boom_deep", 209, -19, at=.105, dur=1.3, fade=.9, rate=.8); put("riser", 222, -15, at=.82, fade=.02)
put("firework", 222, -14, at=.025, dur=1.6, fade=1.); put("sub_drop", 222, -16, at=.40, dur=1.3, fade=.7)
for a, back in ((222, (3, 5)), (251, (3, 5)), (279, (3,)), (287, (3,)), (294, (3, 6))):
    hit(a, -14); [put("buzz", a + n, -24, ss=.40 + .05 * i, dur=.045, fade=.012, pan=(-.25, .25)[i % 2]) for i, n in enumerate((0, *back))]
for k in (241, 265): put("swish_bright", k, -26, at=.511, rate=.8, fade=.2)
put("boom_deep", 294, -16, at=.105, dur=1.1, fade=.8, pan=-.5); put("boom_deep", 298, -15, at=.105, dur=1.2, fade=.9, pan=.5)
# breaks Beyonce's record
rng = np.random.default_rng(7); rng.uniform(size=23)   # the cuts from here on keep the pitch they had in the first version
cut(310, -21); put("glass", 315, -12, at=.02, ss=1.26, dur=.95, fade=.3); put("glass", 316, -17, ss=0., dur=.9, fade=.3, rate=1.1, pan=.3); hit(315, -15); cut(322, -20)
put("firework", 332, -12, at=.025, dur=2.0, fade=1.); put("hit_clicky", 332, -15, at=.063, dur=1.2, fade=.8); put("sub_drop", 332, -15, at=.40, dur=1.4, fade=.6); put("firework", 337, -17, at=.025, dur=1., rate=1.25, fade=.5, pan=.3); hit(342, -17); hit(346, -16, rate=1.15)
# lights out; then 2005, now, and the last word
i = round(T(349) * SR); fx[i:] = 0; put("switch", 349, -13, at=.075)
cut(352, -25); put("whoosh_dark", 361, -25, at=.365, rate=.8, fade=.4); put("hit_dark", 368, -15, at=.071, dur=1.1, fade=.6); put("boom_deep", 368, -18, at=.105, dur=1.1, fade=.8); crowd([(0, -90), (366, -90), (369, -33), (379, -40), (383, -90), (400, -90)], 6.)
for i in range(6): put("mouse", 380 + i, -30, at=.1, rate=1.2 + .04 * i)
put("boom_deep", 386, -16, at=.105, dur=.75, fade=.4, rate=.9); put("switch", 397, -14, at=.075)

fx[-int(.03 * SR):] *= np.linspace(1, 0, int(.03 * SR))[:, None]
# the voice comes first: the effects drop by up to 6 dB while it speaks
ms = SR // 1000; lev = np.abs(voice).max(1)[:N // ms * ms].reshape(-1, ms).max(1); env = np.zeros(len(lev)); q = 0.
for i, u in enumerate(np.clip(lev / .12, 0, 1)): q += (u - q) * (.25 if u > q else .012); env[i] = q
fx *= db(2 - 6 * np.interp(np.arange(N), np.arange(len(env)) * ms, env))[:, None]
mix = voice + fx
# a soft look-ahead limiter at -1.5 dBFS
c = db(-1.5); pk = np.abs(mix).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); w = 240; g = np.array([need[max(0, i - w):i + w].min() for i in range(0, N, 24)]); g = np.convolve(np.pad(g, 10, "edge"), np.ones(21) / 21, "valid"); mix *= np.interp(np.arange(N), np.arange(len(g)) * 24, g)[:, None]
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", OUT], input=np.clip(mix, -.99, .99).astype(np.float32).tobytes(), check=True)
print("%.3f s, voice %.1f LUFS, mix %.1f LUFS, peak %.1f dBFS" % (N / SR, lufs(voice), lufs(mix), 20 * np.log10(np.abs(mix).max())))
