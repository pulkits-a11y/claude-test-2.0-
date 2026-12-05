"""The bill close-ups for BuffettOracle2's cash run: public-domain scans of US banknotes (Wikimedia Commons; US
currency designs are works of the US government) in the reel's sepia grade, enlarged 2x with a light sharpen so the
composition can push in on the portraits. Writes public/buffett_oracle2/money/<name>.jpg.
usage (from remotion-video/): python3 -I scripts/oracle2/prep_money.py <scans dir>
"""
import os, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)  # -I leaves the script's own folder off the path
from grade_lib import grade  # noqa: E402

src = sys.argv[1]
OUT = os.path.join(ROOT, "public/buffett_oracle2/money")
SCANS = {
    "bill10": "US_S10_Series_2003_obverse.jpg",
    "bill50": "50_USD_Series_2004_Note_Front.jpg",
    "bill100": "Obverse_of_the_series_2009_S100_Federal_Reserve_Note.jpg",
    "bill1": "US_one_dollar_bill_obverse_series_2009.jpg",
}
os.makedirs(OUT, exist_ok=True)
for name, f in SCANS.items():
    im = cv2.imread(os.path.join(src, f)).astype(np.float32)
    L = im @ np.array([0.114, 0.587, 0.299], np.float32)
    lo, hi = np.percentile(L, 1.0), np.percentile(L, 99.5)
    g = np.clip(grade(im, "sepia", lo, hi, 0.0), 0, 255)
    h, w = g.shape[:2]
    big = cv2.resize(g, (w * 2, h * 2), interpolation=cv2.INTER_LANCZOS4)
    soft = cv2.GaussianBlur(big, (0, 0), 1.6)
    big = np.clip(big + 0.55 * (big - soft), 0, 255).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, f"{name}.jpg"), big, [cv2.IMWRITE_JPEG_QUALITY, 92])
    print(f"{name}: {big.shape[1]}x{big.shape[0]} from {f}")
