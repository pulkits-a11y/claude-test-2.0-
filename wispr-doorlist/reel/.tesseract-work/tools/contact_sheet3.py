"""v3 contact sheet: one tile per cut, found by scene detection on the exported MP4.

Usage: python3 contact_sheet3.py <video.mp4> <out.jpg>
Each tile is the middle frame of a segment between two detected cuts, labelled with the
scene, the segment's frames (25 fps) and its time. Segments shorter than 3 frames (glitch
micro-cuts, white flashes, negative frames) are folded into the next segment.
"""
import os, re, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT = ROOT + '/source/fonts/Inter_28pt-Medium.ttf'
FPS = 25
SCENES = [(0, 'S1 hook'), (90, 'S2 Doorlist reveal'), (115, 'S3 UVA, wristbands, QR'), (211, 'S4 campuses, users'),
          (307, 'S5 why a party app'), (390, 'S6 voice-AI race'), (469, 'S7 funding'), (524, 'S8 distribution'),
          (620, 'S9 acquisition logic'), (780, 'S10 Doorlist'), (823, 'S11 keep a competitor alive'),
          (890, 'S12 ending')]


def scene_of(f):
    return [n for a, n in SCENES if a <= f][-1].split(' ')[0]


def cuts(video, thr=0.14):
    out = subprocess.run(['ffmpeg', '-hide_banner', '-i', video, '-vf', f"select='gt(scene,{thr})',showinfo",
                          '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    ts = [float(m) for m in re.findall(r'pts_time:([0-9.]+)', out)]
    return sorted({int(round(t * FPS)) for t in ts})


def frames_total(video):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0',
                                   '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', video], text=True)
    return int(out.strip())


def main(video, out):
    n = frames_total(video)
    bounds = [0] + [c for c in cuts(video) if 0 < c < n] + [n]
    segs = []
    a = 0
    for c in bounds[1:]:
        if c - a >= 3 or c == n:
            segs.append((a, c))
            a = c
    cols, tw = 8, 320
    th = tw * 9 // 16
    lab, head = 30, 70
    rows = (len(segs) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw, head + rows * (th + lab)), (18, 18, 20))
    d = ImageDraw.Draw(sheet)
    fb = ImageFont.truetype(FONT, 30)
    fs = ImageFont.truetype(FONT, 15)
    d.text((16, 8), f'Wispr Flow x Doorlist v3 · {os.path.basename(video)} · {n} frames at {FPS} fps · '
                    f'{len(segs)} segments (one tile per cut)', font=fb, fill=(235, 235, 235))
    d.text((16, 44), '   '.join(n for _, n in SCENES), font=ImageFont.truetype(FONT, 14), fill=(160, 160, 160))
    tmp = tempfile.mkdtemp()
    for i, (a, e) in enumerate(segs):
        mid = (a + e - 1) // 2
        p = f'{tmp}/{i:03d}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'select=eq(n\\,{mid}),scale={tw}:{th}',
                        '-frames:v', '1', p], check=True)
        x, y = (i % cols) * tw, head + (i // cols) * (th + lab)
        sheet.paste(Image.open(p).convert('RGB'), (x, y))
        d.text((x + 6, y + th + 6), f'{scene_of(mid)} · f{a}-{e - 1} · {a / FPS:.2f}s', font=fs, fill=(200, 200, 200))
    sheet.save(out, quality=90)
    print(out, len(segs), 'segments')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
