import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { VO, clamp01, hash, pingPong, seqFrame } from "./timing";
import { GlowLines } from "./GlowText";

// The reference's tile build (its frames 198-244 -> ours 111-163, one to one until the hold), measured frame by frame.
// The screen itself never moves: one light cell on black, a T, a 3x2 block plus one, a dark-glass frame, then the cells
// open outward over a moving close-up while seven video tiles land one at a time at fixed places, each a white card for
// a frame or two before its footage; whole-frame inverts at 120 and 126, inverted cards at 133 and 140, an inverted
// strip at 129. Then it holds inside a TV bezel and curves away. This draws the board flat; scripts/buffett/
// post_collage.py adds the screen: the curve, RGB fringes, vertical RGB stripes, inverts, bezel and the curve-away.
export const C0 = VO.the2; // 111: hard cut on "The"
export const EXIT_DARK = 161.5; // two dark-grey frames before the next set looms up (the reference's 243-244)

// the cell grid in screen px: the reference's cells are ~9.7% x 14% of the frame, the first one just above centre
const UX = 186, UY = 151, CX = 960, CY = 513;
const I = 6, J = 4;
const FW = 1920, FH = 1080;

type Clip = { seq: string; n: number; pos?: string };
type Tile = { id: string; m: Clip; x0: number; y0: number; x1: number; y1: number; white: number; on: number; inv?: number };

// the reference's seven tiles at its measured places (fractions of the frame), in landing order
const TILES: Tile[] = [
  { id: "fans", m: { seq: "c_fans", n: 69, pos: "42% 45%" }, x0: 0.035, y0: 0.1, x1: 0.4, y1: 0.6, white: C0 + 4, on: C0 + 5 },
  { id: "lobby", m: { seq: "c_lobby", n: 68, pos: "64% 30%" }, x0: 0.715, y0: 0.135, x1: 0.935, y1: 0.43, white: C0 + 9, on: C0 + 10 },
  { id: "munger", m: { seq: "t_munger", n: 64 }, x0: 0.47, y0: 0.36, x1: 0.765, y1: 0.65, white: C0 + 14, on: C0 + 16 },
  { id: "mcd", m: { seq: "t_mcd", n: 60 }, x0: 0.375, y0: 0.7, x1: 0.6, y1: 1.0, white: C0 + 19, on: C0 + 20 },
  { id: "crowd", m: { seq: "t_crowd", n: 64 }, x0: 0.075, y0: 0.63, x1: 0.37, y1: 0.93, white: C0 + 24, on: C0 + 27, inv: C0 + 26 },
  { id: "stage", m: { seq: "c_stage", n: 66, pos: "76% 45%" }, x0: 0.42, y0: 0.04, x1: 0.65, y1: 0.33, white: C0 + 28, on: C0 + 29 },
  { id: "oracle", m: { seq: "t_oracle", n: 65 }, x0: 0.695, y0: 0.6, x1: 0.915, y1: 0.89, white: C0 + 33, on: C0 + 34 },
];

// one-frame inverted cards over the board (the reference's 220 and 227)
const POPS: { at: number; m: Clip; x0: number; y0: number; x1: number; y1: number }[] = [
  { at: C0 + 22, m: { seq: "t_coke", n: 65, pos: "60% 40%" }, x0: 0.61, y0: 0.33, x1: 0.75, y1: 0.83 },
  { at: C0 + 29, m: { seq: "t_ukulele", n: 65, pos: "55% 40%" }, x0: 0.58, y0: 0.3, x1: 0.78, y1: 0.65 },
];

// the first cells, exactly the reference's shapes: one cell, a T, a 3x2 block with one below, then a ring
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
// frames a cell stays a translucent white card before the picture shows (the reference keeps some outer ones longer)
const whiteFor = (i: number, j: number) =>
  1 + Math.floor(hash(i * 3.3 + j * 9.1 + 2) * 2.5) + (Math.abs(i) + Math.abs(j) >= 3 && hash(i * 5.7 - j * 2.9) > 0.55 ? 2 + Math.floor(hash(i + j * 11) * 5) : 0);

const CARD = "rgba(236,237,234,0.86)";
const TILE_CARD = "rgba(240,240,238,0.95)";

const ClipView: React.FC<{ m: Clip; local: number; invert?: boolean }> = ({ m, local, invert }) => (
  <Img
    src={staticFile(seqFrame(m.seq, pingPong(local + 2, m.n), m.n))}
    style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: m.pos ?? "50% 50%", filter: invert ? "invert(1)" : undefined }}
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

export const CollageBoard: React.FC<{ t: number }> = ({ t }) => {
  const f = Math.floor(t + 0.5);
  if (t >= EXIT_DARK) {
    // the reference's two dark-grey frames between the collage and the next set
    return <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 45% at 50% 88%, #3a3a3a 0%, #232323 55%, #1b1b1b 100%)" }} />;
  }
  const glass = f === C0 + 3; // the reference's dark-glass frame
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
        {/* the backdrop: CBS Sunday Morning close-up, his face a little above the middle like the reel's speech shot */}
        <Img src={staticFile(seqFrame("bg_cbs", Math.min(59, Math.max(0, t - C0 + 1)), 60))} style={{ position: "absolute", left: -192, top: -54, width: 2112, height: 1188, maxWidth: "none" }} />
        {covers}
        {TILES.map((p) => {
          if (f < p.white) return null;
          const blank = f < p.on && f !== p.inv;
          return (
            <div key={p.id} style={{ ...box(p.x0, p.y0, p.x1, p.y1), background: TILE_CARD }}>
              {blank ? null : <ClipView m={p.m} local={t - p.on} invert={f === p.inv} />}
            </div>
          );
        })}
        {POPS.filter((p) => f === p.at).map((p) => (
          <div key={`pop${p.at}`} style={box(p.x0, p.y0, p.x1, p.y1)}>
            <ClipView m={p.m} local={t - C0} invert />
          </div>
        ))}
      </AbsoluteFill>
      {/* "The Oracle / of Omaha" over the board, on a soft dark bed so it reads on the busy tiles */}
      <AbsoluteFill style={{ opacity: clamp01((t - (C0 + 2)) / 4), background: "radial-gradient(ellipse 34% 26% at 50% 66%, rgba(0,0,0,0.66) 0%, rgba(0,0,0,0.4) 45%, rgba(0,0,0,0) 100%)" }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 552, display: "flex", justifyContent: "center" }}>
        <GlowLines
          t={t}
          size={128}
          align="center"
          lines={[
            [{ text: "The", at: C0 + 2 }, { text: "Oracle", at: VO.oracle }],
            [{ text: "of", at: VO.of2 }, { text: "Omaha", at: VO.omaha }],
          ]}
        />
      </div>
    </AbsoluteFill>
  );
};
