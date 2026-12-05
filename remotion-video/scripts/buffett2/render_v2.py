"""Final BuffettV2 render: real motion blur, the reel's grain and halation, the voiceover.
Every frame is rendered as a few exact sub-frames across a centred 180-degree shutter (scripts/subframes.mjs) and
averaged in float. Scene choice and footage frames are picked with Math.round(t), so sub-frames never straddle a cut:
the blur only softens what moves inside a shot (the blooms dying away, the streaking word, the slow pushes).
Then each frame gets the reel's finish (post_v2.py: highlight shoulder, halation, 24p grain).
The averaged frames are written as 16-bit PNGs (<work>/avg/f000.png ...) and encoded with the voiceover (the first
8.53 s of public/buffett/audio/vo_full.mp3, compressed and limited to -16 LUFS, faded over the last 10 frames; also
written as <work>/vo.wav, which the HyperFrames project uses).
usage (from remotion-video/): python3 -I scripts/buffett2/render_v2.py <bundle dir> <work dir> <out.mp4>
       [--frames A-B,C,...] [--workers 3] [--shutter 0.5] [--encode-only]
"""
import os, sys, subprocess, argparse, json
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
from post_v2 import FRAMES, FPS, FLAT, post  # noqa: E402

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

BUSY = set(range(20, 37)) | set(range(55, 61)) | set(range(100, 105)) | set(range(115, 130)) | set(range(149, 156))


def samples(f):
    if f in FLAT:
        return 1  # black, burnt-out and cream flash frames do not move
    return 4 if f in BUSY else 3  # blooms and the streak change fastest


raw = os.path.join(a.work, "raw")
avg = os.path.join(a.work, "avg")
os.makedirs(raw, exist_ok=True)
os.makedirs(avg, exist_ok=True)
want = []
for part in a.frames.split(","):  # "A-B" or "A", comma-separated
    lo, _, hi = part.partition("-")
    want += range(int(lo), int(hi or lo) + 1)
todo = [f for f in sorted(set(want)) if not os.path.exists(os.path.join(avg, f"f{f:03d}.png"))]


def start(chunk):
    """render a chunk's sub-frames with a few Chrome workers, balanced by sample count"""
    loads = [[] for _ in range(a.workers)]
    for f in sorted(chunk, key=samples, reverse=True):
        min(loads, key=lambda l: sum(samples(x) for x in l)).append(f)
    env = dict(os.environ, COMP="BuffettV2", PROPS=json.dumps({"withAudio": False}))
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
vo = os.path.join(ROOT, "public/buffett/audio/vo_full.mp3")
# the voiceover at -16 LUFS: the clip sits at -25 LUFS with peaks at -3.6 dBTP, too peaky for a plain gain (and
# single-pass loudnorm lands ~2 LU low on a clip this short), so: a gentle compressor (3:1 above -24 dBFS), the gain
# measured to reach -16, a limiter holding the peaks under -2 dBFS, then measured again and corrected once
pre = f"atrim=0:{dur:.4f},asetpts=PTS-STARTPTS,acompressor=threshold=0.0631:ratio=3:attack=4:release=90:knee=4"
fade = f"afade=t=out:st={(FRAMES - 10) / FPS:.4f}:d={10 / FPS:.4f}"


def loudness(chain):
    err = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", vo, "-af", f"{chain},ebur128", "-f", "null", "-"], capture_output=True, text=True, check=True).stderr
    return float(err[err.rindex("I:") :].split()[1])


gain = -16 - loudness(f"{pre},{fade}")
chain = lambda g: f"{pre},volume={g:.2f}dB,alimiter=limit=0.794:attack=1.5:release=60:level=false,{fade}"
gain += -16 - loudness(chain(gain))
vo_wav = os.path.join(a.work, "vo.wav")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vo, "-af", f"{chain(gain)},aresample=48000", "-c:a", "pcm_s24le", vo_wav], check=True)
subprocess.run(
    ["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", os.path.join(avg, "f%03d.png"), "-i", vo_wav,
     "-map", "0:v", "-map", "1:a",
     "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     "-c:a", "aac", "-b:a", "320k", "-movflags", "+faststart", "-t", f"{dur:.4f}", a.out],
    check=True,
)
print("wrote", a.out)
