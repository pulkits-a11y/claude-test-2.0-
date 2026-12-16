"""v4 captions: our own type, not the competitor's serif + boxed pixel mono (dropped on 16 Dec).

The concept: one heavy condensed sans, Archivo at width 62 and weight 900 (the RawCanvas house font),
in capitals, white, with the key word of each phrase in amber. No boxes, no slant, no second face.
Each phrase is at most 3 words. The words appear one by one, each on its own voice onset (a hard cut,
no animation), already in their final place on the centred line, and the whole phrase clears when the
next one starts. The quote 'my car is falling apart' is set in curly quotes.

Times are processed-VO seconds (VO3_115.wav, word onsets from timings_v3.json); scenes4.F() maps them
to frames.
"""
import json
import os

from PIL import ImageFont

from lib import Batch, rng, xf
from scenes4 import F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_FILE = os.path.join(ROOT, "fonts", "Archivo-VF.ttf")
FAMILY, STYLE = "Archivo SemiBold Regular", "Black"   # how Tesseract names the imported variable font
AXES = {"wdth": 62, "wght": 900}
SIZE = 130
# Measured in a Tesseract render (calibration, 16 Dec): with verticalAlign centre the caps are 88 px tall,
# cap top = box centre - 46, baseline = box centre + 42; Tesseract sets this face ~1 % tighter than PIL.
CENTRE_Y = 962          # caps span y 916-1004: optically centred on y 960
GAP = 28                # between words
MAX_W = 936             # x 72-1008, inside the vertical safe zone
WHITE = [1, 1, 1, 1]
AMBER = [1.0, 0.76, 0.10, 1]   # #FFC21A
VAR_ID = 9100           # fontVariations ids must not clash with any other item id
HALO_WORDS = {"LEWIS", "HAMILTON"}

# Phrases split by "|", key words marked "*". Must match the voiceover's 181 words in order.
PHRASES = """
For *seven years | nobody had *won | more in | *Abu *Dhabi | than | Lewis *Hamilton |
*Then | Max *Verstappen | *happened |
Last *Sunday | Max Verstappen | took that *record | for himself |
In a *car | he almost | *gave *up on |
*Literally halfway | through the race | he gets on | the *radio | and says |
‘my car is | *falling *apart’ |
There’s *16 laps | left and | he’s only in | *fifth position |
It really looked | like *Antonelli | had already won | the *title | at that point |
It looked like | there was *nothing | left to | race for |
*except | there *was |
That *week | Max lost | his *uncle | and he *promised | his *family | one *thing |
which is that | he’d *win | this one | for *him |
So the car | that’s *falling *apart | starts *hunting |
*Russell | *Norris |
Then there’s | *one car left | Oscar *Piastri |
With just | *one lap left | Max goes | for the *gap | and gets | *past him |
*Six | Abu Dhabi *wins |
Nobody’s *ever | had that |
It’s an | *all-time record |
and it’s the | *76th win | of his career |
It came in | his *last race | with his *engineer | of *10 years |
*Not bad | for a car | that was | *falling *apart
"""

_font = None


def font():
    global _font
    if _font is None:
        _font = ImageFont.truetype(FONT_FILE, SIZE)
        _font.set_variation_by_axes([AXES["wght"], AXES["wdth"]])   # PIL's axis order: weight, width
    return _font


def _norm(w):
    return "".join(c for c in w.lower().replace("’", "'") if c.isalnum() or c in "'-")


def phrases():
    """[(t_start, t_end_or_None, [(WORD, onset, accent)])] with onsets from timings_v3.json."""
    words = json.load(open(os.path.join(ROOT, "timings_v3.json")))["words"]
    groups = [g.split() for g in PHRASES.replace("\n", " ").split("|") if g.strip()]
    flat = [w for g in groups for w in g]
    if len(flat) != len(words):
        raise ValueError(f"{len(flat)} caption words vs {len(words)} spoken")
    out, i = [], 0
    for g in groups:
        items = []
        for tok in g:
            vo = words[i]
            if _norm(tok.strip("*‘’")) != _norm(vo["word"].strip(".,")):
                raise ValueError(f"word {i}: caption {tok!r} vs voice {vo['word']!r}")
            accent = tok.startswith("*") or tok.startswith("‘*")
            items.append((tok.replace("*", "").upper(), vo["start"], accent))
            i += 1
        out.append(items)
    res = []
    for k, items in enumerate(out):
        t1 = out[k + 1][0][1] if k + 1 < len(out) else None
        res.append((items[0][1], t1, items))
    return res


def build(b: Batch, parent, total):
    vid = VAR_ID
    for t0, t1, items in phrases():
        f_end = F(t1) if t1 is not None else total
        widths = [font().getlength(w) * 0.99 for w, _, _ in items]
        line = sum(widths) + GAP * (len(items) - 1)
        k = min(1.0, MAX_W / line)          # shrink a phrase that would not fit
        size = round(SIZE * k)
        x = 540 - line * k / 2
        for (word, onset, accent), w in zip(items, widths):
            w *= k
            cx = x + w / 2
            f0 = F(onset)
            lid = b.nid()
            vid += 1
            box_w = w + 80
            b.add({"type": "createFxTextLayer", "layerId": lid, "name": f"cap {word}", "parentLayerId": parent,
                   "activeRange": rng(f0, f_end), "transform": xf((cx, CENTRE_Y), (cx, CENTRE_Y)),
                   "sourceText": {"text": word, "fontFamily": FAMILY, "fontStyle": STYLE, "fontSize": size,
                                  "tracking": 0, "leading": size,
                                  "fontVariations": {"id": vid, "axes": dict(AXES)},
                                  "fillColor": AMBER if accent else WHITE, "strokeWidth": 0,
                                  "justification": "center", "boxText": True, "verticalAlign": "center",
                                  "boxPosition": [cx - box_w / 2, CENTRE_Y - 150], "boxSize": [box_w, 300]}})
            # A soft shadow keeps the words readable on bright footage. Over Hamilton's white silhouette
            # flicker the shadow is a denser halo, so the name still reads on white.
            halo = word in HALO_WORDS
            b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.9 if halo else 0.65],
                           "offset": [0, 4], "blurRadius": 26 if halo else 20, "spreadRadius": 10 if halo else 0,
                           "blendMode": "normal" if halo else "multiply"})
            x += w + GAP * k


if __name__ == "__main__":
    ps = phrases()
    print(len(ps), "phrases")
    for t0, t1, items in ps:
        line = sum(font().getlength(w) * 0.99 for w, _, _ in items) + GAP * (len(items) - 1)
        print(f"{t0:6.2f} {' '.join(('*' if a else '') + w for w, _, a in items):32s} {line:5.0f}"
              + ("  SHRINK" if line > MAX_W else ""))
