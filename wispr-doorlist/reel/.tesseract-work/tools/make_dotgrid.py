"""World-locked dot-grid textures (v7 notes #6, #9-#11).

A PNG placed inside a moving world group stays stuck to its position, so a camera move reads as the camera moving.
(The dot_matrix shader samples in screen space, so it cannot do this.)

usage: python3 make_dotgrid.py NAME W H PITCH DOT RGB ALPHA [PLUS_EVERY PLUS_ALPHA]
"""
import sys
from PIL import Image, ImageDraw

SS = 3  # supersample for round dots


def make(path, w, h, pitch, dot, rgb, alpha, plus_every=0, plus_alpha=0, phase=None):
    im = Image.new('RGBA', (w * SS, h * SS), rgb + (0,))
    d = ImageDraw.Draw(im)
    r = dot * SS / 2
    ox, oy = phase if phase else ((w % pitch) / 2, (h % pitch) / 2)
    nx, ny = int(w // pitch) + 1, int(h // pitch) + 1
    for j in range(ny):
        for i in range(nx):
            x, y = (ox + i * pitch) * SS, (oy + j * pitch) * SS
            if plus_every and i % plus_every == 0 and j % plus_every == 0:
                a = int(255 * plus_alpha)
                arm, t = 9 * SS, 1.1 * SS
                d.rectangle([x - arm, y - t, x + arm, y + t], fill=rgb + (a,))
                d.rectangle([x - t, y - arm, x + t, y + arm], fill=rgb + (a,))
            else:
                d.ellipse([x - r, y - r, x + r, y + r], fill=rgb + (int(255 * alpha),))
    im = im.resize((w, h), Image.LANCZOS)
    im.save(path, optimize=True)
    print(path, w, h)


if __name__ == '__main__':
    a = sys.argv[1:]
    name, w, h, pitch, dot = a[0], int(a[1]), int(a[2]), float(a[3]), float(a[4])
    rgb = tuple(int(a[5].lstrip('#')[k:k + 2], 16) for k in (0, 2, 4))
    alpha = float(a[6])
    pe = int(a[7]) if len(a) > 7 else 0
    pa = float(a[8]) if len(a) > 8 else 0
    ph = (float(a[9]), float(a[10])) if len(a) > 10 else None
    make('/home/user/claude-test-2.0-/wispr-doorlist/reel/source/textures/' + name, w, h, pitch, dot, rgb, alpha, pe, pa, ph)
