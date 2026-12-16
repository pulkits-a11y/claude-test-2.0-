"""v5 captions: the font and tracking of the user's type reference (IG DgzyTRah8CF, 16 Dec).

The reference sets its captions in Helvetica Regular, sentence case with the punctuation kept, tracked
tight. Measured on its 1080p frames ("companies." at t 14 s: x-height 83 px, 659 px wide), the fit is
Helvetica Regular at 147.5 px with tracking -57/1000 em; stroke weight matches Regular, not Medium/Bold.
We use URW Nimbus Sans Regular, Helvetica's metric clone (GPL with font exception, so it can be
embedded), at tracking -57 exactly as in the reference.

Everything else is the v4 concept the user kept: words appear one by one on their own voice onsets
(a hard cut), at most 3 words to a phrase, centred, key words in amber, quote marks on the radio line.

Times are processed-VO seconds (VO5_115.wav, word onsets in timings_v5.json); scenes5.F() maps them
to frames.
"""
import json
import os

from PIL import ImageFont

from lib import Batch, rng, xf
from scenes5 import F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_FILE = os.path.join(ROOT, "fonts", "NimbusSans-Regular.otf")
FAMILY, STYLE = "Nimbus Sans", "Regular"
TRACKING = -57          # 1/1000 em, as measured on the reference
SIZE = 120              # caps 86 px, x-height 63 px: the same visual size as v4's 88 px capitals
# Calibration render (16 Dec): with verticalAlign centre the x-height band is centred 3 px above the box
# centre, and Tesseract lays out the trailing tracking too, so the ink sits T/2 left of the box centre.
CENTRE_Y = 963          # x-height band centred on y 960
GAP = 27                # a Helvetica word space (0.278 em) less one tracking step
MAX_W = 936             # x 72-1008, inside the vertical safe zone
WHITE = [1, 1, 1, 1]
AMBER = [1.0, 0.76, 0.10, 1]   # #FFC21A
HALO_WORDS = {"Lewis", "Hamilton."}

# Phrases split by "|", key words marked "*". Must match the voiceover's 181 words in order.
PHRASES = """
For *seven years, | nobody had *won | more in | *Abu *Dhabi | than | Lewis *Hamilton. |
*Then, | Max *Verstappen | *happened. |
Last *Sunday, | Max Verstappen | took that *record | for himself… |
in a *car | he almost | *gave *up on. |
*Literally halfway | through the race, | he gets on | the *radio | and says, |
‘My car is | *falling *apart.’ |
There’s *16 laps | left, and | he’s only in | *fifth position. |
It really looked | like *Antonelli | had already won | the *title | at that point. |
It looked like | there was *nothing | left to | race for, |
*except, | there *was. |
That *week, | Max lost | his *uncle, | and he *promised | his *family | one *thing, |
which is that | he’d *win | this one | for *him. |
So the car | that’s *falling *apart | starts *hunting. |
*Russell. | *Norris. |
Then there’s | *one car left. | Oscar *Piastri. |
With just | *one lap left, | Max goes | for the *gap… | and gets | *past him. |
*Six | Abu Dhabi *wins. |
Nobody’s *ever | had that. |
It’s an | *all-time record. |
And it’s the | *76th win | of his career. |
It came in | his *last race | with his *engineer | of *10 years. |
*Not bad | for a car | that was | *falling *apart.
"""

_font = None


def font():
    global _font
    if _font is None:
        _font = ImageFont.truetype(FONT_FILE, SIZE)
    return _font


def width(word, size=SIZE):
    """Ink-advance width of a word as Tesseract sets it: kerned advances plus tracking between letters."""
    f = font() if size == SIZE else ImageFont.truetype(FONT_FILE, size)
    return f.getlength(word) + TRACKING / 1000 * size * (len(word) - 1)


def _norm(w):
    return "".join(c for c in w.lower().replace("’", "'") if c.isalnum() or c in "'-")


def phrases():
    """[(t_start, t_end_or_None, [(WORD, onset, accent)])] with onsets from timings_v5.json."""
    words = json.load(open(os.path.join(ROOT, "timings_v5.json")))["words"]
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
            items.append((tok.replace("*", ""), vo["start"], accent))
            i += 1
        out.append(items)
    res = []
    for k, items in enumerate(out):
        t1 = out[k + 1][0][1] if k + 1 < len(out) else None
        res.append((items[0][1], t1, items))
    return res


def build(b: Batch, parent, total):
    for t0, t1, items in phrases():
        f_end = F(t1) if t1 is not None else total
        widths = [width(w) for w, _, _ in items]
        line = sum(widths) + GAP * (len(items) - 1)
        k = min(1.0, MAX_W / line)          # shrink a phrase that would not fit
        size = round(SIZE * k)
        x = 540 - line * k / 2
        for (word, onset, accent), w in zip(items, widths):
            w *= k
            cx = x + w / 2
            f0 = F(onset)
            lid = b.nid()
            box_w = w + 80
            lx = cx + abs(TRACKING) / 1000 * size / 2      # trailing tracking: shift the box so the ink centres
            b.add({"type": "createFxTextLayer", "layerId": lid, "name": f"cap {word}", "parentLayerId": parent,
                   "activeRange": rng(f0, f_end), "transform": xf((lx, CENTRE_Y), (lx, CENTRE_Y)),
                   "sourceText": {"text": word, "fontFamily": FAMILY, "fontStyle": STYLE, "fontSize": size,
                                  "tracking": TRACKING, "leading": size,
                                  "fillColor": AMBER if accent else WHITE, "strokeWidth": 0,
                                  "justification": "center", "boxText": True, "verticalAlign": "center",
                                  "boxPosition": [lx - box_w / 2, CENTRE_Y - 150], "boxSize": [box_w, 300]}})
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
        line = sum(width(w) for w, _, _ in items) + GAP * (len(items) - 1)
        print(f"{t0:6.2f} {' '.join(('*' if a else '') + w for w, _, a in items):32s} {line:5.0f}"
              + ("  SHRINK" if line > MAX_W else ""))
