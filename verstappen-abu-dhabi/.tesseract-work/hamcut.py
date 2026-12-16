"""v8 (asked 16 Dec): the cut-out effect on Lewis Hamilton over "nobody had won more in".

A port of the user's hamcut_effect.py (the HamCut class from the project that made
cutout-effect-reference.mp4), number for number, baked with numpy/OpenCV to an MP4 that is placed as one
clip in the Tesseract edit. The reference project was also 1080 x 1920 at 30 fps, so every constant
(framing, punch-in, slide, border widths) carries over unchanged.

Inputs (assets/hamcut/): the user's photo (paddock-color.webp, 1086 x 1448) and the user's matte of Hamilton
and his helmet (paddock-ham-matte.png), the same pair the reference was made from.

Beat: from "nobody" (VO 0.88 s) to "Abu" (VO 1.84 s), frames 29-58 of the edit (29 frames). The 18 fps
cadence then lands its phases on our words: j0 "nobody" (q0), j6 "had" (q10, the border starts on the word),
j11 the punch-in (q19, inside "won", which runs q15-q22), the negative on the last two frames (q27-28),
then the hard cut to "Abu Dhabi".

Not ported: the reference's grade_warm() (not in the supplied file). The clip sits under the edit's own LOOK
grade like every other shot.

usage: python3 hamcut.py OUT.mp4
"""
import math
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, "assets", "hamcut") + "/"
W, H = 1080, 1920

# the beat, in edit frames: "nobody" (VO 0.88) to "Abu" (VO 1.84); scenes5.F
sys.path.insert(0, HERE)
from scenes5 import F  # noqa: E402

NOBODY = (F(0.88), F(1.84))

# ---- constants: exactly as in hamcut_effect.py ----
HAM_HEAD = (452, 640)        # Hamilton's face in the photo
HAM_WIDE = (1.62, (540, 612))
HAM_PUNCH_S = 2.4            # the punch-in's scale (x1.35 on the pulled-back picture)
HAM_PUNCH = (712, 595)       # where his face lands on the punch-in: right of centre, in the upper third
HAM_SLIDE = 264              # then it slides this far left (24 % of the frame width)
HAM_BORDER_ENDS = ((110, 935), (600, 805))


def still(name):
    return np.asarray(Image.open(IMG + name).convert("RGB")).astype(np.float32) / 255.0


class HamCut:
    def __init__(self):
        self.img = still("paddock-color.webp")
        self.ih, self.iw = self.img.shape[:2]
        a = np.asarray(Image.open(IMG + "paddock-ham-matte.png").convert("L")).astype(np.float32) / 255.0
        self.matte = a
        # the paper border: the outline grown ~16 px, simplified into a hand-cut polygon, its corners jittered
        bin_ = (a > 0.5).astype(np.uint8)
        grown = cv2.dilate(bin_, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (29, 29)))
        cs, _ = cv2.findContours(grown, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
        poly = cv2.approxPolyDP(max(cs, key=cv2.contourArea), 9.0, True)[:, 0, :].astype(np.float32)
        poly += np.random.default_rng(7).uniform(-4.0, 4.0, poly.shape).astype(np.float32)
        outer = np.zeros_like(bin_)
        cv2.fillPoly(outer, [poly.astype(np.int32)], 1)
        ring = np.clip(cv2.GaussianBlur(outer.astype(np.float32), (0, 0), 0.8) - a, 0, 1)
        ys, xs = np.nonzero(bin_)
        yy, xx = np.mgrid[0:self.ih, 0:self.iw].astype(np.float32)
        (lx, ly), (rx, ry) = HAM_BORDER_ENDS
        above = ((yy - ly) * (rx - lx) < (ry - ly) * (xx - lx)).astype(np.float32)   # above the line hand-elbow
        self.ring = ring * cv2.GaussianBlur(above, (0, 0), 0.8)
        cx_, cy_ = xs.mean(), ys.mean()
        ang = np.degrees(np.arctan2(-(yy - cy_), xx - cx_))              # 0 = east, counter-clockwise
        a_r = math.degrees(math.atan2(-(ry - cy_), rx - cx_)) - 8.0      # from just past the elbow ...
        a_l = math.degrees(math.atan2(-(ly - cy_), lx - cx_)) + 8.0      # ... over the head to the hand
        self.sweep = (ang - a_r) % 360.0
        self.sweep_span = (a_l - a_r) % 360.0
        self.bg_blur = cv2.GaussianBlur(self.img, (0, 0), 4.6)           # 11 px on screen, punched in
        self.k0, face = HAM_WIDE                                         # the pulled-back picture
        self.A = np.array(face, np.float32)                              # his face in it (the pull-back's centre)
        self.T0 = self.A - self.k0 * np.array(HAM_HEAD, np.float32)
        self.paper = np.array([238, 234, 226], np.float32) / 255.0
        self.white = np.array([246, 246, 244], np.float32) / 255.0

    def xf(self, j):
        """photo -> frame: out = s * p + T"""
        t = j / 18.0
        if j <= 10:
            g = 1 + 0.709 * math.exp(-t / 0.28)
            return self.k0 * g, self.A + g * (self.T0 - self.A), False
        s = HAM_PUNCH_S
        hx = HAM_PUNCH[0] - HAM_SLIDE * (1 - math.exp(-(t - 11 / 18) / 0.3))
        return s, np.array([hx - s * HAM_HEAD[0], HAM_PUNCH[1] - s * HAM_HEAD[1]], np.float32), True

    def warp(self, arr, s, T, border=cv2.BORDER_REFLECT, interp=cv2.INTER_LINEAR):
        M = np.float32([[s, 0, T[0]], [0, s, T[1]]])
        return cv2.warpAffine(arr, M, (W, H), flags=interp, borderMode=border)

    def compose(self, s, T, punched, border_p=0.0, white=False):
        img = self.warp(self.img, s, T, interp=cv2.INTER_CUBIC)
        mat = self.warp(self.matte, s, T, cv2.BORDER_CONSTANT)[..., None]
        if punched:  # the room goes soft; the cut-out stays sharp
            img = self.warp(self.bg_blur, s, T) * (1 - mat) + img * mat
        out = img
        if border_p > 0:
            reveal = (self.sweep <= border_p * self.sweep_span).astype(np.float32)
            ring = self.warp(self.ring * reveal, s, T, cv2.BORDER_CONSTANT)[..., None]
            out = out * (1 - ring) + self.paper * ring
        if white:  # the white-silhouette flash, glowing into the room
            glow = cv2.GaussianBlur(mat[..., 0], (0, 0), 30)[..., None]
            out = out + (1 - out) * np.clip(glow * 0.75, 0, 1)
            out = out * (1 - mat) + self.white * mat
        return np.clip(out, 0, 1)

    def frame(self, q):
        if q >= NOBODY[1] - NOBODY[0] - 2:   # the last two frames: the negative of the pulled-back picture
            return 1.0 - self.compose(self.k0, self.T0, False, border_p=1.0)
        j = (q * 18) // 30
        s, T, punched = self.xf(j)
        p = 0.0 if j < 6 else min(1.0, (j - 5) / 5.0)
        return self.compose(s, T, punched, border_p=p, white=j in (1, 2, 4, 5))


def main(out):
    hc = HamCut()
    tmp = tempfile.mkdtemp()
    n = NOBODY[1] - NOBODY[0]
    for q in range(n):
        fr = (hc.frame(q) * 255 + 0.5).astype(np.uint8)
        Image.fromarray(fr).save(os.path.join(tmp, f"f_{q:03d}.png"))
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-framerate", "30", "-i", os.path.join(tmp, "f_%03d.png"),
                           "-c:v", "libx264", "-crf", "12", "-preset", "slow", "-pix_fmt", "yuv420p", out])
    print(f"{n} frames, edit frames {NOBODY[0]}-{NOBODY[1]} -> {out}")


if __name__ == "__main__":
    main(sys.argv[1])
