"""v5 shot list (16 Dec): the v4 edit re-timed to the new voiceover (VO5_115.wav).

The script is word-for-word the same as v3/v4, so every v4 time (cuts, transitions, flashes, the
Hamilton strobe keys) is mapped onto the new read through the word onsets: a time that was a word
onset in timings_v3.json lands on the same word's onset in timings_v5.json, and a time between two
words keeps its relative place between them.
"""
import json
import os

import scenes4 as s4

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VO_OFF = s4.VO_OFF
END_HOLD = 0.60

_old = [w["start"] for w in json.load(open(os.path.join(ROOT, "timings_v3.json")))["words"]]
_v5 = json.load(open(os.path.join(ROOT, "timings_v5.json")))
_new = [w["start"] for w in _v5["words"]]
VO_END = _v5["words"][-1]["end"]
VO_LEN = _v5["vo_length_s"]


def remap(t):
    """Old (v3/v4) VO time -> new (v5) VO time, piecewise linear through the word onsets."""
    if t <= _old[0]:
        return max(0.0, t - _old[0] + _new[0]) if t > 0 else 0.0
    for i in range(len(_old) - 1):
        a, b = _old[i], _old[i + 1]
        if a <= t <= b:
            k = (t - a) / (b - a) if b > a else 0
            return _new[i] + k * (_new[i + 1] - _new[i])
    return _new[-1] + (t - _old[-1]) * (VO_END - _new[-1]) / max(0.01, s4.VO_END - _old[-1])


def F(t):
    return int(round(t * 30)) + VO_OFF


TOTAL = F(VO_END + END_HOLD)

_m = {t: round(remap(t), 3) for t, *_ in s4.CUTS}
# "Six Abu Dhabi wins": the six fast cuts are spread evenly from "Six" to "Nobody's" (the new read says
# "wins" late, so the word map would bunch the last two into 5 frames each).
_SIX = [38.60, 38.87, 39.14, 39.41, 39.68, 39.95, 40.24]
for k, t in enumerate(_SIX):
    _m[t] = round(_m[_SIX[0]] + k * (_m[_SIX[-1]] - _m[_SIX[0]]) / 6, 3)
CUTS = [(_m[t], src, in_, opt) for t, src, in_, opt in s4.CUTS]
# v5 holds the opening shot longer (17 frames), so from 404.28 it ran into the broadcast's wipe graphic
# at 404.45 (the crop went black for 6 frames). 403.80 is the same podium moment, clear of the wipe.
CUTS[0] = (CUTS[0][0], "B46", 403.80, CUTS[0][3])
# v7 (16 Dec): on "Max Verstappen" (0:04) the user wants Max's face, on black: IG3's front-facing portrait,
# clean from 13.60 to 14.02 (the next shot starts at 14.03), held 3x slow over the 33 frames.
assert CUTS[6][1] == "IG3" and CUTS[6][2] == 12.56
CUTS[6] = (CUTS[6][0], "IG3", 13.63, {"rate": 0.34, "what": "Max facing camera, on black (slowed)"})
# ...which was also the "Nobody's ever had that" shot at 37.68. That beat now runs one shot: Max from
# behind on black, 7.13-7.90 (text enters the source at 7.95), slowed over both old shots' 32 frames.
assert CUTS[64][2] == 13.63 and CUTS[65][2] == 7.13
CUTS[64] = (CUTS[64][0], "IG3", 7.13, {"rate": 0.72, "what": "Max from behind, in a dark room (slowed)"})
del CUTS[65]
IDS = [f"v5_{i:02d}" for i in range(len(CUTS) + 1) if i != 65]     # shot ids stay as in v5/v6 (select names)
TRANSITIONS = [(k, _m.get(t, round(remap(t), 3))) for k, t in s4.TRANSITIONS]
SOFT_ZONE = (remap(s4.SOFT_ZONE[0]), remap(s4.SOFT_ZONE[1]))
DOUBLE = {_m[t] for t in s4.DOUBLE}
NO_FLASH = {_m[t] for t in s4.NO_FLASH}
HAM_T = _m[2.70]
LEWIS_T, HAMILTON_T = remap(2.92), remap(3.22)

# ---- v8 (16 Dec) ---------------------------------------------------------------------------------------
IDS = list(IDS)
# "nobody had won": the HamCut cut-out beat on the user's paddock photo (hamcut.py bakes it to
# selects/hamcut_nobody.mp4, frames F(0.88)-F(1.84)), in place of the 2016 white-cap shot and the first
# 7 frames of the aerial, which now starts on "Abu". No flash into or out of it: the beat is its own
# hard cut in, and ends on two negative frames.
assert CUTS[2][:2] == (0.88, "B44") and CUTS[3][:2] == (1.6, "B08")
CUTS[2] = (0.88, "HAMCUT", 0, {"what": "HamCut: Hamilton cut out of the paddock photo"})
CUTS[3] = (1.84, "B08", CUTS[3][2], CUTS[3][3])
IDS[2] = "v8_hamcut"
NO_FLASH |= {0.88, 1.84}
# 0:21: the two head-down close-ups were cropped to 28 % of the source width; shown 1.125x on a blurred,
# darkened copy of themselves instead (50 % of the width, no bars).
assert CUTS[32][1] == CUTS[33][1] == "B27"
CUTS[32] = (CUTS[32][0], "B27", 21.4, {"fill": 1.125, "sx": 960, "sy": 400, "what": "2026: head down, hand over his eyes"})
CUTS[33] = (CUTS[33][0], "B27", 24.0, {"fill": 1.125, "sx": 1440, "sy": 380, "what": "2026: head down, alone"})
# 0:44 "engineer of 10 years": GP Lambiase with Max on the 2023 Abu Dhabi grid (B39 15.9-16.8, clean).
assert CUTS[72][1] == "B15"
CUTS[72] = (CUTS[72][0], "B39", 15.9, {"sx": 1210, "sy": 300, "what": "2023: GP Lambiase and Max on the grid"})
# 0:46 "that was falling apart": a car falling apart, not the trophy lift. Hulkenberg's Renault launched
# and rolled at Abu Dhabi 2018 (driver unhurt, out of the car on his own): it lifts on "that was" and
# turns over on "falling", slowed to 0.75.
assert CUTS[75][1] == "IG3" and CUTS[76][1] == "B27"
CUTS[75] = (CUTS[75][0], "B45", 30.55, {"sx": 1200, "sy": 560, "rate": 0.75,
                                        "what": "2018: Hulkenberg's Renault rolls (driver unhurt)"})
del CUTS[76], IDS[76]
IDS[75] = "v5_78"
assert len(IDS) == len(CUTS)
# 0:35-0:37 ("past him ... 6 Abu Dhabi wins"): no white flashes. The user found the run of flashes on
# those fast cuts like flash bangs; the cuts stay, the flash on "6" becomes a straight cut.
NOFLASH_ZONE = (34.70, 37.75)
TRANSITIONS = [(k, t) for k, t in TRANSITIONS if not (k == "flash" and NOFLASH_ZONE[0] <= t <= NOFLASH_ZONE[1])]


def shots():
    out = []
    for i, (t, src, in_, opt) in enumerate(CUTS):
        f1 = F(CUTS[i + 1][0]) if i + 1 < len(CUTS) else TOTAL
        out.append(dict(id=IDS[i], f0=F(t), f1=f1, src=src, in_=in_, t=t, **opt))
    return out


def flash_plan():
    done = {t for k, t in TRANSITIONS if k in ("flash", "burn", "leak")}
    whips = {t for k, t in TRANSITIONS if k == "whip"}
    out = []
    for i, (t, src, _, _) in enumerate(CUTS):
        if t in NO_FLASH or t in done or src == "BLACK" or NOFLASH_ZONE[0] <= t <= NOFLASH_ZONE[1]:
            continue
        if t in whips:
            out.append((t, "quick"))
        elif t in DOUBLE:
            out.append((t, "double"))
        elif SOFT_ZONE[0] <= t < SOFT_ZONE[1]:
            out.append((t, "soft"))
        else:
            out.append((t, "hard" if int(IDS[i][3:]) % 2 == 0 else "quick"))     # (no HamCut: in NO_FLASH)
    return out


if __name__ == "__main__":
    print("TOTAL", TOTAL, "frames", TOTAL / 30, "s; VO end", VO_END)
    sh = shots()
    short = [(s["id"], s["f1"] - s["f0"]) for s in sh if s["f1"] - s["f0"] < 4]
    print("shots", len(sh), "shortest", min(s["f1"] - s["f0"] for s in sh), "under 4 frames:", short)
    for (t0, src, _, o), (t1, *_r) in zip(s4.CUTS, CUTS):
        print(f"{t0:6.2f} -> {t1:6.2f}  {src:5s} {o.get('what','')[:40]}")
