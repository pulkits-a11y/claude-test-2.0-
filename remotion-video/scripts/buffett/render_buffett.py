"""Final BuffettOracle render with real motion blur.
Every frame is rendered as several exact sub-frames across a centred shutter (scripts/subframes.mjs, post=true), the
collage's sub-frames get their screen from post_collage.py at their own sub-frame time, and the sub-frames are averaged
into a 16-bit frame (public frames: <work>/avg/f000.png ...). Then the frames are encoded with the sound mix.
Fast moves (the card zoom, the curve-away, the loom out of the dark) get 16 samples, cuts' punch-ins and the tile build 8.
The shutter is 180 degrees (half a frame); the curve-away gets a shorter one, since the reel keeps those frames sharp.
usage (from remotion-video/): python3 -I scripts/buffett/render_buffett.py <bundle dir> <work dir> <out.mp4>
       [--frames A-B] [--workers 3] [--shutter 0.5] [--encode-only]
"""
import os, sys, subprocess, argparse, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from post_collage import process as screen  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(HERE))
FRAMES = 256
COLLAGE = range(111, 164)  # frames drawn by CollageBoard (t in [110.5, 163.5))

ap = argparse.ArgumentParser()
ap.add_argument("bundle")
ap.add_argument("work")
ap.add_argument("out")
ap.add_argument("--frames", default=f"0-{FRAMES - 1}")
ap.add_argument("--workers", type=int, default=3)
ap.add_argument("--shutter", type=float, default=0.5)
ap.add_argument("--chunk", type=int, default=12)
ap.add_argument("--encode-only", action="store_true")
a = ap.parse_args()


def samples(f):
    if 14 <= f <= 24 or 158 <= f <= 161 or 164 <= f <= 174:
        return 16  # the card zoom, the curve-away, the loom
    if 33 <= f <= 40 or 60 <= f <= 67 or 84 <= f <= 91 or 111 <= f <= 131:
        return 8  # punch-ins on the cuts, the tile build on its bending screen
    if 162 <= f <= 163 or f >= 251:
        return 2  # dark frames, TV static
    return 4


def shutter(f):
    return 0.35 if 159 <= f <= 161 else a.shutter


raw = os.path.join(a.work, "raw")
avg = os.path.join(a.work, "avg")
os.makedirs(raw, exist_ok=True)
os.makedirs(avg, exist_ok=True)
lo, hi = map(int, a.frames.split("-"))
todo = [f for f in range(lo, hi + 1) if not os.path.exists(os.path.join(avg, f"f{f:03d}.png"))]


def start(chunk):
    """render a chunk's sub-frames with a few Chrome workers, balanced by sample count"""
    loads = [[] for _ in range(a.workers)]
    for f in sorted(chunk, key=samples, reverse=True):
        min(loads, key=lambda l: sum(samples(x) for x in l)).append(f)
    env = dict(os.environ, COMP="BuffettOracle", PROPS=json.dumps({"post": True}))
    procs = []
    for l in loads:
        if l:
            spec = ",".join(f"{f}:{samples(f)}:{shutter(f)}" for f in sorted(l))
            procs.append(subprocess.Popen(["node", os.path.join(ROOT, "scripts/subframes.mjs"), raw, spec, a.bundle, str(a.shutter)], cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE))
    return procs


def finish(procs):
    for p in procs:
        err = p.communicate()[1].decode(errors="replace")
        if p.returncode:
            sys.exit(f"subframes worker failed:\n{err[-3000:]}")


def average(f):
    n = samples(f)
    acc = None
    for j in range(n):
        path = os.path.join(raw, f"f{f:03d}_s{j:02d}.png")
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            sys.exit(f"missing sub-frame {path}")
        if f in COLLAGE:
            img = screen(img, f + ((j + 0.5) / n - 0.5) * shutter(f))
        acc = img.astype(np.float32) if acc is None else acc + img
    out = np.clip(acc / n * 257.0 + 0.5, 0, 65535).astype(np.uint16)
    cv2.imwrite(os.path.join(avg, f"f{f:03d}.png"), out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    for j in range(n):
        os.remove(os.path.join(raw, f"f{f:03d}_s{j:02d}.png"))


if not a.encode_only and todo:
    chunks = [todo[i : i + a.chunk] for i in range(0, len(todo), a.chunk)]
    total = sum(samples(f) for f in todo)
    done = 0
    procs = start(chunks[0])
    for k, chunk in enumerate(chunks):
        finish(procs)
        procs = start(chunks[k + 1]) if k + 1 < len(chunks) else []  # the next chunk renders while this one averages
        for f in chunk:
            average(f)
        done += sum(samples(f) for f in chunk)
        print(f"frames {chunk[0]}-{chunk[-1]} done ({done}/{total} sub-frames)", flush=True)

missing = [f for f in range(FRAMES) if not os.path.exists(os.path.join(avg, f"f{f:03d}.png"))]
if missing:
    print(f"{len(missing)} frames not rendered yet (first {missing[0]}); not encoding")
    sys.exit(0)
audio = os.path.join(ROOT, "public/buffett/audio/mix.wav")
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(avg, "f%03d.png"), "-i", audio,
     "-map", "0:v", "-map", "1:a",
     "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-shortest", a.out],
    check=True,
)
print("wrote", a.out)
