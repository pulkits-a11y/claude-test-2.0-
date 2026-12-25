#!/usr/bin/env python3
"""Cuts the people out of the shots where the type stands behind them: SAM 2.1 (tiny, Apache-2.0, through transformers) follows them from the points given here.
usage: python3 scripts/mattes.py [shot ...]      reads assets/seq/<shot>, writes assets/seq/<shot>_a (from picture `first` on)"""
import cv2, fcntl, json, os, shutil, sys
import numpy as np, torch
from transformers import Sam2VideoModel, Sam2VideoProcessor
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SEQ, J = HERE + "/assets/seq", HERE + "/assets/img/img.json"
# shot: first picture, last, the picture the points are on, one list of points (x, y, 1 on him / 0 not him) for each person
WHO = {"s_i": (0, 16, 0, [[(1110, 300, 1), (1200, 120, 1), (1150, 740, 1), (1080, 480, 1), (500, 150, 0), (500, 560, 0), (900, 300, 0)]]), "s_i2": (0, 19, 0, [[(1640, 480, 1), (1500, 250, 1), (1580, 900, 1), (1800, 700, 1), (400, 200, 0), (500, 800, 0), (900, 500, 0)]]),
       "s_f": (0, 25, 0, [[(1000, 540, 1), (1060, 170, 1), (880, 190, 1), (1200, 250, 1), (1416, 918, 1), (720, 1000, 1), (1056, 1000, 1), (396, 320, 0), (1626, 216, 0), (300, 900, 0), (1290, 60, 0)]]),
       "roc": (11, 43, 28, [[(520, 340, 1), (260, 700, 1), (400, 560, 1), (120, 520, 0), (600, 620, 0), (900, 500, 0)]]),
       "g0": (0, 11, 0, [[(680, 440, 1), (960, 880, 1), (920, 280, 1), (300, 760, 0)], [(1420, 580, 1), (1580, 480, 1), (1640, 920, 1)]]),
       "g1": (0, 11, 0, [[(760, 560, 1), (560, 800, 1), (640, 1040, 1), (1200, 1050, 1)], [(460, 320, 1), (420, 440, 1), (200, 920, 1), (320, 880, 1)], [(1400, 500, 1), (1400, 720, 1), (1760, 1000, 1)], [(100, 460, 1), (60, 640, 1)]]),
       "g2": (0, 12, 0, [[(360, 420, 1), (360, 600, 1), (480, 920, 1), (900, 500, 0)], [(1440, 260, 1), (1440, 480, 1), (1520, 880, 1), (1780, 380, 1)], [(60, 560, 1)]])}


def guided(p, g, r=9, e=4e-4):      # the soft edge follows the picture's own edge
    b = lambda a: cv2.boxFilter(a, -1, (2 * r + 1, 2 * r + 1)); mg, mp = b(g), b(p); a = (b(g * p) - mg * mp) / (b(g * g) - mg * mg + e); c = mp - a * mg; return b(a) * g + b(c)


torch.set_num_threads(int(os.environ.get("THREADS", "4"))); N = "facebook/sam2.1-hiera-tiny"; proc, model = Sam2VideoProcessor.from_pretrained(N), Sam2VideoModel.from_pretrained(N).eval(); META = {}
for name in sys.argv[1:] or WHO:
    a, b, k, P = WHO[name]; F = [cv2.imread(f"{SEQ}/{name}/{i:03d}.webp") for i in range(a, b + 1)]; H, W = F[0].shape[:2]; L = {}
    for run in ([*range(k - a, len(F), 2)], [*range(k - a, -1, -2)]):      # every second picture, from the marked one on, then from it back
        if len(run) < 2: continue
        S = proc.init_video_session(video=[F[i][..., ::-1].copy() for i in run], inference_device="cpu", dtype=torch.float32)
        m_ = max(map(len, P)); Q = [q + [q[0]] * (m_ - len(q)) for q in P]      # everybody goes in with one call, with as many points each
        proc.add_inputs_to_inference_session(inference_session=S, frame_idx=0, obj_ids=[*range(1, len(Q) + 1)], input_points=[[[[x, y] for x, y, _ in q] for q in Q]], input_labels=[[[v for *_, v in q] for q in Q]])
        with torch.no_grad():
            model(inference_session=S, frame_idx=0)
            for o in model.propagate_in_video_iterator(S, start_frame_idx=0): L[run[o.frame_idx]] = torch.sigmoid(proc.post_process_masks([o.pred_masks], original_sizes=[[H, W]], binarize=False)[0]).amax(0)[0].numpy()
    for i in range(len(F)):      # the pictures between: halfway between their neighbours
        if i not in L: q = [L[j] for j in (i - 1, i + 1) if j in L]; L[i] = sum(q) / len(q)
    d = f"{SEQ}/{name}_a"; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, f in enumerate(F): m = guided(L[i].astype(np.float32), cv2.cvtColor(f, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255); m = np.clip((cv2.GaussianBlur(m, (0, 0), 1.2) - .30) / .45, 0, 1); q = 7 if name == "roc" else 5; m = np.clip((cv2.GaussianBlur(cv2.erode(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (q, q))), (0, 0), 1.6) - .25) / .7, 0, 1); cv2.imwrite(f"{d}/{i:03d}.webp", np.dstack([f, m * 255]).astype(np.uint8), [cv2.IMWRITE_WEBP_QUALITY, 82])
    if name not in ("s_i", "s_i2"): META[f"seq_{name}_a"] = dict(n=len(F), w=W, h=H)      # those two only tell start_clips.py where he ends and the wall begins
    print(name, len(F), "cut out, covering", [round(float(L[i].mean()), 2) for i in (0, len(F) // 2, len(F) - 1)], flush=True)
with open(J + ".lock", "w") as K: fcntl.flock(K, fcntl.LOCK_EX); M = json.load(open(J)); M.update(META); json.dump(M, open(J, "w"), indent=0, sort_keys=True)
os.path.exists(J + ".lock") and os.remove(J + ".lock")
