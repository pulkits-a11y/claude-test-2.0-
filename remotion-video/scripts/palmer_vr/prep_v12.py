"""PalmerVR's opening (since v6): "His name is Palmer Luckey" as the user's own edit v12 cut it, its frames 550-592
(22.917-24.708 s at 24 fps: the silhouette flash, Palmer cut out and outlined in yellow over the showroom with "His name
is" and a huge "Palmer Luckey", its inverted and grey flashes, the grey "Palmer Luckey" card). The composition shows
frame 550 + floor(t * 24) for its first 1.8 s (camera.json "v12"), then flashes and cuts to the board at "At 17".

usage (from remotion-video/): python3 -I scripts/palmer_vr/prep_v12.py <palmer-luckey-v12.mp4>
writes public/palmer_vr/v12/f550.jpg ... f592.jpg (1920 x 1080)
"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
V12 = json.load(open(os.path.join(ROOT, "src/PalmerVR/camera.json")))["v12"]
OUT = os.path.join(ROOT, "public/palmer_vr/v12")
os.makedirs(OUT, exist_ok=True)
src = sys.argv[1]
a, b = V12["first"], V12["last"]
tmp = os.path.join(OUT, "tmp_%03d.jpg")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf", f"select='between(n\\,{a}\\,{b})'", "-vsync", "0",
                "-q:v", "2", tmp], check=True)
for i in range(b - a + 1):
    os.replace(os.path.join(OUT, f"tmp_{i + 1:03d}.jpg"), os.path.join(OUT, f"f{a + i}.jpg"))
print("wrote", b - a + 1, "frames to", OUT)
