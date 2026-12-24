#!/usr/bin/env python3
"""Checks the finished film: every frame against the picture that belongs there (version 5 or renders/frames), the length of picture and sound, loudness, and the sound round each join.
usage: python3 -I scripts/check.py [film.mp4]"""
import os, subprocess, sys
import numpy as np
from concurrent.futures import ThreadPoolExecutor
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); F = sys.argv[1] if len(sys.argv) > 1 else "renders/kanye-west-film-v6.mp4"; W, H, SR = 160, 90, 48000
def small(args): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", *args, "-vf", f"scale={W}:{H}:flags=area", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout, np.uint8).reshape(-1, H, W).astype(np.int16)
def pcm(p): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "2", "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
with ThreadPoolExecutor(4) as ex: film, v5, png, a = [f.result() for f in (ex.submit(small, ["-i", F]), ex.submit(small, ["-i", "renders/v5.mp4"]), ex.submit(small, ["-framerate", "30", "-start_number", "0", "-i", "renders/frames/%03d.png"]), ex.submit(pcm, F))]
want = [("speech", v5, i // 2) for i in range(792)] + [("opening", png, min(289, int(i * 24 / 60 + 1e-6))) for i in range(725)] + [("lost", v5, 651 + i // 2) for i in range(166)] + [("album", png, 290 + i // 2) for i in range(504)] + [("rest", v5, 1056 + i // 2) for i in range(3554)]
print("frames", len(film), "wanted", len(want), "| pictures", len(png), "| sound", round(len(a) / SR, 3), "s, picture", round(len(film) / 60, 3), "s"); assert len(film) == len(want)
D = {}
for i, (n, S, k) in enumerate(want): D.setdefault(n, []).append((float(np.abs(film[i] - S[k]).mean()), i, k))
for n, L in D.items(): L.sort(reverse=True); print(f"{n:8} worst difference {L[0][0]:.2f} of 255 at frame {L[0][1]} (picture {L[0][2]}), typical {np.median([d for d, _, _ in L]):.2f}")
r = subprocess.run(["ffmpeg", "-hide_banner", "-i", F, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr.splitlines(); print("whole film:", [x.strip() for x in r if x.strip().startswith(("I:", "LRA:", "Peak:"))][-3:])
m = a.mean(1); db = lambda x: 20 * np.log10(np.sqrt((x ** 2).mean()) + 1e-6)
for n, t in (("speech / opening", 13.2), ("opening / lost", 13.2 + 725 / 60), ("lost / album", 13.2 + 891 / 60), ("album / rest", 13.2 + 1395 / 60)):
    i = round(t * SR); print(f"{n:17} {t:7.3f} s, dB every 20 ms:", " ".join(f"{db(m[i + int(q * SR):i + int((q + .02) * SR)]):.0f}" for q in np.arange(-.2, .2, .02)), "| step at the join", round(float(np.abs(np.diff(m[i - 200:i + 200])).max()), 3))
