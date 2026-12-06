"""The car shot (35.000-35.800 of the user's video) without its burned word-by-word caption.

  python3 -I scripts/car_clean.py <buffett_v3a_60fps_r3.mp4> assets/car.mp4 [check.jpg]

Frame i is t = 34.8 + (i - 1) / 60. The caption "The same man" sits on the back seat (x 642-1157, y 725-800);
"The" appears at frame 17 (under the cut's white flash), "same" at 27 and "man" at 42. Every frame is aligned
to frame 40 by a homography fitted on the seat around the words (ECC, words masked). Each word's patch is the
median of the aligned frames from before it appeared (the flash frames 19-24 un-flashed first: the flash is
white laid over at a known opacity); "The" never shows a clean frame, so its patch is
filled smoothly from the seat around it. The patches go back into every frame through the word
masks (feathered) with grain like the shot's. Frames 13-24 (the flash) hold frame 25: the scene draws the flash.
"""
import subprocess, sys
import cv2
import numpy as np

V, OUT = sys.argv[1], sys.argv[2]
CHECK = sys.argv[3] if len(sys.argv) > 3 else None
SEG0, N = 34.8, 62
raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{SEG0}", "-i", V, "-frames:v", str(N), "-f", "rawvideo",
                      "-pix_fmt", "bgr24", "-"], capture_output=True, check=True).stdout
F = np.frombuffer(raw, np.uint8).reshape(-1, 1080, 1920, 3)
fr = lambda i: F[i - 1]
FLASH = {19: 0.253, 20: 0.187, 21: 0.124, 22: 0.078, 23: 0.034, 24: 0.005}   # white opacity (measured)


def unflash(i):
    img = fr(i).astype(np.float32)
    w = FLASH.get(i, 0.0)
    return ((img - 255 * w) / (1 - w)).clip(0, 255)


# ------------------------------------------------------------------ word masks (from frame 58, all words up)
def capmask(img, thr=205):
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    m = ((hsv[..., 2] > thr) & (hsv[..., 1] < 60)).astype(np.uint8)
    m[:700] = 0
    m[820:] = 0
    m[:, :630] = 0
    m[:, 1170:] = 0
    return cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))


WORDS = {"The": (630, 755, 17), "same": (755, 920, 27), "man": (920, 1170, 42)}   # x range, first frame

# ------------------------------------------------------------------ alignment to frame REF (seat around the words)
REF, sc = 40, 0.5
ROI = (560, 930, 420, 1400)                     # rows, cols the fit sees
allwords = cv2.dilate(capmask(fr(58)), np.ones((31, 31), np.uint8))


def small(img):
    g = cv2.cvtColor(img.astype(np.uint8), cv2.COLOR_BGR2GRAY)
    return cv2.resize(g, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA).astype(np.float32) / 255


emask = np.zeros((1080, 1920), np.uint8)
emask[ROI[0]:ROI[1], ROI[2]:ROI[3]] = 1
emask[allwords > 0] = 0
emask = cv2.resize(emask, None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST)
ref = small(unflash(REF))
Ssc = np.diag([1 / sc, 1 / sc, 1])
H = {REF: np.eye(3)}
for rng in (range(REF + 1, N + 1), range(REF - 1, 18, -1)):
    warp = np.eye(3, dtype=np.float32)
    for i in rng:
        _, warp = cv2.findTransformECC(ref, small(unflash(i)), warp, cv2.MOTION_HOMOGRAPHY,
                                       (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 300, 1e-7), emask, 5)
        H[i] = Ssc @ warp.astype(np.float64) @ np.linalg.inv(Ssc)    # frame REF coords -> frame i coords

# masks in REF coords: the union of each word's pixels over the frames where it is fully up
B0, B1 = 640, 880
mref = np.zeros((1080, 1920), np.uint8)
for i in range(52, N + 1):
    mref |= cv2.warpPerspective(capmask(fr(i)), H[i], (1920, 1080), flags=cv2.INTER_NEAREST | cv2.WARP_INVERSE_MAP)
mref = cv2.dilate(mref, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (17, 17)))


def to_ref(img, i):
    return cv2.warpPerspective(img, H[i], (1920, 1080), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                               borderMode=cv2.BORDER_REPLICATE)


plate = to_ref(unflash(REF), REF)
for name, (x0, x1, first) in WORDS.items():
    ok = [i for i in range(19, first - 1) if i in H]
    if len(ok) == 0:
        continue
    stack = np.stack([to_ref(unflash(i), i)[B0:B1, x0:x1] for i in ok])
    plate[B0:B1, x0:x1] = np.median(stack, 0)
    print(name, "from frames", ok[0], "-", ok[-1])

# "The": filled smoothly from the seat around it (normalised convolution, finest scale that reaches each pixel)
x0, x1, _ = WORDS["The"]
hole = np.zeros((1080, 1920), np.uint8)
hole[B0:B1, x0:x1] = mref[B0:B1, x0:x1]
known = (1 - cv2.dilate(mref, np.ones((5, 5), np.uint8)).clip(0, 1)).astype(np.float32)
fill = plate.copy()
todo = hole > 0
for sig in (4, 8, 14, 24, 40):
    num = cv2.GaussianBlur(plate * known[..., None], (0, 0), sig)
    den = cv2.GaussianBlur(known, (0, 0), sig)
    ok = todo & (den > 0.25)
    fill[ok] = (num[ok] / den[ok][:, None])
    todo &= ~ok
fill = cv2.GaussianBlur(fill, (0, 0), 2)                 # no seams between the scales
soft = cv2.GaussianBlur(cv2.dilate(hole, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 3)[..., None]
plate = plate * (1 - soft) + fill * soft

# ------------------------------------------------------------------ back into every frame
rng = np.random.default_rng(7)
mfeather = cv2.GaussianBlur(cv2.dilate(mref, np.ones((5, 5), np.uint8)).astype(np.float32), (0, 0), 3)
out = {}
for i in range(25, N + 1):
    img = fr(i).astype(np.float32)
    pw = cv2.warpPerspective(plate, H[i], (1920, 1080), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = cv2.warpPerspective(mfeather, H[i], (1920, 1080), flags=cv2.INTER_LINEAR)[..., None]
    g = cv2.GaussianBlur(rng.normal(0, 4.0, (1080, 1920)).astype(np.float32), (0, 0), 0.7)[..., None] * 1.6
    out[i] = (img * (1 - m) + (pw + g) * m).clip(0, 255).astype(np.uint8)

frames = [out[max(i, 25)] for i in range(13, 13 + 48)]          # 35.000 ... 35.783
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", "1920x1080", "-r", "60",
                      "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "12", "-pix_fmt", "yuv420p", "-g", "1",
                      "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
for f in frames:
    p.stdin.write(f.tobytes())
p.stdin.close()
p.wait()
if CHECK:
    rows = [np.hstack([fr(i)[620:860, 560:1260], out[i][620:860, 560:1260]]) for i in (26, 33, 45, 58)]
    cv2.imwrite(CHECK, np.vstack(rows))
print("car", len(frames), "frames")
