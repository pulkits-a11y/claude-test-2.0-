"""Build v5 of Verstappen-AbuDhabi.tsrct (16 Dec, on top of v4):

- the new voiceover (VO5_115.wav: gaps cut with a few beats kept, 115 %), and the whole v4 edit
  re-timed to it word by word (scenes5);
- captions in the type reference's font and tracking: Helvetica Regular (URW Nimbus Sans), -57 (captions5);
- the sound pass (audio5): the Mitski bed edited to the story with cuts, dips, filter sweeps and risers,
  SFX on transitions, impacts, flickers and captions, a cleaned-up voice, a true-peak limiter;
- the video ends on a hard cut to black just after the last "apart." (v7; was the song's last hit).
Everything else (grade, grain, vignette, logo, flashes, Hamilton's silhouette strobe) is as in v4.

v8 (16 Dec): the HamCut beat on "nobody had won" (hamcut.py), the 0:21 close-ups less zoomed on a blurred
copy of themselves, GP Lambiase at 0:44, Hulkenberg's 2018 roll at 0:46, no flashes 0:35-0:37, faster
glowing captions without punctuation, and a shutter on every caption phrase.

usage: python3 build5.py   (recreates the project, imports, applies one action batch)
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(__file__))
from lib import Batch, rng, ms, xf
import footage as fo
import scenes5, captions5, transitions, audio5

ROOT = fo.ROOT
PROJECT = os.path.join(ROOT, "Verstappen-AbuDhabi.tsrct")
WORK = os.path.join(ROOT, ".tesseract-work")
T = fo.TSRCT
F = scenes5.F
VO = os.path.join(ROOT, "voiceover/v5/VO5_115.wav")
LOGO = os.path.join(ROOT, "brand/rawcanvas_R_white.png")      # 394 x 400, white on transparent
DIMS_PATH = os.path.join(WORK, "dims_v7.json")     # v7: the 40/30 rule (cache keyed by select; v8 adds @fill)


def caption_band_dim(s):
    """Dim for a shot from its caption band (canvas x 72-1008, y 860-1060) in the shot's middle frame,
    measured on the select: 40 % if the band's median luma >= 0.55, 30 % if >= 0.42 or its 75th
    percentile >= 0.65, else none. (v3's rule was 35/25; v7 lifts each 5 points, because the spec's
    light caption colour #E6E3E5 has only a soft glow, no dark shadow.)"""
    import numpy as np
    from PIL import Image
    rect, _, _ = fo.frame_rect(s)
    t = s["handle"] + (s["f1"] - s["f0"]) / 60 * s.get("rate", 1.0)
    png = os.path.join("/tmp", f"band_{os.getpid()}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.3f}", "-i", s["select"], "-frames:v", "1", png], check=True)
    im = np.asarray(Image.open(png).convert("L"), dtype=np.float32) / 255
    kx, ky = s["w"] / rect["width"], s["h"] / rect["height"]
    x0, x1 = int(max(0, (72 - rect["x"]) * kx)), int(min(s["w"], (1008 - rect["x"]) * kx))
    y0, y1 = int(max(0, (860 - rect["y"]) * ky)), int(min(s["h"], (1060 - rect["y"]) * ky))
    band = im[y0:y1, x0:x1]
    med, p75 = float(np.median(band)), float(np.percentile(band, 75))
    return 40 if med >= 0.55 else 30 if (med >= 0.42 or p75 >= 0.65) else 0

# Hamilton's close-up (VO 2.70, "than Lewis Hamilton") and its person matte: white on black, same frames as
# its select (made with MODNet portrait matting, kept to the largest figure; see README).
HAM_T = scenes5.HAM_T
HAM_MATTE = os.path.join(ROOT, "selects/v3_04_B44_212.30_matte.mp4")
# v7: the cars at 0:32 ("Oscar Piastri", right behind the McLaren) and their matte, made by car_matte.py
# (BiRefNet-lite) from the shot's own select, so the two line up frame for frame.
CAR_SHOT = "v5_52"
CAR_MATTE = os.path.join(ROOT, "selects/v5_52_B14_566.00_carmatte.mp4")
# v8: the HamCut beat on "nobody had won", baked by hamcut.py (1080 x 1920, 29 frames at 30 fps)
HAMCUT = os.path.join(ROOT, "selects/hamcut_nobody.mp4")

# Logo: the vertical keep-out from the house spec (x 72, 80 px tall), lowered from y 236 to 256 so it
# sits clear of Instagram's top-left controls.
LOGO_X, LOGO_TOP, LOGO_H = 72, 256, 80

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


def silhouette_strobe(b, foot, ham):
    """A copy of Hamilton's shot made of his matte (white figure on black) laid over it. On the strobe
    frames the picture flips to his white silhouette on black; hold keys strobe it on the name, then it
    dissolves back into the footage. (Screening it over the shot doesn't read: his backdrop is near-white.)"""
    m = dict(ham)
    m["id"] = ham["id"] + "m"
    m["asset"] = "v_ham_matte"
    m["what"] = "Hamilton silhouette (matte)"
    lid = fo.place(b, m, foot, broadcast_fx=False)
    b.effect(lid, {"type": "glow", "glowThreshold": 40, "glowRadius": 60, "glowIntensity": 1.0})
    lewis, hamilton = F(scenes5.LEWIS_T), F(scenes5.HAMILTON_T)
    keys = [(ham["f0"], 0, "linear"),
            (lewis, 100, "hold"), (lewis + 2, 0, "hold"), (lewis + 4, 100, "hold"), (lewis + 5, 0, "hold"),
            (lewis + 7, 100, "hold"), (hamilton, 100, "hold"), (hamilton + 9, 0, "easeOutQuad")]
    b.keys(lid, "opacity", keys, ham["f0"])
    return lid


def car_strobe(b, shot):
    """v7 (asked 16 Dec): a quick white flash flicker on the cars' silhouettes at 0:32. The cars' matte
    (white on black, the shot's own frames, same framing and push) is screened over the picture as a root
    layer above the LOOK, so the grade's bloom can't melt the two cars into one white blob. Three hard
    flickers just after the cut's own flash (hold keys), the last one fading out."""
    m = dict(shot)
    m["id"] = shot["id"] + "m"
    m["asset"] = "v_car_matte"
    m["what"] = "CARS white silhouette flicker (matte, above the grade)"
    n = shot["f1"] - shot["f0"]
    if n >= 9:
        m["push"] = [(shot["f0"], 100, "linear"), (shot["f1"], 100 + min(6, 0.25 * n), "easeOutQuad")]
    lid = fo.place(b, m, None, broadcast_fx=False)
    act = next(x for x in reversed(b.actions) if x.get("layerId") == lid and x["type"] == "createFxVideoLayer")
    act.pop("parentLayerId", None)
    act.pop("insertIndex", None)            # root, in creation order: under TEXT, above the LOOK
    b.add({"type": "updateLayerField", "layerId": lid, "propertyName": "blendMode", "value": "screen"})
    b.effect(lid, {"type": "glow", "glowThreshold": 60, "glowRadius": 10, "glowIntensity": 0.35})
    f = shot["f0"]
    keys = [(f, 0, "hold"), (f + 3, 95, "hold"), (f + 5, 0, "hold"), (f + 7, 95, "hold"), (f + 8, 0, "hold"),
            (f + 10, 95, "hold"), (f + 16, 0, "easeOutQuad")]
    b.keys(lid, "opacity", keys, f)
    return lid


# v7: the end is a hard cut to black (picture and music together) 0.25 s after the last "apart.",
# then 6 frames of black. (v5/v6 ran on to the song's last hit through a muffled chant and a surge.)
def blur_fill_back(b, s, foot):
    """v8: behind a 'fill' shot, the same select cover-fit, 12 % bigger (so the blur has no soft frame edge),
    blurred and darkened to 70 %, so the less zoomed picture sits on its own colours, not on bars."""
    bg = dict(s)
    bg.pop("fill")
    bg.pop("push", None)
    bg["scale0"] = 112
    bg["id"] = s["id"] + " back"
    lid = fo.place(b, bg, foot, broadcast_fx=False)
    b.effect(lid, {"type": "gaussianBlur", "blurriness": 45})
    d = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": d, "name": f"{s['id']} back dim 30 %", "parentLayerId": foot,
           "insertIndex": 0, "activeRange": rng(s["f0"], s["f1"]), "transform": xf(opacity=30),
           "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
    return lid


def end_time():
    words = json.load(open(os.path.join(ROOT, "timings_v5.json")))["words"]
    return words[-1]["end"] + audio5.VO_DELAY + audio5.END_TAIL


END_F = int(round(end_time() * 30))
TOTAL = END_F + 6
scenes5.TOTAL = TOTAL
# Hamilton's shot keeps the exact select its matte was made from.
REUSE = {"v5_04": os.path.join(ROOT, "selects", "v4_04_B44_212.30.mp4")}


def main():
    if os.path.exists(PROJECT):
        os.remove(PROJECT)
    run("project", "create", "--project", PROJECT, "--width", "1080", "--height", "1920")
    run("project", "import-font", "--project", PROJECT, "--file", captions5.Q_FONT)
    run("project", "import-asset", "--project", PROJECT, "--file", VO, "--asset-id", "vo5", "--kind", "audio")
    run("project", "import-asset", "--project", PROJECT, "--file", audio5.SONG, "--asset-id", "bgm", "--kind", "audio")
    sfx_files = audio5.prepare_sfx()
    for key, (path, _, _) in sfx_files.items():
        run("project", "import-asset", "--project", PROJECT, "--file", path, "--asset-id", f"sfx_{key}", "--kind", "audio")
    run("project", "import-asset", "--project", PROJECT, "--file", LOGO, "--asset-id", "logo_r", "--kind", "image")
    run("project", "import-video", "--project", PROJECT, "--file", HAM_MATTE, "--asset-id", "v_ham_matte")
    run("project", "import-video", "--project", PROJECT, "--file", CAR_MATTE, "--asset-id", "v_car_matte")

    shots = scenes5.shots()
    for s in shots:
        if s["src"] == "BLACK":
            continue
        s["in"] = s.pop("in_")
        if s["src"] == "HAMCUT":
            s["select"], s["handle"] = HAMCUT, 0.0
            s["w"], s["h"] = fo.probe(HAMCUT)
        elif s["id"] in REUSE:
            s["handle"] = s["in"] - max(0.0, s["in"] - fo.HANDLE)
            s["select"] = REUSE[s["id"]]
            s["w"], s["h"] = fo.probe(s["select"])
        else:
            fo.make_select(s)
        fo.import_select(PROJECT, s)
    dims = json.load(open(DIMS_PATH)) if os.path.exists(DIMS_PATH) else {}
    for s in shots:
        if s["src"] == "HAMCUT":
            s["band_dim"] = 0               # the beat is graded and framed for its captions in hamcut.py
        elif s["src"] != "BLACK":
            key = os.path.basename(s["select"]) + ("@fill" if s.get("fill") else "")
            if key not in dims:
                dims[key] = caption_band_dim(s)
            s["band_dim"] = dims[key]
    json.dump(dims, open(DIMS_PATH, "w"), indent=1, sort_keys=True)

    b = Batch()
    b.add({"type": "updateFxComposition", "startTimeMs": 0, "durationMs": ms(TOTAL)})
    # Root order, top first: LOGO, FINISH (grain, vignette), TEXT, QUOTE B&W, CARS flicker, LOOK (bloom + grade),
    # FOOTAGE, audio, black.
    logo = b.nid()
    k = LOGO_H / 400
    cx, cy = LOGO_X + 394 * k / 2, LOGO_TOP + LOGO_H / 2
    b.add({"type": "createFxImageLayer", "layerId": logo, "name": "LOGO RawCanvas R (top-left, never animated)",
           "activeRange": rng(0, TOTAL), "transform": xf((394 / 2, 400 / 2), (cx, cy), k * 100),
           "source": {"assetId": "logo_r"}})
    finish = b.nid()
    b.add({"type": "createFxAdjustmentLayer", "layerId": finish, "name": "FINISH: grain + vignette (over text)",
           "activeRange": rng(0, TOTAL), "transform": xf()})
    b.effect(finish, {"type": "grain", "amount": 0.32, "size": 1.4, "softness": 0.4})
    b.effect(finish, {"type": "vignette", "amount": 0.4, "radius": 0.75, "feather": 0.6})
    text_g = b.group("TEXT (captions)", 0, TOTAL, lid=10)
    # v6: the radio quote plays in black and white (above the grade, so the warm halation can't tint it)
    q_in, q_out = captions5.quote_span()
    bw = b.nid()
    b.add({"type": "createFxAdjustmentLayer", "layerId": bw, "name": "QUOTE black and white ('My car is falling apart')",
           "activeRange": rng(q_in, q_out), "transform": xf()})
    b.effect(bw, {"type": "hueSaturation", "hue": 0, "saturation": -100, "lightness": 0})
    b.effect(bw, {"type": "brightnessContrast", "brightness": 0, "contrast": 18})
    car_strobe(b, next(s for s in shots if s["id"] == CAR_SHOT))
    look = b.nid()
    b.add({"type": "createFxAdjustmentLayer", "layerId": look, "name": "LOOK: bloom + one grade for every shot",
           "activeRange": rng(0, TOTAL), "transform": xf()})
    # Bloom like DgnPgKytZAl: highlights glow and bleed warm.
    glow = b.effect(look, {"type": "glow", "glowThreshold": 55, "glowRadius": 40, "glowIntensity": 0.8})
    hal = b.effect(look, {"type": "halation", "threshold": 0.7, "radius": 30, "intensity": 0.45,
                          "tintRed": 1.0, "tintGreen": 0.45, "tintBlue": 0.2})
    # v8: off for the HamCut beat's two negative frames, which are mostly white: the bloom washed them out
    # and the halation warmed them, where the reference's negative is crisp and cool.
    neg = F(1.84) - 2
    b.effect_keys(look, glow, "glowIntensity", [(0, 0.8, "hold"), (neg, 0.0, "hold"), (neg + 2, 0.8, "hold")], 0)
    b.effect_keys(look, hal, "intensity", [(0, 0.45, "hold"), (neg, 0.0, "hold"), (neg + 2, 0.45, "hold")], 0)
    # One grade across every source: a little contrast, softer highlights, deeper blacks, less saturation,
    # then a split tone (teal shadows, warm highlights) so broadcast, fan and reel footage read as one film.
    b.effect(look, {"type": "primaryGrade", "semanticVersion": 1, "temperature": 0.05, "tint": 0.0,
                    "exposure": 0.0, "contrast": 0.12, "highlights": -0.1, "shadows": -0.04, "whites": 0.0,
                    "blacks": -0.05, "saturation": -0.12, "vibrance": 0.05})
    b.effect(look, {"type": "tonalColor", "semanticVersion": 1, "globalRed": 0, "globalGreen": 0, "globalBlue": 0,
                    "shadowsRed": -0.04, "shadowsGreen": 0.0, "shadowsBlue": 0.05,
                    "midtonesRed": 0.01, "midtonesGreen": 0.0, "midtonesBlue": -0.01,
                    "highlightsRed": 0.05, "highlightsGreen": 0.02, "highlightsBlue": -0.04})
    foot = b.group("FOOTAGE (+ transitions)", 0, TOTAL)

    for s in shots:
        if s["src"] == "BLACK":
            lid = b.nid()
            b.add({"type": "createFxRectLayer", "layerId": lid, "name": f"{s['id']} {s['what']}", "parentLayerId": foot,
                   "insertIndex": 0, "activeRange": rng(s["f0"], s["f1"]), "transform": xf(),
                   "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
            s["layer"] = lid
            continue
        n = s["f1"] - s["f0"]
        if s.get("fill"):
            blur_fill_back(b, s, foot)
        if n >= 9 and s["src"] != "HAMCUT":     # the HamCut beat carries its own moves
            # A slow push on every shot long enough to read it, still moving at the cut (easeOutQuad).
            s["push"] = [(s["f0"], 100, "linear"), (s["f1"], 100 + min(6, 0.25 * n), "easeOutQuad")]
        fo.place(b, s, foot, broadcast_fx=False)
        # Caption contrast: a black solid over shots whose caption band is bright (caption_band_dim).
        dim = max(s.get("dim", 0), s.get("band_dim", 0))
        if dim:
            d = b.nid()
            b.add({"type": "createFxRectLayer", "layerId": d, "name": f"{s['id']} dim {dim} %", "parentLayerId": foot,
                   "insertIndex": 0, "activeRange": rng(s["f0"], s["f1"]), "transform": xf(opacity=dim),
                   "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
        if s["t"] == HAM_T:
            silhouette_strobe(b, foot, s)

    order = list(shots)
    for kind, t in scenes5.TRANSITIONS:
        f = F(t)
        if kind == "flash":
            transitions.flash(b, foot, f)
        elif kind == "burn":
            transitions.burn(b, foot, f)
        elif kind == "leak":
            transitions.leak(b, foot, f)
        elif kind == "whip":
            i = next(k for k, s in enumerate(order) if s["f0"] == f)
            transitions.whip(b, order[i - 1], order[i], f)
    for t, kind in scenes5.flash_plan():
        f = F(t)
        if kind == "hard":
            transitions.flash(b, foot, f, n=3, peak=85)
        elif kind == "quick":
            transitions.flash(b, foot, f, n=2, peak=65)
        elif kind == "soft":
            transitions.flash(b, foot, f, n=5, peak=40)
        elif kind == "double":
            transitions.flicker(b, foot, f)

    # The end: black just after the last "apart." (above the footage, under the text, which has cleared by then).
    end_card = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": end_card, "name": "END black after the last 'apart.'",
           "parentLayerId": foot, "insertIndex": 0, "activeRange": rng(END_F, TOTAL), "transform": xf(),
           "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})

    captions5.build(b, text_g, END_F)
    captions5.quote_waveform(b, text_g, VO, audio5.VO_DELAY)
    words = json.load(open(os.path.join(ROOT, "timings_v5.json")))["words"]
    snd = audio5.Sound(b, words, captions5.phrases(), scenes5.TRANSITIONS, scenes5.flash_plan(), scenes5.CUTS)
    song_end, clicks = snd.build(None, sfx_files, "vo5", vo_ms())
    snd.cue_sheet(os.path.join(ROOT, "cue_sheet_v5.md"))
    print(f"sound: {len(snd.cues)} cues ({clicks} caption clicks), song ends {song_end:.2f} s, END_F {END_F}")
    bg = b.nid()
    b.add({"type": "createFxRectLayer", "layerId": bg, "name": "BLACK background", "activeRange": rng(0, TOTAL),
           "transform": xf(), "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})

    path = os.path.join(WORK, "edits_v5.json")
    json.dump(b.actions, open(path, "w"), indent=0)
    print(f"{len(b.actions)} actions, {TOTAL} frames")
    r = subprocess.run([T, "project", "apply", "--project", PROJECT, "--actions", path], capture_output=True, text=True)
    print(r.stdout[-600:], r.stderr[-3000:])


if __name__ == "__main__":
    main()
