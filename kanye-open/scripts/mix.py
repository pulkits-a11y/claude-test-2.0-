"""The opening's sound (assets/mix.wav, 48 kHz stereo, 14.1 s): the voiceover at -16 LUFS from 0.25 s, a music bed cut in two,
and an effect on every cut, word burst and card, timed to the picture (k = frames at 24 fps, c = frames at 30 fps from 11.07 s,
the reels' own grids).

Music: Epidemic Sound "Maybe Not" (Dylan Sitts), 92 BPM. The full beat runs under "From rapping ... had it all"; on the cut to
"until 2022" it drops to the track's own drumless breakdown (73.93 s in), whose build ends on its drop (78.26 s in), and that
drop lands on "beat" (13.04 s).

usage: python3 -I scripts/mix.py <voiceover> <Maybe Not.wav> <sfx dir> [out.wav]
<sfx dir> holds the effects, one folder deep or flat: hit_dark, hit_clicky, boom_deep, sub_drop, whoosh_dark, whoosh_rev,
swish_bright, riser, glitch, paper_drop, shutter_click, tick, button (.wav). They are Epidemic Sound files, not committed."""
import glob, os, subprocess, sys
import numpy as np

vo_path, music_path, sfx_dir = sys.argv[1:4]
OUT = sys.argv[4] if len(sys.argv) > 4 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/mix.wav")
SR, DUR, VO_AT, B0, C0 = 48000, 14.1, .25, 8.71, 11.07
N = int(DUR * SR)
db = lambda g: 10 ** (np.asarray(g) / 20)


def load(path, ss=0., t=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(ss)] + (["-t", str(t)] if t else []) + ["-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True)
    return float([ln for ln in r.stderr.decode().splitlines() if ln.strip().startswith("I:")][-1].split()[1])


def smooth(v, a, r):
    """envelope with an attack and a release, in 1 ms steps"""
    o = np.empty_like(v); s = 0.
    for i, u in enumerate(v): k = a if u > s else r; s += (u - s) * k; o[i] = s
    return o


# voice
vo = load(vo_path, 0, DUR - VO_AT - .42); vo[-960:] *= np.linspace(1, 0, 960)[:, None]   # stops before "Back" (13.87 s)
vo *= db(-16 - lufs(vo)); voice = np.zeros((N, 2)); i = int(VO_AT * SR); voice[i:i + len(vo)] = vo[:N - i]

# music: the beat, then the breakdown and its drop
bed = np.zeros((N, 2)); nb = int(B0 * SR)
a = load(music_path, 5.186 - .10, B0); b = load(music_path, 78.26 - (13.04 - B0), DUR - B0)   # downbeats at 0.10, 2.71, 5.32 ("billion"), 7.93 ("all"); the drop at 13.04
g = -24.5 - lufs(a); a *= db(g); b *= db(g + 1.5)
a[:480] *= np.linspace(0, 1, 480)[:, None]; a[-480:] *= np.linspace(1, 0, 480)[:, None]; b[:480] *= np.linspace(0, 1, 480)[:, None]
b *= db(np.interp(np.arange(len(b)) / SR + B0, [B0, 11., 12.4], [12, 9, 2]))[:, None]   # the breakdown starts very quiet: lifted, back to its own level for the build
b[-int(.12 * SR):] *= np.linspace(1, .0, int(.12 * SR))[:, None]
bed[:len(a)] = a[:nb]; bed[nb:nb + len(b)] = b[:N - nb]
ms = SR // 1000; lev = np.abs(voice).max(1)[:N // ms * ms].reshape(-1, ms).max(1)
duck = 1 - .34 * np.clip(smooth(lev, .12, .006) / .22, 0, 1); bed *= np.interp(np.arange(N), np.arange(len(duck)) * ms, duck)[:, None]

# effects
files = {os.path.basename(p)[:-4]: p for p in glob.glob(os.path.join(sfx_dir, "**", "*.wav"), recursive=True)}
cache = {}; fx = np.zeros((N, 2))


def clip(name, win=None):
    if (name, win) not in cache:
        x = load(files[name]); x = x[int(win[0] * SR):int(win[1] * SR)] if win else x
        cache[name, win] = x / np.abs(x).max()
    return cache[name, win]


def put(name, at, gain, on="onset", win=None, dur=None, pan=0., rate=1.):
    """the clip's onset (or its loudest point: on="peak"; or its end: on="end") lands on `at`"""
    x = clip(name, win)
    if rate != 1: q = np.arange(0, len(x) - 1, rate); x = np.stack([np.interp(q, np.arange(len(x)), x[:, j]) for j in (0, 1)], 1)
    e = np.abs(x).max(1)
    off = {"onset": lambda: int(np.argmax(e > .3)), "peak": lambda: int(np.argmax(np.convolve(e, np.ones(960) / 960, "same"))), "end": lambda: len(x)}[on]()
    x = x.copy()
    if dur: m = min(len(x), off + int(dur * SR)); x = x[:m]; f = min(m, int(dur * .6 * SR)); x[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    x *= db(gain) * np.array([1 - max(0, pan), 1 + min(0, pan)])
    s = int(at * SR) - off
    if s < 0: x = x[-s:]; s = 0
    x = x[:max(0, N - s)]; fx[s:s + len(x)] += x


K = lambda k: k / 24
C = lambda c: C0 + c / 30
HITS = [(0, .55), (.55, 1.1), (1.1, 1.65)]   # hit_dark holds several variations; `hit` takes them in turn
nh = [0]


def hit(at, g=-13, click=-19):
    """a word burst: a short dark hit under a click"""
    e = np.abs(clip("hit_dark")).max(1); on = [j / 1000 for j in range(0, len(e) * 1000 // SR - 20, 5) if e[j * 48:j * 48 + 960].max() > .45 and e[max(0, j * 48 - 2400):j * 48 + 1].max() < .18]
    s = on[nh[0] % len(on)] if on else 0.; nh[0] += 1
    put("hit_dark", at, g, win=(s, min(s + .42, len(e) / SR)), dur=.30); put("button", at, click, dur=.12)


tick = lambda at, g=-20, pan=0., rate=1.: put("tick", at, g, pan=pan, rate=rate)
snap = lambda at, g=-20: put("shutter_click", at, g, dur=.22)
paper = lambda at, g=-14: put("paper_drop", at, g)

# --- reel 1's part
put("whoosh_dark", K(3), -15, "peak", dur=.35); hit(K(8), -11); snap(K(9), -19); snap(K(11), -19); paper(K(12), -11)
hit(K(18.5)); tick(K(20)); tick(K(22)); hit(K(25)); tick(K(23)); tick(K(26))
put("whoosh_dark", K(36), -14, "peak", dur=.4); hit(K(39.5), -10)
put("swish_bright", K(53), -19, "peak", dur=.25); hit(K(57.5)); put("whoosh_dark", K(60), -13, "peak", dur=.4); put("boom_deep", K(60), -14, dur=.8)
snap(K(64), -17); hit(K(70)); tick(K(75)); tick(K(77))
put("swish_bright", K(81), -16, "peak", dur=.35); put("whoosh_dark", K(94), -16, "peak", dur=.35)
paper(K(97)); paper(K(100)); hit(K(103))
for n, k in enumerate((105, 108, 111, 114, 117, 120, 122, 124, 126)): paper(K(k), -13); tick(K(k), -17, pan=(-.35, .35)[n % 2], rate=1 + .03 * n)
put("boom_deep", K(128), -16, dur=.5); hit(K(128.5), -11); hit(K(137), -16)
put("swish_bright", K(143), -19, "peak", dur=.3); hit(K(150)); hit(K(167))
put("whoosh_rev", K(169), -15, "end"); put("boom_deep", K(169), -13, dur=.8); put("hit_clicky", K(169), -15, dur=.5); snap(K(169), -15)
hit(K(172), -15); hit(K(177), -10); snap(K(177), -15); snap(K(180), -18); snap(K(184), -18)
for n, k in enumerate(range(188, 194)): snap(K(k), -19 + n * .4)
put("whoosh_dark", K(196), -13, "peak", dur=.45); hit(K(194.5), -11); put("whoosh_rev", B0, -13, "end")
# --- reel 2's part
put("sub_drop", B0, -13, dur=1.5); snap(B0, -18); hit(8.88, -12); put("swish_bright", 9.14, -24, "peak", dur=.25)
for n in range(8): tick(9.60 + n * .026, -21 + n * .5, rate=1 + .05 * n)
put("button", 9.79, -13, dur=.2); hit(10.28, -14); hit(10.54, -11); put("boom_deep", 10.54, -17, dur=.5)
# --- reel 3's part: a projector click on every strip step
snap(C0, -15); hit(C0, -14)
for n, c in enumerate((2, 4, 6, 8, 10, 12, 14, 16, 17, 18, 19, 20, 21, 23, 27, 29, 30, 32, 34)): snap(C(c), -19); tick(C(c), -21, pan=(-.4, .4)[n % 2])
put("whoosh_rev", C(25), -19, "end"); snap(C(25), -12); put("boom_deep", C(25), -16, dur=.6)
for n, c in enumerate(range(36, 48, 2)): tick(C(c), -20 + n * .6, rate=1 + .06 * n)
put("riser", C(59), -15, "end"); put("boom_deep", C(59), -11, dur=.6); put("hit_clicky", C(59), -13, dur=.4); snap(C(59), -13)
put("whoosh_dark", C(66), -17, "peak", dur=.35); hit(C(66), -13)

fx *= db(-1.5) * np.interp(np.arange(N), np.arange(len(duck)) * ms, 1 - (1 - duck) * .75)[:, None]   # a little of the voice's duck on the effects too
mix = voice + bed + fx
# a soft limiter at -1.2 dBFS: 4 ms look-ahead, 80 ms release
c = db(-1.2); pk = np.abs(mix).max(1); need = np.minimum(1, c / np.maximum(pk[:N // ms * ms].reshape(-1, ms).max(1), 1e-9))
look = np.array([need[max(0, i - 1):i + 5].min() for i in range(len(need))]); gr = 1 - smooth(1 - look, 1., .012)
gr = np.minimum(np.convolve(gr, np.ones(3) / 3, "same"), look); gr[0] = look[0]; gr[-1] = look[-1]
mix = np.clip(mix * np.interp(np.arange(N), np.arange(len(gr)) * ms, gr)[:, None], -c, c); mix[-240:] *= np.linspace(1, 0, 240)[:, None]
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s16le", OUT], input=mix.astype(np.float32).tobytes(), check=True)
print(f"{OUT}: mix {lufs(mix):.1f} LUFS, voice {lufs(voice):.1f}, bed {lufs(bed):.1f}, effects {lufs(fx):.1f}; least limiter gain {20 * np.log10(gr.min()):.1f} dB")
if os.environ.get("STEMS"):
    for n, x in (("voice", voice), ("bed", bed), ("fx", fx)): np.save(os.path.join(os.environ["STEMS"], n + ".npy"), x.astype(np.float32))
