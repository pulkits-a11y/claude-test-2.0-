"""rawcanvas_R_white.png: the RawCanvas R mark, white on transparent, 400 px tall.

Source: the R monogram served by rawcanvas.co as the site icon (black R on a white rounded card,
4152 x 4204 PNG). Alpha = darkness of the R inside the card; cropped to the R with a 20 px margin.

usage: python3 -I make_logo.py SOURCE.png OUT.png
"""
import sys

import numpy as np
from PIL import Image


def main(src, out):
    im = np.array(Image.open(src).convert("RGBA")).astype(np.float32)
    lum, al = im[..., :3].mean(-1), im[..., 3]
    ys, xs = np.nonzero((lum < 100) & (al > 250))
    pad = 20
    y0, y1, x0, x1 = ys.min() - pad, ys.max() + 1 + pad, xs.min() - pad, xs.max() + 1 + pad
    a = np.where(al > 250, 255 - lum, 0)[y0:y1, x0:x1]
    rgba = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
    rgba[..., :3] = 255
    rgba[..., 3] = np.clip(a, 0, 255).astype(np.uint8)
    o = Image.fromarray(rgba, "RGBA")
    o.resize((round(o.size[0] * 400 / o.size[1]), 400), Image.LANCZOS).save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
