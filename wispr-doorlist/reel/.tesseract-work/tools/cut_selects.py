"""Cut the footage selects: one 25 fps clip per shot with 0.4 s handles either side.

Reads the footage picks (.tesseract-work/selects/pick_{A,B,C}.json). A shot without a
pick yet gets a provisional in-point (flagged "provisional") so the project can be built
and checked before every pick is in.

Full-frame shots are cropped (when the pick gives a crop) and scaled to exactly
1920x1080 with Lanczos, so vertical and low-res sources are upscaled once, well, instead
of by the compositor. Card shots keep their native size.

Writes source/selects/Snn_Bxx.mp4, source/selects/stills/*.png and
.tesseract-work/selects/selects.json + stills.json.
"""
import json, os, subprocess, sys
from PIL import Image, ImageStat

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import FPS, win

ROOT = '/home/user/claude-test-2.0-/wispr-doorlist/reel'
WORK = ROOT + '/.tesseract-work'
BROLL = ROOT + '/source/broll/'
OUT = ROOT + '/source/selects/'
STILLS = OUT + 'stills/'
TMP = '/tmp/claude-0/-home-user-claude-test-2-0-/6437d923-95b6-51ff-a076-8f0b9b20b20a/scratchpad/cut_tmp/'
HANDLE = 0.4
for d in (OUT, STILLS, TMP):
    os.makedirs(d, exist_ok=True)

# plan section 11 sources (substitutes for the missing B16 / B29 / B47 come from the picks).
# Shot 24 uses the plan's backup still B25.png (B23 shows no bars), so it has no select.
PLAN_SRC = {1: 'B04', 2: 'B02', 3: 'B03', 4: 'B01', 6: 'B07', 7: 'B09', 8: 'B10', 9: 'B11', 11: 'B13',
            12: 'B14', 14: 'B15', 15: 'B09', 16: 'B17', 17: 'B20', 18: 'B03', 20: 'B21', 21: 'B22',
            22: 'B24', 23: 'B26', 26: 'B27', 27: 'B28', 28: 'B28', 30: 'B32', 31: 'B34',
            32: 'B33', 34: 'B35', 36: 'B19', 37: 'B37', 38: 'B44', 41: 'B45', 43: 'B46', 44: 'B48',
            45: 'B31', 47: 'B50', 48: 'B49', 49: 'B53', 50: 'B08', 51: 'B49'}
CARD = {9, 17, 32, 41}                       # shown as cards: native size
FIXED_DIM = {1: 0.6, 15: 0.45, 34: 0.45, 51: 0.35}   # plan: post-card backdrop, big stats, last shot
STILL_KEYS = {'still-B03': ('B03', 3.0), 'still-hallway': ('B09', 60.0), 'still-B20': ('B20', 2.0)}


def need(n):
    """Frames of the timeline this select must cover."""
    if n == 31:                    # B34 runs through the card shrink and the card split (one take)
        return win(31)[0], win(32)[1]
    if n == 45:                    # B31 stays visible under the pinwheel (8 frames into shot 46)
        return win(45)[0], win(46)[0] + 8
    return win(n)


def probe(path):
    out = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
                                   'stream=width,height:format=duration', '-of', 'json', path])
    d = json.loads(out)
    s = d['streams'][0]
    return int(s['width']), int(s['height']), float(d['format']['duration'])


def load_picks():
    picks = {}
    for k in 'ABC':
        p = f'{WORK}/selects/pick_{k}.json'
        if not os.path.exists(p):
            continue
        for e in json.load(open(p)):
            key = str(e['shot']).split('+')[0].strip()
            picks[key] = e
    return picks


def luma(path, t):
    f = TMP + 'luma.png'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', path, '-frames:v', '1',
                    '-vf', 'scale=320:-2', f], check=True)
    return ImageStat.Stat(Image.open(f).convert('L')).mean[0] / 255.0


def cut(n, pick):
    a, e = need(n)
    nframes = e - a
    src = BROLL + pick['file']
    sw, sh, sdur = probe(src)
    t_in = float(pick['in'])
    start = max(0.0, t_in - HANDLE)
    handle = t_in - start
    length = min(handle + nframes / FPS + HANDLE, sdur - start)
    assert length >= handle + nframes / FPS, (n, pick, 'source too short for the window')
    crop = pick.get('crop')
    vf = []
    if crop:
        x, y, w, h = [int(round(v)) for v in crop]
        vf.append(f'crop={w}:{h}:{x}:{y}')
    else:
        w, h = sw, sh
    if n in CARD:
        vf.append('scale=trunc(iw/2)*2:trunc(ih/2)*2')
    else:
        vf.append('scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos')
        vf.append('crop=1920:1080')
        if max(1920 / w, 1080 / h) > 1.6:
            vf.append('unsharp=5:5:0.5:5:5:0.0')     # soft sources upscaled a lot
    vf += ['fps=25', 'format=yuv420p']
    tag = pick['file'].split('.')[0]
    out = f'{OUT}S{n:02d}_{tag}.mp4'
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{start:.3f}', '-i', src, '-t', f'{length:.3f}',
                    '-vf', ','.join(vf), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '12', '-g', '25',
                    '-an', out], check=True)
    ow, oh, odur = probe(out)
    L = luma(out, handle + nframes / FPS / 2)
    dim = FIXED_DIM.get(n, round(0.15 + 0.20 * min(1.0, max(0.0, (L - 0.22) / 0.28)), 2))
    return {"asset": f"sel-{n:02d}", "path": out, "src": tag, "w": ow, "h": oh,
            "dur_ms": int(odur * 1000) - 1, "handle_ms": int(round(handle * 1000)), "dim": dim,
            "luma": round(L, 3), "frames_needed": nframes, "provisional": bool(pick.get('provisional')),
            "desc": pick.get('desc', ''), "pick_in": t_in, "crop": crop,
            "phone_screen": pick.get('phone_screen')}


def main(only=None):
    picks = load_picks()
    sel = {}
    old = {}
    sp = WORK + '/selects/selects.json'
    if os.path.exists(sp):
        old = json.load(open(sp))
    for n, srcname in PLAN_SRC.items():
        if only and n not in only:
            if str(n) in old:
                sel[str(n)] = old[str(n)]
            continue
        p = picks.get(str(n))
        if p is None:
            a, e = need(n)
            f = srcname + '.mp4'
            sdur = probe(BROLL + f)[2]
            t = 1.0 if sdur > 1.0 + (e - a) / FPS + HANDLE + 0.1 else HANDLE
            p = {"file": f, "in": t, "crop": None, "provisional": True, "desc": "provisional in-point"}
        sel[str(n)] = cut(n, p)
        s = sel[str(n)]
        print(f"shot {n:>2} {s['src']} in {s['pick_in']:>7.2f} {s['w']}x{s['h']} dim {s['dim']}"
              f"{'  PROVISIONAL' if s['provisional'] else ''}")
    json.dump(sel, open(sp, 'w'), indent=1)
    stills = {}
    for key, (srcname, t) in STILL_KEYS.items():
        p = picks.get(key)
        f = (p or {}).get('file', srcname + '.mp4')
        t = float((p or {}).get('in', t))
        out = STILLS + key.replace('still-', 'still_') + '.png'
        vf = []
        if p and p.get('crop'):
            x, y, w, h = [int(round(v)) for v in p['crop']]
            vf = ['-vf', f'crop={w}:{h}:{x}:{y}']
        subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', f'{t:.3f}', '-i', BROLL + f, '-frames:v', '1'] + vf + [out],
                       check=True)
        w, h = Image.open(out).size
        stills[key] = {"asset": 'img-' + key, "path": out, "src": f, "t": t, "w": w, "h": h,
                       "provisional": p is None}
        print(key, f, t, w, h, 'PROVISIONAL' if p is None else '')
    json.dump(stills, open(WORK + '/selects/stills.json', 'w'), indent=1)


if __name__ == '__main__':
    only = {int(x) for x in sys.argv[1:]} or None
    main(only)
