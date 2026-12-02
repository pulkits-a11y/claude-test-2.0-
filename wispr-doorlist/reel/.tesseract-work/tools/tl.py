"""Timeline helpers shared by the select cutter and the project builder."""
import json, os

FPS = 25
WORK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TL = json.load(open(os.path.join(WORK, 'timeline.json')))
END = TL['frames']
WF = [w['f'] for w in TL['words']]
SHOT = {s['shot']: s for s in TL['shots']}
SCENE = {s['n']: s for s in TL['scenes']}
GLITCH_INTO = {g['into_shot'] for g in TL['glitches']}


def win(n):
    """Visual window [a, e) of shot n. A glitch micro-cut into a shot takes the last 2 frames
    of the outgoing shot; the second of them already shows the incoming clip, so the incoming
    shot starts 1 frame early and the outgoing one ends 1 frame early."""
    s = SHOT[n]
    a = s['start'] - (1 if n in GLITCH_INTO else 0)
    e = s['end'] - (1 if (n + 1) in GLITCH_INTO else 0)
    return a, e


def scene_shots(k):
    return [s['shot'] for s in TL['shots'] if s['scene'] == k]


def scene_vis(k):
    sh = scene_shots(k)
    return win(sh[0])[0], win(sh[-1])[1]
