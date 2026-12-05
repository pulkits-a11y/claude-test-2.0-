import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { B_DARK, B_START, VO, clamp01, frameOf, hash, seq } from "./timing";
import { GlyphSet, flicker } from "./Type";

// B (frames 111-164): the reel's tile collage (its 198-244), one to one until the hold, measured frame by frame.
// The screen never moves: one light cell on black, a T, a 3x2 block plus one, a dark-glass frame, then the cells open
// outward over a moving close-up while video tiles land one at a time at fixed places, each a white card for a frame
// or two before its footage; whole-frame inverts at 120 and 126, inverted cards at 133 and 140, an inverted strip at
// 129. Then it holds inside a TV bezel and curves away, and two dark frames follow. This draws the board flat; the
// render's post pass (scripts/buffett/post_collage.py, the same screen as BuffettOracle's) bends it into the curved
// screen with RGB fringes, aperture-grille stripes, the inverts, the bezel and the curve-away.
// Every picture is moving video from the Drive clips; "The Oracle / of Omaha" flickers on over it with the voice.
const C0 = B_START;

// the cell grid in screen px: the reel's cells are ~9.7% x 14% of the frame, the first one just above the middle
const UX = 186, UY = 151, CX = 960, CY = 513;
const I = 6, J = 4;
const FW = 1920, FH = 1080;

type Clip = { seq: string; n: number; pos?: string; zoom?: number };
type Tile = { id: string; m: Clip; x0: number; y0: number; x1: number; y1: number; white: number; on: number; inv?: number };

// the reel's tiles at its measured places (fractions of the frame), in landing order
const TILES: Tile[] = [
  { id: "fans", m: { seq: "t_fans", n: 66, pos: "42% 50%" }, x0: 0.035, y0: 0.1, x1: 0.4, y1: 0.6, white: C0 + 4, on: C0 + 5 },
  { id: "summit", m: { seq: "t_summit", n: 66, pos: "50% 30%", zoom: 1.12 }, x0: 0.715, y0: 0.135, x1: 0.935, y1: 0.43, white: C0 + 9, on: C0 + 10 },
  // the middle one sits under "of Omaha": the city itself
  { id: "omaha", m: { seq: "t_omaha", n: 66, pos: "40% 50%" }, x0: 0.47, y0: 0.36, x1: 0.765, y1: 0.65, white: C0 + 14, on: C0 + 16 },
  { id: "drive", m: { seq: "t_drive", n: 66, pos: "62% 50%" }, x0: 0.375, y0: 0.7, x1: 0.6, y1: 1.0, white: C0 + 19, on: C0 + 20 },
  { id: "office", m: { seq: "t_office", n: 66, pos: "50% 40%" }, x0: 0.075, y0: 0.63, x1: 0.37, y1: 0.93, white: C0 + 24, on: C0 + 27, inv: C0 + 26 },
  { id: "lobby", m: { seq: "t_lobby", n: 66, pos: "55% 35%" }, x0: 0.42, y0: 0.04, x1: 0.65, y1: 0.33, white: C0 + 28, on: C0 + 29 },
  { id: "gates", m: { seq: "t_gates", n: 66, pos: "50% 35%" }, x0: 0.695, y0: 0.6, x1: 0.915, y1: 0.89, white: C0 + 33, on: C0 + 34 },
  { id: "dq", m: { seq: "t_dq", n: 66, pos: "50% 45%" }, x0: 0.02, y0: 0.66, x1: 0.2, y1: 0.98, white: C0 + 38, on: C0 + 39 },
];

// one-frame inverted cards over the board (the reel's 220 and 227)
const POPS: { at: number; m: Clip; x0: number; y0: number; x1: number; y1: number }[] = [
  { at: C0 + 22, m: { seq: "p_bull", n: 40, pos: "55% 50%" }, x0: 0.61, y0: 0.33, x1: 0.75, y1: 0.83 },
  { at: C0 + 29, m: { seq: "p_fortune", n: 40, pos: "45% 40%" }, x0: 0.58, y0: 0.3, x1: 0.78, y1: 0.65 },
  { at: C0 + 41, m: { seq: "t_arch", n: 66, pos: "50% 40%" }, x0: 0.2, y0: 0.12, x1: 0.44, y1: 0.42 },
];

// the first cells, exactly the reel's shapes: one cell, a T, a 3x2 block with one below, then a ring
const EARLY: Record<string, number> = {
  "0,0": C0,
  "0,-1": C0 + 1, "-1,0": C0 + 1, "1,0": C0 + 1,
  "-1,-1": C0 + 2, "1,-1": C0 + 2, "0,1": C0 + 2,
  "-2,0": C0 + 3, "2,0": C0 + 3, "0,-2": C0 + 3, "-1,1": C0 + 3, "1,1": C0 + 3,
};
const appearAt = (i: number, j: number) => {
  const e = EARLY[`${i},${j}`];
  if (e !== undefined) return e;
  const d = Math.abs(i) + 1.2 * Math.abs(j);
  if (d <= 2.4) return C0 + 4;
  return C0 + 4 + Math.floor((d - 2.4) * 1.6 + hash(i * 13.1 + j * 7.7) * 2);
};
// frames a cell stays a translucent white card before the picture shows (the reel keeps some outer ones longer)
const whiteFor = (i: number, j: number) =>
  1 + Math.floor(hash(i * 3.3 + j * 9.1 + 2) * 2.5) + (Math.abs(i) + Math.abs(j) >= 3 && hash(i * 5.7 - j * 2.9) > 0.55 ? 2 + Math.floor(hash(i + j * 11) * 5) : 0);

const CARD = "rgba(236,237,234,0.86)";
const TILE_CARD = "rgba(240,240,238,0.95)";

const ClipView: React.FC<{ m: Clip; idx: number; invert?: boolean }> = ({ m, idx, invert }) => (
  <Img
    src={staticFile(seq(m.seq, Math.min(m.n - 1, Math.max(0, idx)), m.n))}
    style={{
      width: "100%",
      height: "100%",
      objectFit: "cover",
      objectPosition: m.pos ?? "50% 50%",
      transform: m.zoom ? `scale(${m.zoom})` : undefined,
      transformOrigin: m.pos ?? "50% 50%",
      filter: invert ? "invert(1)" : undefined,
    }}
  />
);

const box = (x0: number, y0: number, x1: number, y1: number): React.CSSProperties => ({
  position: "absolute",
  left: Math.round(x0 * FW),
  top: Math.round(y0 * FH),
  width: Math.round((x1 - x0) * FW),
  height: Math.round((y1 - y0) * FH),
  overflow: "hidden",
});

// "The Oracle / of Omaha": each word flickers on with the voice, like the reel's glowing words
const ORACLE_AT = [C0 + 1, VO.oracle, VO.of2, VO.omaha];

// words: false leaves them out (BuffettOracle3 draws its own over the board, src/BuffettOracle3/Oracle.tsx)
export const Collage: React.FC<{ t: number; words?: boolean }> = ({ t, words = true }) => {
  const f = frameOf(t);
  if (f >= B_DARK) {
    // the reel's two dark-grey frames between the collage and the next shot
    return <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 45% at 50% 88%, #3a3a3a 0%, #232323 55%, #1b1b1b 100%)" }} />;
  }
  const glass = f === C0 + 3; // the reel's dark-glass frame
  const covers: React.ReactNode[] = [];
  for (let i = -I; i <= I; i++) {
    for (let j = -J; j <= J; j++) {
      const a = appearAt(i, j);
      const x = CX + i * UX - UX / 2, y = CY + j * UY - UY / 2;
      if (f < a) covers.push(<div key={`c${i},${j}`} style={{ position: "absolute", left: x - 1, top: y - 1, width: UX + 2, height: UY + 2, background: "#000" }} />);
      else if (f < a + whiteFor(i, j)) covers.push(<div key={`c${i},${j}`} style={{ position: "absolute", left: x, top: y, width: UX, height: UY, background: CARD }} />);
    }
  }
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: glass ? "brightness(0.38) contrast(1.5) saturate(0.6)" : undefined }}>
        {/* the backdrop: the HBO interview close-up, 1916x900 cropped above its caption, scaled to cover */}
        <Img src={staticFile(seq("b_hbo", f - C0, 58))} style={{ position: "absolute", left: -190, top: 0, width: 2300, height: 1080, maxWidth: "none" }} />
        {covers}
        {TILES.map((p) => {
          if (f < p.white) return null;
          const blank = f < p.on && f !== p.inv;
          return (
            <div key={p.id} style={{ ...box(p.x0, p.y0, p.x1, p.y1), background: TILE_CARD }}>
              {blank ? null : <ClipView m={p.m} idx={f - p.on + 2} invert={f === p.inv} />}
            </div>
          );
        })}
        {POPS.filter((p) => f === p.at).map((p) => (
          <div key={`pop${p.at}`} style={box(p.x0, p.y0, p.x1, p.y1)}>
            <ClipView m={p.m} idx={f - C0} invert />
          </div>
        ))}
      </AbsoluteFill>
      {/* a soft dark bed so the words read on the busy board */}
      <AbsoluteFill style={{ opacity: clamp01((t - (C0 + 1)) / 3), background: "radial-gradient(ellipse 32% 26% at 50% 50%, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0.36) 50%, rgba(0,0,0,0) 100%)" }} />
      {words ? <GlyphSet set="oracle" x={960} y={530} alpha={(i, w) => flicker(f, ORACLE_AT[w], ORACLE_AT[w] + 6, i, 11 + w)} /> : null}
    </AbsoluteFill>
  );
};
