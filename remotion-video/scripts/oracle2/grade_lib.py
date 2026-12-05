"""The reel's money grade (its frames 968-1008), shared by prep_footage.py and prep_money.py: the picture's luminance
is stretched to the reel's range and mapped through tone curves measured on the reel (frame 975: the stacks, teal
shadows and cream highlights; frame 1001: a bill, sepia), keeping a little of the source's own colour; a vignette.
"""
import numpy as np

# tone maps: luminance -> RGB, measured on the reel (frame 975: the stacks, frame 1001: a bill)
TEAL = [(0, (2, 3, 3)), (35, (21, 41, 38)), (85, (77, 91, 75)), (121, (122, 124, 101)), (168, (173, 169, 145)), (196, (202, 196, 173)), (255, (242, 238, 218))]
SEPIA = [(0, (4, 4, 2)), (19, (20, 20, 13.5)), (53, (56, 53, 42)), (91, (99, 90, 73)), (138, (148, 137, 114)), (193, (204, 192, 168)), (255, (246, 238, 214))]
WARM = [(0, (3, 3, 2)), (40, (40, 44, 36)), (100, (108, 104, 86)), (160, (170, 160, 132)), (215, (222, 212, 186)), (255, (248, 242, 222))]


def lut(points):
    xs = np.array([p[0] for p in points], np.float32)
    out = np.zeros((256, 3), np.float32)
    for c in range(3):
        out[:, c] = np.interp(np.arange(256), xs, [p[1][2 - c] for p in points])  # BGR
    return out


LUTS = {"teal": (lut(TEAL), 0.22), "sepia": (lut(SEPIA), 0.12), "warm": (lut(WARM), 0.38)}


def grade(img, kind, lo, hi, vignette):
    """img float BGR -> the reel's money look: the source's luminance stretched to the reel's range, then mapped"""
    table, keep = LUTS[kind]
    L = img @ np.array([0.114, 0.587, 0.299], np.float32)
    Ln = np.clip((L - lo) / max(1.0, hi - lo) * 235.0, 0, 255)
    out = table[Ln.astype(np.uint8)] + keep * (img - L[..., None])
    if vignette:
        h, w = L.shape
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
        out *= (1 - vignette * np.clip(r2 / 2, 0, 1) ** 1.3)[..., None]
    return out
