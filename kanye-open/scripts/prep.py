#!/usr/bin/env python3
"""Cuts every picture of the Kanye West opening from the raw clips (kanye-edit/raw).

    python3 -I scripts/prep.py <kanye-edit/raw> <isnet-general-use.onnx> [group ...]

groups: seq wall cut board photos (default: all)
Writes assets/seq/<name>/NN.webp and assets/img/*.webp (cutouts keep their alpha).
"""
import glob, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
import cv2
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW, ISNET = sys.argv[1], sys.argv[2]
GROUPS = sys.argv[3:] or ["seq", "wall", "cut", "board", "photos"]
SEQ, IMG = os.path.join(HERE, "assets/seq"), os.path.join(HERE, "assets/img")
cv2.setNumThreads(1)


def src(name):
    hits = sorted(glob.glob(os.path.join(RAW, "**", name + "*"), recursive=True))
    hits = [h for h in hits if h.lower().endswith((".mp4", ".mkv", ".mov", ".webm"))]
    assert hits, name
    return hits[0]


def sec(t):
    if isinstance(t, str):
        p = [float(x) for x in t.split(":")]
        return p[0] * 60 + p[1] if len(p) == 2 else p[0]
    return float(t)


def grab(name, t, n=1, fps=24, speed=1.0, vf=""):
    """n frames from t at fps, as BGR arrays."""
    f = src(name)
    w, h = map(int, subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                                    "-of", "csv=p=0", f], capture_output=True, text=True).stdout.strip().strip(",").split(",")[:2])
    flt = f"setpts=PTS/{speed},fps={fps}" + ("," + vf if vf else "")
    r = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-ss", f"{sec(t):.3f}", "-i", f, "-an", "-vf", flt, "-frames:v", str(n),
                        "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    a = a[: len(a) // (w * h * 3) * (w * h * 3)].reshape(-1, h, w, 3)
    assert len(a), (name, t, r.stderr[-300:])
    return [x.copy() for x in a]


def crop(im, box, size):
    """box = cx, cy, w (fractions of the frame's width / height / width); aspect from size."""
    H, W = im.shape[:2]
    cx, cy, w = box
    w *= W
    h = w * size[1] / size[0]
    x = min(max(cx * W - w / 2, 0), W - w)
    y = min(max(cy * H - h / 2, 0), H - h)
    M = np.float32([[size[0] / w, 0, -x * size[0] / w], [0, size[1] / h, -y * size[1] / h]])
    if w > size[0]:
        im = cv2.resize(im[int(y):int(y + h) + 1, int(x):int(x + w) + 1], size, interpolation=cv2.INTER_AREA)
        return im
    return cv2.warpAffine(im, M, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def save(path, im, q=84):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    cv2.imwrite(path, im, [cv2.IMWRITE_WEBP_QUALITY, q])


# ---- full-frame sequences: name, clip, time, frames, fps, speed, crop box, size
FULL = [
    ("crouch", "reel11", 14.4, 4, 24, 1, (.5, .5, 1), (1440, 1080)),
    ("teeth", "reel01", 6.4, 4, 24, 1, (.5, .52, 1), (1600, 900)),
    ("jay", "doc_rise", "54:27", 12, 24, 1, (.52, .45, .8), (1600, 900)),
    ("fire", "reel01", 27.0, 8, 24, 1, (.5, .4, 1), (1600, 900)),
    ("spiral", "forbes_yeezy_process", "1:50", 16, 24, 1, (.555, .47, .62), (1600, 900)),
    ("c1", "reel09", 4.8, 6, 24, 1, (.5, .5, 1), (1600, 900)),
    ("c2", "reel09", 19.8, 6, 24, 1, (.5, .5, 1), (1600, 900)),
    ("c3", "reel01", 23.0, 6, 24, 1, (.5, .5, 1), (1600, 900)),
    ("c4", "reel08", 8.4, 6, 24, 1, (.5, .5, 1), (1600, 900)),
    ("c5", "reel12", 16.2, 6, 24, 1, (.5, .55, 1), (1600, 900)),
    ("speech", "edit_i_guess", 43.9, 12, 24, 1, (.5, .3, .72), (1280, 720)),
    ("q0", "reel09", 12.4, 14, 12, 1, (.5, .46, 1), (960, 540)),
    ("q1", "reel08", 8.0, 14, 12, 1, (.5, .46, 1), (960, 540)),
    ("q2", "reel01", 27.4, 14, 12, 1, (.5, .46, 1), (960, 540)),
    ("q3", "reel03", 45.0, 14, 12, 1, (.5, .46, 1), (960, 540)),
    ("beat", "x17", 127.6, 36, 30, .5, (.47, .55, .94), (1600, 900)),
]
# ---- the wall of concert screens (and scene B's tiles)
WALL = [
    ("reel09", 4.0), ("reel01", 12.3), ("reel09", 12.4), ("reel03", 44.6), ("reel11", 0.4), ("reel08", 24.0), ("reel11", 28.0),
    ("reel12", 21.0), ("reel01", 24.9), ("reel09", 24.8), ("doc_rise", "140:59.5"), ("reel08", 8.0), ("reel03", 45.0), ("reel11", 40.3),
    ("reel12", 15.6), ("reel01", 5.6), ("doc_rise", "53:41"), ("doc_rise", "61:56"), ("doc_rise", "54:08.6"), ("scene_pack", 229.6),
    ("doc_kanye_fashion", "31:31.3"), ("reel09", 19.6), ("reel01", 27.4), ("ye_returns", 10.8),
]


def do_seq():
    def one(s):
        name, clip, t, n, fps, sp, box, size = s
        for i, f in enumerate(grab(clip, t, n, fps, sp)):
            save(f"{SEQ}/{name}/{i:02d}.webp", crop(f, box, size))
        return name
    with ThreadPoolExecutor(4) as ex:
        print("seq", list(ex.map(one, FULL)))


def do_wall():
    def one(a):
        i, (clip, t) = a
        for j, f in enumerate(grab(clip, t, 16, 12, 1)):
            box = {"ye_returns": (.5, .36, .7), "doc_rise": (.55, .56, .82)}.get(clip, (.5, .46, .94))
            save(f"{SEQ}/w{i:02d}/{j:02d}.webp", crop(f, box, (480, 270)), 78)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, enumerate(WALL)))
    print("wall", len(WALL))


_s = None


def matte(im):
    global _s
    import onnxruntime as ort
    if _s is None:
        o = ort.SessionOptions(); o.intra_op_num_threads = 4
        _s = ort.InferenceSession(ISNET, o, providers=["CPUExecutionProvider"])
    x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA)[:, :, ::-1].astype(np.float32) / 255 - .5
    y = _s.run(None, {_s.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
    y = np.clip((y - y.min()) / (np.ptp(y) + 1e-6), 0, 1)
    return cv2.resize(y, (im.shape[1], im.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)


def biggest(a, n=1):
    k, lab, st, _ = cv2.connectedComponentsWithStats((a > .5).astype(np.uint8))
    keep = np.argsort(-st[1:, 4])[:n] + 1
    m = cv2.dilate(np.isin(lab, keep).astype(np.uint8), np.ones((9, 9), np.uint8))
    return a * m


def rgba(im, a):
    return np.dstack([im, (np.clip(a * 1.15 - .08, 0, 1) * 255).astype(np.uint8)])


def gcut(f, a, fg=(), bg=(), maybe=(), region=None, it=4):
    """GrabCut started from the matte a, with hand-placed seeds: polylines (points, width) or filled polygons (points, 0)."""
    m = np.where(a > .85, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    if region is not None:
        r = np.zeros(m.shape, np.uint8)
        cv2.fillPoly(r, [np.int32(region)], 1)
        m[r == 0] = cv2.GC_BGD
    for seeds, v in ((maybe, cv2.GC_PR_FGD), (bg, cv2.GC_BGD), (fg, cv2.GC_FGD)):
        for pts, w in seeds:
            z = np.zeros(m.shape, np.uint8)
            cv2.polylines(z, [np.int32(pts)], False, 1, w) if w else cv2.fillPoly(z, [np.int32(pts)], 1)
            m[z > 0] = v
    cv2.grabCut(f, m, None, np.zeros((1, 65)), np.zeros((1, 65)), it, cv2.GC_INIT_WITH_MASK)
    g = biggest(((m == 1) | (m == 3)).astype(np.float32))
    g = cv2.morphologyEx(g, cv2.MORPH_OPEN, np.ones((3, 3)))
    return cv2.GaussianBlur(g, (0, 0), 1.1)


def do_cut():
    # him at the microphone, turned to face right, on a sticker's rough cut; the microphone kept by its rim light
    for i, f in enumerate(grab("doc_rise", "61:54.4", 20, 24)[4:16]):
        lift = np.clip((f / 255.) ** .5 * 255, 0, 255).astype(np.uint8)[:, ::-1][:, :1300]
        a = biggest(matte(lift))
        a = cv2.morphologyEx(a, cv2.MORPH_CLOSE, cv2.getStructuringElement(2, (41, 41)))
        mic = np.zeros(lift.shape[:2], np.float32)
        cv2.fillPoly(mic, [np.int32([(826, 500), (838, 425), (862, 410), (1016, 436), (1048, 470), (1160, 512), (1238, 540), (1236, 572), (1150, 566),
                                     (1040, 548), (985, 556), (850, 540)])], 1.)
        mic = cv2.GaussianBlur(mic, (0, 0), 2)
        save(f"{SEQ}/rap/{i:02d}.webp", rgba(lift, np.maximum(a, mic)), 86)
    # the Grammys held up (the channel's mark painted out where it crosses the horn)
    f = grab("doc_how_built", "2:51")[0]
    t = np.zeros(f.shape[:2], np.uint8)
    t[14:100, 1552:1836] = (f[14:100, 1552:1836].min(2) > 170) * 255
    f = cv2.inpaint(f, cv2.dilate(t, np.ones((7, 7), np.uint8)), 7, cv2.INPAINT_TELEA)
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
    blue = (hsv[..., 0] > 98) & (hsv[..., 0] < 128) & (hsv[..., 1] > 90) & (hsv[..., 2] < 150)
    a = np.where(blue, 0, 1).astype(np.float32)
    region = [(240, 0), (700, 0), (680, 330), (560, 420), (640, 700), (840, 760), (850, 560), (1070, 560), (1075, 740), (1300, 700),
              (1560, 520), (1560, 40), (1830, 40), (1810, 330), (1770, 560), (1560, 760), (1420, 1080), (560, 1080), (420, 900), (270, 480), (230, 150)]
    a = gcut(f, a, fg=[([(902, 650), (916, 592), (950, 570), (1010, 572), (1046, 602), (1058, 680), (1046, 800), (892, 800), (888, 700)], 0)], region=region)
    save(f"{IMG}/grammys.webp", rgba(f, a), 90)
    # the two of them, arms out
    f = grab("scene_pack", 229.5)[0]
    a = gcut(f, matte(f), fg=[([(96, 360), (190, 365), (290, 350), (390, 352)], 16), ([(850, 345), (930, 352), (1010, 350), (1060, 330)], 14)],
             maybe=[([(70, 362), (400, 350)], 44), ([(820, 345), (1080, 326)], 44)],
             region=[(50, 335), (430, 318), (446, 250), (455, 196), (560, 196), (590, 285), (640, 262), (725, 270), (760, 325), (1080, 298), (1085, 372),
                     (825, 392), (850, 560), (850, 720), (330, 720), (335, 600), (440, 400), (50, 390)])
    save(f"{IMG}/two_cut.webp", rgba(f, a), 90)
    # Yeezys on white and on the green set
    for i, (c, t) in enumerate([("doc_kanye_fashion", "30:31"), ("doc_kanye_fashion", "34:49.7"), ("doc_kanye_fashion", "38:03.5"),
                                ("doc_kanye_fashion", "38:04.5"), ("doc_kanye_fashion", "38:05.5"), ("yeezy700", 16.1)]):
        f = grab(c, t)[0]
        a = biggest(matte(f))
        ys, xs = np.where(a > .3)
        x0, x1, y0, y1 = max(xs.min() - 6, 0), xs.max() + 6, max(ys.min() - 6, 0), ys.max() + 6
        out = rgba(f, a)[y0:y1, x0:x1]
        k = 1000 / out.shape[1]
        save(f"{IMG}/shoe{i}.webp", cv2.resize(out, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC), 88)
    # scene B: the empty office and him in it
    f = grab("x17", 108.8, 1, 30)[0]
    a = gcut(f, biggest(matte(f)), fg=[([(862, 508), (868, 474), (890, 456), (918, 450), (948, 458), (966, 478), (972, 508)], 0), ([(800, 905), (985, 905), (960, 1080), (800, 1080)], 0)],
             maybe=[([(770, 880), (1000, 880), (985, 1080), (775, 1080)], 0)],
             region=[(700, 560), (850, 520), (858, 470), (888, 448), (920, 443), (952, 450), (976, 472), (985, 510), (1110, 620), (1110, 960), (1004, 940), (985, 1080), (770, 1080), (700, 960)])
    save(f"{IMG}/office.webp", f, 92)
    save(f"{IMG}/office_man.webp", rgba(f, a), 92)
    print("cut")


def warp(im, quad, size, k):
    q = np.float32(quad) * k
    M = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [size[0], 0], [size[0], size[1]], [0, size[1]]]))
    return cv2.warpPerspective(im, M, size, flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def do_board():
    k = 1622 / 480
    Q = {"xray": (28.5, [(172, 108), (367, 22), (474, 222), (272, 316)], (640, 700)),
         "glasses": (33, [(94, 22), (350, 88), (287, 318), (26, 262)], (640, 640)),
         "shut": (71, [(101, 25), (417, 12), (432, 315), (96, 318)], (700, 700)),
         "kweli": (60, [(151, 68), (374, 26), (428, 256), (203, 304)], (640, 700)),
         "dentist": (40.5, [(125, 45), (388, 38), (398, 285), (141, 286)], (700, 660))}
    for n, (t, q, size) in Q.items():
        f = cv2.fastNlMeansDenoisingColored(grab("through_the_wire_b", t)[0], None, 3, 6, 5, 11)
        save(f"{IMG}/pol_{n}.webp", warp(f, q, size, k), 90)
    f = grab("through_the_wire_b", 52.8)[0]
    save(f"{IMG}/pol_film.webp", f[60:1060], 90)
    # cork: grain and flecks in the music video board's own orange
    r = np.random.default_rng(4)
    H, W = 1080, 1920
    n = sum(cv2.resize(r.normal(size=(H // s + 1, W // s + 1)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * w
            for s, w in ((2, 13), (5, 14), (14, 9), (70, 9), (300, 9)))
    fl = cv2.resize(r.normal(size=(H // 4, W // 4)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
    n -= 46 * np.clip(fl - 1.7, 0, 1.2)
    base = np.array([30, 88, 176], np.float32)
    cork = np.clip(base[None, None] * (1 + n[..., None] / 105), 0, 255).astype(np.uint8)
    save(f"{IMG}/cork.webp", cork, 86)
    print("board")


def do_photos():
    P = (900, 955)
    L = [("p0", "reel01", 6.1, (.5, .5, .7)), ("p1", "doc_rise", "36:37.5", (.52, .5, .49)), ("p2", "scene_pack", 91, (.52, .5, .5)),
         ("p3", "bbc", 24.6, (.5, .5, .53)), ("p4", "doc_rise", "9:50", (.57, .5, .5)), ("p5", "reel04", 14.4, (.5, .5, .52)),
         ("p6", "doc_kanye_fashion", "11:28", (.5, .5, .5))]
    for n, c, t, b in L:
        g = cv2.cvtColor(crop(grab(c, t)[0], b, P), cv2.COLOR_BGR2GRAY)
        lo, hi = np.percentile(g, (1, 99.3))
        g = np.clip((g.astype(np.float32) - lo) / (hi - lo), 0, 1)
        g = np.clip(.5 + (g - .5) * 1.18, 0, 1) ** .95
        save(f"{IMG}/{n}.webp", cv2.cvtColor((g * 255).astype(np.uint8), cv2.COLOR_GRAY2BGR), 84)
    # the name's portrait: him moved right of centre, his dark background carried on to the left
    f = grab("doc_incredible", "1:14")[0]
    save(f"{IMG}/portrait.webp", f, 92)
    # the two of them, before
    f = grab("doc_incredible", "3:38.4")[0]
    save(f"{IMG}/duo.webp", f[20:884, 193:1729], 90)
    f = grab("doc_how_built", "2:51")[0]
    save(f"{IMG}/win.webp", f, 88)
    f = grab("doc_incredible", "4:53.0")[0]
    save(f"{IMG}/cover.webp", f[34:812, 568:1348], 90)
    f = grab("doc_how_built", "2:49.5")[0]
    save(f"{IMG}/plaque.webp", crop(f, (.42, .6, .62), (1280, 720)), 86)
    # the bright wall and black hill behind the rapper (the globe stage against a white screen)
    f = grab("reel01", 25.3)[0]
    f = crop(cv2.flip(f, 1), (.14, .485, .28), (1920, 1080))
    save(f"{IMG}/hill.webp", cv2.GaussianBlur(f, (0, 0), 2.2), 84)
    print("photos")


if __name__ == "__main__":
    for g in GROUPS:
        globals()["do_" + g]()
