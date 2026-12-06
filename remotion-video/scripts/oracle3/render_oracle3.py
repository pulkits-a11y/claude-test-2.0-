"""Final BuffettOracle3 render: motion blur where the picture moves fast inside a frame, the finish and the
voiceover, at 30 or 60 fps. The composition's times are 30 fps frames; at 60 fps every frame f is drawn twice, at f
and f + 0.5 (cuts, typing, the words' sweeps, flashes and inverts stay on f's two frames, smooth moves and whips step
at 60), and each output frame gets its own grain.
The push-in onto the typing's cursor (73.5-80) is averaged from sub-frames across a centred 180-degree shutter.
Everything else is rendered at its exact time, like the references: their cuts, typing, sweeps, flash, collage,
meeting and countdown are crisp from frame to frame (the whip pans are baked into the footage by
scripts/oracle3/prep_footage.py, the countdown's smear is post_oracle3.py's).
The title card (0-32), the glowing words (33-63, 111-164) and the countdown (195-255) are rendered twice: the picture
without the glowing type (layer "photo") and that type's coverage (layer "mask"); post_oracle3.py draws the fills, the
countdown's smear and the glow from the two. The typing (64-110) is drawn in the picture.
The collage frames (111-164) get BuffettOracle2's curved screen (scripts/buffett/post_collage.py with the reel's light
grey bezel) at BuffettOracle2's time, a quarter frame back (as Oracle.tsx's collage), and their words' coverage is
bent with it (post_collage.bend); then every frame gets post_oracle3.py's finish, is written to <work>/avg/f000.png ...
(f0000.png ... at 60 fps), and the whole is encoded with public/buffett_oracle2/audio/vo.wav (BuffettOracle's
voiceover).
usage (from remotion-video/): python3 -I scripts/oracle3/render_oracle3.py <bundle dir> <work dir> <out.mp4>
       [--fps 30|60] [--frames A-B,C,...] [--workers 3] [--draft] [--encode-only] [--plan]
       --frames are 30 fps frames (at 60 fps each one is two output frames)
"""
import os, sys, subprocess, argparse, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
sys.path.insert(0, os.path.join(ROOT, "scripts/buffett"))
from post_oracle3 import FRAMES, TYPE_START, B_START, M_START, CD_START, post  # noqa: E402
import post_collage  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("bundle")
ap.add_argument("work")
ap.add_argument("out")
ap.add_argument("--fps", type=int, default=30, choices=(30, 60))
ap.add_argument("--frames", default=f"0-{FRAMES - 1}")
ap.add_argument("--workers", type=int, default=3)
ap.add_argument("--chunk", type=int, default=12)
ap.add_argument("--draft", action="store_true")
ap.add_argument("--plan", action="store_true")
ap.add_argument("--encode-only", action="store_true")
ap.add_argument("--crf", type=float, default=None, help="x264 quality (default 14 at 30 fps, 10 at 60)")
ap.add_argument("--audio", default=os.path.join(ROOT, "public/buffett_oracle2/audio/vo.wav"))
a = ap.parse_args()

K = a.fps // 30  # output frames per composition frame
SHUTTER = 0.5 / K  # 180 degrees, in composition frames


def frame_of(J):
    return J // K


def offset_of(J):
    return (J % K) / K


PUSH = (73, 80)  # Greatest.tsx's push-in onto the cursor (73.5-80): the frames it moves on


def samples(J):
    """sub-frames averaged for output frame J: the push-in's, across a centred 180-degree shutter; one elsewhere"""
    f = frame_of(J)
    if a.draft or not PUSH[0] <= f <= PUSH[1]:
        return 1
    return (32 if 75 <= f <= 79 else 16) // K  # more where it moves fastest


def masked(J):
    """frames drawn from a second pass, layer "mask": the title's words, the glowing words ("was the", "greatest", "The
    Oracle of Omaha") and the countdown's number (the typing is drawn in the picture)"""
    f = frame_of(J)
    return f < TYPE_START or B_START <= f < M_START or f >= CD_START


def collage_t(t):
    """BuffettOracle2's time for BuffettOracle3's t on the collage: a quarter frame back, as Oracle.tsx draws it (BO2
    switches its frames at t + 0.5, BO3 at t + 0.25)"""
    return t - 0.25


def sub_t(J, j, n):
    t = frame_of(J) + offset_of(J)
    return t + ((j + 0.5) / n - 0.5) * SHUTTER if n > 1 else t


def raw_name(J, j):
    off = offset_of(J)
    tag = f"_h{round(off * 100)}" if off else ""
    return f"f{frame_of(J):03d}{tag}_s{j:02d}.png"


def avg_name(J):
    return f"f{J:04d}.png" if K > 1 else f"f{J:03d}.png"


raw = os.path.join(a.work, "raw")
rawmask = os.path.join(a.work, "rawmask")  # the glowing type's coverage (layer "mask")
avg = os.path.join(a.work, "avg")
os.makedirs(raw, exist_ok=True)
os.makedirs(rawmask, exist_ok=True)
os.makedirs(avg, exist_ok=True)
want = []
for part in a.frames.split(","):
    lo, _, hi = part.partition("-")
    for f in range(int(lo), int(hi or lo) + 1):
        want += [K * f + k for k in range(K)]
todo = [J for J in sorted(set(want)) if not os.path.exists(os.path.join(avg, avg_name(J)))]
if a.plan:
    counts = [samples(J) for J in range(FRAMES * K)]
    print("sub-frames per output frame:", " ".join(f"{J}:{c}" for J, c in enumerate(counts) if c > 1))
    print("total sub-frames:", sum(counts))
    sys.exit(0)


def spec(J, n):
    off = offset_of(J)
    return f"{frame_of(J)}:{n}:{SHUTTER}" + (f":{off}" if off else "")


def start(chunk):
    loads = [[] for _ in range(a.workers)]
    for J in sorted(chunk, key=samples, reverse=True):
        min(loads, key=lambda l: sum(samples(x) for x in l)).append(J)

    def run(out, specs, layer):
        env = dict(os.environ, COMP="BuffettOracle3", PROPS=json.dumps({"withAudio": False, "layer": layer}))
        return subprocess.Popen(["node", os.path.join(ROOT, "scripts/subframes.mjs"), out, specs, a.bundle, str(SHUTTER)], cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)

    procs = [run(raw, ",".join(spec(J, samples(J)) for J in sorted(l)), "photo") for l in loads if l]
    titles = [J for J in chunk if masked(J)]
    if titles:
        procs.append(run(rawmask, ",".join(spec(J, 1) for J in titles), "mask"))
    return procs


def finish(procs):
    for p in procs:
        err = p.communicate()[1].decode(errors="replace")
        if p.returncode:
            sys.exit(f"subframes worker failed:\n{err[-3000:]}")


def average(J):
    f = frame_of(J)
    n = samples(J)
    acc = None
    for j in range(n):
        path = os.path.join(raw, raw_name(J, j))
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            sys.exit(f"missing sub-frame {path}")
        if B_START <= f < M_START:
            img = post_collage.process(img, collage_t(sub_t(J, j, n)), light=True)
        acc = img.astype(np.float32) if acc is None else acc + img
    mask = None
    if masked(J):
        mpath = os.path.join(rawmask, raw_name(J, 0))
        mask = cv2.imread(mpath, cv2.IMREAD_COLOR)
        if mask is None:
            sys.exit(f"missing mask {mpath}")
        mask = mask.astype(np.float32)
        if B_START <= f < M_START:
            mask = post_collage.bend(mask, collage_t(sub_t(J, 0, 1)))  # the words on the curved screen
    out = np.clip(post(acc / n, f, mask, seed=J, t=sub_t(J, 0, 1)) + 0.5, 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(avg, avg_name(J)), out, [cv2.IMWRITE_PNG_COMPRESSION, 1])
    for j in range(n):
        os.remove(os.path.join(raw, raw_name(J, j)))
    if masked(J):
        os.remove(os.path.join(rawmask, raw_name(J, 0)))


if not a.encode_only and todo:
    chunks = [todo[i : i + a.chunk] for i in range(0, len(todo), a.chunk)]
    total = sum(samples(J) for J in todo)
    done = 0
    procs = start(chunks[0])
    for k, chunk in enumerate(chunks):
        finish(procs)
        procs = start(chunks[k + 1]) if k + 1 < len(chunks) else []  # the next chunk renders while this one averages
        for J in chunk:
            average(J)
        done += sum(samples(J) for J in chunk)
        print(f"output frames {chunk[0]}-{chunk[-1]} done ({done}/{total} sub-frames)", flush=True)

missing = [J for J in range(FRAMES * K) if not os.path.exists(os.path.join(avg, avg_name(J)))]
if missing:
    print(f"{len(missing)} frames not rendered yet (first {missing[0]}); not encoding")
    sys.exit(0)
crf = a.crf if a.crf is not None else (14 if K == 1 else 10)
audio = ["-i", a.audio, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "320k"] if os.path.exists(a.audio) else ["-map", "0:v"]
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-framerate", str(a.fps), "-i", os.path.join(avg, "f%04d.png" if K > 1 else "f%03d.png"), *audio,
     "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
     "-c:v", "libx264", "-preset", "slow", "-crf", str(crf), "-profile:v", "high", "-tune", "film",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     "-movflags", "+faststart", "-t", f"{FRAMES / 30:.4f}", a.out],
    check=True,
)
print("wrote", a.out)
