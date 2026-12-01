"""Grab full-res frames for face candidates, embed them (SFace), align to the canonical template.
usage: python3 -I embed_faces.py <facesdir> <name> <yunet.onnx> <sface.onnx> [yawMax=0.14] [eyeMin=80]
writes <facesdir>/<name>_emb.npz (emb, meta json) and aligned crops <facesdir>/aligned/<name>_<k>.jpg (1000x1250)
"""
import sys, json, subprocess, os
import numpy as np, cv2

facesdir, name, yunet, sface = sys.argv[1:5]
yawMax = float(sys.argv[5]) if len(sys.argv) > 5 else 0.14
eyeMin = float(sys.argv[6]) if len(sys.argv) > 6 else 80
d = json.load(open(f"{facesdir}/{name}.json"))
video = d["video"]
cands = [f for f in d["faces"] if abs(f["yaw"]) < yawMax and abs(f["roll"]) < 14 and f["eye"] >= eyeMin and f["t"] is not None]
rec = cv2.FaceRecognizerSF.create(sface, "")
os.makedirs(f"{facesdir}/aligned", exist_ok=True)
os.makedirs(f"{facesdir}/frames", exist_ok=True)
# canonical template (1000x1250): ArcFace 5-point layout scaled to eye distance 260, eyes at y=520
D = 260.0
TPL = np.array([[370, 520], [630, 520], [500.8, 668.6], [394.0, 821.0], [609.4, 821.0]], np.float32)
embs, meta = [], []
for k, f in enumerate(cands):
    fr = f"{facesdir}/frames/{name}_{f['t']:.3f}.png"
    if not os.path.exists(fr):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{f['t']:.3f}", "-i", video, "-frames:v", "1", fr])
    img = cv2.imread(fr)
    if img is None:
        continue
    H, W = img.shape[:2]
    # refine landmarks at full res around the box
    x, y, w, h = f["box"]
    pad = 0.6
    x0, y0 = int(max(0, x - w * pad)), int(max(0, y - h * pad))
    x1, y1 = int(min(W, x + w * (1 + pad))), int(min(H, y + h * (1 + pad)))
    roi = img[y0:y1, x0:x1]
    det = cv2.FaceDetectorYN.create(yunet, "", (roi.shape[1], roi.shape[0]), 0.7, 0.3, 10)
    _, faces = det.detect(roi)
    if faces is None:
        continue
    # pick the detection closest to the original box centre
    cx, cy = x + w / 2 - x0, y + h / 2 - y0
    fbest = min(faces, key=lambda q: (q[0] + q[2] / 2 - cx) ** 2 + (q[1] + q[3] / 2 - cy) ** 2)
    row = fbest.copy()
    row[0] += x0; row[1] += y0
    row[4:14:2] += x0; row[5:14:2] += y0
    lm = row[4:14].reshape(5, 2).astype(np.float32)
    aligned112 = rec.alignCrop(img, row)
    e = rec.feature(aligned112).flatten()
    e = e / np.linalg.norm(e)
    M, _ = cv2.estimateAffinePartial2D(lm, TPL, method=cv2.LMEDS)
    if M is None:
        continue
    scale = float(np.sqrt(abs(np.linalg.det(M[:, :2]))))
    out = cv2.warpAffine(img, M, (1000, 1250), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    # sharpness of the aligned face core
    core = cv2.cvtColor(out[380:900, 300:700], cv2.COLOR_BGR2GRAY)
    sharp = float(cv2.Laplacian(cv2.resize(core, (200, 260)), cv2.CV_64F).var())
    fn = f"{facesdir}/aligned/{name}_{len(meta):03d}.jpg"
    cv2.imwrite(fn, out, [cv2.IMWRITE_JPEG_QUALITY, 93])
    embs.append(e)
    meta.append({"file": fn, "video": name, "t": f["t"], "eye": float(np.hypot(*(lm[1] - lm[0]))), "upscale": 1 / scale if scale else None,
                 "yaw": f["yaw"], "roll": f["roll"], "pitch": f["pitch"], "sharp": sharp, "lm": lm.tolist(), "M": M.tolist(), "frame": fr})
np.savez(f"{facesdir}/{name}_emb.npz", emb=np.array(embs), meta=json.dumps(meta))
print(name, "candidates", len(cands), "embedded", len(meta))
