"""Pre-baked layers for the desk paint scene, so Remotion stacks plain images (deterministic, no CSS masks):
paint/d_{blue,orange,red}_col_NN.png  coloured spills shaded by the set's own texture (960x540 RGBA)
seq/desk_cut/fNNN.webp                Buffett in colour, cut out by his matte (1920x1080 RGBA)
seq/desk_white/fNNN.png               his silhouette in white, for the 2-frame flash (960x540 RGBA)
usage (from remotion-video/): python3 -I scripts/buffett/bake_desk_layers.py public/buffett
"""
import sys, os, glob, shutil
import numpy as np, cv2
pub = sys.argv[1]
mid = cv2.resize(cv2.imread(f"{pub}/seq/desk_bw/f048.jpg"), (960, 540), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
lum = mid[..., 1:2]
COL = {"blue": (0.86, 0.20, 0.04), "orange": (0.15, 0.40, 0.90), "red": (0.17, 0.12, 0.84)}  # BGR
for name, bgr in COL.items():
    for f in sorted(glob.glob(f"{pub}/paint/d_{name}_[0-9][0-9].png")):
        a = cv2.imread(f, cv2.IMREAD_UNCHANGED)[..., 3]
        shade = 0.62 + 0.55 * lum if name != "red" else np.ones_like(lum)
        c = np.clip(np.array(bgr, np.float32)[None, None, :] * shade, 0, 1)
        cv2.imwrite(f.replace(f"d_{name}_", f"d_{name}_col_"), np.dstack([(c * 255).astype(np.uint8), a]))
for d in ("desk_cut", "desk_white"):
    shutil.rmtree(f"{pub}/seq/{d}", ignore_errors=True)
    os.makedirs(f"{pub}/seq/{d}")
for f in sorted(glob.glob(f"{pub}/seq/desk/f*.jpg")):
    n = os.path.basename(f)[:-4]
    col = cv2.imread(f)
    m = cv2.imread(f"{pub}/seq/desk_matte/{n}.png", cv2.IMREAD_UNCHANGED)[..., 3]
    mf = cv2.resize(m, (1920, 1080), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(f"{pub}/seq/desk_cut/{n}.webp", np.dstack([col, mf]), [cv2.IMWRITE_WEBP_QUALITY, 92])
    cv2.imwrite(f"{pub}/seq/desk_white/{n}.png", np.dstack([np.full((540, 960, 3), 255, np.uint8), m]))
print("baked", len(os.listdir(f"{pub}/seq/desk_cut")))
