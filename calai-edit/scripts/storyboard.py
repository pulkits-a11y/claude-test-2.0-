"""storyboard.py: draws storyboard/picks.txt as pages (storyboard/storyboard_N.jpg): four voiceover lines a page, four frames a line, first choice in yellow.
picks.txt: "m:ss.s | line", then "file@m:ss.s | what it shows" (the start of a name in raw/ is enough). Run from calai-edit/."""
import cv2, numpy as np, subprocess, glob, os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
W, H, PER = 464, 261, 4; font = lambda s, b=False: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf" % ("-Bold" if b else ""), s)
L = []
for l in open("storyboard/picks.txt"):
    a, b = [x.strip() for x in l.split(" | ", 1)]
    if "@" in a: L[-1][2].append((*a.split("@"), b))
    else: L.append((a, b, []))
def grab(p):
    n, t, _ = p; m, s = t.split(":"); f = sorted(glob.glob("raw/" + n + "*"))[0]
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(int(m) * 60 + float(s)), "-i", f, "-frames:v", "1", "-vf", f"scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x202020", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return Image.fromarray(np.frombuffer(b, np.uint8).reshape(H, W, 3))
with ThreadPoolExecutor(4) as ex: G = dict(zip([p for _, _, P in L for p in P], ex.map(grab, [p for _, _, P in L for p in P])))
for k in range(0, len(L), PER):
    S = L[k:k + PER]; R = H + 74; im = Image.new("RGB", (4 * (W + 10) + 10, len(S) * R + 10), (16, 16, 18)); d = ImageDraw.Draw(im)
    for i, (t, line, P) in enumerate(S):
        y = i * R + 8; d.text((10, y), t, font=font(18, True), fill=(255, 214, 64)); d.text((92, y), line, font=font(18, True), fill=(240, 240, 240))
        for j, p in enumerate(P):
            x = 10 + j * (W + 10); im.paste(G[p], (x, y + 28))
            if j == 0: d.rectangle((x - 2, y + 26, x + W + 1, y + 28 + H + 1), outline=(255, 214, 64), width=4)
            d.text((x, y + 32 + H), f"{p[0].split('_')[0] if p[0].startswith('reel') else p[0]} {p[1]}", font=font(13, True), fill=(150, 200, 255)); d.text((x, y + 48 + H), p[2], font=font(12), fill=(180, 180, 180))
    im.save(f"storyboard/storyboard_{k // PER + 1}.jpg", quality=86)
print(len(L), "lines,", len(G), "frames")
