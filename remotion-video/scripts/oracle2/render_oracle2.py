"""Final BuffettOracle2 render: the reel's motion and finish, and the voiceover.
The reel's design canvas, its dive into the card and its collage screen are crisp: measured at 720p, the card's edges
stay 1-2 px sharp while it grows (12 px a frame) and while it dives in (up to 128 px a frame), and the screen bends away
without a smear; the smoothness is all in the ease-out. So frames 0-194 are rendered at their exact times, and only the
cash run (195-255) is averaged from two sub-frames across a centred 180-degree shutter (scripts/subframes.mjs) for its
drifting stills and footage.
The collage frames (111-164) get the reel's curved screen first (scripts/buffett/post_collage.py, the same screen as
BuffettOracle's, with the reel's light grey bezel); then every frame gets post_oracle2.py's finish and is written to
<work>/avg/f000.png ..., and the whole is encoded with public/buffett_oracle2/audio/vo.wav.
usage (from remotion-video/): python3 -I scripts/oracle2/render_oracle2.py <bundle dir> <work dir> <out.mp4>
       [--frames A-B,C,...] [--workers 3] [--shutter 0.5] [--draft] [--encode-only] [--plan]
"""
import os, sys, subprocess, argparse, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
sys.path.insert(0, os.path.join(ROOT, "scripts/buffett"))
from post_oracle2 import FRAMES, FPS, B_START, C_START, post  # noqa: E402
import post_collage  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("bundle")
ap.add_argument("work")
ap.add_argument("out")
ap.add_argument("--frames", default=f"0-{FRAMES - 1}")
ap.add_argument("--workers", type=int, default=3)
ap.add_argument("--shutter", type=float, default=0.5)
ap.add_argument("--chunk", type=int, default=12)
ap.add_argument("--draft", action="store_true")
ap.add_argument("--plan", action="store_true")
ap.add_argument("--encode-only", action="store_true")
ap.add_argument("--audio", default=os.path.join(ROOT, "public/buffett_oracle2/audio/vo.wav"))
a = ap.parse_args()


def samples(f):
    if a.draft:
        return 1
    return 2 if f >= 195 else 1  # see above: only the cash run is averaged


def sub_t(f, j, n):
    return f + ((j + 0.5) / n - 0.5) * a.shutter


raw = os.path.join(a.work, "raw")
avg = os.path.join(a.work, "avg")
os.makedirs(raw, exist_ok=True)
os.makedirs(avg, exist_ok=True)
want = []
for part in a.frames.split(","):
    lo, _, hi = part.partition("-")
    want += range(int(lo), int(hi or lo) + 1)
todo = [f for f in sorted(set(want)) if not os.path.exists(os.path.join(avg, f"f{f:03d}.png"))]
if a.plan:
    counts = [samples(f) for f in range(FRAMES)]
    print("sub-frames per frame:", " ".join(f"{f}:{c}" for f, c in enumerate(counts) if c > 1))
    print("total sub-frames:", sum(counts))
    sys.exit(0)


def start(chunk):
    loads = [[] for _ in range(a.workers)]
    for f in sorted(chunk, key=samples, reverse=True):
        min(loads, key=lambda l: sum(samples(x) for x in l)).append(f)
    env = dict(os.environ, COMP="BuffettOracle2", PROPS=json.dumps({"withAudio": False}))
    procs = []
    for l in loads:
        if l:
            spec = ",".join(f"{f}:{samples(f)}" for f in sorted(l))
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
        if B_START <= f < C_START:
            img = post_collage.process(img, sub_t(f, j, n), light=True)
        acc = img.astype(np.float32) if acc is None else acc + img
    out = np.clip(post(acc / n, f) + 0.5, 0, 255).astype(np.uint8)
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
audio = ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] if os.path.exists(a.audio) else ["-map", "0:v"]
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(avg, "f%03d.png"), *audio,
     "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     "-movflags", "+faststart", "-t", f"{FRAMES / FPS:.4f}", a.out],
    check=True,
)
print("wrote", a.out)
