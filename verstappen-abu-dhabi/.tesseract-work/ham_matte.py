"""Person matte for Hamilton's close-up (v4 silhouette strobe), made outside Tesseract.

Why: Tesseract's own personMatte effect needs a model it downloads on first use, and in the cloud
container that download fails (the CLI's TLS does not trust the container's proxy CA). So the matte is
made here with MODNet portrait matting (ONNX, https://huggingface.co/Xenova/modnet, onnx/model.onnx)
and imported as a video: white figure on black, same size, frame rate and length as the shot's select.

Steps: run MODNet on every frame of the select; keep the largest figure plus pieces split off by the
microphone stand (>= 3 % of its area, centroid right of source x 470, which drops the F1 logo); dilate
the kept mask 9 px, multiply it back into the soft matte, blur 3 px; encode at CRF 12.

usage: python3 -I ham_matte.py MODEL.onnx SELECT.mp4 OUT.mp4
"""
import glob
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import onnxruntime as ort


def main(model, select, out):
    tmp = tempfile.mkdtemp()
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", select, os.path.join(tmp, "f_%03d.png")])
    fps = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=r_frame_rate", "-of", "csv=p=0", select], text=True).strip()
    sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    for p in sorted(glob.glob(os.path.join(tmp, "f_*.png"))):
        im = cv2.imread(p)[:, :, ::-1]
        h, w = im.shape[:2]
        k = 512 / min(h, w)                      # MODNet: shortest edge 512, sides multiples of 32
        nh, nw = int(round(h * k / 32) * 32), int(round(w * k / 32) * 32)
        x = cv2.resize(im, (nw, nh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        x = ((x - 0.5) / 0.5).transpose(2, 0, 1)[None]
        m = sess.run(None, {name: x})[0][0, 0]
        m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
        m = np.clip(m * 255, 0, 255).astype(np.uint8)
        b = (m > 100).astype(np.uint8)
        n, lab, st, cen = cv2.connectedComponentsWithStats(b)
        keep = np.zeros_like(b)
        if n > 1:
            big = st[1:, cv2.CC_STAT_AREA].max()
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] >= 0.03 * big and cen[i][0] >= 470:
                    keep[lab == i] = 1
            keep = cv2.dilate(keep, np.ones((9, 9), np.uint8))
        m = cv2.GaussianBlur((m * keep).astype(np.uint8), (3, 3), 0)
        cv2.imwrite(p.replace("f_", "c_"), m)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", os.path.join(tmp, "c_%03d.png"),
                           "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", out])


if __name__ == "__main__":
    main(*sys.argv[1:4])
