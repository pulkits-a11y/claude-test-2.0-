# Sound design for the Palantir reel: music edit + SFX.
# Exec'd by build_reel.py just before the actions are applied, so it uses that script's
# globals: run, PROJ, SRC, FPS, A, POST, nid, neid, vo (the VO layer id) and merged (the captions).
#
# Music: "Alchemist (instrumental)", used only from 1:45 on (the project holds the part from 1:45.000
# to 2:36, trimmed losslessly). It is a steady trap groove at about 157 BPM with a kick on every bar
# (every 1.53 s). Times below are in track time; the file starts at TRACK_OFF = 105.0 s.
#   M0  f0-f84     the 1:45 section start, low-passed and quieter (tease), then a dropout f84-f89.
#   M1  f89-f889   drops on a kick downbeat (1:49.03) at "PALANTIR", bass-out dim for the ICE section
#                  (f425-f577), filter closing through the Lord of the Rings line, dropout f889-f896.
#   M2  f896-f964  re-enters on the 8-bar phrase start at 2:22.66 on "spy", dims under "Nobody forced
#                  that name on them.", then cuts out for "They chose it."
#   M3  f989-f1083 back in on a downbeat (2:25.72) on the push-up; the filter closes into the last dropout.
#   M4  f1089-f1103 one bar (2:31.83) slammed in on "I'D", hard stop on "HINT."
import subprocess
import numpy as np

SND_SR = 22050
SFXD = f'{SRC}/audio/sfx'
MUSIC_FILE = f'{SRC}/audio/music/alchemist-instrumental_from-1m45.wav'
TRACK_OFF = 105.0   # the music file starts at 1:45.000 of the track
SND_INFO = {}
_snd_k = [0]


def _snd_decode(path):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', path, '-ac', '1', '-ar', str(SND_SR), '-f', 'f32le', '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32)


def snd_asset(aid, fname, folder=None):
    """Import an audio file as an asset and measure it (duration, onset, peak, loudest 50 ms)."""
    if aid in SND_INFO:
        return
    path = f'{folder or SFXD}/{fname}'
    run(['project', 'import-asset', '--project', PROJ, '--file', path, '--asset-id', aid, '--kind', 'audio'])
    x = _snd_decode(path)
    dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path],
                               capture_output=True, text=True).stdout.strip())
    SND_INFO[aid] = dict(x=x, dur=dur, name=fname)


def _snd_slice_stats(aid, s0, s1):
    x = SND_INFO[aid]['x'][int(s0 * SND_SR):int(s1 * SND_SR)]
    hop = int(SND_SR * 0.005)
    n = max(1, len(x) // hop)
    e = np.sqrt((x[:n * hop].reshape(n, hop) ** 2).mean(1) + 1e-12)
    w = 10   # 50 ms window
    rms50 = np.sqrt(np.convolve(e ** 2, np.ones(w) / w, mode='same'))
    ref = 20 * np.log10(rms50.max() + 1e-9)
    onset = np.argmax(e > e.max() * 0.1) * 0.005
    peak = np.argmax(rms50) * 0.005
    return ref, onset, peak


def _kid(tag):
    _snd_k[0] += 1
    return f'snd-{tag}-{_snd_k[0]}'


def _ease(kind):
    if kind == 'hold':
        return {"type": "hold"}
    if kind == 'linear':
        return {"type": "linear"}
    c = {'out': (0.16, 1, 0.3, 1), 'in': (0.7, 0, 0.84, 0), 'inout': (0.65, 0, 0.35, 1)}[kind]
    return {"type": "cubicBezier", "x1": c[0], "y1": c[1], "x2": c[2], "y2": c[3]}


def _auto(layer, control, keys, tag):
    """keys: (ms on the layer's clock, value, easing-name)."""
    A.append({"type": "setFxAutomationKeyframes", "compositionId": "main", "layerId": layer, "control": control,
              "keyframes": [{"id": _kid(tag), "layerTime": int(round(t)), "value": {"type": "float", "value": float(v)},
                             "easing": _ease(e)} for t, v, e in keys]})


SFX_LOG = []


def sfx(aid, label, frame, level_db, align='onset', src=None, until=None, fade_in=None, fade_out=None, pan=0.0):
    """Place a sound so its onset/peak (or `align` seconds into the slice) lands on `frame`.
    level_db: the loudest 50 ms of the slice, in dBFS, after gain. src: (start, end) seconds of the file.
    until: frame where the sound is cut (with a short fade)."""
    info = SND_INFO[aid]
    s0, s1 = src if src else (0.0, info['dur'])
    ref, onset, peak = _snd_slice_stats(aid, s0, s1)
    a = onset if align == 'onset' else peak if align == 'peak' else float(align)
    start = frame / FPS - a
    if start < 0:
        s0 -= start
        start = 0.0
    if until is not None:
        s1 = min(s1, s0 + (until / FPS - start))
    dur = s1 - s0
    gain = 10 ** ((level_db - ref) / 20)
    lid = nid()
    A.append({"type": "createFxAudioLayer", "compositionId": "main", "layerId": lid,
              "name": f"SFX f{frame} {label} ({info['name']})",
              "activeRange": {"start": int(round(start * 1000)), "duration": int(round(dur * 1000))},
              "sourceRange": {"start": int(round(s0 * 1000)), "duration": int(round(dur * 1000))},
              "sourceIntrinsicDuration": int(round(info['dur'] * 1000)), "source": {"assetId": aid}, "volume": round(gain, 5),
              "metadata": {"isAiEdit": False, "modality": "soundEffect", "source": "uploaded", "sourceName": info['name']}})
    trimmed = src is not None or until is not None
    fi = fade_in if fade_in is not None else (0.006 if trimmed else 0)
    fo = fade_out if fade_out is not None else (0.03 if trimmed else 0)
    if fi or fo:
        D = dur * 1000
        keys = [(0, 0 if fi else gain, 'linear'), (fi * 1000 if fi else 1, gain, 'linear'),
                (D - fo * 1000 if fo else D - 1, gain, 'linear'), (D, 0 if fo else gain, 'linear')]
        _auto(lid, {"type": "channel", "propertyType": "volume"}, keys, 'fade')
    if pan:
        A.append({"type": "updateFxMixerChannel", "compositionId": "main", "layerId": lid, "values": {"pan": pan}})
    SFX_LOG.append((frame, label, info['name'], round(start, 3), round(dur, 3), level_db))
    return lid


# ---------------------------------------------------------------- assets
snd_asset('mus', 'alchemist-instrumental_from-1m45.wav', f'{SRC}/audio/music')
for aid, fn in [('wh_zoom', 'Quick Intense Whoosh.wav'), ('wh_fast', 'Fast Whoosh.wav'), ('wh_whip', '25 Cool Whip A.wav'),
                ('wh_push', 'simple whoosh 2.wav'), ('wh_up', 'Woosh 03.wav'), ('wh_deep', 'Deep Mini Whoosh 13.wav'),
                ('hit_boom', 'Cinematic Hit 1.wav'), ('hit_body', 'Impact 02.wav'), ('hit_build', 'Impact 05.wav'),
                ('hit_word', 'Hit Impact with fx 9.wav'), ('hit_low', 'Hit 1.mp3'), ('gl_hit', 'Glitch Impact.wav'),
                ('gl_flick', 'Glitch Flicker Text 2.wav'), ('gl_tick', 'Glitch Flicker Text 19.wav'),
                ('fl_lotr', 'flash 1.wav'), ('fl_cia', 'flash 2.wav'), ('rs_noise', 'Riser Layered.wav'),
                ('rs_cine', 'Cinematic Riser.wav'), ('lock', 'zoom 1.wav'),
                ('dig_term', 'Digital Text 01.wav'), ('ui_blip', 'UI D.wav'),
                ('ui_click', 'Button Cursor Select 3.wav'), ('ui_slide', 'slide 3.wav'), ('marker', 'marker-lines.mp3'),
                ('paper', 'paper 1.wav'), ('keys', 'Typing short v1.wav'), ('drone', '45 Drones.mp3'),
                ('pwr_down', 'PowerDown 1 sec.wav'), ('scan', 'Scan Flicker Text 1.wav')]:
    snd_asset(aid, fn)

# ---------------------------------------------------------------- music
MUS_BED = 0.16          # bed gain before the voice duck: music about 10.5 LU under the voice
MUSIC_LAYERS = []


def music_layer(name, f0, f1, src_start, vol_keys, lpf_keys=None, hpf_keys=None):
    """vol_keys/lpf_keys/hpf_keys: (composition frame, value, easing) converted to the layer's clock."""
    lid = nid()
    start_ms = int(round(f0 / FPS * 1000))
    dur_ms = int(round((f1 - f0) / FPS * 1000))
    A.append({"type": "createFxAudioLayer", "compositionId": "main", "layerId": lid, "name": name,
              "activeRange": {"start": start_ms, "duration": dur_ms},
              "sourceRange": {"start": int(round((src_start - TRACK_OFF) * 1000)), "duration": dur_ms},
              "sourceIntrinsicDuration": int(round(SND_INFO['mus']['dur'] * 1000)), "source": {"assetId": "mus"},
              "volume": MUS_BED, "metadata": {"isAiEdit": False, "modality": "music", "source": "uploaded",
                                              "sourceName": "Alchemist ( instrumental).wav, from 1:45"}})
    eq_id, b_pres, b_lc, b_hc, comp_id = neid(), neid(), neid(), neid(), neid()
    A.append({"type": "addFxMixerEffect", "compositionId": "main", "layerId": lid,
              "effect": {"id": eq_id, "enabled": True, "effect": {"type": "eq", "outputDb": 0, "bands": [
                  {"id": b_pres, "shape": "bell", "frequencyHz": 2600, "gainDb": -3.0, "q": 0.8, "enabled": True},
                  {"id": b_lc, "shape": "lowCut", "frequencyHz": 20, "gainDb": 0, "q": 0.71, "slopeDbPerOct": 24, "enabled": True},
                  {"id": b_hc, "shape": "highCut", "frequencyHz": 20000, "gainDb": 0, "q": 0.71, "slopeDbPerOct": 24, "enabled": True}]}}})
    A.append({"type": "addFxMixerEffect", "compositionId": "main", "layerId": lid,
              "effect": {"id": comp_id, "enabled": True, "effect": {
                  "type": "compressor", "thresholdDb": -30, "ratio": 2.2, "attackMs": 35, "releaseMs": 320, "kneeDb": 6,
                  "makeupDb": 0, "detection": "rms", "sidechain": {"layerId": vo}}}})
    to_ms = lambda f: (f - f0) / FPS * 1000
    _auto(lid, {"type": "channel", "propertyType": "volume"}, [(to_ms(f), MUS_BED * v, e) for f, v, e in vol_keys], 'mvol')
    if lpf_keys:
        _auto(lid, {"type": "item", "itemId": b_hc, "propertyName": "frequencyHz"}, [(to_ms(f), v, e) for f, v, e in lpf_keys], 'mlpf')
    if hpf_keys:
        _auto(lid, {"type": "item", "itemId": b_lc, "propertyName": "frequencyHz"}, [(to_ms(f), v, e) for f, v, e in hpf_keys], 'mhpf')
    MUSIC_LAYERS.append(lid)
    return lid


# M0: the section start at 1:45 as a muffled tease under the opening line, then a dropout.
music_layer("MUSIC M0 tease from 1:45 (muffled), dropout before PALANTIR", 0, 85, 105.0,
            vol_keys=[(0, 0.0, 'linear'), (0.5, 0.62, 'linear'), (80, 0.8, 'out'), (83, 0.8, 'linear'), (84, 0.0, 'linear')],
            lpf_keys=[(0, 650, 'linear'), (80, 2400, 'in')])

# M1: a kick downbeat (onset 1:49.026) lands on "PALANTIR" (f89).
music_layer("MUSIC M1 drop on PALANTIR -> ICE dim -> LOTR filter-down", 89, 889, 109.02,
            vol_keys=[(89, 0.0, 'linear'), (89.2, 1.0, 'linear'),             # drop
                      (343, 1.0, 'linear'), (344.5, 0.35, 'linear'),        # breath before "MILLION"
                      (348.6, 0.35, 'linear'), (349, 1.0, 'linear'),
                      (424, 1.0, 'linear'), (426, 0.82, 'linear'),          # ICE: quieter, bass out
                      (576, 0.82, 'linear'), (577, 1.0, 'linear'),          # US Army: full again
                      (790, 1.0, 'linear'), (884, 1.08, 'inout'),           # lean in under the riser
                      (888.2, 1.08, 'linear'), (889, 0.0, 'linear')],
            lpf_keys=[(89, 20000, 'linear'), (424, 20000, 'linear'), (426, 4200, 'linear'), (576, 4200, 'linear'),
                      (577.5, 20000, 'linear'), (790, 20000, 'linear'), (886, 520, 'in')],
            hpf_keys=[(89, 20, 'linear'), (424, 20, 'linear'), (426, 240, 'linear'), (576, 240, 'linear'),
                      (577.5, 20, 'linear')])

# M2: the 8-bar phrase start at 2:22.656 on "spy" (f896).
music_layer("MUSIC M2 drop on 'spy' -> dim under 'Nobody forced' -> out for 'They chose it.'", 896, 964, 142.65,
            vol_keys=[(896, 0.0, 'linear'), (896.2, 1.1, 'linear'), (922, 1.0, 'linear'), (930, 0.5, 'out'),
                      (961, 0.5, 'linear'), (962.5, 0.0, 'linear')],
            lpf_keys=[(896, 20000, 'linear'), (922, 20000, 'linear'), (932, 600, 'out')])

# M3: back in on a kick downbeat (2:25.715) on the push-up into the ending (f989); the filter closes
# and the level leans in over the last second as the build into "I'D".
music_layer("MUSIC M3 back in on the push-up, filter closes into the last dropout", 989, 1084, 145.71,
            vol_keys=[(989, 0.0, 'linear'), (989.2, 1.0, 'linear'), (1048, 1.0, 'linear'), (1082, 1.12, 'in'),
                      (1083, 1.12, 'linear'), (1083.8, 0.0, 'linear')],
            lpf_keys=[(989, 20000, 'linear'), (1048, 20000, 'linear'), (1083, 900, 'in')])

# M4: one bar (kick onset 2:31.831) slammed in on "I'D", hard stop on "HINT."
music_layer("MUSIC M4 slam on I'D, hard stop on HINT.", 1089, 1104, 151.825,
            vol_keys=[(1089, 0.0, 'linear'), (1089.2, 1.15, 'linear'), (1102.6, 1.15, 'linear'), (1103.2, 0.0, 'linear')])

# ---------------------------------------------------------------- SFX (frame = picture event)
# Hook
sfx('hit_word', "'There's' red type lands", 0, -15)
sfx('wh_zoom', "zoom-through into the window", 29, -15, align='peak', until=42, fade_out=0.2)
sfx('lock', "red tracking box locks on", 45, -21, align='peak')
sfx('paper', "punch cut to the Bloomberg page", 52, -21, src=(0.06, 0.62))
sfx('marker', "highlighter sweep", 58, -21, src=(0.50, 0.96), fade_out=0.08)
sfx('rs_noise', "riser into PALANTIR", 84, -16, align=1.20, src=(0.68, 2.13), until=84, fade_in=0.25)
sfx('hit_boom', "PALANTIR (music drop)", 89, -9, src=(0, 1.9), fade_out=0.7)
sfx('hit_word', "KNOWS", 101, -21)
sfx('hit_word', "EVERYTHING", 110, -20)
sfx('hit_word', "ABOUT", 128, -21)
sfx('hit_word', "YOU. (red)", 139, -16)
# Silhouette flicker -> Karp
sfx('gl_flick', "silhouette flicker", 141, -20)
sfx('gl_hit', "silhouette flash", 148, -17)
sfx('gl_tick', "flicker after the cut", 152, -21)
sfx('lock', "red brackets lock on Karp", 170, -22, align='peak')
sfx('ui_click', "ID card frame", 172, -23)
# Investors / CIA
sfx('wh_fast', "whip to the investors", 211, -15, align='peak')
sfx('hit_word', "'investors' title", 219, -23)
sfx('fl_cia', "red flash", 244, -16, align='peak', src=(0, 1.3), fade_out=0.4)
sfx('hit_body', "the CIA's", 246, -14, src=(0, 1.4), fade_out=0.5)
# IRS
sfx('wh_push', "curved push-down to the TV", 290, -15, align='peak')
sfx('dig_term', "terminal typing the analysis log", 292, -28, src=(0.0, 0.62))
sfx('hit_word', "'$1'", 328, -21)
sfx('hit_word', "'30'", 341, -19)
sfx('hit_build', "MILLION", 349, -11, align='peak', src=(0, 1.7), fade_out=0.5)
sfx('wh_up', "push-up to the tax form", 376, -16, align='peak')
sfx('lock', "red tracking box on the tax form", 401, -23, align='peak')
sfx('hit_word', "rubber stamp 'TAX'", 397, -17)
sfx('paper', "stamp lands on the paper", 397, -24, src=(0.06, 0.40))
# ICE
sfx('hit_low', "cut to ICE (music dims)", 425, -16, src=(0, 1.1), fade_out=0.4)
# Drone feed (0:14.2): boxes draw on the cars, the digital zoom servos in and the target locks with a double beep
sfx('ui_blip', "drone: track box on VEH-02", 429, -26, pan=0.15)
sfx('ui_blip', "drone: track box on VEH-01", 433, -27, pan=0.1)
sfx('lock', "drone: digital zoom servo", 441, -21, align='peak')
sfx('ui_blip', "drone: target lock beep 1", 441, -22)
sfx('ui_blip', "drone: target lock beep 2", 444, -22)
sfx('scan', "map app scan line", 491, -21)
for k, f in enumerate([500, 503, 506, 509]):
    sfx('ui_blip', f"map pin {k + 1}", f, -24 + (k % 2), pan=[-0.15, 0.1, -0.05, 0.15][k])
sfx('ui_slide', "bottom sheet slides up", 515, -21, align='peak')
# Army / NHS / Ukraine
sfx('hit_word', "US Army wall (music back)", 577, -17)
for k, f in enumerate([578, 580, 582, 584, 586, 588]):          # the six screens power on, staggered
    sfx('ui_blip', f"screen {k + 1} powers on", f, -29 + (k % 2), pan=[-0.05, -0.25, 0.25, -0.25, 0.25, 0.0][k])
sfx('ui_blip', "wall: target locked beep 1", 605, -22)
sfx('ui_blip', "wall: target locked beep 2", 608, -22)
sfx('wh_whip', "whip to the NHS", 622, -16, align='peak')
sfx('gl_tick', "white flash on Karp (0:22)", 669, -24)
sfx('paper', "cut to the Reuters page", 703, -21, src=(0.06, 0.62))
sfx('marker', "highlighter, headline line 1", 706, -21, src=(3.25, 3.58), fade_out=0.06)
sfx('marker', "highlighter, headline line 2", 715, -22, src=(6.40, 6.66), fade_out=0.06)
sfx('gl_tick', "cut to the targeting shot", 749, -24)
sfx('ui_blip', "reticle locks on the crater", 750, -23)
sfx('gl_hit', "Maven laptop", 760, -17)
# Lord of the Rings
sfx('fl_lotr', "red flash into the stone", 784, -16)
sfx('wh_push', "curved push-down to the hooded figure", 833, -16, align='peak')
sfx('rs_cine', "riser into 'spy'", 889, -15, align=2.11, until=889)
sfx('hit_body', "'spy' (music drop)", 896, -9, src=(0, 1.5), fade_out=0.5)
sfx('hit_word', "'spy' crack", 896, -15)
sfx('hit_word', "'on'", 904, -22)
sfx('hit_word', "'people.'", 910, -19)
sfx('wh_deep', "pull-back into the lobby stone", 927, -15, align='peak')
sfx('drone', "dark drone under 'Nobody forced... They chose it.'", 915, -27, src=(2.0, 4.6), fade_in=0.6, fade_out=0.35)
sfx('hit_boom', "THEY CHOSE", 970, -9, src=(0, 1.9), fade_out=0.6)
sfx('hit_word', "IT.", 979, -15)
sfx('wh_up', "push-up into the ending (music back)", 993, -16, align='peak')
sfx('hit_body', "I'D (music slam)", 1089, -11, src=(0, 0.9), fade_out=0.3)
sfx('hit_word', "TAKE", 1093, -19)
sfx('hit_word', "THE", 1099, -20)
sfx('hit_boom', "HINT. (music stops)", 1103, -9, until=TOTAL_F, fade_out=0.7)
# The end card now holds ~1.5 s: the boom rings out over a low drone, and a power-down lands on the cut to black.
sfx('drone', "low drone under the held end card", 1104, -29, src=(2.0, 3.9), until=TOTAL_F, fade_in=0.35, fade_out=0.45)
sfx('pwr_down', "shut-off into the black", END_CUT, -17, align=0.38, until=TOTAL_F, fade_out=0.18)

# Words coming on screen: a soft keystroke for each caption and each title word (five different keys in turn,
# alternating slightly left and right), slightly firmer on a title's key line. Skipped where a bigger sound
# already lands, and only one tick per frame.
KEY_SLICES = [(0.045, 0.115), (0.141, 0.205), (0.205, 0.28), (0.283, 0.345), (0.345, 0.41)]
BIG = sorted({f for f, *_ in SFX_LOG})
events = sorted({c['f']: ('cap', c['word']) for c in merged}.items())
events = sorted(set([(f, k[0], k[1]) for f, k in events] + [(f, kind, '') for f, kind in TITLE_WORDS]))
seen = set()
ck = 0
for f, kind, wd in events:
    if f in seen or any(abs(f - b) <= 3 for b in BIG):
        continue
    seen.add(f)
    lvl = {'cap': -32, 'lead': -31.5, 'key': -29}[kind] + (ck % 3 == 1) * 1.0
    sfx('keys', f"{'caption' if kind == 'cap' else 'title ' + kind} tick f{f} {wd}", f, lvl, src=KEY_SLICES[ck % 5], align=0.004,
        fade_in=0.002, fade_out=0.015, pan=(0.08 if ck % 2 else -0.08))
    ck += 1
# The $130M letters get the same keystroke as they pop in
for f in [351, 353, 355, 357, 359, 361]:
    sfx('keys', f"type tick f{f}", f, -31, src=KEY_SLICES[ck % 5], align=0.004, fade_in=0.002, fade_out=0.015)
    ck += 1

print('sound: music layers', len(MUSIC_LAYERS), 'sfx layers', len(SFX_LOG), 'caption ticks', ck)
json.dump(SFX_LOG, open(f'{WORK}/sfx-cue-list.json', 'w'), indent=0)
