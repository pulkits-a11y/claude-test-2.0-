"""v5 captions, restyled in v7 (16 Dec) to the user's caption spec (first used on the v6 radio quote).

v7: every caption now uses the spec, at the size and position the v6 captions had (100 px, one line,
centred on x 540, x-height band on y 960):
  TeX Gyre Heros Bold (Helvetica Bold's metric clone, GUST licence), letter-spacing -0.07 em, the line
  scaled 1.067 wide about its centre; colour from the footage under it: #E6E3E5 with a white 0.14 glow on
  dark footage, #262123 with a black 0.10 glow on light footage (every caption band in this edit measured
  dark, see caption_color); no accent colour. Each word enters on its own voice onset from
  {opacity 0, y +0.272 em, blur 0.112 em} over 0.75 s on the PAL ease; the phrase fades out over 0.18 s
  (sine.inOut) ending on the next phrase's first word, or dims to 0.3 over 0.15 s when a pause follows.
Words appear one by one, at most 3 to a phrase, numerals for numbers.

v8: the entrance runs 0.55 s (same PAL curve, faster); every word has a stronger white shadow (0.32) and a
native glow; no punctuation on screen (commas, full stops, ellipses, the radio line's quote marks); the
radio quote is left-aligned inside the block the centred lines made, and its waveform spans that block.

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
FONT_FILE = os.path.join(ROOT, "fonts", "TeXGyreHeros-Bold.otf")
FAMILY, STYLE = "TeX Gyre Heros", "Bold"
TRACKING = -70          # 1/1000 em: letter-spacing -0.07 em
SIZE = 100              # v6 size, kept in v7
SX = 1.067              # the spec's scaleX on the whole line, about its centre
CENTRE_Y = 962          # x-height band centred on y 960 (v6 calibration, verticalAlign centre)
RISE, BLUR, GLOW = 0.272 * SIZE, 0.112 * SIZE, 0.144 * SIZE   # the spec's 34 / 14 / 18 px at 125 px
MAX_W = 936             # x 72-1008, inside the vertical safe zone
LIGHT_TEXT = [0xE6 / 255, 0xE3 / 255, 0xE5 / 255, 1]          # on dark footage
DARK_TEXT = [0x26 / 255, 0x21 / 255, 0x23 / 255, 1]           # on light footage
# Over the white silhouette strobes (Hamilton at 0:03, the cars at 0:32) the words keep a dense dark halo
# so they still read on white.
HALO_WORDS = {"Lewis", "Hamilton", "Oscar", "Piastri"}
HALO_PHRASES = {"nobody had won"}       # v8: over the HamCut white flash at 0:01
PAUSE = 0.5             # s of silence after a phrase that counts as a pause (dim to 0.3 instead of a fade)
ENTER = 0.55            # v8: s of the per-word entrance (was the spec's 0.75 s; the user found it slow)
# v8 glow: the spec's 0.14 white text-shadow read as plain; each word now carries a stronger white shadow
# and a native glow over it.
GLOW_ALPHA = 0.32
GLOW_FX = {"type": "glow", "glowThreshold": 30, "glowRadius": 22, "glowIntensity": 0.7}
# v8: no punctuation in the captions (in-word apostrophes and hyphens stay: There's, all-time)
PUNCT = ",.…‘’\"“”?!:;"


def clean(tok):
    return tok.replace("*", "").strip(PUNCT)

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
    """Unscaled ink advance of a word: kerned advances plus letter-spacing between its letters."""
    f = font() if size == SIZE else ImageFont.truetype(FONT_FILE, size)
    return f.getlength(word) + TRACKING / 1000 * size * (len(word) - 1)


def space(size=SIZE):
    """Ink gap between two words: the word's trailing letter-spacing, a space, and the space's own."""
    f = font() if size == SIZE else ImageFont.truetype(FONT_FILE, size)
    return f.getlength(" ") + 2 * TRACKING / 1000 * size


def caption_color(t0, t1):
    """(fill, glow colour) for a phrase. The spec switches to dark text on light footage; measured on the
    v6 render (median luma of the band above and below the caption, 5 samples per phrase, flashes aside),
    no caption band in this edit is light (the brightest hold around 0.55 under their dims), so every
    phrase takes the dark-footage colours."""
    return LIGHT_TEXT, [1, 1, 1, GLOW_ALPHA]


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
            if tok.startswith("‘") and not items:
                _QUOTE.add(vo["start"])         # the radio quote, kept by its onset now its marks are gone
            items.append((clean(tok), vo["start"], accent))
            i += 1
        out.append(items)
    res = []
    for k, items in enumerate(out):
        t1 = out[k + 1][0][1] if k + 1 < len(out) else None
        res.append((items[0][1], t1, items))
    return res


_QUOTE = set()


def is_quote(items):
    if not _QUOTE:
        phrases()
    return items[0][1] in _QUOTE


def build(b: Batch, parent, total):
    q_in, q_end = quote_span()
    words = json.load(open(os.path.join(ROOT, "timings_v5.json")))["words"]
    ends = {w["start"]: w["end"] for w in words}
    fade, n = round(0.18 * 30), round(ENTER * 30)
    for t0, t1, items in phrases():
        if is_quote(items):
            build_quote(b, parent, items)
            continue
        f_end = F(t1) if t1 is not None else total
        widths = [width(w) for w, _, _ in items]
        gap = space()
        line = sum(widths) + gap * (len(items) - 1)
        k = min(1.0, MAX_W / (line * SX))   # shrink a phrase that would not fit
        size = SIZE * k
        fill, glow = caption_color(t0, t1)
        # one group per phrase carries its exit (a fade into the next phrase, or a dim on a pause); groups
        # run their children on the group's clock, so it spans the film like the TEXT group
        grp = b.group(f"caption '{' '.join(w for w, _, _ in items)}'", 0, TOTAL_F(), parent=parent)
        f_first = max(q_end, F(items[0][1])) if q_in <= F(items[0][1]) < q_end else F(items[0][1])
        last_end = ends[items[-1][1]]
        if t1 is not None and t1 - last_end > PAUSE:
            f_dim = F(last_end)
            keys = [(f_first, 100, "linear"), (f_dim, 100, "linear"), (f_dim + round(0.15 * 30), 30, "linear"),
                    (f_end - fade, 30, "linear"), (f_end, 0, "easeInOutSine")]
        elif t1 is not None:
            keys = [(f_first, 100, "linear"), (f_end - fade, 100, "linear"), (f_end, 0, "easeInOutSine")]
        else:
            keys = [(f_first, 100, "linear")]
        clean = []
        for kf in keys:                         # a phrase pushed late by the quote can be shorter than its fade
            if not clean or kf[0] > clean[-1][0]:
                clean.append(kf)
        b.keys(grp, "opacity", clean, 0)
        x = 540 - line * k / 2                  # unscaled left edge; the 1.067 scale is about x 540
        for (word, onset, _), w in zip(items, widths):
            f0 = F(onset)
            if q_in <= f0 < q_end:              # spoken while the quote block still holds: appears as it clears
                f0 = q_end
            lid = b.nid()
            box_w = w * k + 200
            b.add({"type": "createFxTextLayer", "layerId": lid, "name": f"cap {word}", "parentLayerId": grp,
                   "activeRange": rng(f0, f_end),
                   "transform": xf((540, CENTRE_Y), (540, CENTRE_Y), (SX * 100, 100), opacity=0),
                   "sourceText": {"text": word, "fontFamily": FAMILY, "fontStyle": STYLE, "fontSize": size,
                                  "tracking": TRACKING, "leading": size, "fillColor": fill, "strokeWidth": 0,
                                  "justification": "left", "boxText": True, "verticalAlign": "center",
                                  "boxPosition": [x, CENTRE_Y - 150], "boxSize": [box_w, 300]}})
            if word in HALO_WORDS or " ".join(w for w, _, _ in items) in HALO_PHRASES:
                b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [0, 0, 0, 0.9], "offset": [0, 4],
                               "blurRadius": 26, "spreadRadius": 10, "blendMode": "normal"})
            # text-shadow 0 0 0.144em, then the entrance blur over text + shadow (CSS filter order)
            b.effect(lid, {"type": "dropShadow", "enabled": True, "color": glow, "offset": [0, 0],
                           "blurRadius": GLOW * k * 1.6, "spreadRadius": 0, "blendMode": "normal"})
            b.effect(lid, dict(GLOW_FX))
            blur = b.effect(lid, {"type": "gaussianBlur", "blurriness": BLUR * k * BLUR_PER_SIGMA})
            op, py, bl = [], [], []
            for j in range(n + 1):
                e = PAL(min(1.0, j / (ENTER * 30)))
                op.append((f0 + j, 100 * e, "linear"))
                py.append((f0 + j, CENTRE_Y + RISE * k * (1 - e), "linear"))
                bl.append((f0 + j, BLUR * k * BLUR_PER_SIGMA * (1 - e), "linear"))
            b.keys(lid, "opacity", op, f0)
            b.keys(lid, "positionY", py, f0)
            b.effect_keys(lid, blur, "blurriness", bl, f0)
            x += (w + gap) * k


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
# v7: the block is centred (each line on x 540, scaled about it) and, with the waveform under it, centred
# on the frame's middle: the user found the left-aligned block and its waveform off centre.
Q_CY, Q_SX = 880, 1.067
Q_RISE, Q_BLUR = 34 * Q_K, 14 * Q_K
Q_COLOR = [0xE6 / 255, 0xE3 / 255, 0xE5 / 255, 1]
Q_LINES = [["My", "car"], ["is"], ["falling"], ["apart"]]   # v8: no quote marks or full stop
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
    """[(word, x_left, line_top)] in canvas px before the 1.067 scale about x 540. v8: every line starts on
    the left edge the v7 centred block had (its widest line's), so the block keeps its place and bounds."""
    f = ImageFont.truetype(Q_FONT, round(Q_SIZE))
    k = Q_SIZE / round(Q_SIZE)
    ls = Q_LS * Q_SIZE
    space = f.getlength(" ") * k + ls
    top = Q_CY - Q_LEAD * len(Q_LINES) / 2
    out = []
    left = 540 - quote_ink() / 2
    for i, line in enumerate(Q_LINES):
        adv = [f.getlength(w) * k + ls * len(w) for w in line]     # inline-block: letter-spacing after every glyph
        x = left
        for w, a in zip(line, adv):
            out.append((w, x, top + i * Q_LEAD))
            x += a + space
    return out


def quote_ink():
    """Ink width of the quote's widest line, before the 1.067 scale."""
    f = ImageFont.truetype(Q_FONT, round(Q_SIZE))
    k = Q_SIZE / round(Q_SIZE)
    ls = Q_LS * Q_SIZE
    space = f.getlength(" ") * k + ls
    return max(sum(f.getlength(w) * k + ls * len(w) for w in line) + space * (len(line) - 1) - ls
               for line in Q_LINES)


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
               "activeRange": rng(f0, f_out), "transform": xf((540, cy), (540, cy), (Q_SX * 100, 100), opacity=0),
               "sourceText": {"text": word, "fontFamily": Q_FAMILY, "fontStyle": Q_STYLE, "fontSize": Q_SIZE,
                              "tracking": round(Q_LS * 1000), "leading": Q_LEAD, "fillColor": Q_COLOR,
                              "strokeWidth": 0, "justification": "left", "boxText": True, "verticalAlign": "center",
                              "boxPosition": [x, top], "boxSize": [box_w, Q_LEAD]}})
        # text-shadow 0 0 18px rgba(255,255,255,.14), then the entrance blur over text + shadow (CSS filter order)
        b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [1, 1, 1, GLOW_ALPHA], "offset": [0, 0],
                       "blurRadius": 18 * Q_K * 1.6, "spreadRadius": 0, "blendMode": "normal"})
        b.effect(lid, dict(GLOW_FX))
        blur = b.effect(lid, {"type": "gaussianBlur", "blurriness": Q_BLUR * BLUR_PER_SIGMA})
        n = round(ENTER * 30)
        op, py, bl = [], [], []
        for j in range(n + 1):
            e = PAL(min(1.0, j / (ENTER * 30)))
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
    nb, bw, hmax = 24, 12, 130
    width = Q_SX * quote_ink()                              # v8: spans the left-aligned block, edge to edge
    gap = (width - nb * bw) / (nb - 1)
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
    x0 = 540 - width / 2                                    # the block's left edge on screen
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
        b.effect(lid, {"type": "dropShadow", "enabled": True, "color": [1, 1, 1, GLOW_ALPHA], "offset": [0, 0],
                       "blurRadius": 18 * Q_K * 1.6, "spreadRadius": 0, "blendMode": "normal"})
        b.effect(lid, dict(GLOW_FX))
    return grp, width


if __name__ == "__main__":
    ps = phrases()
    print(len(ps), "phrases")
    for t0, t1, items in ps:
        line = (sum(width(w) for w, _, _ in items) + space() * (len(items) - 1)) * SX
        print(f"{t0:6.2f} {' '.join(('*' if a else '') + w for w, _, a in items):32s} {line:5.0f}"
              + ("  SHRINK" if line > MAX_W else ""))
