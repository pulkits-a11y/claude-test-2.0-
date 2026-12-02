"""v6 note #3: a quiet paper texture for the white "So why is a dictation company..." frame (2200 x 1240, so the
slow camera push and drift never show an edge). Off-white #F6F5F2 with fine grain, a faint large-scale mottle and a
soft light falloff to the corners. Writes source/textures/paper.png.   Usage: python3 make_paper.py"""
import numpy as np
from PIL import Image, ImageFilter

W, H = 2200, 1240
rng = np.random.default_rng(7)
base = np.array([246, 245, 242], np.float32)
fine = rng.normal(0, 5.5, (H, W)).astype(np.float32)
mott = Image.fromarray(np.clip(128 + rng.normal(0, 60, (H // 8, W // 8)), 0, 255).astype(np.uint8))
mott = np.asarray(mott.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(30)), np.float32) - 128
fib = Image.fromarray(np.clip(128 + rng.normal(0, 70, (H, W // 3)), 0, 255).astype(np.uint8))
fib = np.asarray(fib.resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(1.2)), np.float32) - 128
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
fall = -16.0 * np.clip(r - 0.35, 0, None) ** 1.6
lum = fine + 0.2 * mott + 0.07 * fib + fall
img = np.clip(base[None, None, :] + lum[..., None], 0, 255).astype(np.uint8)
Image.fromarray(img, 'RGB').save('/home/user/claude-test-2.0-/wispr-doorlist/reel/source/textures/paper.png')
print('ok', img.mean(axis=(0, 1)))
