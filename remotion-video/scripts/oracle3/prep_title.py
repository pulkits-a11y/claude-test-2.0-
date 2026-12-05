"""The title card's photo for BuffettOracle3: Buffett in colour on a dark black-and-white vault, like the reference
reel's "Ari Rastegar / American investor" card (its man in muted colour, the room around him grey and dark).
  1. upscale x4 with Real-ESRGAN's general model (realesr-general-x4v3.pth, BSD-3) and bring it down to 2600 px wide,
     enough for the card's 1.53x framing at 1080p without softness
  2. cut Buffett out with ISNet (isnet-general-use.onnx, Apache-2.0), the mask shrunk a little so no gold from the
     boxes behind his hair stays coloured
  3. grade: the background to grey, darker and flatter (the reel's room sits at 15-60 of 255 around the type); Buffett
     a little less saturated, his whites kept
usage (from remotion-video/): python3 -I scripts/oracle3/prep_title.py <photo> <realesr-general-x4v3.pth> <isnet-general-use.onnx>
writes public/buffett_oracle3/title/buffett.jpg (and buffett_mask.png for checking)
"""
import os, sys
import numpy as np, cv2

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "public/buffett_oracle3/title")
photo, esr_path, isnet_path = sys.argv[1:4]
WIDTH = 2600


def upscale(img):
    import torch
    from torch import nn
    from torch.nn import functional as F

    class SRVGGNetCompact(nn.Module):
        def __init__(self, feat=64, conv=32, scale=4):
            super().__init__()
            self.scale = scale
            body = [nn.Conv2d(3, feat, 3, 1, 1), nn.PReLU(num_parameters=feat)]
            for _ in range(conv):
                body += [nn.Conv2d(feat, feat, 3, 1, 1), nn.PReLU(num_parameters=feat)]
            body.append(nn.Conv2d(feat, 3 * scale * scale, 3, 1, 1))
            self.body = nn.ModuleList(body)
            self.up = nn.PixelShuffle(scale)

        def forward(self, x):
            out = x
            for layer in self.body:
                out = layer(out)
            return self.up(out) + F.interpolate(x, scale_factor=self.scale, mode="nearest")

    net = SRVGGNetCompact()
    sd = torch.load(esr_path, map_location="cpu")
    net.load_state_dict(sd.get("params", sd.get("params_ema", sd)), strict=True)
    net.eval()
    torch.set_num_threads(max(1, os.cpu_count() or 1))
    rgb = img[..., ::-1].astype(np.float32) / 255.0
    h, w = rgb.shape[:2]
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    tile, pad = 256, 12
    with torch.no_grad():
        for y in range(0, h, tile):
            for x in range(0, w, tile):
                y0, x0 = max(0, y - pad), max(0, x - pad)
                y1, x1 = min(h, y + tile + pad), min(w, x + tile + pad)
                t = torch.from_numpy(rgb[y0:y1, x0:x1].transpose(2, 0, 1).copy())[None]
                o = net(t)[0].numpy().transpose(1, 2, 0)
                yy, xx = (y - y0) * 4, (x - x0) * 4
                th, tw = min(tile, h - y) * 4, min(tile, w - x) * 4
                out[y * 4 : y * 4 + th, x * 4 : x * 4 + tw] = o[yy : yy + th, xx : xx + tw]
    out = np.clip(out, 0, 1)[..., ::-1]
    return (out * 255 + 0.5).astype(np.uint8)


def cutout(img):
    import onnxruntime as ort
    sess = ort.InferenceSession(isnet_path, providers=["CPUExecutionProvider"])
    x = cv2.resize(img[..., ::-1], (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    x = ((x - 0.5) / 1.0).transpose(2, 0, 1)[None]
    m = sess.run(None, {sess.get_inputs()[0].name: x})[0][0, 0]
    m = (m - m.min()) / max(1e-6, m.max() - m.min())
    return cv2.resize(m, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC).clip(0, 1)


src = cv2.imread(photo, cv2.IMREAD_COLOR)
mask = cutout(src)
big = upscale(src)
h = int(round(big.shape[0] * WIDTH / big.shape[1]))
img = cv2.resize(big, (WIDTH, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
m = cv2.resize(mask, (WIDTH, h), interpolation=cv2.INTER_CUBIC)
k = max(1, int(WIDTH / 1672 * 3))
m = cv2.erode(m, np.ones((2 * k + 1, 2 * k + 1), np.uint8))  # keep the colour off the gold behind his hair
m = cv2.GaussianBlur(m, (0, 0), WIDTH / 1672 * 2.0).clip(0, 1)[..., None]

L = (img * np.array([0.114, 0.587, 0.299], np.float32)).sum(2, keepdims=True)
bg = 0.035 + 0.52 * np.power(L, 1.18)  # grey, darker and flatter
bg = np.repeat(bg, 3, 2)
sat = 0.78
person = L + (img - L) * sat
person = np.clip(person * 0.97 + 0.005, 0, 1)
out = bg * (1 - m) + person * m
os.makedirs(OUT, exist_ok=True)
cv2.imwrite(os.path.join(OUT, "buffett.jpg"), (out * 255 + 0.5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
cv2.imwrite(os.path.join(OUT, "buffett_mask.png"), (m[..., 0] * 255).astype(np.uint8))
print("wrote", os.path.join(OUT, "buffett.jpg"), out.shape)
