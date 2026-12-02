"""v3 hook cutouts: Tanay from B34 (354.6 s, 2 s = 50 frames at 25 fps), background removed.

Writes source/cutouts/hook_tanay/fNNN.png (source size, alpha) and
source/cutouts/hook_frames/hNNN.png (1920x1080, the cutout shifted +180, +150 so the
burned-in subtitles fall off the bottom of the frame). build3.py uses hook_frames.
Also writes source/cutouts/qr_doorlist.png (QR code that encodes "DOORLIST").

Needs: ffmpeg, rembg (model u2net_human_seg), Pillow, qrcode.
Usage: python3 hook_cutout.py
"""
import glob, os, subprocess, tempfile

from PIL import Image

ROOT = '/home/user/claude-test-2.0-/wispr-doorlist/reel'
CUT = ROOT + '/source/cutouts/'


def main():
    from rembg import remove, new_session
    raw = tempfile.mkdtemp(prefix='hook_raw_')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '354.6', '-i', ROOT + '/source/broll/B34.mp4', '-t', '2.0',
                    '-vf', 'fps=25', raw + '/f%03d.png'], check=True)
    os.makedirs(CUT + 'hook_tanay', exist_ok=True)
    os.makedirs(CUT + 'hook_frames', exist_ok=True)
    s = new_session('u2net_human_seg')
    for p in sorted(glob.glob(raw + '/*.png')):
        im = Image.open(p).convert('RGB')
        m = remove(im, session=s, only_mask=True, post_process_mask=True)
        rgba = im.copy()
        rgba.putalpha(m)
        rgba.save(CUT + 'hook_tanay/' + os.path.basename(p))
    for k in range(1, 51):
        im = Image.open(CUT + f'hook_tanay/f{k:03d}.png').convert('RGBA')
        out = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0))
        out.paste(im, (180, 150))
        out.save(CUT + f'hook_frames/h{k:03d}.png')

    import qrcode
    q = qrcode.QRCode(version=2, error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=20, border=0)
    q.add_data('DOORLIST')
    q.make(fit=True)
    q.make_image(fill_color='black', back_color='white').convert('RGB').save(CUT + 'qr_doorlist.png')


if __name__ == '__main__':
    main()
