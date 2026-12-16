"""Captions, hero words and the two audio sources (Max from B01, the narrator)."""
import json, os

from lib import Batch, rng, ms, xf
from text_cues import CUES

FADE_5MS = {"durationMs": 5, "curve": "linear"}
CAP_FONT = ("Inter Display Light", "Regular")   # stand-in for Neue Haas Grotesk Display 45 Light
HERO_FONT = ("Inter Display", "Regular")        # stand-in for Neue Haas Grotesk Display 55 Roman


# Re-measured for the centred captions (caption_luma_v2.json, written after a render); none until then.
LUMA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "caption_luma_v2.json")


def build_text(b: Batch, parent):
    # Caption contrast (plan): white, no shadow or box; where the frame is bright behind the words, a black
    # solid at 25 % sits over the shot, under the text. Measured from a render (median luma >= 0.5 or
    # 75th percentile >= 0.68 in a 200 px band at the text's y, x 72-940): see caption_luma.json.
    bright = {d["i"] for d in json.load(open(LUMA))
              if d["median"] >= 0.5 or d["p75"] >= 0.68} if os.path.exists(LUMA) else set()
    for i, (words, style, x, y, f0, f1, size) in enumerate(CUES):
        if i in bright:
            solid = b.nid()
            b.add({"type": "createFxRectLayer", "layerId": solid, "name": f"caption contrast 25 % ({words})",
                   "parentLayerId": parent, "activeRange": rng(f0, f1), "transform": xf(opacity=25),
                   "rect": {"size": [1080, 1920], "fillColor": [0, 0, 0, 1]}})
    for words, style, x, y, f0, f1, size in CUES:
        lid = b.nid()
        hero = style == "hero"
        fs = size or (190 if hero else 96)
        lead = round(fs * (0.92 if hero else 1.0))
        family, fstyle = HERO_FONT if hero else CAP_FONT
        text = words.replace("/", "\n")
        lines = text.count("\n") + 1
        box_h = max(lead * lines + 160, 260)
        b.add({"type": "createFxTextLayer", "layerId": lid, "name": f"{'HERO' if hero else 'cap'} {words}",
               "parentLayerId": parent, "insertIndex": 0, "activeRange": rng(f0, f1),
               "transform": xf((x, y), (x, y)),
               "sourceText": {"text": text, "fontFamily": family, "fontStyle": fstyle, "fontSize": fs,
                              "tracking": -60, "leading": lead, "fillColor": [1, 1, 1, 1], "strokeWidth": 0,
                              "justification": "center", "boxText": True, "verticalAlign": "center",
                              "boxPosition": [x - 410, y - box_h / 2], "boxSize": [820, box_h]}})
        # Hard cut on and off with the words, no scale move (the user asked for no zoom on "champion").


def build_audio(b: Batch, max_asset, vo_asset, vo_ms):
    vo_full_ms = vo_ms
    # Max 1: B01 0.000-3.000 s at frames 0-90. Max 2: B01 3.000-5.040 s at frames 101-162.
    # The narration starts at 177: 0.5 s of silence after "or-" (162-177).
    m1 = b.nid()
    b.add({"type": "createFxAudioLayer", "layerId": m1, "name": "Max 1 (B01 0-3.00 s)",
           "activeRange": rng(0, 90), "sourceRange": {"start": 0, "duration": ms(90)},
           "sourceIntrinsicDuration": 6000, "volume": 1.0, "source": {"assetId": max_asset}})
    m2 = b.nid()
    b.add({"type": "createFxAudioLayer", "layerId": m2, "name": "Max 2 (B01 3.00-5.04 s)",
           "activeRange": rng(101, 162), "sourceRange": {"start": 3000, "duration": ms(162) - ms(101)},
           "sourceIntrinsicDuration": 6000, "volume": 1.0, "source": {"assetId": max_asset}})
    vo_ms = min(vo_ms, ms(1164) - ms(177))
    vo = b.nid()
    b.add({"type": "createFxAudioLayer", "layerId": vo, "name": "VO narration 115% (L02-L09)",
           "activeRange": {"start": ms(177), "duration": vo_ms}, "sourceRange": {"start": 0, "duration": vo_ms},
           "sourceIntrinsicDuration": vo_full_ms, "volume": 1.0, "source": {"assetId": vo_asset}})
    # 5 ms fade-out on Max 2: it ends inside "like", so avoid a click.
    b.add({"type": "setFxAudioClipFade", "layerId": m2, "edge": "end", "fade": FADE_5MS})
    return m1, m2, vo
