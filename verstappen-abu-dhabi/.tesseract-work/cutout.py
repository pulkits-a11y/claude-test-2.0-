"""Trace a cut-out outline from a still frame (GrabCut seeded with a box),
and return it as a polygon for a native Tesseract shape mask.

usage: python3 cutout.py FRAME.png x0 y0 x1 y1 OUT.json [--preview OUT.png]
"""
import json, sys
import cv2
import numpy as np


def trace(img_path, box, iters=8, eps=1.2):
    img = cv2.imread(img_path)
    x0, y0, x1, y1 = [int(v) for v in box]
    mask = np.zeros(img.shape[:2], np.uint8)
    bgd = np.zeros((1, 65), np.float64)
    fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, (x0, y0, x1 - x0, y1 - y0), bgd, fgd, iters, cv2.GC_INIT_WITH_RECT)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    # Clean up: close small gaps, drop specks, keep the largest piece.
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, k, iterations=2)
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, k, iterations=1)
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, eps, True)
    pts = [(float(p[0][0]), float(p[0][1])) for p in c]
    return img, pts


def main():
    a = sys.argv[1:]
    img_path, box, out = a[0], a[1:5], a[5]
    img, pts = trace(img_path, box)
    rect = cv2.minAreaRect(np.array(pts, np.float32))
    json.dump({"frame": img_path, "box": [float(v) for v in box], "points": pts,
               "minAreaRect": {"center": rect[0], "size": rect[1], "angle": rect[2]}}, open(out, "w"))
    if "--preview" in a:
        pv = a[a.index("--preview") + 1]
        rgba = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
        m = np.zeros(img.shape[:2], np.uint8)
        cv2.fillPoly(m, [np.array(pts, np.int32)], 255)
        rgba[:, :, 3] = m
        x0, y0, x1, y1 = [int(v) for v in box]
        pad = 20
        crop = rgba[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
        # Show on magenta so edge quality is easy to judge.
        bg = np.zeros_like(crop); bg[:, :] = (255, 0, 255, 255)
        al = crop[:, :, 3:4] / 255.0
        comp = (crop[:, :, :3] * al + bg[:, :, :3] * (1 - al)).astype(np.uint8)
        comp = cv2.resize(comp, None, fx=2, fy=2, interpolation=cv2.INTER_NEAREST)
        cv2.imwrite(pv, comp)
    print(json.dumps({"points": len(pts), "minAreaRect": rect}))


if __name__ == "__main__":
    main()


def refine(img_path, poly_pts, band=14, iters=6, eps=1.0):
    """GrabCut seeded by a rough hand-drawn outline: outside the outline is background,
    deep inside it is foreground, and a band either side of it is left for GrabCut to decide."""
    img = cv2.imread(img_path)
    rough = np.zeros(img.shape[:2], np.uint8)
    cv2.fillPoly(rough, [np.array(poly_pts, np.int32)], 255)
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (band * 2 + 1, band * 2 + 1))
    inner = cv2.erode(rough, k)
    outer = cv2.dilate(rough, k)
    mask = np.full(img.shape[:2], cv2.GC_BGD, np.uint8)
    mask[outer > 0] = cv2.GC_PR_BGD
    mask[rough > 0] = cv2.GC_PR_FGD
    mask[inner > 0] = cv2.GC_FGD
    bgd = np.zeros((1, 65), np.float64); fgd = np.zeros((1, 65), np.float64)
    cv2.grabCut(img, mask, None, bgd, fgd, iters, cv2.GC_INIT_WITH_MASK)
    fg = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype(np.uint8)
    kk = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
    fg = cv2.morphologyEx(fg, cv2.MORPH_OPEN, kk, iterations=1)
    fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, kk, iterations=2)
    cnts, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    c = max(cnts, key=cv2.contourArea)
    c = cv2.approxPolyDP(c, eps, True)
    return [(float(p[0][0]), float(p[0][1])) for p in c]
