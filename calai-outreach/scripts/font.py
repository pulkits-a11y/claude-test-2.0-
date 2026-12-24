#!/usr/bin/env python3
"""The two faces of the piece, from TeX Gyre Heros Bold (GUST Font License, a free Helvetica), made as for kanye-yeezy, with figures and signs added:
  assets/fonts/HerosBold.woff2   the face as it is, latin subset: the big words and numbers ("25 assistants", "220,000", "1%")
  assets/fonts/CalCurl.woff2     the caption face: the same letters set almost touching, with a t whose foot curls up under its bar and a
                                 u-shaped y. Both were drawn for this piece after the look of the reel's captions; under the licence a
                                 changed font carries another name, so it is called Cal Curl.
usage: python3 -I scripts/font.py <folder with texgyreheros-bold.otf>      (qhv2.004otf.zip from gust.org.pl)"""
import os, sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.transformPen import TransformPen

SRC = os.path.join(sys.argv[1], "texgyreheros-bold.otf")
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets/fonts")


def save(f, name, text):
    o = subset.Options(); o.flavor = "woff2"; o.layout_features = []; o.name_IDs = ["*"]; o.notdef_outline = True
    s = subset.Subsetter(o); s.populate(text=text); s.subset(f); f.flavor = "woff2"; f.save(os.path.join(OUT, name + ".woff2")); print(name, os.path.getsize(os.path.join(OUT, name + ".woff2")))


def t_curl(p):
    """stem to 670, bar at the x-height running right, foot curling up to 347 under the bar's end"""
    p.moveTo((60, 670)); p.lineTo((60, 190)); p.curveTo((60, 64), (148, -9), (284, -9)); p.curveTo((420, -9), (508, 64), (508, 190))
    p.lineTo((508, 347)); p.lineTo((370, 347)); p.lineTo((370, 207)); p.curveTo((370, 142), (338, 108), (285, 108)); p.curveTo((232, 108), (200, 142), (200, 207))
    p.lineTo((200, 424)); p.lineTo((508, 424)); p.lineTo((508, 540)); p.lineTo((200, 540)); p.lineTo((200, 670)); p.closePath()


def y_curl(p):
    """a u whose right stem runs on below the line into a g's hook"""
    p.moveTo((541, -18)); p.lineTo((541, 540)); p.lineTo((401, 540)); p.lineTo((401, 216)); p.curveTo((401, 152), (356, 110), (288, 110)); p.curveTo((228, 110), (198, 142), (198, 207))
    p.lineTo((198, 540)); p.lineTo((58, 540)); p.lineTo((58, 178)); p.curveTo((58, 59), (124, -9), (239, -9)); p.curveTo((305, -9), (352, 12), (401, 58))
    p.lineTo((401, -18)); p.curveTo((401, -83), (354, -124), (287, -124)); p.curveTo((232, -124), (203, -104), (198, -56)); p.lineTo((58, -56))
    p.curveTo((60, -153), (140, -218), (284, -218)); p.curveTo((447, -218), (541, -145), (541, -18)); p.closePath()


# side bearings, in units: straight sides nearly touch, round ones do
SB = dict(a=(-2, 4), b=(10, -4), c=(-4, -6), d=(-4, 10), e=(-4, -4), f=(2, -34), g=(-4, 10), h=(10, 10), i=(10, 10), k=(10, -10), l=(10, 10), m=(10, 10), n=(10, 10), o=(-4, -4),
          p=(10, -4), q=(-4, 10), r=(10, -22), s=(0, 0), t=(6, 4), u=(10, 10), v=(-12, -12), w=(-12, -12), x=(-6, -6), y=(10, 10), z=(4, 4), j=(-20, 10), **{c: (6, 6) for c in '0123456789'}, **{',': (10, 8), '.': (12, 10), "'": (6, 2), '%': (4, 4), '?': (4, 4), '!': (14, 14)})
SPACE = 148

f = TTFont(SRC); save(f, "HerosBold", "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 $.,-%'")
f = TTFont(SRC); cm = f.getBestCmap(); gs = f.getGlyphSet(); cff = f["CFF "].cff; top = cff.topDictIndex[0]; cs = top.CharStrings
for ch, (l, r) in SB.items():
    g = cm[ord(ch)]; draw = {"t": t_curl, "y": y_curl}.get(ch, gs[g].draw); b = BoundsPen(gs); draw(b); x0, _, x1, _ = b.bounds
    adv = round(l + x1 - x0 + r); pen = T2CharStringPen(adv, gs); draw(TransformPen(pen, (1, 0, 0, 1, l - x0, 0)))
    cs[g] = pen.getCharString(private=top.Private, globalSubrs=cff.GlobalSubrs); f["hmtx"][g] = (adv, round(l))
sp = cm[32]; pen = T2CharStringPen(SPACE, gs); cs[sp] = pen.getCharString(private=top.Private, globalSubrs=cff.GlobalSubrs); f["hmtx"][sp] = (SPACE, 0)
for n in f["name"].names:
    if n.nameID in (1, 3, 4, 6, 16): n.string = {6: "CalCurl-Bold"}.get(n.nameID, "Cal Curl Bold" if n.nameID != 1 else "Cal Curl")
cff.fontNames[0] = "CalCurl-Bold"; top.FullName = "Cal Curl Bold"; top.FamilyName = "Cal Curl"
for t in ("GPOS", "GSUB", "kern"):
    if t in f: del f[t]
save(f, "CalCurl", "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 ,.'%?!-")
