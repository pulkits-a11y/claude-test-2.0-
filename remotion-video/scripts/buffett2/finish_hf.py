"""Finish a HyperFrames render of buffett-v2 the way render_v2.py finishes the Remotion render: every frame through
post_v2.post (highlight shoulder, halation, the reel's 24p grain), encoded with the same settings; the voiceover track
is copied as it is.
usage (from remotion-video/): python3 -I scripts/buffett2/finish_hf.py <hyperframes render.mp4> <out.mp4>
"""
import os, sys, subprocess
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
from post_v2 import FRAMES, FPS, post  # noqa: E402

src, out = sys.argv[1], sys.argv[2]
S = 1080
dec = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-i", src, "-map", "0:v", "-vf", "scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int",
     "-f", "rawvideo", "-pix_fmt", "bgr48le", "-"], stdout=subprocess.PIPE)
enc = subprocess.Popen(
    ["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr48le", "-s", f"{S}x{S}", "-r", str(FPS), "-i", "-", "-i", src,
     "-map", "0:v", "-map", "1:a",
     "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv",
     "-c:v", "libx264", "-preset", "slow", "-crf", "14", "-profile:v", "high", "-tune", "film",
     "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
     "-c:a", "copy", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
size = S * S * 3 * 2
f = 0
while True:
    buf = dec.stdout.read(size)
    if len(buf) < size:
        break
    img = np.frombuffer(buf, np.uint16).reshape(S, S, 3).astype(np.float32) / 257.0
    img = post(img, f)
    enc.stdin.write(np.clip(img * 257.0 + 0.5, 0, 65535).astype(np.uint16).tobytes())
    f += 1
enc.stdin.close()
if enc.wait() or dec.wait():
    sys.exit("ffmpeg failed")
if f != FRAMES:
    sys.exit(f"expected {FRAMES} frames, got {f}")
print("wrote", out)
