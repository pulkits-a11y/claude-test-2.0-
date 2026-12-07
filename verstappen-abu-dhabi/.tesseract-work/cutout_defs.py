"""Hand-drawn cut-out outlines (source pixels) for the HAM_COLLAGE stills, and the hero's shards.

Heads: a person matte (track matte) gives the fine edge; the polygon only keeps other people out,
and the fade rectangle (intersect, feathered) dissolves the cut edges (lower thirds, frame edges).
Run: python3 cutout_defs.py   -> writes cutouts.json (merging any cars already there) + previews.
"""
import json, os, sys

ROOT = "/home/user/claude-test-2.0-/verstappen-abu-dhabi"
CUT = os.path.join(ROOT, "cutouts")
WORK = os.path.join(ROOT, ".tesseract-work")

HEADS = {
    # 2014, B43 163.36: podium, Pirelli "1st" cap. A man in a white shirt stands right behind him,
    # so the outline follows Hamilton's cap, face, neck and shoulders closely.
    "C06": {"frame": f"{CUT}/C06_B43_163.36.jpg", "box": [600, 170, 1240, 830],
            "mask": [(605, 830), (612, 700), (625, 620), (660, 560), (720, 512), (800, 490), (865, 478), (895, 455),
                     (885, 420), (872, 380), (866, 330), (858, 290), (862, 250), (885, 222), (920, 200), (955, 182),
                     (1000, 172), (1040, 178), (1070, 200), (1092, 230), (1098, 252), (1080, 262), (1078, 300),
                     (1076, 340), (1068, 385), (1050, 420), (1030, 448), (1025, 470), (1045, 500), (1085, 528),
                     (1130, 548), (1175, 575), (1205, 610), (1228, 660), (1240, 750), (1240, 830)],
            "fade": [0, 0, 1920, 760], "fade_feather": 110},
    # 2016, B44 214.20: white cap, three-quarter, smiling at Rosberg. Navy backdrop.
    "C07": {"frame": f"{CUT}/C07_B44_214.20.jpg", "box": [1150, 90, 1800, 820],
            "rough": [(1163, 238), (1195, 150), (1250, 105), (1300, 92), (1360, 100), (1420, 130), (1475, 170),
                      (1510, 215), (1515, 255), (1490, 270), (1475, 320), (1470, 370), (1478, 405), (1520, 425),
                      (1590, 455), (1650, 490), (1690, 545), (1720, 620), (1745, 700), (1765, 800), (1780, 900),
                      (1790, 1000), (1795, 1075), (1150, 1075), (1150, 500), (1240, 470), (1300, 440), (1310, 420),
                      (1270, 405), (1255, 380), (1240, 340), (1228, 295), (1240, 262), (1200, 250)],
            "band": 7, "fade": [1175, 0, 1920, 790], "fade_feather": 100,
            # The white "A" of AIRWAYS touches the cap brim; keep it out.
            "exclude": [(1130, 70), (1262, 70), (1262, 125), (1252, 150), (1250, 185), (1240, 198), (1222, 207),
                        (1200, 212), (1180, 217), (1165, 222), (1150, 240), (1130, 260)]},
    # 2018, B47 1044.0 (the plan's backup for B45): interview after the win, helmet off, facing camera.
    "C08": {"frame": f"{CUT}/C08_B47_1044.0.jpg", "box": [200, 100, 1100, 800],
            "rough": [(220, 800), (230, 740), (250, 680), (280, 630), (330, 600), (400, 580), (480, 565), (550, 548),
                      (555, 510), (545, 480), (530, 440), (520, 410), (510, 350), (505, 330), (510, 270), (520, 220),
                      (540, 180), (600, 150), (650, 145), (710, 160), (750, 190), (770, 230), (780, 280), (785, 330),
                      (785, 400), (775, 430), (765, 460), (755, 500), (765, 540), (840, 565), (910, 590), (960, 620),
                      (1000, 660), (1030, 720), (1050, 780), (1055, 800)],
            "refine": False, "feather": [3, 3], "fade": [0, 0, 1920, 740], "fade_feather": 100},
}

# 2019, B46 404.28: the tallest trophy on the podium edge. Its base is cut by the frame bottom,
# so it is placed low enough that the cut sits below the canvas.
TROPHY = {"frame": f"{CUT}/C09_B46_404.28.jpg", "box": [503, 833, 621, 1080],
          "mask": [(504, 853), (508, 843), (522, 836), (542, 833), (556, 838), (572, 834), (596, 834), (614, 842),
                   (620, 852), (619, 881), (613, 904), (604, 924), (596, 941), (590, 959), (584, 981), (581, 1010),
                   (583, 1039), (587, 1067), (589, 1084), (530, 1084), (533, 1067), (539, 1039), (541, 1010),
                   (540, 981), (536, 953), (527, 933), (516, 916), (507, 896), (504, 876)],
          "feather": [1.5, 1.5]}

# Hero outline at frame 352 (B44 212.834 s), source pixels; refined with GrabCut, then moved with
# FACE_TRACK (a native shape mask standing in for personMatte, which cannot download its model here).
HERO_FRAME = "/tmp/claude-0/s/336194883565/scratchpad/ham_track/src_352.png"
HERO_ROUGH = [(440, 1090), (450, 960), (470, 860), (520, 780), (600, 730), (700, 702), (760, 681), (835, 650),
              (860, 600), (847, 552), (791, 475), (772, 375), (760, 300), (747, 250), (754, 162), (747, 62),
              (797, 25), (885, 6), (972, 12), (1060, 37), (1147, 87), (1185, 137), (1210, 200), (1222, 262),
              (1197, 312), (1191, 375), (1172, 412), (1160, 525), (1160, 587), (1235, 675), (1335, 712),
              (1435, 750), (1522, 787), (1585, 850), (1622, 950), (1647, 1075), (1660, 1090)]
HERO_SX, K = 900, 1920 / 1080
HERO_X0 = 540 - HERO_SX * K

# Shards: drawn on the hero at frame 352 (B44 212.834 s) in the cover-fit space of a crop whose left
# edge is source x 546 (sx = 850). SHARD_DX converts to the final framing (sx = 900): -(50 * 1920/1080).
SHARD_DX = -50 * 1920 / 1080
SHARDS_352 = {
    "S1": [(405, 470), (480, 420), (640, 350), (840, 300), (960, 318), (950, 425), (700, 470), (420, 575)],
    "S2": [(470, 450), (640, 430), (720, 600), (690, 740), (440, 770), (395, 610)],
    "S3": [(700, 480), (930, 455), (950, 650), (830, 755), (690, 690)],
}
# Face drift (local px) relative to frame 352, from YuNet landmarks (mean of eyes + nose), 1920/1080 scale.
FACE_TRACK = [(325, 37, 68), (331, 46, 78), (337, 59, 34), (343, 53, 16), (349, 16, 5), (352, 0, 0),
              (355, -11, -14), (361, -16, -18), (367, -41, -27), (371, -41, -34)]


def shards():
    return {k: [(x + SHARD_DX, y) for x, y in pts] for k, pts in SHARDS_352.items()}


def preview(name, c, out):
    import cv2, numpy as np
    img = cv2.imread(c["frame"])
    m = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(m, [np.array(c["mask"], np.int32)], 255)
    if c.get("fade"):
        f = np.zeros_like(m); x0, y0, x1, y1 = c["fade"]; f[y0:y1, x0:x1] = 255
        k = int(c["fade_feather"]) | 1
        f = cv2.GaussianBlur(f, (k * 2 + 1, k * 2 + 1), k / 2)
        m = (m.astype(np.float32) * f / 255).astype(np.uint8)
    x0, y0, x1, y1 = c["box"]
    al = (m[y0:y1, x0:x1, None] / 255.0)
    bg = np.zeros_like(img[y0:y1, x0:x1]); bg[:] = (255, 0, 255)
    cv2.imwrite(out, (img[y0:y1, x0:x1] * al + bg * (1 - al)).astype(np.uint8))


def refine_all():
    sys.path.insert(0, WORK)
    from cutout import refine
    for k, c in HEADS.items():
        if c.get("rough") and c.get("refine", True) is False:
            c["mask"] = c["rough"]
        elif c.get("rough"):
            c["mask"] = refine(c["frame"], c["rough"], band=c.get("band", 14))
            if c.get("exclude"):
                import cv2, numpy as np
                img = cv2.imread(c["frame"])
                m = np.zeros(img.shape[:2], np.uint8)
                cv2.fillPoly(m, [np.array(c["mask"], np.int32)], 255)
                cv2.fillPoly(m, [np.array(c["exclude"], np.int32)], 0)
                cnts, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
                cc = cv2.approxPolyDP(max(cnts, key=cv2.contourArea), 1.0, True)
                c["mask"] = [(float(p[0][0]), float(p[0][1])) for p in cc]
    hero = refine(HERO_FRAME, HERO_ROUGH)
    # Close the outline below the frame so the bottom edge is left to the fade mask.
    return [(x * K + HERO_X0, min(y, 1078) * K if y < 1078 else 2100) for x, y in hero]


def main():
    path = os.path.join(WORK, "cutouts.json")
    data = json.load(open(path)) if os.path.exists(path) else {}
    data["heads"] = HEADS
    data["trophy"] = TROPHY
    data["shards"] = shards()
    data["face_track"] = FACE_TRACK
    data["hero_mask"] = refine_all()
    data.setdefault("cars", {})
    json.dump(data, open(path, "w"), indent=1)
    if "--preview" in sys.argv:
        d = sys.argv[sys.argv.index("--preview") + 1]
        for k, c in list(HEADS.items()) + [("C09", TROPHY)]:
            preview(k, c, os.path.join(d, f"cut_{k}.jpg"))
    print("wrote", path)


if __name__ == "__main__":
    main()
