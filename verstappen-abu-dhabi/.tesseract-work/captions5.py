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
import math
import os

from PIL import ImageFont

from lib import Batch, rng, xf
from scenes5 import F

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
FONT_FILE = os.path.join(ROOT, "fonts", "NimbusSans-Regular.otf")
FAMILY, STYLE = "Nimbus Sans", "Regular"
TRACKING = -57          # 1/1000 em, as measured on the reference
SIZE = 100              # v6 (16 Dec): "too big" - down from 120
# Calibration render (16 Dec): with verticalAlign centre the x-height band is centred 3 px above the box
# centre, and Tesseract lays out the trailing tracking too, so the ink sits T/2 left of the box centre.
CENTRE_Y = 962          # x-height band centred on y 960
GAP = round(SIZE * 0.221)  # a Helvetica word space (0.278 em) less one tracking step
MAX_W = 936             # x 72-1008, inside the vertical safe zone
WHITE = [1, 1, 1, 1]
ACCENT = [0.24, 0.88, 0.47, 1]  # #3DE078 green (v6: was amber #FFC21A)
HALO_WORDS = {"Lewis", "Hamilton."}

# Phrases split by "|", key words marked "*". Must match the voiceover's 181 words in order.
PHRASES = """
For *7 years, | nobody had *won | more in | *Abu *Dhabi | than | Lewis *Hamilton. |
*Then, | Max *Verstappen | *happened. |
Last *Sunday, | Max Verstappen | took that *record | for himself… |
in a *car | he almost | *gave *up on. |
*Literally halfway | through the race, | he gets on | the *radio | and says, |
‘My car is falling apart.’ |
There’s *16 laps | left, and | he’s only in | *5th position. |
It really looked | like *Antonelli | had already won | the *title | at that point. |
It looked like | there was *nothing | left to | race for, |
*except, | there *was. |
That *week, | Max lost | his *uncle, | and he *promised | his *family | 1 *thing, |
which is that | he’d *win | this one | for *him. |
So the car | that’s *falling *apart | starts *hunting. |
*Russell. | *Norris. |
Then there’s | *1 car left. | Oscar *Piastri. |
With just | *1 lap left, | Max goes | for the *gap… | and gets | *past him. |
*6 | Abu Dhabi *wins. |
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


# v6: numbers are written as numerals in the captions; the voice says the words.
NUMERALS = {"7": "seven", "5th": "fifth", "1": "one", "6": "six"}


def _norm(w):
    w = "".join(c for c in w.lower().replace("’", "'") if c.isalnum() or c in "'-")
    return NUMERALS.get(w, w)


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


def is_quote(items):
    return items[0][0].startswith("‘")


def build(b: Batch, parent, total):
    q_in, q_end = quote_span()
    for t0, t1, items in phrases():
        if is_quote(items):
            build_quote(b, parent, items)
            continue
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
            if q_in <= f0 < q_end:          # spoken while the quote block still holds: appears as it clears
                f0 = q_end
            lid = b.nid()
            box_w = w + 80
            lx = cx + abs(TRACKING) / 1000 * size / 2      # trailing tracking: shift the box so the ink centres
            b.add({"type": "createFxTextLayer", "layerId": lid, "name": f"cap {word}", "parentLayerId": parent,
                   "activeRange": rng(f0, f_end), "transform": xf((lx, CENTRE_Y), (lx, CENTRE_Y)),
                   "sourceText": {"text": word, "fontFamily": FAMILY, "fontStyle": STYLE, "fontSize": size,
                                  "tracking": TRACKING, "leading": size,
                                  "fillColor": ACCENT if accent else WHITE, "strokeWidth": 0,
                                  "justification": "center", "boxText": True, "verticalAlign": "center",
                                  "boxPosition": [lx - box_w / 2, CENTRE_Y - 150], "boxSize": [box_w, 300]}})
            # v6: a subtle shadow and a subtle glow (asked 16 Dec, "EMPHASIS ON SUBTLE"). Over Hamilton's
            # white silhouette flicker the shadow stays a denser halo, so the name still reads on white.
            halo = word in HALO_WORDS
            if halo:
                b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.9], "offset": [0, 4],
                               "blurRadius": 26, "spreadRadius": 10, "blendMode": "normal"})
            else:
                b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.38], "offset": [0, 3],
                               "blurRadius": 9, "spreadRadius": 0, "blendMode": "multiply"})
            b.effect(lid, {"type": "glow", "glowThreshold": 45, "glowRadius": 14, "glowIntensity": 0.35})
            x += w + GAP * k


# ---- the radio quote (v6) -------------------------------------------------------------------------
# The user's spec (written for a 720 x 1280 HyperFrames/GSAP page), built natively here at 1.5x for the
# 1080 x 1920 canvas: TeX Gyre Heros Bold 125 px (187.5), letter-spacing -0.07 em, line height 101 px
# (151.5), the block scaled 1.067 wide from its left edge, left-aligned at 200 px (300), centred on
# y 640 (960). Dark footage: #E6E3E5 with text-shadow 0 0 18px rgba(255,255,255,.14) (27 px here).
# Each word enters on its own voice onset from {opacity 0, y +34 (51), blur 14 (21)} over 0.75 s with
# the PAL ease, baked here one key per frame (30 fps) so the curve is exact. The block then fades out
# over 0.18 s (sine.inOut) just before the next caption. No exit motion.
Q_FONT = os.path.join(ROOT, "fonts", "TeXGyreHeros-Bold.otf")
Q_FAMILY, Q_STYLE = "TeX Gyre Heros", "Bold"
Q_K = 1.5                                   # 720 x 1280 spec -> 1080 x 1920 canvas
Q_SIZE, Q_LS, Q_LEAD = 125 * Q_K, -0.07, 101 * Q_K
Q_LEFT, Q_CY, Q_SX = 200 * Q_K, 640 * Q_K, 1.067
Q_RISE, Q_BLUR = 34 * Q_K, 14 * Q_K
Q_COLOR = [0xE6 / 255, 0xE3 / 255, 0xE5 / 255, 1]
Q_LINES = [["‘My", "car"], ["is"], ["falling"], ["apart.’"]]
Q_HOLD = 0.36                               # s the full quote holds after its last word is spoken
BLUR_PER_SIGMA = 1.0                        # Tesseract blurriness per CSS blur() px (calibrated below)


def TOTAL_F():
    import scenes5
    return scenes5.TOTAL


def PAL(x):
    t = x * 0.75
    v = 12 * t if t < 1 / 24 else 1 - 0.5 * math.exp(-(t - 1 / 24) / 0.15)
    return min(1.0, v / 0.995552)


def quote_span():
    """(first frame, frame the next caption may start) of the quote block."""
    for t0, t1, items in phrases():
        if is_quote(items):
            words = json.load(open(os.path.join(ROOT, "timings_v5.json")))["words"]
            last = next(w for w in words if abs(w["start"] - items[-1][1]) < 1e-6)
            return F(t0), F(last["end"] + Q_HOLD)
    raise ValueError("no quote")


def quote_layout():
    """[(word, x_left, line_top)] in canvas px, as the browser would lay the block out."""
    f = ImageFont.truetype(Q_FONT, round(Q_SIZE))
    k = Q_SIZE / round(Q_SIZE)
    ls = Q_LS * Q_SIZE
    space = f.getlength(" ") * k + ls
    top = Q_CY - Q_LEAD * len(Q_LINES) / 2
    out = []
    for i, line in enumerate(Q_LINES):
        x = 0.0
        for w in line:
            out.append((w, Q_LEFT + Q_SX * x, top + i * Q_LEAD))
            x += f.getlength(w) * k + ls * len(w) + space        # inline-block: letter-spacing after every glyph
    return out


def build_quote(b: Batch, parent, items):
    f_in, f_out = quote_span()
    fade = round(0.18 * 30)
    # groups run their children on the group's own clock, so the group spans the whole film (like TEXT)
    grp = b.group("QUOTE 'My car is falling apart' (word by word)", 0, TOTAL_F(), parent=parent)
    # exit: the whole block fades out over 0.18 s, sine.inOut, as the next caption arrives
    b.keys(grp, "opacity", [(f_in, 100, "linear"), (f_out - fade, 100, "linear"), (f_out, 0, "easeInOutSine")], 0)
    layout = quote_layout()
    assert [w for w, _, _ in layout] == [w for w, _, _ in items], (layout, items)
    for (word, x, top), (_, onset, _) in zip(layout, items):
        f0 = F(onset)
        lid = b.nid()
        box_w = 1080
        cy = top + Q_LEAD / 2
        b.add({"type": "createFxTextLayer", "layerId": lid, "name": f"quote {word}", "parentLayerId": grp,
               "activeRange": rng(f0, f_out), "transform": xf((x, cy), (x, cy), (Q_SX * 100, 100), opacity=0),
               "sourceText": {"text": word, "fontFamily": Q_FAMILY, "fontStyle": Q_STYLE, "fontSize": Q_SIZE,
                              "tracking": round(Q_LS * 1000), "leading": Q_LEAD, "fillColor": Q_COLOR,
                              "strokeWidth": 0, "justification": "left", "boxText": True, "verticalAlign": "center",
                              "boxPosition": [x, top], "boxSize": [box_w, Q_LEAD]}})
        # text-shadow 0 0 18px rgba(255,255,255,.14), then the entrance blur over text + shadow (CSS filter order)
        b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [1, 1, 1, 0.14], "offset": [0, 0],
                       "blurRadius": 18 * Q_K, "spreadRadius": 0, "blendMode": "normal"})
        blur = b.effect(lid, {"type": "gaussianBlur", "blurriness": Q_BLUR * BLUR_PER_SIGMA})
        n = round(0.75 * 30)
        op, py, bl = [], [], []
        for j in range(n + 1):
            e = PAL(min(1.0, j / (0.75 * 30)))
            op.append((f0 + j, 100 * e, "linear"))
            py.append((f0 + j, cy + Q_RISE * (1 - e), "linear"))
            bl.append((f0 + j, Q_BLUR * BLUR_PER_SIGMA * (1 - e), "linear"))
        b.keys(lid, "opacity", op, f0)
        b.keys(lid, "positionY", py, f0)
        b.effect_keys(lid, blur, "blurriness", bl, f0)
    return grp


def quote_waveform(b: Batch, parent, vo_wav, vo_delay):
    """A radio voice meter under the quote: 24 bars whose heights follow the voice's own spectrum frame by
    frame (24 log-spaced bands, 120 Hz - 6 kHz), mirrored about its centre line, in the quote's colour."""
    import numpy as np
    import subprocess
    f_in, f_out = quote_span()
    sr = 48000
    x = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", vo_wav, "-ac", "1", "-ar", str(sr),
                                               "-f", "f32le", "-"]), dtype=np.float32)
    nb, bw, gap, hmax = 24, 12, 12, 130
    edges = np.geomspace(120, 6000, nb + 1)
    win = 2048
    frames = range(f_in, f_out + 1)
    mags = []
    for f in frames:
        c = int((f / 30 - vo_delay) * sr)
        seg = x[max(0, c - win // 2): c + win // 2]
        seg = np.pad(seg, (0, win - len(seg)))
        S = np.abs(np.fft.rfft(seg * np.hanning(win)))
        fr = np.fft.rfftfreq(win, 1 / sr)
        mags.append([S[(fr >= edges[i]) & (fr < edges[i + 1])].mean() + 1e-9 for i in range(nb)])
    m = 20 * np.log10(np.array(mags))
    m = np.clip((m - (m.max(axis=0) - 30)) / 30, 0, 1) ** 1.3   # each band against its own peak, 30 dB of range
    # centre the loudest bands: speech energy sits low, so fold the bands outward from the middle
    order = sorted(range(nb), key=lambda i: i)
    centre = [order[i] for i in (list(range(nb - 2, -1, -2)) + list(range(1, nb, 2)))] if nb > 1 else order
    width = nb * bw + (nb - 1) * gap
    x0 = Q_LEFT + 4
    _, _, top = quote_layout()[-1]
    y = top + Q_LEAD + 95                                   # under the block's last line
    grp = b.group("QUOTE radio waveform (voice-driven)", 0, TOTAL_F(), parent=parent)
    fade = round(0.18 * 30)
    b.keys(grp, "opacity", [(f_in, 0, "linear"), (f_in + 4, 100, "easeOutQuad"), (f_out - fade, 100, "linear"),
                            (f_out, 0, "easeInOutSine")], 0)
    for i in range(nb):
        lid = b.nid()
        cx = x0 + i * (bw + gap) + bw / 2
        b.add({"type": "createFxRectLayer", "layerId": lid, "name": f"wave bar {i + 1}", "parentLayerId": grp,
               "activeRange": rng(f_in, f_out), "transform": xf((bw / 2, hmax / 2), (cx, y), (100, 6)),
               "rect": {"size": [bw, hmax], "fillColor": Q_COLOR, "roundness": bw / 2}})
        band = centre[i]
        keys = [(f, max(8.0, 100 * m[j][band]), "linear") for j, f in enumerate(frames)]
        b.keys(lid, "scaleY", keys, f_in)
        b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [1, 1, 1, 0.14], "offset": [0, 0],
                       "blurRadius": 18 * Q_K, "spreadRadius": 0, "blendMode": "normal"})
    return grp, width


if __name__ == "__main__":
    ps = phrases()
    print(len(ps), "phrases")
    for t0, t1, items in ps:
        line = sum(width(w) for w, _, _ in items) + GAP * (len(items) - 1)
        print(f"{t0:6.2f} {' '.join(('*' if a else '') + w for w, _, a in items):32s} {line:5.0f}"
              + ("  SHRINK" if line > MAX_W else ""))
