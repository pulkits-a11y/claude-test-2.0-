"""BuffettOracle3's voiceover: BuffettOracle's (public/buffett_oracle2/audio/vo.wav, 24-bit 48 kHz) with its pause after
"all time" cut, so "The Oracle of Omaha" follows straight on. PAUSE frames (src/BuffettOracle3/timing.ts: 11 at 30
fps, 0.367 s) are taken out of the silence between "time" and "The": from frame 97, where the tail of "time" is down to
about -45 dB, to 108, the room tone just before the breath into "The" (109). The join is a 20 ms equal-power crossfade
in that room tone. Whole frames are cut, so everything from "The" on keeps its place on the frame grid, PAUSE frames
earlier, and the gap from the end of "time" to "The" is about 0.13 s.
writes public/buffett_oracle3/audio/vo.wav (24-bit, 48 kHz, stereo, like its source)
usage (from remotion-video/): python3 -I scripts/oracle3/vo.py
"""
import os, re, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, "public/buffett_oracle2/audio/vo.wav")
OUT = os.path.join(ROOT, "public/buffett_oracle3/audio/vo.wav")
TIMING = open(os.path.join(ROOT, "src/BuffettOracle3/timing.ts")).read()
PAUSE = int(re.search(r"export const PAUSE = (\d+);", TIMING).group(1))
SR = 48000
CUT_FROM = 97  # the first 30 fps frame taken out
XFADE = 960  # samples (20 ms)

raw = subprocess.run(["ffmpeg", "-v", "error", "-i", SRC, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
a = np.frombuffer(raw, np.float32).reshape(-1, 2)
s0 = CUT_FROM * SR // 30
s1 = (CUT_FROM + PAUSE) * SR // 30
h = XFADE // 2
th = (np.arange(XFADE, dtype=np.float64) + 0.5) / XFADE * (np.pi / 2)
join = a[s0 - h : s0 + h] * np.cos(th)[:, None] + a[s1 - h : s1 + h] * np.sin(th)[:, None]
out = np.concatenate([a[: s0 - h], join.astype(np.float32), a[s1 + h :]])
os.makedirs(os.path.dirname(OUT), exist_ok=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-c:a", "pcm_s24le", OUT], input=out.tobytes(), check=True)
print(f"cut {PAUSE} frames ({(s1 - s0) / SR:.3f} s) at {s0 / SR:.3f} s: {len(a) / SR:.3f} s -> {len(out) / SR:.3f} s, wrote {OUT}")
