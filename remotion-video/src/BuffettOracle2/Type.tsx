import React from "react";
import { Img, staticFile } from "remotion";
import { TYPE } from "./typeLayout";
import { clamp01, hash } from "./timing";

// One set of the reel's display type (scripts/oracle2/make_type.py), glyph by glyph: `alpha` gives each glyph's
// opacity from its index, its word and its line. (x, y) is the set's anchor: a line's middle or right end, on the
// first line's baseline.
export const GlyphSet: React.FC<{
  set: string;
  x: number;
  y: number;
  alpha: (glyph: number, word: number, line: number) => number;
  style?: React.CSSProperties;
}> = ({ set, x, y, alpha, style }) => {
  const s = TYPE[set];
  const white = s.look === "white";
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        width: 0,
        height: 0,
        // the reel's white words: a tight bright halo, a wide soft one and a dark soft shadow under the letters
        // (it is what shows through their speckles)
        filter: white ? "drop-shadow(0 0 2px rgba(255,255,255,0.5)) drop-shadow(0 0 16px rgba(255,255,255,0.3)) drop-shadow(0 3px 9px rgba(0,0,0,0.42))" : undefined,
        ...style,
      }}
    >
      {s.glyphs.map((g, i) => {
        const a = clamp01(alpha(i, g.w, g.l));
        if (a <= 0.003) return null;
        return (
          <Img
            key={i}
            src={staticFile(g.s)}
            style={{ position: "absolute", left: g.x, top: g.y, width: g.iw, height: g.ih, opacity: a, maxWidth: "none" }}
          />
        );
      })}
    </div>
  );
};

// The reel's letter flicker (its PARTICIPATE at 8-30 and "Participate" at 141-156): each letter blinks between off, dim
// and on, more often on as it goes, and stays on from its own settle frame; the last ones settle by `end`.
export const flicker = (f: number, start: number, end: number, i: number, seed: number) => {
  if (f < start) return 0;
  const settle = start + 2 + Math.floor(hash(seed * 7.13 + i * 3.71) * (end - start - 1));
  if (f >= settle) return 1;
  const p = (f - start) / Math.max(1, settle - start);
  const h = hash(seed * 1.37 + i * 9.11 + f * 0.731);
  if (h < 0.6 - 0.3 * p) return 0;
  if (h < 0.78 - 0.18 * p) return 0.42;
  return 1;
};

// a word coming up from grey over a few frames (the reel's captions and right-aligned lines)
export const fadeUp = (t: number, at: number, frames = 3) => clamp01((t - at + 1) / frames);

// number of glyphs in a set
export const glyphCount = (set: string) => TYPE[set].glyphs.length;
