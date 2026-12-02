"""Retime the generated phone-toss clip (24 fps, 121 frames) to 21 frames at 25 fps: 0:07.6-0:08.4 of the edit."""
import os, subprocess, tempfile, shutil
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
SRC = ROOT + '/source/higgsfield/phone_toss_qr_seedance.mp4'
OUT = ROOT + '/source/higgsfield/phone_toss_qr_0760_0840.mp4'
toss = [round(60 * (1 - (1 - i / 8) ** 2.2)) for i in range(9)]        # toss eases into the landing
SEQ = toss + [82, 84, 86, 88, 90, 92, 95, 98, 103, 108, 114, 120]       # glitch, flash, clean QR
tmp = tempfile.mkdtemp()
subprocess.run(['ffmpeg', '-v', 'error', '-i', SRC, '-start_number', '0', f'{tmp}/s%03d.png'], check=True)
for k, f in enumerate(SEQ):
    shutil.copy(f'{tmp}/s{f:03d}.png', f'{tmp}/o{k:03d}.png')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '25', '-i', f'{tmp}/o%03d.png', '-c:v', 'libx264',
                '-crf', '12', '-pix_fmt', 'yuv420p', '-g', '1', OUT], check=True)
shutil.rmtree(tmp)
print(len(SEQ), SEQ)
