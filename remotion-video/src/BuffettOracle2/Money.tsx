import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { C_START, D_START, frameOf, seq } from "./timing";
import { GlyphSet } from "./Type";

// C (165-194) and D (195-255): the reel's "now worth / 75 billion dollars" run (its 951-1008), shot for shot.
// C: one shot of a crowd seen from high up (the reel's office atrium full of people), the line already on it at the cut.
// D: the cash under a constant "$150 billion": teal stacks of notes with the longer holds first (3-6 frames), then the
// notes' portraits three frames each in an aged sepia; an inverted frame where the stacks turn into portraits and on
// the last cut. The stills drift in a little so nothing freezes; everything else is moving footage.
// The whole-frame inverts and the fine vertical scratches, grain and vignette over everything (the type too) are the
// render's post pass (scripts/oracle2/render_oracle2.py).

type Bill = "bill10" | "bill50" | "bill100" | "bill1";
// the graded scans (scripts/oracle2/prep_money.py): size and the portrait's middle, as fractions of the image
const BILL: Record<Bill, { w: number; h: number; fx: number; fy: number }> = {
  bill10: { w: 2400, h: 1018, fx: 0.4, fy: 0.47 },
  bill50: { w: 2298, h: 986, fx: 0.41, fy: 0.45 },
  bill100: { w: 2400, h: 1010, fx: 0.37, fy: 0.45 },
  bill1: { w: 2432, h: 1038, fx: 0.5, fy: 0.55 },
};

type Shot = {
  from: number;
  to: number;
  clip?: { name: string; n: number; start?: number; pos?: string };
  bill?: Bill;
  size?: number; // a clip's zoom, or a note's height in frame heights
  at?: [number, number]; // where a note's portrait sits on the screen (fractions)
  focus?: [number, number]; // the point of the note held there, if not its portrait
  drift?: number; // zoom added per frame
  rot?: number; // degrees
};

const SHOTS: Shot[] = [
  // the stacks (the reel's 967-987)
  { from: 195, to: 200, clip: { name: "d_sea", n: 8 }, size: 1.03, drift: 0.004 },
  { from: 201, to: 203, clip: { name: "d_bands", n: 5 }, size: 1.04, drift: 0.004 },
  { from: 204, to: 209, clip: { name: "d_pile", n: 14 }, size: 1.0, drift: 0.003 },
  { from: 210, to: 215, clip: { name: "d_pile", n: 14, start: 6, pos: "62% 40%" }, size: 1.32, drift: 0.003 },
  { from: 216, to: 221, clip: { name: "d_spread", n: 8 }, size: 1.04, drift: 0.004 },
  // the turn to the portraits (the reel's 988-989, both inverted): the spread at an angle, then a note
  { from: 222, to: 222, clip: { name: "d_spread", n: 8, start: 7 }, size: 1.5, rot: -13 },
  { from: 223, to: 223, bill: "bill50", size: 1.1, at: [0.52, 0.5] },
  // the portraits, three frames each (the reel's 990-1007)
  { from: 224, to: 226, bill: "bill10", size: 1.25, drift: 0.008 },
  { from: 227, to: 229, bill: "bill50", size: 1.25, drift: 0.008 },
  { from: 230, to: 232, clip: { name: "d_franklin", n: 6 }, size: 1.02, drift: 0.004 },
  { from: 233, to: 235, bill: "bill1", size: 1.25, drift: 0.008 },
  { from: 236, to: 238, bill: "bill100", size: 1.25, drift: 0.008 },
  { from: 239, to: 241, clip: { name: "d_macro", n: 7 }, size: 1.02, drift: 0.004 },
  { from: 242, to: 244, clip: { name: "d_old1", n: 5 }, size: 1.02, drift: 0.004 },
  { from: 245, to: 247, clip: { name: "d_battered", n: 6 }, size: 1.02, drift: 0.004 },
  { from: 248, to: 250, bill: "bill100", size: 1.8, focus: [0.355, 0.42], drift: 0.008 },
  // the last cut (inverted on its first frame, like the reel's 1008)
  { from: 251, to: 255, clip: { name: "d_pile", n: 14, start: 9, pos: "40% 55%" }, size: 1.18, drift: 0.005 },
];

const ShotView: React.FC<{ s: Shot; t: number }> = ({ s, t }) => {
  const dt = t - s.from;
  const z = (s.size ?? 1) * (1 + (s.drift ?? 0) * dt);
  if (s.bill) {
    const b = BILL[s.bill];
    const [fx, fy] = s.focus ?? [b.fx, b.fy];
    const [ax, ay] = s.at ?? [0.46, 0.5];
    const h = 1080 * z;
    const w = (h * b.w) / b.h;
    return (
      <Img
        src={staticFile(`buffett_oracle2/money/${s.bill}.jpg`)}
        style={{ position: "absolute", left: ax * 1920 - fx * w, top: ay * 1080 - fy * h, width: w, height: h, maxWidth: "none" }}
      />
    );
  }
  const c = s.clip!;
  return (
    <AbsoluteFill style={{ transform: `rotate(${s.rot ?? 0}deg) scale(${z})`, transformOrigin: c.pos ?? "50% 50%" }}>
      <Img
        src={staticFile(seq(c.name, (c.start ?? 0) + dt, c.n))}
        style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: c.pos ?? "50% 50%" }}
      />
    </AbsoluteFill>
  );
};

// C: the crowd, "a man worth around"
export const Arena: React.FC<{ t: number }> = ({ t }) => {
  const dt = t - C_START;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${1.0 + 0.001 * dt})` }}>
        <Img src={staticFile(seq("c_crowd", dt, 32))} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 50%" }} />
      </AbsoluteFill>
      <GlyphSet set="worth" x={960} y={597} alpha={() => 1} />
    </AbsoluteFill>
  );
};

// D: the cash, "$150 billion"
export const Cash: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  const s = SHOTS.find((x) => f >= x.from && f <= x.to) ?? SHOTS[SHOTS.length - 1];
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <ShotView key={s.from} s={s} t={t} />
      <GlyphSet set="billion" x={960} y={597} alpha={() => 1} />
    </AbsoluteFill>
  );
};

export const CASH_START = D_START;
