"""Final BuffettFlow render: real motion blur, BuffettV2's finish plus soft lens edges, and the sound mix.
Every frame is rendered as exact sub-frames across a centred 180-degree shutter (scripts/subframes.mjs) and averaged
in float. The camera never stops, so the number of sub-frames follows how far the picture moves during the shutter:
the camera path (src/BuffettFlow/camera.json, the same PCHIP as board.ts) is sampled at the shutter's two ends and the
farthest-moving point of the frame sets the count, about one sub-frame per 5 px of smear (2 to 12).
Then each frame gets the finish (post_flow.py) and the averaged frames are written as 16-bit PNGs
(<work>/avg/f000.png ...) and encoded with public/buffett_flow/audio/mix.wav (scripts/buffett2/mix_flow.py).
usage (from remotion-video/): python3 -I scripts/buffett2/render_flow.py <bundle dir> <work dir> <out.mp4>
       [--frames A-B,C,...] [--workers 3] [--shutter 0.5] [--max-samples 12] [--draft] [--encode-only] [--plan]
--draft renders one sample per frame and skips nothing else (a quick look at the move); --plan prints the counts.
"""
import os, sys, subprocess, argparse, json, math
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
from post_flow import FRAMES, FPS, post  # noqa: E402
import flow_camera  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("bundle")
ap.add_argument("work")
ap.add_argument("out")
ap.add_argument("--frames", default=f"0-{FRAMES - 1}")
ap.add_argument("--workers", type=int, default=3)
ap.add_argument("--shutter", type=float, default=0.5)
ap.add_argument("--max-samples", type=int, default=12)
ap.add_argument("--chunk", type=int, default=12)
ap.add_argument("--draft", action="store_true")
ap.add_argument("--plan", action="store_true")
ap.add_argument("--encode-only", action="store_true")
ap.add_argument("--audio", default=os.path.join(ROOT, "public/buffett_flow/audio/mix.wav"))
a = ap.parse_args()


# ---- the camera (flow_camera.py: board.ts's camera without its hand-held wobble of a px or two) ----
def smear(f):
    """px the farthest-moving point of frame f travels while the shutter is open"""
    return flow_camera.smear(f, a.shutter)


def samples(f):
    if a.draft:
        return 1
    if f < 2:
        return 1  # black, fading up
    return int(min(a.max_samples, max(3, math.ceil(smear(f) / 5))))


raw = os.path.join(a.work, "raw")
avg = os.path.join(a.work, "avg")
os.makedirs(raw, exist_ok=True)
os.makedirs(avg, exist_ok=True)
want = []
for part in a.frames.split(","):  # "A-B" or "A", comma-separated
    lo, _, hi = part.partition("-")
    want += range(int(lo), int(hi or lo) + 1)
todo = [f for f in sorted(set(want)) if not os.path.exists(os.path.join(avg, f"f{f:03d}.png"))]
if a.plan:
    counts = [samples(f) for f in range(FRAMES)]
    print("sub-frames per frame:", " ".join(f"{f}:{c}" for f, c in enumerate(counts)))
    print("smear px (max):", f"{max(smear(f) for f in range(FRAMES)):.1f}", "total sub-frames:", sum(counts))
    sys.exit(0)


def start(chunk):
    """render a chunk's sub-frames with a few Chrome workers, balanced by sample count"""
    loads = [[] for _ in range(a.workers)]
    for f in sorted(chunk, key=samples, reverse=True):
        min(loads, key=lambda l: sum(samples(x) for x in l)).append(f)
    env = dict(os.environ, COMP="BuffettFlow", PROPS=json.dumps({"withAudio": False}))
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
        acc = img.astype(np.float32) if acc is None else acc + img
    img = post(acc / n, f)
    out = np.clip(img * 257.0 + 0.5, 0, 65535).astype(np.uint16)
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
dur = FRAMES / FPS
audio = ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] if os.path.exists(a.audio) else ["-map", "0:v"]
if not os.path.exists(a.audio):
    print(f"no {a.audio}: encoding without sound")
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(avg, "f%03d.png"), *audio,
     "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     "-movflags", "+faststart", "-t", f"{dur:.4f}", a.out],
    check=True,
)
print("wrote", a.out)
