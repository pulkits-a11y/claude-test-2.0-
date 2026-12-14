"""PalmerOpen's sound: Palmer's line (public/palmer_open/audio/vo.wav, from scripts/palmer_open/prep.py) at about -16 LUFS,
coming in at 1.0 s, with effects on the picture's events, like the openings of the two reference reels:
- a bass riser under the whole montage, peaking into the voice;
- the shutter blur's cut (0.333 s): a scratchy vinyl whoosh with its loudest point on the cut (the carousel's own
  advice) and a deep boom;
- a camera shutter on the box flash, a glitch burst on the glitch frame;
- a reversed whoosh into a sub drop and a boom as the voice starts;
- whooshes on the cuts to the table (1.98 s) and back to Palmer (4.61 s);
- a low clicky hit on each company's name, harder ones on "all", "of", "them" as the names are struck, and a boom
  under "them".
The effects are Epidemic Sound files (kept out of the repo), named in <sfx dir> as: riser, vinyl_whoosh, boom_deep,
shutter_click, glitch, whoosh_rev, sub_drop, whoosh_dark, swish_bright, hit_clicky (.wav).
usage (from remotion-video/): python3 -I scripts/palmer_open/mix_audio.py <sfx dir> [out.wav]
"""
import argparse, os, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
ap = argparse.ArgumentParser()
ap.add_argument("sfx")
ap.add_argument("out", nargs="?", default=os.path.join(ROOT, "public/palmer_open/audio/mix.wav"))
a = ap.parse_args()

SR = 48000
DUR = 5.94
N = int(round(DUR * SR))


def load(path):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ar", str(SR), "-ac", "2", "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)


def lufs(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128", "-f", "null", "-"],
                       input=x.astype(np.float32).tobytes(), capture_output=True)
    lines = [ln for ln in r.stderr.decode().splitlines() if ln.strip().startswith("I:")]
    return float(lines[-1].split()[1])


mix = np.zeros((N, 2))
vo = load(os.path.join(ROOT, "public/palmer_open/audio/vo.wav"))
vo *= 10 ** ((-16 - lufs(vo)) / 20)
v0 = int(round(1.0 * SR))
mix[v0:v0 + len(vo)] += vo[:N - v0]


def place(name, at, gain_db, src=(0.0, None), fade_out=None):
    """Put <name>.wav at `at` seconds (the file's src window), gain in dB, an optional fade-out length (s) at its end."""
    x = load(os.path.join(a.sfx, name + ".wav"))
    s0 = int(round(src[0] * SR))
    s1 = len(x) if src[1] is None else int(round(src[1] * SR))
    x = x[s0:s1].copy()
    if fade_out:
        f = min(len(x), int(fade_out * SR))
        x[-f:] *= np.linspace(1, 0, f)[:, None] ** 2
    i = int(round(at * SR))
    if i < 0:
        x, i = x[-i:], 0
    j = min(N, i + len(x))
    mix[i:j] += x[:j - i] * 10 ** (gain_db / 20)


CUT1, Q1, TABLE, Q3 = 1 / 3, 1.0, 1.98, 4.61
place("riser", 0.05, -1)                                         # peaks at 0.85 s, into the voice
place("vinyl_whoosh", CUT1 - 0.35, -4, src=(0.0, 1.0))           # its loudest point (0.35 s in) on the cut
place("boom_deep", CUT1 - 0.10, -9, fade_out=0.8)
place("shutter_click", 2 / 3 - 0.20, -11)                        # the box flash
place("glitch", 0.765, -9, src=(0.88, 1.05))                     # the glitch frame
place("whoosh_rev", Q1 - 0.50, -6)                               # into the voice
place("sub_drop", Q1 - 0.32, -9, fade_out=1.2)
place("boom_deep", Q1 - 0.10, -11, fade_out=1.0)
place("whoosh_dark", TABLE - 0.20, -11)                          # to the table
for t0 in (2.06, 3.10, 4.16):                                    # each company's name
    place("hit_clicky", t0 - 0.05, -17, fade_out=0.35, src=(0.0, 0.6))
place("swish_bright", Q3 - 0.50, -12)                            # back to Palmer: "we beat"
place("boom_deep", Q3 - 0.10, -15, fade_out=0.6)
for t0, g in ((5.14, -12), (5.40, -12), (5.61, -9)):             # the strikes on "all", "of", "them"
    place("hit_clicky", t0 - 0.05, g, fade_out=0.3, src=(0.0, 0.5))
place("boom_deep", 5.61 - 0.10, -8)

peak = np.abs(mix).max()
if peak > 0.89:  # -1 dBFS
    mix *= 0.89 / peak
os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
pcm = (np.clip(mix, -1, 1) * 32767).round().astype("<i2")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le", "-ar", str(SR), "-ac", "2", "-i", "-", a.out], input=pcm.tobytes(), check=True)
print("wrote", a.out, f"{DUR} s, peak {20 * np.log10(np.abs(mix).max()):.1f} dBFS, integrated {lufs(mix):.1f} LUFS")
