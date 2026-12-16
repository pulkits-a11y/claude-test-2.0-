"""Car matte for the 0:32 shot (v7 white silhouette flicker on the cars, asked 16 Dec), made outside
Tesseract for the same reason as ham_matte.py (its matte models can't download in this container).

Model: BiRefNet-lite (MIT), ONNX build from https://huggingface.co/onnx-community/BiRefNet_lite-ONNX
(onnx/model.onnx): salient-object segmentation at 1024 x 1024, ImageNet normalisation, sigmoid output.
MODNet (Hamilton's matte) only knows people; BiRefNet takes both cars cleanly.

Steps: run it on every frame of the shot's select; keep blobs of at least 5 % of the largest (drops
specks); light 3 px blur; encode white-on-black at the select's size, rate and length (CRF 12).

usage: python3 -I car_matte.py MODEL.onnx SELECT.mp4 OUT.mp4
"""
import glob
import os
import subprocess
import sys
import tempfile

import cv2
import numpy as np
import onnxruntime as ort

MEAN = np.array([0.485, 0.456, 0.406], np.float32)
STD = np.array([0.229, 0.224, 0.225], np.float32)


def main(model, select, out):
    tmp = tempfile.mkdtemp()
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-i", select, os.path.join(tmp, "f_%03d.png")])
    fps = subprocess.check_output(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=r_frame_rate", "-of", "csv=p=0", select], text=True).strip()
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = os.cpu_count() or 4
    sess = ort.InferenceSession(model, opts, providers=["CPUExecutionProvider"])
    frames = sorted(glob.glob(os.path.join(tmp, "f_*.png")))
    for k, p in enumerate(frames):
        im = cv2.imread(p)[:, :, ::-1]
        h, w = im.shape[:2]
        x = cv2.resize(im, (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
        x = ((x - MEAN) / STD).astype(np.float32).transpose(2, 0, 1)[None]
        m = sess.run(None, {"input_image": x})[0][0, 0]
        m = 1 / (1 + np.exp(-m))
        m = np.clip(cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR) * 255, 0, 255).astype(np.uint8)
        b = (m > 100).astype(np.uint8)
        n, lab, st, _ = cv2.connectedComponentsWithStats(b)
        keep = np.zeros_like(b)
        if n > 1:
            big = st[1:, cv2.CC_STAT_AREA].max()
            for i in range(1, n):
                if st[i, cv2.CC_STAT_AREA] >= 0.05 * big:
                    keep[lab == i] = 1
            keep = cv2.dilate(keep, np.ones((7, 7), np.uint8))
        m = cv2.GaussianBlur((m * keep).astype(np.uint8), (3, 3), 0)
        cv2.imwrite(p.replace("f_", "c_"), m)
        print(f"{k + 1}/{len(frames)}", flush=True)
    subprocess.check_call(["ffmpeg", "-v", "error", "-y", "-framerate", fps, "-i", os.path.join(tmp, "c_%03d.png"),
                           "-c:v", "libx264", "-crf", "12", "-preset", "medium", "-pix_fmt", "yuv420p", out])


if __name__ == "__main__":
    main(*sys.argv[1:4])
