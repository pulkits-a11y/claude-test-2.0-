#!/usr/bin/env python3
"""Builds assets/fonts from open fonts: python3 -I scripts/fonts.py <unpacked @fontsource packages dir>"""
import glob, os, shutil, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/fonts")
P = sys.argv[1]
LATIN = list(range(0x20, 0x7F)) + [0xA0, 0xA9, 0xB7, 0x2013, 0x2014, 0x2018, 0x2019, 0x201C, 0x201D, 0x2022, 0x2026, 0x2713]


def out(font, name):
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = ["kern", "liga", "mark", "ccmp"]
    s = subset.Subsetter(o); s.populate(unicodes=LATIN); s.subset(font)
    font.flavor = "woff2"; font.save(os.path.join(OUT, name + ".woff2"))


I = "/usr/share/fonts/opentype/inter/InterDisplay-"
for w in ("Regular", "Medium", "SemiBold", "Bold"):
    out(TTFont(I + w + ".otf"), "InterDisplay-" + w)
fr = glob.glob(P + "/fontsource-variable-fraunces*/package/files/fraunces-latin-full-normal.woff2")[0]
for w, n, o in ((250, "Thin", 92), (430, "Text", 144)):
    f = TTFont(fr); f.flavor = None
    out(instancer.instantiateVariableFont(f, {"wght": w, "opsz": o, "SOFT": 0, "WONK": 0}), "Fraunces-" + n)
L = "/usr/share/fonts/truetype/liberation/Liberation"
for n in ("Sans-Regular", "Sans-BoldItalic", "Serif-Regular", "Serif-Bold", "Serif-Italic", "Serif-BoldItalic"):
    out(TTFont(L + n + ".ttf"), "Liberation" + n)
for g, n in (("space-mono", "space-mono-latin-400-normal"), ("courier-prime", "courier-prime-latin-400-normal")):
    shutil.copy(glob.glob(f"{P}/fontsource-{g}*/package/files/{n}.woff2")[0], os.path.join(OUT, n.split("-latin")[0] + ".woff2"))
shutil.copy(os.path.join(OUT, "../../../palmer-anduril/assets/fonts/InstrumentSerif-Italic.woff2"), OUT)
print(sorted(os.listdir(OUT)))
