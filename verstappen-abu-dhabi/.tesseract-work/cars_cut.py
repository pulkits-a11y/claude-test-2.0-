"""Car cut-outs C01-C05 for the TOPDOWN scenes, from the B14 race feed (high crane at Turn 5).

None of B14's frames is truly top-down: these are the steepest (about 50-60 degrees), noses toward
the camera. B14 has no overhead Piastri, so C05 uses a McLaren from the same replay (papaya, number
unreadable at this size). Writes cutouts.json["cars"] and a preview sheet.
usage: python3 cars_cut.py [--preview OUT.jpg]
"""
import json, math, os, subprocess, sys
import cv2, numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cutout import trace

ROOT = "/home/user/claude-test-2.0-/verstappen-abu-dhabi"
CUT = os.path.join(ROOT, "cutouts")
B14 = os.path.join(ROOT, "broll", "B14.mp4")

# key: (name, source time, box, heading: degrees the nose points, 0 = up, clockwise positive)
CARS = {
    "max": ("C01", 447.61, (1000, 270, 1220, 465), 175),  # Max RB22, lap 49 vs Antonelli, nose down, 5 deg right
    "rus": ("C02", 594.20, (1050, 304, 1390, 550), 180),  # Russell #63 (name graphic), replay
    "ant": ("C03", 447.61, (735, 215, 925, 400), 180),    # Antonelli #12 (ANT vs VER battle)
    "nor": ("C04", 594.20, (690, 280, 1040, 516), 180),   # Norris #1 (name graphic), replay
    "pia": ("C05", 595.70, (610, 170, 930, 450), 180),    # stand-in: a McLaren from the same replay
}


# GrabCut takes the grey tarmac with Max's dark car, so his outline is drawn by hand (source px).
OUTLINES = {"max": [(1032, 272), (1140, 272), (1142, 296), (1150, 306), (1190, 306), (1194, 330), (1192, 372),
                    (1180, 380), (1192, 392), (1220, 398), (1224, 440), (1196, 448), (1196, 462), (1040, 462),
                    (1040, 450), (1024, 447), (1020, 420), (1022, 388), (1040, 382), (1002, 378), (998, 340),
                    (1002, 308), (1040, 306), (1035, 296)]}


def drop_white(frame, pts, eps=1.2):
    """Remove white run-off / kerb that GrabCut kept: bright, unsaturated pixels, then keep the biggest piece."""
    img = cv2.imread(frame)
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    white = ((hsv[..., 2] > 170) & (hsv[..., 1] < 60)) | ((hsv[..., 2] > 150) & (hsv[..., 0] > 160))  # white, pink kerb
    m[white] = 0
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7))
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, k, iterations=2)
    m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, k, iterations=2)
    cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = cv2.approxPolyDP(max(cnts, key=cv2.contourArea), eps, True)
    return [(float(p[0][0]), float(p[0][1])) for p in c]


WHITE_FIX = {"pia"}


def grab(t, out):
    if not os.path.exists(out):
        subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", B14, "-frames:v", "1",
                               "-q:v", "1", out])


def measure(pts, heading):
    h = math.radians(heading)
    d = np.array([math.sin(h), -math.cos(h)])
    n = np.array([math.cos(h), math.sin(h)])
    p = np.array(pts, float)
    a, b = p @ d, p @ n
    mid = (a.min() + a.max()) / 2 * d + (b.min() + b.max()) / 2 * n
    return float(mid[0]), float(mid[1]), float(a.max() - a.min())


def main():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cutouts.json")
    data = json.load(open(path))
    cars, tiles = {}, []
    for key, (cid, t, box, heading) in CARS.items():
        frame = os.path.join(CUT, f"{cid}_B14_{t:.2f}.jpg")
        grab(t, frame)
        pts = OUTLINES[key] if key in OUTLINES else trace(frame, box)[1]
        if key in WHITE_FIX:
            pts = drop_white(frame, pts)
        cx, cy, length = measure(pts, heading)
        cars[key] = {"id": cid, "frame": frame, "src_t": t, "box": list(box), "mask": pts,
                     "cx": round(cx, 1), "cy": round(cy, 1), "length": round(length, 1), "heading": heading}
        if "--preview" in sys.argv:
            img = cv2.imread(frame)
            m = np.zeros(img.shape[:2], np.uint8)
            cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
            x0, y0, x1, y1 = box
            al = m[y0:y1, x0:x1, None] / 255.0
            bg = np.zeros_like(img[y0:y1, x0:x1]); bg[:] = (255, 0, 255)
            tile = (img[y0:y1, x0:x1] * al + bg * (1 - al)).astype(np.uint8)
            tile = cv2.resize(tile, (300, int(300 * (y1 - y0) / (x1 - x0))))
            tiles.append(cv2.copyMakeBorder(tile, 0, 320 - tile.shape[0], 0, 4, cv2.BORDER_CONSTANT))
        print(key, cid, len(pts), "pts", "length", round(length), "c", round(cx), round(cy))
    data["cars"] = cars
    json.dump(data, open(path, "w"), indent=1)
    if tiles:
        cv2.imwrite(sys.argv[sys.argv.index("--preview") + 1], np.hstack(tiles))


if __name__ == "__main__":
    main()
