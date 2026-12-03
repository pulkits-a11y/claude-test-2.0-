"""v6 hook cutouts: Tanay on the Voice Summit stage (B32, 89.0 s, 42 frames at 25 fps; v7 holds the card to frame 41), background removed.

The v5 review (note #4) asked for better Tanay footage than the B34 interview frames. B32 is the summit's own
stage camera: sharp, evenly lit, a flat backdrop, no burned-in subtitles. Tanay looks off to the side with a slight
smile, gesturing with his left hand.

Writes source/cutouts/hook6_frames/hNNN.png (1920x1080, alpha): the source scaled by S and placed so his face sits
at FACE on the frame and his jacket runs off the bottom edge (no gap under him).
Needs: ffmpeg, rembg (u2net_human_seg), Pillow.   Usage: python3 hook_cutout6.py [--test]
"""
import glob, os, subprocess, sys, tempfile
from PIL import Image

ROOT = '/home/user/claude-test-2.0-/wispr-doorlist/reel'
OUT = ROOT + '/source/cutouts/hook6_frames/'
T0, N = 89.0, 67                 # v9: 67 frames (the card runs to the whip; B32 dissolves to the next guest at 67)
S = 1.3                        # source px -> frame px (head in the top half, jacket to the bottom edge)
SRC_FACE = (898, 236)          # anchor in the B32 source frame (his body centre x, his face y)
FACE = (960, 209)              # where it lands on the 1920x1080 frame: body centred, face in the upper third
CLEAR_X = 1920                 # alpha cleared right of this (nothing: his gesturing hand stays)


def place(rgba):
    w, h = rgba.size
    im = rgba.resize((round(w * S), round(h * S)), Image.LANCZOS)
    out = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
    out.paste(im, (round(FACE[0] - SRC_FACE[0] * S), round(FACE[1] - SRC_FACE[1] * S)))
    a = out.getchannel('A')
    a.paste(0, (CLEAR_X, 0, 1920, 1080))
    out.putalpha(a)
    return out


def main(test=False):
    from rembg import remove, new_session
    raw = tempfile.mkdtemp(prefix='hook6_raw_')
    n = 1 if test else N
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(T0), '-i', ROOT + '/source/broll/B32.mp4',
                    '-frames:v', str(n), '-vf', 'fps=25', raw + '/f%03d.png'], check=True)
    os.makedirs(OUT, exist_ok=True)
    s = new_session('u2net_human_seg')
    for k, p in enumerate(sorted(glob.glob(raw + '/*.png'))):
        if os.path.exists(OUT + f'h{k + 1:03d}.png'):      # keep frames already cut
            continue
        im = Image.open(p).convert('RGB')
        m = remove(im, session=s, only_mask=True, post_process_mask=True)
        rgba = im.copy()
        rgba.putalpha(m)
        place(rgba).save(OUT + f'h{k + 1:03d}.png')
    print('wrote', n, 'frames to', OUT)


if __name__ == '__main__':
    main('--test' in sys.argv)
