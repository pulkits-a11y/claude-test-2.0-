"""v3 captions in the style of DPPTbLEkhtk: 1-3 words, centred, hard cuts on the voice.

Two faces on one baseline: a serif in lower case (Newsreader Medium, stand-in for the reference's
book serif) and one key word in pixel capitals (VT323), either plain white, boxed (black on a white
box) or slanted. No punctuation, no animation: each chunk cuts on and off with the words.
Times are processed-VO seconds (VO3_115.wav); scenes3.F() maps them to frames.
"""
from PIL import ImageFont

from lib import Batch, rng, xf
from scenes3 import F

FONT_DIR = "/home/user/claude-test-2.0-/verstappen-abu-dhabi/fonts/"
SERIF = ("Newsreader 16pt 16pt Medium", "Regular", FONT_DIR + "Newsreader-Medium.ttf", 96)
SERIF_I = ("Newsreader 16pt 16pt Medium", "Italic", FONT_DIR + "Newsreader-MediumItalic.ttf", 96)
MONO = ("VT323", "Regular", FONT_DIR + "VT323-Regular.ttf", 116)
# Measured in a Tesseract render (calibration, 15 Dec): with verticalAlign centre, the serif's baseline sits
# 22 px below its box centre and VT323's 34 px below; both have caps about 65 px tall.
BASE_DROP = {"serif": 22, "mono": 34}
BASELINE = 992          # caps span y ~927-992: the optical centre of the line is y 960
GAP = 24                # between segments (about a serif word space)
PAD_X, PAD_Y = 10, 12   # white box around a boxed word
SKEW = 12               # slanted pixel capitals (positive leans right)

# (start, end, [(kind, text)]): s serif, si serif italic, m pixel caps, b boxed pixel caps, i slanted pixel caps
CHUNKS = [
    (0.03, 0.96, [("s", "for"), ("b", "SEVEN"), ("s", "years")]),
    (0.96, 1.73, [("s", "nobody had"), ("m", "WON")]),
    (1.73, 2.16, [("s", "more in")]),
    (2.16, 2.70, [("s", "Abu Dhabi")]),
    (2.70, 2.92, [("s", "than")]),
    (2.92, 3.87, [("s", "Lewis Hamilton")]),
    (3.87, 4.23, [("i", "THEN")]),
    (4.23, 5.08, [("s", "Max Verstappen")]),
    (5.08, 5.67, [("b", "HAPPENED")]),
    (5.67, 6.33, [("s", "last"), ("m", "SUNDAY")]),
    (6.33, 7.06, [("s", "Max Verstappen")]),
    (7.06, 7.87, [("s", "took that"), ("b", "RECORD")]),
    (7.87, 8.55, [("s", "for himself")]),
    (8.55, 9.04, [("s", "in a"), ("m", "CAR")]),
    (9.04, 9.72, [("s", "he almost")]),
    (9.72, 10.28, [("i", "GAVE UP"), ("s", "on")]),
    (10.28, 11.02, [("b", "LITERALLY"), ("s", "halfway")]),
    (11.02, 11.84, [("s", "through the"), ("m", "RACE")]),
    (11.84, 12.43, [("s", "he gets on")]),
    (12.43, 12.72, [("s", "the"), ("b", "RADIO")]),
    (12.72, 13.15, [("s", "and says")]),
    (13.15, 13.61, [("s", "my car is")]),
    (13.61, 14.75, [("b", "FALLING APART")]),
    (14.75, 15.60, [("s", "there's"), ("b", "16 LAPS")]),
    (15.60, 16.24, [("s", "left and he's")]),
    (16.24, 16.80, [("s", "only in")]),
    (16.80, 17.47, [("m", "FIFTH"), ("s", "position")]),
    (17.47, 17.88, [("s", "it really")]),
    (17.88, 18.43, [("s", "looked like")]),
    (18.43, 18.91, [("s", "Antonelli")]),
    (18.91, 19.62, [("s", "had already"), ("m", "WON")]),
    (19.62, 20.08, [("s", "the"), ("b", "TITLE")]),
    (20.08, 20.71, [("s", "at that point")]),
    (20.71, 21.25, [("s", "it looked like")]),
    (21.25, 21.96, [("s", "there was"), ("i", "NOTHING")]),
    (21.96, 22.24, [("s", "left to")]),
    (22.24, 22.72, [("m", "RACE"), ("s", "for")]),
    (22.72, 23.22, [("s", "except")]),
    (23.22, 24.15, [("s", "there"), ("b", "WAS")]),
    (24.15, 24.69, [("s", "that"), ("m", "WEEK")]),
    (24.69, 25.26, [("s", "Max lost")]),
    (25.26, 25.84, [("s", "his"), ("b", "UNCLE")]),
    (25.84, 26.44, [("s", "and he"), ("i", "PROMISED")]),
    (26.44, 26.97, [("s", "his family")]),
    (26.97, 27.35, [("b", "ONE THING")]),
    (27.35, 27.86, [("s", "which is that")]),
    (27.86, 28.42, [("s", "he'd"), ("m", "WIN"), ("s", "this")]),
    (28.42, 29.11, [("s", "one for"), ("b", "HIM")]),
    (29.11, 29.51, [("s", "so the car")]),
    (29.51, 29.84, [("s", "that's")]),
    (29.84, 30.51, [("b", "FALLING APART")]),
    (30.51, 31.40, [("s", "starts"), ("i", "HUNTING")]),
    (31.40, 31.91, [("s", "Russell")]),
    (31.91, 32.48, [("s", "Norris")]),
    (32.48, 33.21, [("s", "then there's")]),
    (33.21, 34.05, [("b", "ONE CAR"), ("s", "left")]),
    (34.05, 35.15, [("s", "Oscar Piastri")]),
    (35.15, 35.78, [("s", "with just"), ("m", "ONE")]),
    (35.78, 36.32, [("b", "LAP"), ("s", "left")]),
    (36.32, 37.08, [("s", "Max goes for")]),
    (37.08, 37.56, [("s", "the"), ("b", "GAP")]),
    (37.56, 38.19, [("s", "and gets"), ("i", "PAST")]),
    (38.19, 38.60, [("s", "him")]),
    (38.60, 39.09, [("b", "SIX")]),
    (39.09, 39.55, [("s", "Abu Dhabi")]),
    (39.55, 40.24, [("m", "WINS")]),
    (40.24, 40.86, [("s", "nobody's"), ("i", "EVER")]),
    (40.86, 41.47, [("s", "had that")]),
    (41.47, 41.80, [("s", "it's an")]),
    (41.80, 42.80, [("s", "all-time"), ("b", "RECORD")]),
    (42.80, 43.36, [("s", "and it's the")]),
    (43.36, 43.99, [("b", "76TH"), ("s", "win")]),
    (43.99, 44.91, [("s", "of his"), ("m", "CAREER")]),
    (44.91, 45.54, [("s", "it came in his")]),
    (45.54, 46.02, [("i", "LAST"), ("s", "race")]),
    (46.02, 46.93, [("s", "with his"), ("b", "ENGINEER")]),
    (46.93, 47.99, [("s", "of"), ("m", "10 YEARS")]),
    (47.99, 48.44, [("s", "not bad")]),
    (48.44, 48.87, [("s", "for a"), ("m", "CAR")]),
    (48.87, 49.40, [("s", "that was")]),
    (49.40, None, [("b", "FALLING APART")]),
]

_fonts = {}


def _font(spec):
    if spec[2] not in _fonts:
        _fonts[spec[2]] = ImageFont.truetype(spec[2], spec[3])
    return _fonts[spec[2]]


def _spec(kind):
    return {"s": SERIF, "si": SERIF_I}.get(kind, MONO)


def _width(kind, text):
    w = _font(_spec(kind)).getlength(text) * 0.98     # Tesseract sets these ~2 % tighter than PIL
    return w + (2 * PAD_X if kind == "b" else 0)


def _text(b, parent, f0, f1, kind, text, cx, color, skew=0, name=None):
    fam, sty, _, fs = _spec(kind)
    drop = BASE_DROP["serif" if kind in ("s", "si") else "mono"]
    cy = BASELINE - drop
    w = _font(_spec(kind)).getlength(text) + 60
    lid = b.nid()
    t = xf((cx, cy), (cx, cy))
    if skew:
        t["skew"] = skew
    b.add({"type": "createFxTextLayer", "layerId": lid, "name": name or f"cap {text}", "parentLayerId": parent,
           "activeRange": rng(f0, f1), "transform": t,
           "sourceText": {"text": text, "fontFamily": fam, "fontStyle": sty, "fontSize": fs, "tracking": 0,
                          "leading": fs, "fillColor": color, "strokeWidth": 0, "justification": "center",
                          "boxText": True, "verticalAlign": "center",
                          "boxPosition": [cx - w / 2, cy - 150], "boxSize": [w, 300]}})
    return lid


def build(b: Batch, parent, total):
    for k, (t0, t1, segs) in enumerate(CHUNKS):
        f0, f1 = F(t0), (F(t1) if t1 is not None else total)
        widths = [_width(kind, text) for kind, text in segs]
        x = 540 - (sum(widths) + GAP * (len(segs) - 1)) / 2
        for (kind, text), w in zip(segs, widths):
            cx = x + w / 2
            if kind == "b":
                # Text first, then its box: layers added later sit lower, so the box ends up under the word.
                _text(b, parent, f0, f1, kind, text, cx, [0.04, 0.04, 0.04, 1], name=f"cap {text} (boxed)")
                box = b.nid()
                cap_top = BASELINE - 65
                b.add({"type": "createFxRectLayer", "layerId": box, "name": f"cap box {text}", "parentLayerId": parent,
                       "activeRange": rng(f0, f1), "transform": xf((0, 0), (x, cap_top - PAD_Y)),
                       "rect": {"size": [round(w), 65 + 2 * PAD_Y], "fillColor": [1, 1, 1, 1]}})
            else:
                lid = _text(b, parent, f0, f1, kind, text, cx, [1, 1, 1, 1], skew=SKEW if kind == "i" else 0)
                # A soft shadow keeps white words readable on bright footage; the reference has none visible.
                b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.6], "offset": [0, 3],
                               "blurRadius": 18, "spreadRadius": 0, "blendMode": "multiply"})
            x += w + GAP
