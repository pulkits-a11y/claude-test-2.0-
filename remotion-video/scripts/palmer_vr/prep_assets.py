"""Assets for PalmerVR (the "His name is Palmer Luckey ... Oculus Rift." motion graphic).
Builds every picture in public/palmer_vr/img from the user's Drive files and a few public-domain / CC BY photos
from Wikimedia Commons, graded like the reference reel's soft faded prints but in colour (since v6): lifted blacks and
pulled whites on the lightness, the colours kept, a hair of warmth on the board photos; the hero cards' subject in
colour on a neutral grey studio backdrop.

usage (from remotion-video/):
  python3 -I scripts/palmer_vr/prep_assets.py <palmer-edit dir> <commons dir> <isnet-general-use.onnx>
    <palmer-edit dir>  the repo's palmer-edit folder after `bash scripts/fetch_raw.sh` (raw/ videos, photos/)
    <commons dir>      the Wikimedia Commons photos listed below (bash scripts/palmer_vr/fetch_commons.sh <dir> gets them)
    isnet              ISNet general-use matting model (Apache-2.0), to set card 1's subject on its studio backdrop
Also needed in public/palmer_vr (not built here): fonts/ = Inter Display Regular, Inter Regular and Inter Bold
(OFL, from the system's fonts-inter package, with Inter-OFL.txt) and vo.wav = the voiceover's 22.75-32.25 s
(ffmpeg -ss 22.75 -t 9.5 -ar 48000 -ac 2 from the Drive's Palmer voiceover). Sources and licences: CREDITS.md there.
"""
import os, sys, subprocess
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "public/palmer_vr/img")
os.makedirs(OUT, exist_ok=True)
PE, COM, ISNET = sys.argv[1:4]

def frame(video, t):
    """One decoded frame of a Drive clip (BGR uint8)."""
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.3f}", "-i", os.path.join(PE, "raw", video),
                        "-frames:v", "1", "-f", "image2pipe", "-vcodec", "png", "-"], capture_output=True, check=True)
    return cv2.imdecode(np.frombuffer(p.stdout, np.uint8), cv2.IMREAD_COLOR)

def load(path):
    im = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    if im is None:
        raise SystemExit(f"missing {path}")
    if im.ndim == 3 and im.shape[2] == 4:  # flatten transparency on white (product shots)
        a = im[..., 3:4].astype(np.float32) / 255.0
        im = (im[..., :3].astype(np.float32) * a + 255 * (1 - a)).astype(np.uint8)
    return im

def tone(L, black, white, gamma=1.0):
    """Faded-print curve: lift the blacks, pull the whites, soft shoulder."""
    L = np.clip(L, 0, 1) ** gamma
    s = L * L * (3 - 2 * L)            # gentle S
    L = 0.55 * L + 0.45 * s
    return black + (white - black) * L

def grain(shape, amount, seed):
    r = np.random.default_rng(seed)
    n = r.normal(0, 1, shape[:2]).astype(np.float32)
    n = cv2.GaussianBlur(n, (0, 0), 0.7)
    return (n / (n.std() + 1e-6) * amount)[..., None]

def vignette(h, w, strength):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((x - w / 2) / (w / 2)) ** 2 + ((y - h / 2) / (h / 2)) ** 2) / np.sqrt(2)
    return (1 - strength * np.clip(d, 0, 1) ** 2.2)[..., None]

def crop_aspect(img, aspect, cx=0.5, cy=0.5, zoom=1.0):
    h, w = img.shape[:2]
    if w / h > aspect:
        ch, cw = h / zoom, h * aspect / zoom
    else:
        cw, ch = w / zoom, w / aspect / zoom
    x0 = int(round(np.clip(cx * w - cw / 2, 0, w - cw)))
    y0 = int(round(np.clip(cy * h - ch / 2, 0, h - ch)))
    return img[y0:y0 + int(round(ch)), x0:x0 + int(round(cw))]

def save(name, img, width, q=92):
    h = int(round(img.shape[0] * width / img.shape[1]))
    img = cv2.resize(img, (width, h), interpolation=cv2.INTER_AREA if width < img.shape[1] else cv2.INTER_CUBIC)
    cv2.imwrite(os.path.join(OUT, name), img, [cv2.IMWRITE_JPEG_QUALITY, q] if name.endswith(".jpg") else [])
    print("wrote", name, img.shape[1], "x", img.shape[0])

def colour_print(img, black, white, gamma=1.0, sat=1.0, k=0.0):
    """A faded colour print (BGR float 0..1): the faded-print curve on the lightness (CIE Lab), the colours kept (scaled
    by sat), and a slight warm cast (k, the old grey prints' R-B difference)."""
    lab = cv2.cvtColor(img.astype(np.float32) / 255.0, cv2.COLOR_BGR2Lab)
    lab[..., 0] = tone(lab[..., 0] / 100.0, black, white, gamma) * 100.0
    lab[..., 1] = lab[..., 1] * sat + k * 12.0
    lab[..., 2] = lab[..., 2] * sat + k * 75.0
    return np.clip(cv2.cvtColor(lab, cv2.COLOR_Lab2BGR), 0, 1)

SAT = 1.0  # how much of each photo's own colour the prints keep

def board_photo(img, seed, black=0.16, white=0.80, k=0.035, vig=0.28, soft=0.6, gamma=1.0):
    """A collage / clipping photo: faded colour print with a little grain and a soft edge darkening."""
    if soft > 0:
        img = cv2.GaussianBlur(img, (0, 0), soft * img.shape[1] / 1000)
    c = colour_print(img, black, white, gamma, SAT, k)
    out = c * vignette(*c.shape[:2], vig) + grain(c.shape, 0.012, seed)
    return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8)

# ---------------------------------------------------------------------------------------------------------- card 1
def matte(img):
    import onnxruntime as ort
    sess = ort.InferenceSession(ISNET, providers=["CPUExecutionProvider"])
    x = cv2.resize(img[..., ::-1], (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = ((x - 0.5) / 1.0).transpose(2, 0, 1)[None]
    m = sess.run(None, {sess.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / max(1e-6, m.max() - m.min())
    return cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)

src = load(os.path.join(PE, "photos/closeups/01_Palmer_Luckey_official_Anduril_headshot_looking_at_camera.jpg"))
src = crop_aspect(src, 0.8, cy=0.47, zoom=1.06)  # the reference card: 4:5, head in the upper third
src = cv2.resize(src, (1200, 1500), interpolation=cv2.INTER_AREA)
m = matte(src)
m = cv2.GaussianBlur(m, (0, 0), 1.2)
m = np.clip((m - 0.08) / 0.84, 0, 1)
C = colour_print(src, 0.05, 0.93, 0.95, SAT)
H, Wd = C.shape[:2]
yy, xx = np.mgrid[0:H, 0:Wd].astype(np.float32)
# a studio backdrop like the reference's portrait: mid grey, lighter behind the head, darker towards the edges
r = np.sqrt(((xx - Wd * 0.55) / (Wd * 0.75)) ** 2 + ((yy - H * 0.30) / (H * 0.80)) ** 2)
back = 0.50 - 0.13 * np.clip(r, 0, 1.4) ** 1.6 + cv2.GaussianBlur(np.random.default_rng(3).normal(0, 1, (H, Wd)).astype(np.float32), (0, 0), 40) * 0.012
card1 = C * m[..., None] + np.dstack([back] * 3) * (1 - m[..., None])
card1 = card1 + grain(card1.shape, 0.014, 11)
card1 = (np.clip(card1, 0, 1) * 255 + 0.5).astype(np.uint8)
save("card1.jpg", card1, 1100)

# ---------------------------------------------------------------------------------------------------------- card 2
# teen Palmer at his workbench holding his Oculus prototype (60 Minutes, 7:43-7:51); crop clear of the 60 MINUTES bug
bench = frame("60min_autonomous_weapons.mp4", 470.0)
c2 = bench[20:1060, 300:1132]  # 832 x 1040 = 4:5
C2 = colour_print(cv2.GaussianBlur(c2, (0, 0), 0.5), 0.05, 0.92, 1.05, SAT)
c2 = (np.clip(C2 + grain(C2.shape, 0.016, 12), 0, 1) * 255 + 0.5).astype(np.uint8)
save("card2.jpg", c2, 1100)

# --------------------------------------------------------------------------------------------- the headset collage
COMMONS = {  # file -> (crop aspect, cx, cy, zoom); all public domain (Evan-Amos, NASA, US Army)
    "vb_set": ("Virtual-Boy-Set.png", 0.82, 0.5, 0.42, 1.0),
    "vb_visor": ("Nintendo-Virtual-Boy-Visor-FL.jpg", 1.25, 0.5, 0.5, 1.15),
    "vb_leds": ("Nintendo-Virtual-Boy-Eye-LEDs.jpg", 1.0, 0.5, 0.5, 1.1),
    "vb_ctrl": ("Virtual-Boy-wController.jpg", 1.3, 0.45, 0.45, 1.0),
    "famicom3d": ("Famicom-3D-System.jpg", 1.55, 0.62, 0.5, 1.0),
    "nasa_view": ("AC89-0437-20_a.jpeg", 0.86, 0.5, 0.5, 1.0),
    "vr_helm": ("VR-Helm.jpg", 1.35, 0.42, 0.45, 1.05),
    "vr_helm_b": ("VR-Helm.jpg", 0.8, 0.40, 0.42, 1.55),
    "famicom_b": ("Famicom-3D-System.jpg", 1.0, 0.70, 0.48, 1.6),
}
for i, (name, (f, asp, cx, cy, z)) in enumerate(COMMONS.items()):
    im = crop_aspect(load(os.path.join(COM, f)), asp, cx, cy, z)
    save(f"{name}.jpg", board_photo(im, 100 + i, black=0.17, white=0.82, k=0.04, vig=0.30), 900)

# ------------------------------------------------------------------------ the garage / prototype pictures for the pan
PAN = {  # name -> (video, time, crop x0, y0, x1, y1)
    "bench_wide": ("60min_autonomous_weapons.mp4", 466.5, 300, 200, 1786, 1079),
    "dk1_smile": ("circuit_war_king.mp4", 315.0, 0, 60, 1760, 1080),
    "dk1_on": ("circuit_war_king.mp4", 317.3, 0, 60, 1760, 1080),
    "desk": ("circuit_war_king.mp4", 321.6, 0, 60, 1760, 1080),
    "dk1_macro": ("circuit_war_king.mp4", 319.6, 0, 60, 1760, 1080),
    "sketch": ("wsj_reinvent_defense.mp4", 94.6, 0, 140, 1920, 640),
    "solder": ("wsj_reinvent_defense.mp4", 93.2, 380, 60, 1240, 1000),
    "wear_dk1": ("60min_autonomous_weapons.mp4", 474.0, 330, 30, 1700, 1080),
}
for i, (name, (v, t, x0, y0, x1, y1)) in enumerate(PAN.items()):
    im = frame(v, t)[y0:y1, x0:x1]
    save(f"{name}.jpg", board_photo(im, 200 + i, black=0.13, white=0.86, k=0.03, vig=0.22, soft=0.35), 1100)
dk1 = crop_aspect(load(os.path.join(COM, "Oculus_Rift_-_Developer_Version_-_Front.jpg")), 1.45, 0.5, 0.5, 1.0)
save("dk1_front.jpg", board_photo(dk1, 300, black=0.12, white=0.90, k=0.03, vig=0.2, soft=0.3), 1000)  # CC BY 3.0, S. Stabinger
fore = load(os.path.join(PE, "photos/closeups/07_Palmer_Luckey_Oculus_era_smiling_with_Rift_on_forehead.jpg"))
save("forehead.jpg", board_photo(fore, 301, black=0.12, white=0.88, k=0.03, vig=0.22, soft=0.3), 1000)
young = load(os.path.join(PE, "photos/final_palmer/46_luckey_Palmer_Luckey_wearing_Rift_DK1_SVVR_2014.jpg"))
save("wear_dk1_b.jpg", board_photo(crop_aspect(young, 1.25, 0.5, 0.45, 1.0), 302, black=0.12, white=0.88, k=0.03, vig=0.22), 1000)

# ------------------------------------------------------------------------------------------- window light (gobo)
# soft bands of sunlight through a window, as a luminance mask: 1 = lit, 0 = shadow; the scene multiplies by it
GW, GH = 3600, 2400
yy, xx = np.mgrid[0:GH, 0:GW].astype(np.float32)
ang = np.radians(28)
u = xx * np.cos(ang) + yy * np.sin(ang)          # across the bands
v = -xx * np.sin(ang) + yy * np.cos(ang)
period = 820.0
ph = (u % period) / period
lit = (np.clip((ph - 0.10) / 0.06, 0, 1) * np.clip((0.62 - ph) / 0.06, 0, 1))  # one wide pane of light per period
mullion = np.exp(-(((xx - GW * 0.22) / 70.0) ** 2))  # a vertical window post
lit = lit * (1 - 0.85 * mullion)
lit = cv2.GaussianBlur(lit, (0, 0), 38)
cv2.imwrite(os.path.join(OUT, "window_light.png"), (np.clip(lit, 0, 1) * 255 + 0.5).astype(np.uint8))
print("wrote window_light.png")
# the same light as a multiply layer (lit = 1.0, shadow = 0.58); the composition fades it in at half strength and keeps
# it off the last wall's type
mul = 0.58 + 0.42 * np.clip(lit, 0, 1)
cv2.imwrite(os.path.join(OUT, "window_mul.jpg"), (mul * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 92])
print("wrote window_mul.jpg")

# ------------------------------------------------------------------------------------------------- paper texture
# the repo's paper scan, normalised to a multiply layer: the mottling and fibres stay, the black specks become faint
# dust (the reel's paper barely shows any), mirror-tiled so the long board has no seam
p = cv2.imread(os.path.join(ROOT, "public/dist/tex/paper_wide.jpg"), 0).astype(np.float32)
pv = p / np.median(p)
pv = np.where(pv < 0.95, 0.95 - (0.95 - pv) * 0.18, pv)
pv = np.clip(pv, 0.9, 1.0)
pv = np.hstack([pv, pv[:, ::-1]])
cv2.imwrite(os.path.join(OUT, "paper_mul.jpg"), (pv * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
print("wrote paper_mul.jpg")
