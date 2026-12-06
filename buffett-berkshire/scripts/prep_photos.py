"""The centre pictures of "Berkshire Hathaway" (cards in the reel's three sizes, in the order they flash), from the user's Drive folders
(Warren_Buffett_script_photos and the annual-report folder; their sources.txt list where each comes from):

  python3 -I scripts/prep_photos.py <folder with the downloaded photos> <yunet.onnx>

People are framed head and shoulders around the face YuNet finds; places and scenes use a set centre and height
(fractions of the photo). Writes assets/pics/NN<size>_name.jpg (size B, m or s).
"""
import os, sys
import cv2
import numpy as np

SRC, YUNET = sys.argv[1], sys.argv[2]
OUT = "assets/pics"
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))
SIZE = {"B": (600, 912), "m": (600, 782), "s": (600, 690)}   # the reel's big, medium and small cards (w/h 0.66, 0.77, 0.87)
ORDER = [  # card size, file, framing: "face" or (centre x, centre y, height) as fractions of the photo
    ("B", "mill_sign.jpg", (0.43, 0.41, 0.70)),        # the Berkshire Hathaway sign over the mill (historic)
    ("B", "clock_tower.jpg", (0.397, 0.50, 1.00)),     # Hathaway Mills, New Bedford
    ("s", "report_1955.jpg", (0.50, 0.36, 0.70)),      # Berkshire Hathaway annual reports to the stockholders
    ("m", "report_1965.jpg", (0.50, 0.50, 1.00)),      # 1965: the year Buffett took control
    ("B", "yearbook_1947.jpg", (0.48, 0.50, 1.00)),    # halftone print: YuNet misses the face
    ("m", "office_1970s.jpg", (0.66, 0.42, 0.62)),
    ("B", "formal_1980s.jpg", "face"),
    ("s", "report_1966.jpg", (0.50, 0.50, 1.00)),
    ("B", "bw_seated.jpg", (0.55, 0.42, 0.70)),
    ("m", "suspenders.jpg", (0.30, 0.76, 0.48)),
    ("B", "premiere_2010.jpg", "face"),
    ("s", "dollar.jpg", (0.50, 0.50, 0.66)),
    ("B", "selectusa_2015.jpg", "face"),
    ("m", "certificate.jpg", (0.50, 0.50, 1.00)),      # Buffett holding a Berkshire Hathaway certificate
]
for k, (size, name, how) in enumerate(ORDER, 1):
    W, H = SIZE[size]
    im = cv2.imread(os.path.join(SRC, name))
    h_, w_ = im.shape[:2]
    if how == "face":
        _, faces = cv2.FaceDetectorYN.create(YUNET, "", (w_, h_), 0.6).detect(im)
        fx, fy, fw, fh = max(faces, key=lambda r: r[2] * r[3])[:4]
        ch = min(h_, fh * 3.1)                         # the face a third of the card's height
        cx, cy = fx + fw / 2, fy + fh / 2 + ch * 0.12
    else:
        cx, cy, ch = how[0] * w_, how[1] * h_, how[2] * h_
    cw = ch * W / H
    if cw > w_:
        cw, ch = w_, w_ * H / W
    x0 = int(np.clip(cx - cw / 2, 0, w_ - cw))
    y0 = int(np.clip(cy - ch / 2, 0, h_ - ch))
    crop = im[y0:y0 + int(ch), x0:x0 + int(cw)]
    up = crop.shape[0] < H
    crop = cv2.resize(crop, (W, H), interpolation=cv2.INTER_LANCZOS4 if up else cv2.INTER_AREA)
    if up:                                             # small sources: a light unsharp mask after the upscale
        crop = cv2.addWeighted(crop, 1.35, cv2.GaussianBlur(crop, (0, 0), 1.6), -0.35, 0)
    cv2.imwrite(os.path.join(OUT, "%02d%s_%s" % (k, size, name)), crop, [cv2.IMWRITE_JPEG_QUALITY, 93])
    print(k, name, (x0, y0, int(cw), int(ch)))
