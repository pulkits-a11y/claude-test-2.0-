"""Build Verstappen-AbuDhabi.tsrct from scratch: imports, then one atomic action batch.

usage: python3 build.py            (creates the project if missing, imports, applies)
Inputs: scenes.SHOTS (+ race shots), cutouts.json (cars, heads, trophy, shards).
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from lib import Batch, rng, ms, xf
import footage as fo
import scenes, textaudio, topdown, ham, transitions

ROOT = fo.ROOT
PROJECT = os.path.join(ROOT, "Verstappen-AbuDhabi.tsrct")
WORK = os.path.join(ROOT, ".tesseract-work")
T = fo.TSRCT
TOTAL = 1164          # 1154 + 10 frames of pause after "or-"
PAUSE = 10


def run(*args):
    r = subprocess.run([T, *args], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(" ".join(args) + "\n" + r.stdout + r.stderr)
    return json.loads(r.stdout) if r.stdout.strip().startswith("{") else r.stdout


def imp_asset(path, aid, kind):
    try:
        return run("project", "import-asset", "--project", PROJECT, "--file", path, "--asset-id", aid, "--kind", kind)
    except RuntimeError as e:
        if "exist" in str(e):
            return {"assetId": aid}
        raise


def main():
    if os.path.exists(PROJECT):
        os.remove(PROJECT)
    run("project", "create", "--project", PROJECT, "--width", "1080", "--height", "1920")
    fonts = {}
    for f in ("InterDisplay-Light.otf", "InterDisplay-Regular.otf"):
        fonts[f] = run("project", "import-font", "--project", PROJECT, "--file", f"/usr/share/fonts/opentype/inter/{f}")
    imp_asset(os.path.join(ROOT, "audio/B01_max_0-6s.wav"), "max_b01", "audio")
    imp_asset(os.path.join(ROOT, "voiceover/VO_narration_115.wav"), "vo_115", "audio")
    plates = {}
    for n in ("A01", "A02", "A03", "A04", "A05"):
        imp_asset(os.path.join(ROOT, f"ai/{n}.png"), n.lower(), "image")
        plates[n] = n.lower()
    cut = json.load(open(os.path.join(WORK, "cutouts.json")))
    for key, c in list(cut["cars"].items()) + list(cut["heads"].items()) + [("C09", cut["trophy"])]:
        imp_asset(c["frame"], "still_" + key, "image")
        c["asset"] = "still_" + key

    scenes.prep_all(PROJECT)

    b = Batch()
    b.add({"type": "updateFxComposition", "startTimeMs": 0, "durationMs": ms(TOTAL)})
    # Root order (top first): TEXT, GRADE (warm-blacks solid, adjustment), FOOTAGE groups, audio.
    text_g = b.group("TEXT (captions + hero words)", 0, TOTAL, lid=10)
    warm = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": warm, "name": "GRADE warm blacks #2a2119 (screen 12%)",
           "activeRange": rng(0, TOTAL), "transform": xf(opacity=12),
           "rect": {"size": [1080, 1920], "fillColor": [0x2a / 255, 0x21 / 255, 0x19 / 255, 1]}})
    b.add({"type": "updateLayerField", "layerId": warm, "propertyName": "blendMode", "value": "screen"})
    grade = b.nid()
    b.add({"type": "createFxAdjustmentLayer", "layerId": grade, "name": "GRADE (one grade for the whole film)",
           "activeRange": rng(0, TOTAL), "transform": xf()})
    b.effect(grade, {"type": "temperatureTint", "temperature": 6, "tint": 2})
    b.effect(grade, {"type": "hueSaturation", "hue": 0, "saturation": -10, "lightness": 0})
    b.effect(grade, {"type": "brightnessContrast", "brightness": 0, "contrast": -15})  # plan: contrast 0.95 (AE /300)

    scene_names = ["S1 kid + Jos (Max's audio)", "S2 truck driver", "S3 Abu Dhabi + Hamilton",
                   "S4 nearly didn't finish", "S5 passing people (top-down)", "S6 one car ahead (top-down)",
                   "S7 the pass + sixth win", "S8 his uncle", "S9 loop"]
    groups = {}
    # Scenes 2-9 start PAUSE frames late, so everything in them keeps its frame numbers from before the
    # pause (timeline frame = their frame + 10).
    for i, n in enumerate(scene_names, 1):
        groups[i] = b.group(n, 0 if i == 1 else PAUSE, TOTAL)

    # TOPDOWN first, so the T6 cutaway placed afterwards sits above it.
    topdown.build_topdown(b, groups[5], cut["cars"], plates, plates)
    for s in scenes.SHOTS:
        if s.get("place") is False:
            continue
        sc = s.get("scene") or int(s["id"].split(".")[0])
        fo.place(b, s, groups[sc], broadcast_fx=True)
    scenes.dip_and_card(b, groups[1])
    scenes.glitch(b, groups[1])
    scenes.freeze(b, groups[1], 167, 177)
    transitions.build(b, groups, scenes.SHOTS, scenes.TRANSITIONS)
    hero = scenes.shot("3.4")
    ham.build_ham(b, groups[3], hero, cut["heads"], cut["trophy"], cut["shards"], cut["face_track"], cut["hero_mask"])
    textaudio.build_text(b, text_g)
    textaudio.build_audio(b, "max_b01", "vo_115", 32912)
    # Black under everything: letterboxed reels show black bars above and below.
    bg = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": bg, "name": "BLACK background (letterbox bars)",
           "activeRange": rng(0, TOTAL), "transform": xf(), "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})

    path = os.path.join(WORK, "edits.json")
    json.dump(b.actions, open(path, "w"), indent=0)
    print(f"{len(b.actions)} actions")
    r = subprocess.run([T, "project", "apply", "--project", PROJECT, "--actions", path], capture_output=True, text=True)
    print(r.stdout[-1500:], r.stderr[-3000:])


if __name__ == "__main__":
    main()
