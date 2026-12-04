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
    'tanay_talk':   ('B35', 1305.0, 40, None, 'full'),        # v7 hook: Tanay interview close-up, Wispr lilac wall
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
    # v10 note #13: "for years to come" -- the UVA class walking down the Lawn toward camera (Final Exercises)
    'grads_lawn':   ('B49', 79.2, 34, None, 'full'),
    # ---- v4 additions
    'lights3':      ('B01', 104.0, 12, (0, 0, 1700, 956), 'full'),   # crowd under phone lights
    'uva_drone':    ('B08', 12.0, 16, None, 'full'),          # drone over the Rotunda
    # S6 match-cut montage: centred titles, 4 frames each (in-points checked on 0.5 s scans)
    'mc_nova':      ('B22', 9.0, 4, None, 'full'),            # "NOVA-3" (bright)
    'mc_scribe':    ('B21', 29.0, 4, None, 'full'),           # "Scribe v3"
    'mc_speech':    ('B22', 37.5, 4, None, 'full'),           # "Speech to Text" (green)
    'mc_capture':   ('B22', 10.0, 4, None, 'full'),           # "Accurately capture"
    'mc_greek':     ('B21', 68.0, 4, None, 'full'),           # "Greek"
    'mc_industry':  ('B22', 12.0, 5, None, 'full'),           # "across every industry"
    'mc_global':    ('B21', 66.5, 4, None, 'full'),           # "Built for global teams"
    'mc_challenge': ('B22', 19.5, 4, None, 'full'),           # "Challenging audio"
    'mc_2x':        ('B22', 33.5, 4, None, 'full'),           # "2x more affordable"
    'mc_wave1':     ('B21', 90.0, 4, None, 'full'),           # waveform on black
    'mc_wave2':     ('B21', 92.0, 4, None, 'full'),           # waveform on white
    'mc_transcribe': ('B22', 18.5, 4, None, 'full'),          # "Transcribe..." (green)
    'mc_nwn':       ('B21', 95.0, 4, None, 'full'),           # "Note Word Number"
    'mc_d':         ('B22', 41.0, 4, None, 'full'),           # Deepgram "D"
    'rack_nv':      ('B26', 840.0, 9, (96, 0, 1728, 972), 'full'),   # NVIDIA heatsink close-up
    'acc2':         ('B21', 41.8, 10, None, 'full'),          # transcription accuracy chart
    'wer2':         ('B22', 28.4, 12, None, 'full'),          # word-error-rate bars
    'crowd_lawn':   ('B03', 184.0, 16, None, 'full'),         # huge crowd on the lawn
    'crowd_porch':  ('B03', 148.5, 12, None, 'full'),         # crowd on a house balcony
    'crowd_night':  ('B03', 216.0, 14, None, 'full'),         # night crowd from above
    # S8 / S9
    'meeting':      ('B33', 453.3, 20, (96, 0, 1728, 972), 'full'),  # Wispr team meeting (moving camera)
    'office_move':  ('B33', 472.4, 24, (96, 0, 1728, 972), 'full'),  # Wispr office, team at laptops (moving camera)
    # ---- v5 additions: free stock (Mixkit licence), source/stock_mixkit
    'pa_varsity':   ('../stock_mixkit/46884', 9.0, 30, None, 'full'),    # house party, varsity jacket dancing
    'pb_selfie':    ('../stock_mixkit/42292', 4.4, 26, None, 'full'),    # two friends, phone selfie in a club
    # v11 note #5: the party seen through the door gap is one real house-party shot (no 2-frame cut-ins): a dancer
    # in pink light, friends all round (the build shifts it 200 px left so the dancer sits in the gap)
    'door_party':   ('../stock_mixkit/46884', 0.12, 26, None, 'full'),
    # ---- v8 additions: S4 crowd match cut (note #16), crowds growing in scale, 3 frames each
    'cm01': ('B03', 129.5, 5, None, 'full'),     # crowd close, arms up
    'cm02': ('B03', 100.5, 5, None, 'full'),     # crowd, arms up
    'cm03': ('B03', 188.5, 5, None, 'full'),     # crowd round the band
    'cm04': ('B03', 104.5, 5, None, 'full'),     # wide crowd under the trees
    'cm05': ('B03', 182.5, 5, None, 'full'),     # wide crowd from above
    'cm06': ('B03', 95.5, 5, None, 'full'),      # huge crowd from the porch
    'cm07': ('B03', 146.5, 5, None, 'full'),     # the whole lawn
    'cm08': ('B50', 53.5, 5, None, 'full'),      # Lighting of the Lawn: the night crowd
    'cm09': ('B49', 130.5, 5, None, 'full'),     # Final Exercises: the Lawn full of graduates
    'cm10': ('B50', 55.2, 8, None, 'full'),      # the lit Rotunda over the whole crowd
    # v8 note #11: real funding B-roll (YouTube clips already in the library), square crops for the three cards
    'fund_el':  ('B27', 5.0, 52, (0, 200, 480, 600), 'card'),    # ElevenLabs: "has raised $180 million in a Series C"
    'fund_ca':  ('B28', 13.6, 52, (0, 100, 608, 760), 'card'),   # Cartesia: "$100M to build ... AI voice"
    'fund_el2': ('B27', 34.2, 52, (0, 120, 480, 600), 'card'),
    # v11 note #8 -- INTERIM: the note asks for real footage of people raising money from YouTube, but YouTube refuses
    # downloads from this container (HTTP 403 on the video data), so these three Free-licence Mixkit clips stand in
    # until the YouTube files are supplied (swap each one here: one line). 4:5 crops for the three panels.
    'fund_pitch': ('../stock_mixkit/42649', 0.3, 52, (300, 0, 864, 1080), 'card'),   # a founder pitches their numbers
    'fund_room':  ('../stock_mixkit/42643', 1.0, 52, (600, 0, 864, 1080), 'card'),   # the pitch room: an investor's laptop
    'fund_deal':  ('../stock_mixkit/30010', 5.9, 52, (330, 0, 864, 1080), 'card'),   # the term sheet, then the handshake
    # v8 note #6: the pairing's Wispr Flow window (the ad's dictation close-up: the pill types "Nice job, Daveed!")
    'wf_dict':  ('B04', 26.55, 100, (320, 0, 1600, 900), 'full'),   # ElevenLabs: "This investment brings 11 Labs closer..."
    # ---- v11 note #6: the hook montage. Every shot is framed so its subject sits on one screen point, (960, 520): the
    # whip pans land each new subject exactly where the last one was (the match cut). Crops keep out the burned-in
    # subtitle (B17, from y 891) and lower-thirds; none upscales more than 1.53x.
    'hk_pill':    ('B04', 47.40, 12, (560, 300, 800, 360), 'pill'),   # Wispr ad: the dark pill's waveform, on flat lilac
    'hk_flow':    ('B17', 83.28, 12, (131, 175, 1260, 709), 'full'),  # Flow "Listening" on a phone (waveform 960, 547)
    'hk_gong':    ('B33', 743.32, 18, (20, 99, 1480, 832), 'full'),   # Wispr office: the gong, the team watching
    'hk_steps':   ('B49', 71.30, 11, (31, 0, 1800, 1012), 'full'),    # UVA Final Exercises: grads on the Rotunda steps
    'hk_founder': ('B49', 112.40, 10, (250, 0, 1500, 844), 'full'),   # grads in "FOUNDER" stoles, balloons
    'hk_app':     ('B11', 33.96, 10, (0, 0, 608, 1000), 'card'),      # a phone scans a QR entry pass (vertical)
    'hk_pong':    ('B03', 228.00, 10, (270, 167, 1600, 900), 'full'), # UVA house party: beer pong, rock-on hands
    'hk_point':   ('B49', 83.02, 17, (251, 69, 1700, 956), 'full'),   # a grad points into the lens
    # v12 hook (the IG reference's 0:02-0:05 video wall, Tanay as the subject like the reference's one person)
    'w_open':      ('B35', 1989.60, 30, None, 'full'),                  # Tanay, lilac wall, points into the lens (single camera)
    'w_t_mic':     ('B17', 89.00, 30, (380, 0, 790, 870), 'card'),      # Tanay at the mic (burned subtitles cropped)
    'w_t_name':    ('B17', 17.00, 44, (300, 150, 780, 600), 'card'),    # Tanay + "Tanay Kothari, CEO of Wispr Flow"
    'w_t_stage1':  ('B32', 70.00, 44, None, 'full'),                    # Tanay on the Voice Summit stage, gesturing
    'w_t_stage2':  ('B32', 850.00, 44, None, 'full'),                   # Tanay on stage, both hands
    'w_t_event':   ('B34', 245.00, 44, None, 'full'),                   # Tanay at an event, lanyard
    'w_t_lanyard': ('B34', 365.00, 44, None, 'full'),                   # Tanay close, lanyard, talking
    'w_t_tee':     ('B34', 405.00, 44, None, 'full'),                   # Tanay in a white tee, talking
    'w_t_close':   ('B34', 5.00, 44, None, 'full'),                     # Tanay close-up, white room
    'w_app':       ('B12', 100.00, 30, None, 'full'),                   # the Doorlist app scanning a QR ticket
    'w_qr':        ('B12', 60.00, 30, None, 'full'),                    # a Doorlist QR ticket
    'w_porch':     ('B10', 38.00, 44, (40, 0, 284, 213), 'card'),       # students partying on a porch (news chyron cropped)
    'w_block':     ('B10', 34.00, 30, (60, 0, 284, 213), 'card'),       # students in the street
    'w_street':    ('B10', 64.00, 30, (40, 0, 284, 213), 'card'),       # block-party street
}
PILL_BG = '0xE0ACFF'      # B04's lilac is perfectly flat (224, 172, 255): the pill is cut out and set back on it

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
    if mode == 'pill':          # v11: crop the pill, scale 0.8, centre it on (960, 520) of a flat lilac 1920x1080 plate
        pw, ph = int(w * 0.8) // 2 * 2, int(h * 0.8) // 2 * 2
        vf = [f'crop={w}:{h}:{x}:{y},scale={pw}:{ph}:flags=lanczos,'
              f'pad=1920:1080:{960 - pw // 2}:{520 - ph // 2}:color={PILL_BG}']
    elif mode == 'card':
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
