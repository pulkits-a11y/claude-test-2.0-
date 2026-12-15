"""Build v3 of Verstappen-AbuDhabi.tsrct: the new script and voiceover (15 Dec), cut in the style of
DPPTbLEkhtk, with the pace, transitions and bloom of DgnPgKytZAl.

usage: python3 build3.py   (recreates the project, imports, applies one action batch)
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from lib import Batch, rng, ms, xf
import footage as fo
import scenes3, captions3, transitions

ROOT = fo.ROOT
PROJECT = os.path.join(ROOT, "Verstappen-AbuDhabi.tsrct")
WORK = os.path.join(ROOT, ".tesseract-work")
T = fo.TSRCT
TOTAL = scenes3.TOTAL
VO = os.path.join(ROOT, "voiceover/v3/VO3_115.wav")
DIMS_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dims_v3.json")
DIMS = json.load(open(DIMS_PATH)) if os.path.exists(DIMS_PATH) else {}

fo.CRF = 20          # keeps the .tsrct under GitHub's 100 MB limit with ~80 selects
fo.HANDLE = 0.3


def run(*args):
    r = subprocess.run([T, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(" ".join(args) + "\n" + r.stdout + r.stderr)
    return json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout


def vo_ms():
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VO],
                                  text=True)
    return int(float(out) * 1000)


def main():
    if os.path.exists(PROJECT):
        os.remove(PROJECT)
    run("project", "create", "--project", PROJECT, "--width", "1080", "--height", "1920")
    for f in ("Newsreader-Medium.ttf", "Newsreader-MediumItalic.ttf", "VT323-Regular.ttf"):
        run("project", "import-font", "--project", PROJECT, "--file", os.path.join(ROOT, "fonts", f))
    run("project", "import-asset", "--project", PROJECT, "--file", VO, "--asset-id", "vo3", "--kind", "audio")

    shots = scenes3.shots()
    for s in shots:
        if s["src"] == "BLACK":
            continue
        s["in"] = s.pop("in_")
        fo.make_select(s)
        fo.import_select(PROJECT, s)

    b = Batch()
    b.add({"type": "updateFxComposition", "startTimeMs": 0, "durationMs": ms(TOTAL)})
    # Root order, top first: TEXT, LOOK (bloom + grade over footage and transitions), FOOTAGE, black, audio.
    text_g = b.group("TEXT (captions)", 0, TOTAL, lid=10)
    look = b.nid()
    b.add({"type": "createFxAdjustmentLayer", "layerId": look, "name": "LOOK: bloom, warm grade, grain",
           "activeRange": rng(0, TOTAL), "transform": xf()})
    # Bloom like DgnPgKytZAl: highlights glow and bleed warm.
    b.effect(look, {"type": "glow", "glowThreshold": 55, "glowRadius": 40, "glowIntensity": 0.8})
    b.effect(look, {"type": "halation", "threshold": 0.7, "radius": 30, "intensity": 0.45,
                    "tintRed": 1.0, "tintGreen": 0.45, "tintBlue": 0.2})
    # DPPTbLEkhtk's grade: warm, a little less saturated, slightly lifted contrast, fine grain.
    b.effect(look, {"type": "temperatureTint", "temperature": 8, "tint": 2})
    b.effect(look, {"type": "hueSaturation", "hue": 0, "saturation": -8, "lightness": 0})
    b.effect(look, {"type": "brightnessContrast", "brightness": 0, "contrast": 8})
    b.effect(look, {"type": "grain", "amount": 0.18, "size": 1.2, "softness": 0.5})
    foot = b.group("FOOTAGE (+ transitions)", 0, TOTAL)

    by_f0 = {}
    for s in shots:
        if s["src"] == "BLACK":
            lid = b.nid()
            b.add({"type": "createFxRectLayer", "layerId": lid, "name": f"{s['id']} {s['what']}", "parentLayerId": foot,
                   "insertIndex": 0, "activeRange": rng(s["f0"], s["f1"]), "transform": xf(),
                   "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
            s["layer"] = lid
            continue
        n = s["f1"] - s["f0"]
        if n >= 9:
            # A slow push on every shot long enough to read it, still moving at the cut (easeOutQuad).
            s["push"] = [(s["f0"], 100, "linear"), (s["f1"], 100 + min(6, 0.25 * n), "easeOutQuad")]
        fo.place(b, s, foot, broadcast_fx=False)
        by_f0[s["f0"]] = s
        # Caption contrast: a black solid over shots whose centre band is bright (measured from a render,
        # dims_v3.json: median luma of y 860-1060), so the white words stay readable. No boxes or bars.
        dim = max(s.get("dim", 0), DIMS.get(s["id"], 0))
        if dim:
            d = b.nid()
            b.add({"type": "createFxRectLayer", "layerId": d, "name": f"{s['id']} dim {dim} %", "parentLayerId": foot,
                   "insertIndex": 0, "activeRange": rng(s["f0"], s["f1"]), "transform": xf(opacity=dim),
                   "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
    order = [s for s in shots]
    for kind, t in scenes3.TRANSITIONS:
        f = scenes3.F(t)
        if kind == "flash":
            transitions.flash(b, foot, f)
        elif kind == "burn":
            transitions.burn(b, foot, f)
        elif kind == "leak":
            transitions.leak(b, foot, f)
        elif kind == "whip":
            i = next(k for k, s in enumerate(order) if s["f0"] == f)
            transitions.whip(b, order[i - 1], order[i], f)

    captions3.build(b, text_g, TOTAL)
    vo = b.nid()
    d = vo_ms()
    b.add({"type": "createFxAudioLayer", "layerId": vo, "name": "VO3 (gaps cut, 115 %)",
           "activeRange": {"start": ms(scenes3.VO_OFF), "duration": d}, "sourceRange": {"start": 0, "duration": d},
           "sourceIntrinsicDuration": d, "volume": 1.0, "source": {"assetId": "vo3"}})
    bg = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": bg, "name": "BLACK background", "activeRange": rng(0, TOTAL),
           "transform": xf(), "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})

    path = os.path.join(WORK, "edits_v3.json")
    json.dump(b.actions, open(path, "w"), indent=0)
    print(f"{len(b.actions)} actions, {TOTAL} frames")
    r = subprocess.run([T, "project", "apply", "--project", PROJECT, "--actions", path], capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-3000:])


if __name__ == "__main__":
    main()
