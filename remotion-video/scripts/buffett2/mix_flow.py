"""BuffettFlow's sound: the voiceover at -16 LUFS (BuffettV2's chain) with the reference reel's kinds of sound under it,
placed on the camera move rather than on cuts, so the sound flows the way the picture does:
- a sub boom as the film opens on the eye (the reel's hit at 0 s);
- a whoosh on each fast move of the camera, peaking with it and travelling across the stereo field the way the
  picture moves (the reel's whooshes on its cuts);
- air that follows the camera: band-limited noise whose level and brightness track how fast the board moves (the
  reel's broadband wash), so between the whooshes the move is still heard;
- a film projector rattle under the archive cards (the reel's projector flutter under its archive footage);
- a low drone bed (the reel's sub drone);
- a pop on each node a line reaches, panned to where its dot is, and a ripple of them as the spokes wire every card
  to "$150 billion" (the reel's pops on its flashes);
- a reverse cymbal into "$150", a low boom and a flash crack as it lands with the bloom.
The drone, the air and the projector duck up to 5 dB under the voice. The effects are Epidemic Sound files, kept out
of the repo; <sfx dir> holds them as boom_ultralow, boom_hit, whoosh_air, swish_big, swish_tonal, projector,
riser_cymbal, riser_glass and drone_rumble (.wav). Pops, ticks, thumps and the air are synthesised here so they land
exactly. Wire and spoke timings mirror src/BuffettFlow/board.ts; the camera comes from flow_camera.py.
usage (from remotion-video/): python3 -I scripts/buffett2/mix_flow.py <sfx dir> [out.wav] [--report]
--report prints the voice's and the effects' momentary loudness every 0.1 s.
"""
import os, sys, subprocess, argparse, tempfile, math
import numpy as np
from scipy import signal

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
import flow_camera as cam  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("sfx")
ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "public/buffett_flow/audio/mix.wav"))
ap.add_argument("--report", action="store_true")
a = ap.parse_args()

SR = 48000
FPS = 30
FRAMES = 256
DUR = FRAMES / FPS
N = int(round(DUR * SR))
rng = np.random.default_rng(11)
VO = os.path.join(ROOT, "public/buffett/audio/vo_full.mp3")


def db(g):
    return 10 ** (g / 20)


def load(path, af=None, start=0.0):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start:.4f}", "-i", path] + (["-af", af] if af else [])
    raw = subprocess.run(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def fit(x):
    """pad or cut to the film's length"""
    return np.concatenate([x, np.zeros((max(0, N - len(x)), 2), np.float32)])[:N]


# ---- the voiceover: BuffettV2's chain (render_v2.py): a gentle compressor, the gain measured to reach -16 LUFS, a
# limiter holding peaks under -2 dBFS, measured again and corrected once, faded over the last 10 frames ----
pre = f"atrim=0:{DUR:.4f},asetpts=PTS-STARTPTS,acompressor=threshold=0.0631:ratio=3:attack=4:release=90:knee=4"
fade = f"afade=t=out:st={(FRAMES - 10) / FPS:.4f}:d={10 / FPS:.4f}"


def vo_lufs(chain):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", VO, "-af", f"{chain},ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return float(err[err.rindex("I:") :].split()[1])


gain = -16 - vo_lufs(f"{pre},{fade}")
chain = lambda g: f"{pre},volume={g:.2f}dB,alimiter=limit=0.794:attack=1.5:release=60:level=false,{fade}"
gain += -16 - vo_lufs(chain(gain))
vo = fit(load(VO, chain(gain)))

# ---- the effects, each peak-normalised (the gains below are relative to that) ----
FILTER = {
    "drone_rumble": "highpass=f=28,lowpass=f=170,lowpass=f=170",  # only its sub: the bed sits under the voice
    "projector": "highpass=f=140,lowpass=f=6500",
}
START = {"drone_rumble": 4.0}  # skip its swell-in
SFX = {}
for k in ("boom_ultralow", "boom_hit", "whoosh_air", "swish_big", "swish_tonal", "projector", "riser_cymbal", "riser_glass", "drone_rumble"):
    x = load(os.path.join(a.sfx, k + ".wav"), FILTER.get(k), START.get(k, 0.0))
    SFX[k] = x / max(1e-6, np.abs(x).max())


def rms_env(x, win=0.01):
    w = int(win * SR)
    n = len(x) // w
    m = x[: n * w].mean(1)
    return np.sqrt((m.reshape(n, w) ** 2).mean(1)) + 1e-9


def peak_t(x):
    """seconds into x of its loudest 10 ms: where a whoosh passes, where a riser lands"""
    return (np.argmax(rms_env(x)) + 0.5) * 0.01


def onset_t(x, below=-20):
    """seconds into x where it first comes within `below` dB of its loudest: a boom's hit"""
    e = rms_env(x)
    return np.argmax(20 * np.log10(e / e.max()) > below) * 0.01


BUSES = ("boom", "whoosh", "pops", "drone", "air", "projector")
DUCKED = ("drone", "air", "projector")  # the beds duck under the voice; the transients cut through
bus = {k: np.zeros((N, 2), np.float32) for k in BUSES}
log = []


def put(x, t, gain_db, pan=0.0, to="whoosh"):
    """add x (mono or stereo) starting at t seconds; pan is a number or one value per sample (-1 left .. 1 right)"""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    p = np.broadcast_to(np.asarray(pan, np.float32), (len(x),))
    x = x * np.stack([np.minimum(1, 1 - p), np.minimum(1, 1 + p)], 1) * db(gain_db)
    i = int(round(t * SR))
    if i < 0:
        x, i = x[-i:], 0
    j = min(N, i + len(x))
    if j > i:
        bus[to][i:j] += x[: j - i]


def hit(name, frame, gain_db, align="peak", pan=0.0, travel=0.0, length=None, curve=0.5, keep_last=None, to="whoosh"):
    """effect `name` with its peak (or onset) on `frame`.
    travel: a whoosh moves across the stereo field with the picture, passing the middle at its peak; the direction
    and how far come from the camera (the frame's middle's screen motion at that frame), travel scales it.
    length: keep the first `length` s, faded out (curve > 1 falls away sooner); keep_last: keep only the last
    `keep_last` s, faded in."""
    x = SFX[name]
    at = peak_t(x) if align == "peak" else onset_t(x)
    if keep_last is not None:
        cut = max(0, len(x) - int(keep_last * SR))
        x, at = x[cut:].copy(), at - cut / SR
        r = min(len(x), int(0.3 * SR))
        x[:r] *= np.linspace(0, 1, r)[:, None] ** 2
    if length is not None:
        n = min(len(x), int(length * SR))
        x = x[:n] * np.linspace(1, 0, n)[:, None] ** curve
    if travel:
        vx, _ = cam.flow(frame)
        w = travel * min(1.0, abs(vx) / 45) * (1 if vx >= 0 else -1)
        tt = np.arange(len(x)) / SR - at
        pan = np.clip(tt / 0.45, -1, 1) * w
    put(x, frame / FPS - at, gain_db, pan, to)
    log.append(f"{name} f{frame} {gain_db:+.0f} dB")


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(attack, 1e-5)) * np.exp(-t / decay)


def pop(freq=1300, dur=0.09):
    """a node lighting up: a short pip that chirps down onto its pitch, with a click on the front"""
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 0.6 * np.exp(-t / 0.006))
    tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.0006, 0.016)
    c = np.diff(np.concatenate([[0], rng.standard_normal(n)])) * env(n, 0.0002, 0.0025)
    return (tone + 0.25 * c).astype(np.float32)


def thump(freq=55, dur=0.3):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = freq * (1 + 1.5 * np.exp(-t / 0.02))  # quick pitch drop
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, 0.002, 0.07)).astype(np.float32)


def band_noise(n, lo, hi, order=2):
    """stereo band-limited noise, unit RMS, the two sides independent (wide)"""
    sos = signal.butter(order, [lo, hi], btype="band", fs=SR, output="sos")
    x = signal.sosfilt(sos, rng.standard_normal((n, 2)), axis=0)
    return (x / x.std()).astype(np.float32)


def pan_of(frame, bx, by, width=0.7):
    """where board point (bx, by) is across the frame at `frame`, as a pan"""
    sx, _ = cam.to_screen(frame, bx, by)
    return float(np.clip((sx - 540) / 540, -1, 1)) * width


# ================= the score of effects =================
# the open: a sub boom as the eye fades up, the drone bed growing out of it
hit("boom_ultralow", 0, -9, align="onset", length=1.9, curve=1.6, to="boom")
dr = SFX["drone_rumble"][:N].copy()
dr[: int(0.5 * SR)] *= np.linspace(0, 1, int(0.5 * SR))[:, None]
k = int(0.6 * SR)
dr[N - k : N] *= np.linspace(1, 0, k)[:, None]
put(fit(dr), 0, -17, to="drone")

# the moves (the camera's speed peaks, flow_camera.smear): the eye pulls back to the face and the name (f19), the pan
# down past the corridor to the stage (f37-46), stage to hands (f84, the fastest), the loop's sweep to "the Oracle"
# (f111-122), on to Omaha (f139-148), up through the archive (f170-181), the pull-back onto "$150 billion" (f195-203)
hit("whoosh_air", 19, -14, travel=0.35)
hit("swish_big", 45, -16, travel=0.5)
hit("swish_tonal", 64, -22)  # "Investor" smears in
hit("whoosh_air", 84, -15, travel=0.5)
hit("swish_tonal", 111, -20, travel=0.4)
hit("riser_glass", 118, -18, keep_last=1.25)  # glass swelling into "Oracle"
put(thump(55, 0.32), 118 / FPS, -15, to="pops")
hit("swish_big", 124, -22, travel=0.4)  # the push in on it
hit("whoosh_air", 148, -16, travel=0.5)  # across to Omaha
put(thump(62, 0.25), 147 / FPS, -18, to="pops")
hit("swish_big", 171, -17, travel=0.5)  # up into the archive
hit("swish_tonal", 182, -20, travel=0.4)

# the archive runs like old film: the projector under it
L0, L1 = 154, 202
pr = SFX["projector"][: int((L1 - L0) / FPS * SR)].copy()
k1, k2 = int(8 / FPS * SR), int(12 / FPS * SR)
pr[:k1] *= np.linspace(0, 1, k1)[:, None]
pr[-k2:] *= np.linspace(1, 0, k2)[:, None] ** 2
put(pr, L0 / FPS, -20, pan=0.15, to="projector")

# "$150": a reverse cymbal into it, the boom and a flash crack with the bloom, the pull-back's air after it
hit("riser_cymbal", 196, -12)
hit("boom_hit", 196, -6, align="onset", length=1.8, curve=1.0, to="boom")
n = int(0.2 * SR)
crack = band_noise(n, 5000, 14000) * env(n, 0.002, 0.04)[:, None]
put(crack, 195 / FPS, -24, to="pops")
put(pop(2400, 0.05), 195 / FPS, -22, to="pops")
hit("whoosh_air", 203, -20, travel=0.3)

# a pop on each node a line reaches (board.ts WIRES: end time, end point), panned to its dot
for f, (bx, by) in ((39, (-704, -642)), (96, (-560, 488)), (121, (-40, 1140)), (147, (858, 962)), (173, (858, -118)), (177, (1300, -465)), (184, (878, -860)), (192, (526, -1168))):
    put(pop(1300 * (1 + 0.08 * math.sin(f))), f / FPS, -22, pan=pan_of(f, bx, by), to="pops")

# the spokes: "$150 billion" wires itself to every card, nearest first (board.ts SPOKES), a pop as each one lands,
# rising, each panned to its card
CARDS = [("face", -1150, -1000, 720, 720, "disc"), ("corridor", -700, -470, 440, 330, "card"), ("stage", -1120, -90, 840, 630, "card"),
         ("hands", -760, 760, 720, 540, "card"), ("desk", 330, 820, 600, 450, "card"), ("behind", 1120, 640, 640, 640, "marks"),
         ("a_cert", 1280, 20, 600, 450, "archive"), ("a_floor", 860, -330, 560, 420, "archive"), ("a_sign", 1300, -700, 620, 465, "archive"),
         ("a_vhs", 880, -1080, 580, 435, "archive"), ("jet", 250, -1180, 560, 420, "card")]
spokes = []
for _id, cx, cy, w, h, kind in CARDS:
    L = math.hypot(cx, cy)
    ux, uy = cx / L, cy / L
    re = 1 / math.sqrt((ux / 740) ** 2 + (uy / 190) ** 2)
    ex = w / 2 + 26 if kind == "disc" else min(w / 2 / max(1e-6, abs(ux)), h / 2 / max(1e-6, abs(uy))) + 14
    spokes.append((L - ex - re, cx - ux * ex, cy - uy * ex))
for i, (_d, bx, by) in enumerate(sorted(spokes)):
    f = 209 + 1.1 * i
    put(pop(1500 * 2 ** (i / 14)), f / FPS, -25 + 0.3 * i, pan=pan_of(f, bx, by, 0.8), to="pops")

# air that follows the camera: level ~ speed^1.7, brighter the faster it goes, leaning the way the picture moves
fr = np.arange(FRAMES)
spd = np.array([cam.smear(f, 1.0) for f in fr])
vxs = np.array([cam.flow(f)[0] for f in fr])
ts = np.arange(N) / SR
kk = np.clip(np.interp(ts, fr / FPS, spd) / 100, 0, 1.2)
br = np.clip(kk, 0, 1)[:, None]
air = (band_noise(N, 150, 1100) * (1 - br) + 0.7 * band_noise(N, 1100, 8000) * br) * (kk**1.7)[:, None]
air_end = int((FRAMES - 10) / FPS * SR)
air[air_end:] *= np.linspace(1, 0, N - air_end)[:, None]
put(air, 0, -26, pan=np.clip(np.interp(ts, fr / FPS, vxs) / 70, -1, 1) * 0.4, to="air")

# ---- duck the beds under the voice: up to -5 dB while he speaks ----
e = rms_env(vo, 0.01)
e_db = 20 * np.log10(e)
sm = np.empty_like(e_db)
lev = -90.0
for i, v in enumerate(e_db):  # 10 ms attack, 250 ms release
    lev = v if v > lev else lev + (v - lev) * (0.01 / 0.25)
    sm[i] = lev
duck_db = -5 * np.clip((sm + 42) / 18, 0, 1)
duck = db(np.interp(ts, (np.arange(len(sm)) + 0.5) * 0.01, duck_db)).astype(np.float32)[:, None]
for k in DUCKED:
    bus[k] *= duck
sfx_bus = sum(bus.values())
mix = vo + sfx_bus


# ---- report: momentary loudness (BS.1770 K-weighting, 400 ms) of the voice and the effects ----
def momentary(x):
    b1, a1 = [1.53512485958697, -2.69169618940638, 1.19839281085285], [1.0, -1.69065929318241, 0.73248077421585]
    b2, a2 = [1.0, -2.0, 1.0], [1.0, -1.99004745483398, 0.99007225036621]
    y = signal.lfilter(b2, a2, signal.lfilter(b1, a1, x, axis=0), axis=0)
    p = (y**2).sum(1)
    c = np.concatenate([[0], np.cumsum(p)])
    w, hop = int(0.4 * SR), int(0.1 * SR)
    out = []
    for end in range(hop, N + 1, hop):
        s = max(0, end - w)
        out.append(-0.691 + 10 * math.log10(max(1e-12, (c[end] - c[s]) / (end - s))))
    return out


if a.report:
    m = {"voice": momentary(vo), "all fx": momentary(sfx_bus), **{k: momentary(bus[k]) for k in BUSES}}
    print("   t    f " + " ".join(f"{k:>9s}" for k in m) + "   (momentary LUFS, 400 ms ending at t)")
    for i in range(len(m["voice"])):
        t = (i + 1) * 0.1
        v, s_ = m["voice"][i], m["all fx"][i]
        flag = "  <- within 8 LU" if v > -30 and s_ > v - 8 else ""
        print(f"{t:4.1f} {t * FPS:4.0f} " + " ".join(f"{m[k][i]:9.1f}" if m[k][i] > -70 else "        ." for k in m) + flag)

# ---- master: lookahead limiter to -1 dBFS, then measure ----
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    raw = os.path.join(tmp, "mix.f32")
    mix.astype("<f4").tofile(raw)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw,
                    "-af", "alimiter=limit=0.891:attack=2:release=60:level=false", "-c:a", "pcm_s24le", a.out], check=True)
err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", a.out, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr
summ = err[err.rindex("Integrated loudness:") :]
I = summ.split("I:")[1].split()[0]
TP = summ.split("Peak:")[1].split()[0]
print(f"wrote {a.out}: {N / SR:.3f} s, {I} LUFS integrated, true peak {TP} dBFS (voice alone -16 LUFS)")
print("placed:", "; ".join(log))
