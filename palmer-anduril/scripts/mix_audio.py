"""Build the film's three sound tracks: assets/audio/vo.m4a (voiceover at -16 LUFS),
assets/audio/music.m4a (the bed, ducked under the voice) and assets/audio/sfx.m4a (every effect, placed).

    python3 -I scripts/mix_audio.py <music.wav> <sfx dir>

<music.wav> is Epidemic Sound's "Frozen Thunder" (Hampus Naeselius), played from 24.365 s so its
drop (62.155 s) lands on "He beats all of them" (37.79 s). <sfx dir> holds the Epidemic effect
files named in SFX below (po/ and pa/ subfolders); none of them is committed (see assets/CREDITS.md).
Run scripts/prep.py first: it writes the raw voiceover cut this script normalises.
"""
import os
import re
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import edl  # noqa: E402

ROOT = os.path.dirname(HERE)
MUSIC, SFXDIR = sys.argv[1], sys.argv[2]
SR = 48000
DUR = edl.DUR_F / edl.FPS
N = int(round(DUR * SR))
AUD = os.path.join(ROOT, "assets", "audio")


def load(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", f"{start}", "-i", path]
    if dur:
        cmd += ["-t", f"{dur}"]
    raw = subprocess.run(cmd + ["-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).copy()


def save(path, a):
    codec = ["-c:a", "aac", "-b:a", "256k"] if path.endswith(".m4a") else ["-c:a", "pcm_s24le"]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-"] + codec
                   + [path], input=a.astype(np.float32).tobytes(), check=True)


def lufs(a):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-",
                        "-af", "ebur128=peak=true", "-f", "null", "-"], input=a.astype(np.float32).tobytes(),
                       capture_output=True)
    txt = r.stderr.decode()
    i = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", txt)[-1])
    tp = float(re.findall(r"Peak:\s+(-?[\d.]+) dBFS", txt)[-1])
    return i, tp


def fit(a, n=N):
    out = np.zeros((n, 2), np.float32)
    out[: min(n, len(a))] = a[:n]
    return out


def t(frame):
    return frame / edl.FPS


def limit(a, ceiling_db, look=0.005, release=0.08):
    """Look-ahead peak limiter: the gain that keeps |a| under the ceiling, taken as the minimum over
    the next 5 ms, released over 80 ms."""
    thr = 10 ** (ceiling_db / 20)
    pk = np.abs(a).max(1)
    need = np.minimum(1.0, thr / np.maximum(pk, 1e-9))
    w = int(look * SR)
    # running minimum over [k, k + w): the gain is down before the peak arrives
    from numpy.lib.stride_tricks import sliding_window_view
    padded = np.concatenate([need, np.ones(w)])
    g = sliding_window_view(padded, w).min(1)[: len(need)]
    out = np.empty_like(g)
    rc, v = np.exp(-1 / (release * SR)), 1.0
    for k in range(len(g)):
        v = g[k] if g[k] < v else rc * v + (1 - rc) * g[k]
        out[k] = v
    return a * out[:, None]


# ---------------------------------------------------------------- voiceover: -16 LUFS, peaks at -3.5 dBFS
vo = fit(load(os.path.join(AUD, "vo_raw.wav")))
i, _ = lufs(vo)
vo *= 10 ** ((-16.0 - i) / 20)
vo = limit(vo, -3.5)
i2, tp = lufs(vo)
vo *= 10 ** ((-16.0 - i2) / 20)
vo = limit(vo, -3.5)
print(f"vo   {i:.1f} LUFS -> {lufs(vo)[0]:.1f}, peak {lufs(vo)[1]:.1f} dBFS")

# voice envelope for ducking (50 ms attack, 300 ms release)
env = np.sqrt(np.convolve((vo ** 2).mean(1), np.ones(480) / 480, mode="same"))
act = (20 * np.log10(env + 1e-9) > -38).astype(np.float32)
hold = np.zeros_like(act)
a_c, r_c = np.exp(-1 / (0.05 * SR)), np.exp(-1 / (0.30 * SR))
v = 0.0
for k in range(len(act)):  # one-pole smoother, separate attack/release
    c = a_c if act[k] > v else r_c
    v = c * v + (1 - c) * act[k]
    hold[k] = v
duck_db = -5.0 * hold  # the bed drops 5 dB while he speaks

# ---------------------------------------------------------------- music bed
mu = fit(load(MUSIC, edl.MUSIC_START, DUR + 0.5))
i, _ = lufs(mu)
mu *= 10 ** ((-23.0 - i) / 20)  # bed at -23 LUFS before ducking
gain_db = duck_db.copy()
# the drop: let it through for 1.6 s, then settle back under the voice
d0, d1 = int(t(1134) * SR), int((t(1134) + 1.6) * SR)
gain_db[d0:d1] += np.linspace(4.0, 0.0, d1 - d0)
# the black beat ("but Palmer didn't care."): the bed drops away, back on the cut
b0, b1 = int(t(952) * SR), int(t(998) * SR)
gain_db[b0:b1] -= 7.0
# fade out over the last second
f0 = N - SR
gain_db[f0:] += np.linspace(0, -40, N - f0)
g = 10 ** (gain_db / 20)
mu *= g[:, None]
print(f"music {i:.1f} LUFS -> -23 (ducked 5 dB under the voice)")

# ---------------------------------------------------------------- effects
P, A = os.path.join(SFXDIR, "po"), os.path.join(SFXDIR, "pa")


def peak_of(a, search=3.0):
    return int(np.argmax(np.abs(a[: int(search * SR)]).max(1)))


def place(buf, a, frame, db, peak=None, lead=1):
    """Put clip a so its peak lands `lead` frames after `frame` (sound a frame behind the picture)."""
    pk = peak_of(a) if peak is None else peak
    at = int(round(t(frame + lead) * SR)) - pk
    a = a * 10 ** (db / 20)
    s0, s1 = max(at, 0), min(at + len(a), len(buf))
    if s1 > s0:
        buf[s0:s1] += a[s0 - at: s1 - at]


def cut(a, start, dur, fade=0.02):
    x = a[int(start * SR): int((start + dur) * SR)].copy()
    nf = int(fade * SR)
    x[-nf:] *= np.linspace(1, 0, nf)[:, None]
    return x


def keys(a, n):
    """n typewriter strikes: every strike in the take (each 0.14 s from its onset, found where the
    5 ms peak envelope jumps 12 dB over the 20 ms before it), reused in turn, the repeats a few
    percent higher or lower in pitch so neighbours differ."""
    hop = 240
    e = np.array([np.abs(a[k:k + hop]).max() for k in range(0, len(a) - hop, hop)])
    d = 20 * np.log10(e + 1e-6)
    found, last = [], -1.0
    for k in range(4, len(e)):
        if d[k] - d[k - 4:k].max() > 12 and e[k] > 0.05 and k * hop / SR - last > 0.25:
            last = k * hop / SR
            found.append(cut(a, last - 0.004, 0.14, 0.03))
    out = []
    for j in range(n):
        x = found[j % len(found)]
        r = 1.0 + 0.04 * ((j // len(found)) % 3 - 1) if j >= len(found) else 1.0
        idx = np.arange(0, len(x) - 1, r)
        out.append(np.stack([np.interp(idx, np.arange(len(x)), x[:, c]) for c in range(2)], 1).astype(np.float32))
    return out


sfx = np.zeros((N, 2), np.float32)
boom, whd, whr, swb, vin = (load(os.path.join(P, f)) for f in
                            ("boom_deep.wav", "whoosh_dark.wav", "whoosh_rev.wav", "swish_bright.wav", "vinyl_whoosh.wav"))
glitch, shutter, sub, riser, clicky = (load(os.path.join(P, f)) for f in
                                       ("glitch.wav", "shutter_click.wav", "sub_drop.wav", "riser.wav", "hit_clicky.wav"))
anvil, card, zap, gnoise, expl = (load(os.path.join(A, f)) for f in
                                  ("anvil.wav", "card.wav", "zap.wav", "glitch_noise.wav", "explosion.wav"))
tw = keys(load(os.path.join(A, "typewriter.wav")), 12)

# A: the name card slides in; the press; the invert strobe into "2 Billion Dollars."
place(sfx, whd, 18, -10)
place(sfx, shutter, 44, -14)
place(sfx, shutter, 47, -17)
place(sfx, cut(glitch, 0.85, 0.35), 81, -12)
place(sfx, boom, 83, -4)
place(sfx, zap, 89, -20)
place(sfx, zap, 106, -20)
# B -> C: the white strobe and "24"
place(sfx, swb, 203, -9)
place(sfx, shutter, 203, -13)
place(sfx, sub, 204, -12)
# E: "weapons." strobes in over the rocket motor
place(sfx, cut(expl, 0.0, 2.5), 476, -14)
place(sfx, zap, 476, -20)
# F: the timeline types "2017" and "Anduril"
for k, fr in enumerate((515, 517, 519, 521)):
    place(sfx, tw[k], fr, -15, peak=0)
for k, fr in enumerate((530, 532, 534, 536, 538, 540, 542)):
    place(sfx, tw[4 + k], fr, -17, peak=0)
place(sfx, whr, 503, -14)
place(sfx, cut(gnoise, 0.0, 0.25), 546, -6, peak=0)
# G: the title, the break, the forge
place(sfx, sub, 576, -12)
place(sfx, cut(gnoise, 0.0, 0.2), 611, -6, peak=0)
place(sfx, cut(anvil, 2.95 - 0.02, 0.55), 629, -6)
place(sfx, cut(anvil, 4.12 - 0.02, 0.9), 642, -10)
# H: the products
place(sfx, vin, 663, -14)
place(sfx, cut(expl, 0.0, 3.5), 701, -10)
place(sfx, whd, 777, -11)
# I -> J: "hated" on the negative sign, the black beat, the poster wall's three cards, the invert-blur flicker out
place(sfx, cut(gnoise, 0.0, 0.2), 930, -9, peak=0)
place(sfx, sub, 952, -14)
place(sfx, swb, 1025, -12)
for fr in (1026, 1042, 1063):
    place(sfx, card, fr, -9)
place(sfx, cut(gnoise, 0.0, 0.25), 1096, -7, peak=0)
# K: the hangar opens into the drop
place(sfx, riser, 1133, -8)
place(sfx, boom, 1134, -7)
# L: Thiel, the title card
place(sfx, shutter, 1181, -16)
place(sfx, clicky, 1201, -10)
# N, O: Zuckerberg again, the page
place(sfx, whr, 1325, -13)
place(sfx, swb, 1357, -12)

sfx = limit(sfx, -3.0)
i, tp = lufs(sfx)
print(f"sfx  {i:.1f} LUFS, peak {tp:.1f} dBFS")

# ---------------------------------------------------------------- write, check the sum
mix = vo + mu + sfx
i, tp = lufs(mix)
if tp > -1.2:  # coincident peaks: trim all three tracks together, so the balance holds
    k = 10 ** ((-1.2 - tp) / 20)
    vo, mu, sfx, mix = vo * k, mu * k, sfx * k, mix * k
    print(f"trimmed every track {20 * np.log10(k):.1f} dB for the sum's peak")
save(os.path.join(AUD, "vo.m4a"), vo)
save(os.path.join(AUD, "music.m4a"), mu)
save(os.path.join(AUD, "sfx.m4a"), sfx)
save(os.path.join(AUD, "mix_check.wav"), mix)
i, tp = lufs(mix)
print(f"sum  {i:.1f} LUFS, true peak {tp:.1f} dBFS")
if tp > -1.0:
    print("WARNING: the sum peaks over -1 dBFS")
