"""White-on-black person matte of a frame (MediaPipe selfie segmenter), firm but anti-aliased edge."""
import sys, numpy as np, mediapipe as mp
from mediapipe.tasks.python import vision, BaseOptions
from PIL import Image, ImageFilter
model, src, out = sys.argv[1], sys.argv[2], sys.argv[3]
seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(
    base_options=BaseOptions(model_asset_path=model), output_confidence_masks=True))
img = mp.Image.create_from_file(src)
res = seg.segment(img)
ms = [np.squeeze(np.array(m.numpy_view())) for m in res.confidence_masks]
p = ms[-1] if len(ms) == 2 and model.endswith('segmenter.tflite') else (ms[0] if len(ms) == 1 else 1.0 - ms[0])
p = np.array(Image.fromarray((p * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))) / 255.0
m = np.clip((p - 0.4) / 0.2, 0, 1)
Image.fromarray((m * 255).astype(np.uint8), 'L').convert('RGB').save(out)
seg.close(); print(out, len(ms), 'coverage %.1f%%' % (100 * m.mean()))
