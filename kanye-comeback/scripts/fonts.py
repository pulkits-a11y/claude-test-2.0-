#!/usr/bin/env python3
"""The type (assets/fonts), subset to plain Latin: TeX Gyre Heros (a free Helvetica, GUST Font License) and Wittgenstein (SIL OFL 1.1),
the faces of the edit's opening. usage: python3 scripts/fonts.py <folder with texgyreheros-*.otf and wittgenstein-latin-*.woff2>
Heros: gust.org.pl/projects/e-foundry/tex-gyre/heros. Wittgenstein: cdn.jsdelivr.net/fontsource/fonts/wittgenstein@latest/latin-400-normal.woff2 (400 italic, 900 normal)"""
import os, sys
from fontTools import subset
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/")
for src, out in (("texgyreheros-regular.otf", "HerosRegular"), ("texgyreheros-bold.otf", "HerosBold"), ("texgyreheros-bolditalic.otf", "HerosBoldItalic"),
                 ("wittgenstein-latin-400-normal.woff2", "Wittgenstein-Regular"), ("wittgenstein-latin-900-normal.woff2", "Wittgenstein-Black"), ("wittgenstein-latin-400-italic.woff2", "Wittgenstein-Italic")):
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "mark", "mkmk"]; o.name_IDs = ["*"]; o.notdef_outline = True
    f = subset.load_font(os.path.join(sys.argv[1], src), o); s = subset.Subsetter(o); s.populate(unicodes=list(range(32, 127)) + [0xe9, 0x2019, 0x2014]); s.subset(f); subset.save_font(f, P + out + ".woff2", o)
