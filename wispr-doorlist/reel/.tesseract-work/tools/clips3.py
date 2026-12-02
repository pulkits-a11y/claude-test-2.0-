"""v3 footage: one 25 fps select per clip id, cut from source/broll with a 0.4 s head handle.

CLIPS maps a clip id to (source, in-point s, frames needed, crop or None, mode).
mode 'full' crops/scales to exactly 1920x1080 (cover); 'card' keeps the source's own size.
Writes source/selects_v3/<id>.mp4 and .tesseract-work/selects/v3_clips.json.
Stills (STILLS) are single frames saved as PNG for photo cards.

Usage: python3 clips3.py [id ...]     (no ids: cut everything missing)
"""
import json, os, subprocess, sys

ROOT = '/home/user/claude-test-2.0-/wispr-doorlist/reel'
WORK = ROOT + '/.tesseract-work'
BROLL = ROOT + '/source/broll/'
OUT = ROOT + '/source/selects_v3/'
HANDLE = 0.4
FPS = 25
os.makedirs(OUT, exist_ok=True)
os.makedirs(OUT + 'stills', exist_ok=True)

CLIPS = {
    # S1 hook / parties
    'party_cheer':  ('B03', 127.0, 16, None, 'full'),        # packed UVA crowd cheering, arms up
    'party_arms':   ('B03', 131.2, 24, None, 'full'),        # crowd, arms up
    'party_lights': ('B01', 77.6, 26, (0, 0, 1700, 956), 'full'),   # dorm party, phone lights (Barstool bug cropped)
    # S3 UVA
    'rotunda':      ('B07', 109.6, 32, None, 'full'),
    'lawn':         ('B09', 603.4, 18, None, 'full'),
    'scan_qr':      ('B11', 15.3, 22, None, 'card'),          # dark phone, QR scanning frame
    'scan_valid':   ('B11', 17.9, 18, None, 'card'),          # green VALID
    # S4
    'aerial1':      ('B13', 153.2, 12, None, 'full'),
    'aerial2':      ('B14', 54.2, 10, None, 'full'),
    'aerial3':      ('B15', 71.0, 12, (336, 64, 1584, 891), 'full'),
    'crowd_top':    ('B03', 145.6, 44, None, 'full'),         # huge crowd from above
    # S5
    'dictate':      ('B04', 8.3, 52, (96, 0, 1728, 972), 'full'),           # Wispr Flow ad: dictation pill typing
    'party_hands':  ('B03', 104.6, 30, None, 'full'),         # crowd, hands up
    # S6 voice-AI montage
    'nova3':        ('B22', 7.6, 26, None, 'full'),           # Deepgram NOVA-3 title
    'scribe':       ('B21', 29.4, 10, None, 'full'),          # ElevenLabs Scribe v3 Live
    'openai':       ('B24', 1.0, 10, (185, 108, 1540, 866), 'full'),   # OpenAI audio models page
    'gpu':          ('B26', 1018.0, 10, (96, 0, 1728, 972), 'full'),   # NVIDIA B200 module close-up
    'wer':          ('B22', 28.7, 10, None, 'full'),          # Deepgram word-error-rate bars
    'acc':          ('B21', 41.8, 10, None, 'full'),          # Scribe transcription accuracy chart
    # S7
    'summit':       ('B32', 104.4, 28, None, 'full'),         # Cerebral Valley Voice Summit stage, wide
    'wispr_team':   ('B33', 789.0, 30, (96, 0, 1728, 972), 'full'),   # burned-in subtitles cropped         # Wispr launch: team gathered
    # S8
    'tanay_stage':  ('B32', 30.0, 56, None, 'full'),          # Tanay on stage
    # S9
    'office':       ('B33', 449.4, 25, None, 'full'),         # Wispr office, wide
    # S10
    # S11
    'summit2':      ('B32', 455.0, 17, None, 'full'),
    'verge':        ('B48', 42.2, 12, (40, 170, 528, 740), 'card'),          # The Verge: Humane AI Pin
    'pin':          ('B48', 49.6, 24, None, 'card'),          # AI Pin close-up on a sweater
    'fanwall':     ('B26', 593.86, 38, None, 'full'),       # server fan wall ("accurate" bloom)
    'cartesia':    ('B28', 1.25, 16, (0, 322, 608, 342), 'card'),   # Cartesia founder + green $100M counter (headline cropped out)
    'crowd2':      ('B03', 181.0, 8, None, 'full'),
    'crowd3':      ('B03', 199.0, 8, None, 'full'),
    'lights2':     ('B01', 86.0, 8, (0, 0, 1700, 956), 'full'),
    # S12
    'grads':        ('B49', 93.45, 20, None, 'full'),
    'team2':        ('B33', 815.0, 32, (96, 0, 1728, 972), 'full'),
    'drones':       ('B53', 0.6, 27, None, 'full'),
    'lawn_night':   ('B50', 54.0, 27, None, 'full'),
}

STILLS = {   # photo cards for "doubling down on distribution"
    'st_crowd':  ('B03', 100.44), 'st_grads': ('B49', 51.24), 'st_aerial': ('B13', 160.0),
    'st_lights': ('B50', 40.78), 'st_corner': ('B09', 1013.0), 'st_porch': ('B03', 140.71),
    'st_dance':  ('B03', 198.88), 'st_rotunda': ('B49', 128.62),
}


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height:format=duration', '-of', 'json', path])
    d = json.loads(out)
    s = d['streams'][0]
    return int(s['width']), int(s['height']), float(d['format']['duration'])


def cut(cid):
    src, t_in, frames, crop, mode = CLIPS[cid]
    path = BROLL + src + '.mp4'
    sw, sh, sdur = probe(path)
    start = max(0.0, t_in - HANDLE)
    handle = t_in - start
    length = min(handle + frames / FPS + HANDLE, sdur - start)
    assert length >= handle + frames / FPS - 0.01, (cid, 'source too short')
    vf = []
    if crop:
        x, y, w, h = crop
        vf.append(f'crop={w}:{h}:{x}:{y}')
    else:
        w, h = sw, sh
    if mode == 'card':
        vf.append('scale=trunc(iw/2)*2:trunc(ih/2)*2')
    else:
        vf += ['scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos', 'crop=1920:1080']
        if max(1920 / w, 1080 / h) > 1.6:
            vf.append('unsharp=5:5:0.5:5:5:0.0')
    vf += ['fps=25', 'format=yuv420p']
    out = OUT + cid + '.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{start:.3f}', '-i', path, '-t', f'{length:.3f}',
                    '-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-g', '25',
                    '-an', out], check=True)
    ow, oh, odur = probe(out)
    return {"asset": 'v3-' + cid, "path": out, "src": src, "in": t_in, "w": ow, "h": oh,
            "dur_ms": int(odur * 1000) - 1, "handle_ms": int(round(handle * 1000)), "mode": mode}


def still(sid):
    src, t = STILLS[sid]
    out = OUT + 'stills/' + sid + '.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', BROLL + src + '.mp4', '-frames:v', '1',
                    '-vf', 'scale=960:-2', out], check=True)
    from PIL import Image
    w, h = Image.open(out).size
    return {"asset": 'v3-' + sid, "path": out, "src": src, "t": t, "w": w, "h": h}


def main(only):
    jp = WORK + '/selects/v3_clips.json'
    db = json.load(open(jp)) if os.path.exists(jp) else {}
    for cid in CLIPS:
        if (only and cid not in only) or (not only and cid in db and os.path.exists(db[cid]['path'])
                                          and db[cid]['in'] == CLIPS[cid][1]):
            continue
        db[cid] = cut(cid)
        print('clip', cid, db[cid]['src'], db[cid]['in'], db[cid]['w'], db[cid]['h'])
    for sid in STILLS:
        if (only and sid not in only) or (not only and sid in db and os.path.exists(db[sid]['path'])):
            continue
        db[sid] = still(sid)
        print('still', sid)
    json.dump(db, open(jp, 'w'), indent=1)


if __name__ == '__main__':
    main(set(sys.argv[1:]))
