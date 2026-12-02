"""Contact sheet: one frame per shot, taken from the exported MP4.

Usage: python3 contact_sheet.py <video.mp4> <out.jpg>
Each tile is the shot's middle frame, labelled with shot number, frames and source.
"""
import json, os, subprocess, sys, tempfile
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import TL, win

WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(WORK)
SEL = json.load(open(WORK + '/selects/selects.json'))
FONT = ROOT + '/source/fonts/Inter_28pt-Medium.ttf'

# what each shot shows when it is not a footage select
BUILT = {5: 'B06 icon + "Doorlist"', 10: 'A01 + "QR codes"', 13: 'map + 400+', 15: 'B09 + 3M',
         19: 'black beat', 24: 'B25 chart (backup)', 25: 'A02 + "model"', 29: 'Wispr symbol',
         33: 'C04-C06 + "distribution"', 34: 'B35 + $2B', 35: 'B30 headline (C07)', 39: 'node diagram',
         40: 'editorial page', 42: 'Doorlist icon', 46: 'pinwheel / black beat', 1: 'C01 post card + B04'}


def main(video, out):
    cols, tw = 6, 400
    th = tw * 9 // 16
    lab = 34
    shots = TL['shots']
    rows = (len(shots) + cols - 1) // cols
    head = 70
    sheet = Image.new('RGB', (cols * tw + (cols + 1) * 8, head + rows * (th + lab + 8) + 8), (18, 18, 18))
    d = ImageDraw.Draw(sheet)
    f_big = ImageFont.truetype(FONT, 30)
    f_small = ImageFont.truetype(FONT, 17)
    d.text((10, 16), f'Wispr Flow x Doorlist  ·  contact sheet, one frame per shot  ·  {len(shots)} shots  ·  '
                     f'{TL["frames"]} frames @ 25 fps ({TL["frames"] / 25:.2f} s)', font=f_big, fill=(235, 235, 235))
    tmp = tempfile.mkdtemp()
    for i, s in enumerate(shots):
        n = s['shot']
        a, e = win(n)
        f = a + (e - a) // 2
        png = f'{tmp}/s{n}.png'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', video, '-vf', f'select=eq(n\\,{f})', '-vframes', '1', png],
                       check=True)
        im = Image.open(png).convert('RGB').resize((tw, th), Image.LANCZOS)
        x = 8 + (i % cols) * (tw + 8)
        y = head + (i // cols) * (th + lab + 8)
        sheet.paste(im, (x, y + lab))
        src = SEL[str(n)]['src'] if str(n) in SEL else ''
        what = BUILT.get(n, src)
        d.text((x, y + 6), f'{n:02d}  ·  {a}–{e - 1}  ·  {what}', font=f_small, fill=(255, 214, 90))
    sheet.save(out, quality=90)
    print(out, sheet.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
