"""Final BuffettOracle3 render: motion blur where things move inside a frame, the finish, and the voiceover.
The title card (0-32) is rendered twice, unblurred like the reel's (it steps on the reel's 24 fps frames): the card
without its words (layer "photo") and the words' coverage (layer "mask"); post_oracle3.py draws the words' fills and
glow from the two. The whip away from the typed words (81-83, many sub-frames: it moves up to ~1000 px a frame) and
the article's fast first drift (84-95) are averaged from sub-frames across a centred 180-degree shutter. Everything
else is rendered at its exact time: the reel's cuts, typing, flash, collage and meeting are crisp from frame to frame
(their whip pans are baked into the footage by scripts/oracle3/prep_footage.py).
The collage frames (111-164) get BuffettOracle2's curved screen on each sub-frame (scripts/buffett/post_collage.py with
the reel's light grey bezel); then every frame gets post_oracle3.py's finish, is written to <work>/avg/f000.png ...,
and the whole is encoded with public/buffett_oracle2/audio/vo.wav (BuffettOracle's voiceover).
usage (from remotion-video/): python3 -I scripts/oracle3/render_oracle3.py <bundle dir> <work dir> <out.mp4>
       [--frames A-B,C,...] [--workers 3] [--shutter 0.5] [--draft] [--encode-only] [--plan]
"""
import os, sys, subprocess, argparse, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
sys.path.insert(0, os.path.join(ROOT, "scripts/buffett"))
from post_oracle3 import FRAMES, FPS, G_START, B_START, M_START, post  # noqa: E402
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
    if a.draft or f < G_START:
        return 1  # the title card steps unblurred, like the reel's
    if 81 <= f <= 83:
        return 12  # the whip away from the typed words
    if 84 <= f <= 89:
        return 4  # the article's first drift (~75 px a frame)
    if 90 <= f <= 95:
        return 2
    return 1


def sub_t(f, j, n):
    return f + ((j + 0.5) / n - 0.5) * a.shutter if n > 1 else float(f)


raw = os.path.join(a.work, "raw")
rawmask = os.path.join(a.work, "rawmask")  # the title words' coverage (Title.tsx's layer "mask")
avg = os.path.join(a.work, "avg")
os.makedirs(raw, exist_ok=True)
os.makedirs(rawmask, exist_ok=True)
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
    def run(out, spec, layer):
        env = dict(os.environ, COMP="BuffettOracle3", PROPS=json.dumps({"withAudio": False, "layer": layer}))
        return subprocess.Popen(["node", os.path.join(ROOT, "scripts/subframes.mjs"), out, spec, a.bundle, str(a.shutter)], cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    procs = [run(raw, ",".join(f"{f}:{samples(f)}" for f in sorted(l)), "photo") for l in loads if l]
    titles = [f for f in chunk if f < G_START]
    if titles:
        procs.append(run(rawmask, ",".join(f"{f}:1" for f in titles), "mask"))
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
        if B_START <= f < M_START:
            img = post_collage.process(img, sub_t(f, j, n), light=True)
        acc = img.astype(np.float32) if acc is None else acc + img
    mask = None
    if f < G_START:
        mpath = os.path.join(rawmask, f"f{f:03d}_s00.png")
        mask = cv2.imread(mpath, cv2.IMREAD_COLOR)
        if mask is None:
            sys.exit(f"missing title mask {mpath}")
        mask = mask.astype(np.float32)
    out = np.clip(post(acc / n, f, mask) + 0.5, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(avg, f"f{f:03d}.png"), out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    for j in range(n):
        os.remove(os.path.join(raw, f"f{f:03d}_s{j:02d}.png"))
    if f < G_START:
        os.remove(os.path.join(rawmask, f"f{f:03d}_s00.png"))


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
