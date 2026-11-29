#!/usr/bin/env python3
"""Build the critics' views of the current version: strips (tsrct filmstrip), consecutive MP4 frames,
100% crops from the MP4, and the audio measurements. Writes into critic-input/reel/."""
import json, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = '/home/user/claude-test-2.0-/palantir-reel/Palantir-Reel-Build'
T = '/root/.local/share/Tesseract/bin/tsrct'
PROJ = f'{ROOT}/Palantir-Reel.tsrct'
MP4 = f'{ROOT}/Previews/Palantir-Reel_preview_720p.mp4'
OUT = f'{ROOT}/.tesseract-work/critic-input/reel'
TMP = f'{ROOT}/.tesseract-work/critic-tmp'
os.makedirs(TMP, exist_ok=True)
LBL = ImageFont.truetype(f'{ROOT}/source/fonts/JetBrainsMono-Bold.ttf', 18)


def ms(f):
    return int(f * 1000 / 30) + 5


def strip(name, frames, tile=(180, 320), per_row=8):
    r = subprocess.run([T, 'filmstrip', '--project', PROJ, '--output', f'{OUT}/{name}.png', '--timestamps-ms',
                        *[str(ms(f)) for f in frames], '--tile-width', str(tile[0]), '--tile-height', str(tile[1]),
                        '--items-per-row', str(per_row)], capture_output=True, text=True, check=True)
    info = json.loads([l for l in r.stdout.splitlines() if l.startswith('{')][-1])
    print(name, info['frameCount'], info['width'], info['height'])


STRIPS = {
    'overview-0-18s': [6 + 36 * i for i in range(15)] + [538],
    'overview-18-37s': [560 + 36 * i for i in range(15)] + [1107],
    'opening-0-2s': [0, 3, 6, 9, 12, 16, 20, 23, 25, 27, 29, 31, 34, 38, 44, 50],
    'article-and-eye-2-5s': [52, 55, 58, 61, 64, 67, 70, 76, 84, 89, 101, 110, 120, 128, 139, 146],
    'silhouette-flicker-and-id-card-5-7s': [141, 143, 145, 147, 149, 151, 153, 158, 166, 171, 174, 177, 181, 187, 195, 204],
    'whip-flash-pushdown-7-10s': [207, 209, 211, 213, 219, 230, 243, 245, 248, 256, 266, 285, 287, 289, 292, 300],
    'screens-phone-wall-10-21s': [312, 328, 341, 352, 362, 373, 376, 410, 470, 495, 503, 515, 579, 590, 606, 618],
    'pages-stone-21-30s': [640, 680, 706, 720, 734, 760, 776, 786, 789, 800, 830, 870, 896, 904, 912, 920],
    'pullback-card-ending-30-37s': [923, 925, 927, 929, 931, 950, 970, 979, 990, 993, 1010, 1060, 1089, 1095, 1103, 1108],
}


def mp4_frames(frames):
    frames = sorted(set(frames))
    sel = '+'.join(f'eq(n\\,{f})' for f in frames)
    for p in os.listdir(TMP):
        if p.startswith('m'):
            os.remove(f'{TMP}/{p}')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', MP4, '-vf', f"select='{sel}'", '-vsync', 'vfr', f'{TMP}/m%03d.png'], check=True)
    return {f: Image.open(f'{TMP}/m{i + 1:03d}.png').convert('RGB') for i, f in enumerate(frames)}


def label(im, text):
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=LBL)
    d.rectangle([0, 0, w + 12, 28], fill=(0, 0, 0))
    d.text((6, 4), text, font=LBL, fill=(255, 255, 255))


def tc(f):
    s = f / 30
    return f"{int(s // 60)}:{s % 60:05.2f}"


def consecutive(name, f0, n=12, tile=(180, 320), per_row=6):
    fr = list(range(f0, f0 + n))
    ims = mp4_frames(fr)
    rows = (n + per_row - 1) // per_row
    sheet = Image.new('RGB', (per_row * tile[0], rows * tile[1]), (0, 0, 0))
    for i, f in enumerate(fr):
        im = ims[f].resize(tile, Image.LANCZOS)
        label(im, f"f{f}")
        sheet.paste(im, ((i % per_row) * tile[0], (i // per_row) * tile[1]))
    sheet.save(f'{OUT}/{name}.png')
    print(name, sheet.size)


def crops(name, items):
    """items: (frame, (x0, y0, x1, y1) in 720p pixels, label); 2 x 2 grid of 720 x 360 crops at 100%."""
    ims = mp4_frames([f for f, _, _ in items])
    sheet = Image.new('RGB', (1440, 720), (0, 0, 0))
    for i, (f, box, what) in enumerate(items):
        c = ims[f].crop(box)
        label(c, f"{what} {tc(f)}")
        sheet.paste(c, ((i % 2) * 720, (i // 2) * 360))
    sheet.save(f'{OUT}/{name}.png')
    print(name, sheet.size)


def audio():
    r = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', MP4, '-af', 'ebur128=peak=true', '-f', 'null', '-'],
                       capture_output=True, text=True)
    summ = r.stderr[r.stderr.rfind('Summary:'):]
    I = re.search(r'I:\s+(-?[\d.]+) LUFS', summ).group(1)
    LRA = re.search(r'LRA:\s+(-?[\d.]+) LU', summ).group(1)
    TP = re.search(r'Peak:\s+(-?[\d.]+) dBFS', summ).group(1)
    r2 = subprocess.run(['ffmpeg', '-hide_banner', '-nostats', '-i', MP4, '-af', 'pan=mono|c0=0.5*c0+0.5*c1,ebur128', '-f', 'null', '-'],
                        capture_output=True, text=True)
    s2 = r2.stderr[r2.stderr.rfind('Summary:'):]
    Im = re.search(r'I:\s+(-?[\d.]+) LUFS', s2).group(1)
    pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-show_streams', '-show_format', '-of', 'json', MP4],
                                   capture_output=True, text=True).stdout)
    v = [s for s in pr['streams'] if s['codec_type'] == 'video'][0]
    a = [s for s in pr['streams'] if s['codec_type'] == 'audio'][0]
    open(f'{OUT}/audio-loudness.md', 'w').write(
        "# Audio measurements\n\nContent: the supplied voiceover only. There is no music and there are no sound effects. "
        "A true-peak limiter sits on the master.\n\n"
        f"Exported MP4 ({a['codec_name'].upper()}, {int(a.get('bit_rate', 0)) // 1000} kb/s, {int(a['sample_rate']) // 1000} kHz "
        f"{a.get('channel_layout', '')}, {float(a['duration']):.2f} s), measured after decoding:\n\n"
        f"- Integrated loudness: {I} LUFS\n- True peak: {TP} dBTP\n- Loudness range: {LRA} LU\n"
        f"- Mono fold-down (0.5 L + 0.5 R): {Im} LUFS integrated\n\n"
        f"Video stream: {v['codec_name'].upper()}, {v['width']} x {v['height']}, {v['r_frame_rate']} fps, "
        f"{v.get('nb_frames', '?')} frames, {float(v['duration']):.2f} s.\n")
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP4, '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    W_, H_ = 1400, 360
    im = Image.new('RGB', (W_, H_ + 40), (16, 16, 18))
    d = ImageDraw.Draw(im)
    n = len(x) // W_
    for i in range(W_):
        seg = x[i * n:(i + 1) * n]
        pk = float(np.max(np.abs(seg))) if len(seg) else 0
        rms = float(np.sqrt(np.mean(seg ** 2))) if len(seg) else 0
        d.line([(i, H_ / 2 - pk * H_ / 2), (i, H_ / 2 + pk * H_ / 2)], fill=(90, 120, 170))
        d.line([(i, H_ / 2 - rms * H_ / 2), (i, H_ / 2 + rms * H_ / 2)], fill=(200, 220, 255))
    for sec in range(0, 38, 2):
        xx = sec * W_ / (len(x) / 8000)
        d.line([(xx, H_), (xx, H_ + 8)], fill=(200, 200, 200))
        d.text((xx + 2, H_ + 10), f"{sec}s", font=ImageFont.truetype(f'{ROOT}/source/fonts/JetBrainsMono-Regular.ttf', 13), fill=(200, 200, 200))
    d.text((8, 6), "Waveform of the exported MP4 (mono fold-down): peak (dark) and RMS (light), full scale = 0 dBFS",
           font=ImageFont.truetype(f'{ROOT}/source/fonts/JetBrainsMono-Regular.ttf', 14), fill=(230, 230, 230))
    im.save(f'{OUT}/audio-waveform-peak-rms.png')
    print('audio', I, TP, LRA, Im)


if __name__ == '__main__':
    for k, v in STRIPS.items():
        strip(k, v)
    consecutive('consecutive-frames-430-441-camera-and-stepping', 430)
    crops('mp4-720p-crops-100pct-redtype-0m00.67-highlighter-0m02.40-idcard-0m06.67-irs-0m10.40',
          [(20, (0, 253, 720, 613), 'red type'), (72, (0, 460, 720, 820), 'highlighter'),
           (200, (0, 150, 720, 510), 'ID card'), (312, (0, 287, 720, 647), 'IRS TV')])
    crops('mp4-720p-crops-100pct-phone-0m17.17-wall-0m20.33-spy-0m30.50',
          [(515, (0, 287, 720, 647), 'phone, top'), (515, (0, 647, 720, 1007), 'phone, bottom + caption'),
           (610, (0, 393, 720, 753), 'wall screens'), (915, (0, 767, 720, 1127), 'spy on people.')])
    crops('mp4-720p-crops-100pct-label-0m09.00-number-0m12.10-card-0m32.83-hint-0m36.83',
          [(270, (0, 500, 720, 860), 'CIA label'), (363, (0, 440, 720, 800), '$130 MILLION'),
           (985, (0, 420, 720, 780), 'THEY CHOSE IT.'), (1105, (0, 447, 720, 807), "I'D TAKE THE HINT.")])
    audio()
