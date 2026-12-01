"""Find large, frontal, sharp faces in a video (keyframes only).
usage: python3 -I find_faces.py <video> <name> <outdir> <yunet.onnx>
writes <outdir>/<name>.json: [{t, score, box, lm (5x2 in full-res px), eye, yaw, roll, sharp}]
"""
import sys, json, subprocess, re
import numpy as np, cv2

video, name, outdir, model = sys.argv[1:5]
probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0", video], capture_output=True, text=True).stdout.strip().split(",")
W0, H0 = int(probe[0]), int(probe[1])
DW = 960
DH = int(round(H0 * DW / W0 / 2) * 2)
sc = W0 / DW
cmd = ["ffmpeg", "-v", "info", "-skip_frame", "nokey", "-i", video, "-an", "-vf", f"scale={DW}:{DH},showinfo", "-fps_mode", "vfr", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"]
proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
det = cv2.FaceDetectorYN.create(model, "", (DW, DH), 0.8, 0.3, 50)
fsz = DW * DH * 3
out = []
import threading
times = []
def read_err():
    for line in proc.stderr:
        m = re.search(rb"pts_time:([0-9.]+)", line)
        if m:
            times.append(float(m.group(1)))
th = threading.Thread(target=read_err, daemon=True); th.start()
i = 0
while True:
    buf = proc.stdout.read(fsz)
    if len(buf) < fsz:
        break
    img = np.frombuffer(buf, np.uint8).reshape(DH, DW, 3)
    _, faces = det.detect(img)
    if faces is not None:
        for f in faces:
            x, y, w, h = f[:4]
            lm = f[4:14].reshape(5, 2)
            re_, le_, no, rm, lmo = lm
            eye = np.hypot(*(le_ - re_))
            if eye < 34:  # < ~68 px at 1920 wide
                continue
            ec = (re_ + le_) / 2
            yaw = float(np.dot(no - ec, (le_ - re_) / eye) / eye)
            roll = float(np.degrees(np.arctan2(le_[1] - re_[1], le_[0] - re_[0])))
            mc = (rm + lmo) / 2
            pitch = float(np.linalg.norm(no - ec) / max(1e-3, np.linalg.norm(mc - ec)))
            x0, y0 = int(max(0, x)), int(max(0, y))
            crop = cv2.cvtColor(img[y0:int(y + h), x0:int(x + w)], cv2.COLOR_BGR2GRAY)
            if crop.size == 0:
                continue
            crop = cv2.resize(crop, (128, 160))
            sharp = float(cv2.Laplacian(crop, cv2.CV_64F).var())
            out.append({"i": i, "score": float(f[14]), "box": [float(v * sc) for v in (x, y, w, h)], "lm": (lm * sc).round(1).tolist(),
                        "eye": float(eye * sc), "yaw": yaw, "roll": roll, "pitch": pitch, "sharp": sharp})
    i += 1
proc.wait(); th.join(timeout=2)
for o in out:
    o["t"] = times[o["i"]] if o["i"] < len(times) else None
json.dump({"video": video, "W": W0, "H": H0, "frames": i, "faces": out}, open(f"{outdir}/{name}.json", "w"))
print(name, "keyframes", i, "faces", len(out))
