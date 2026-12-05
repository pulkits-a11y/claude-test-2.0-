import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { C, V2_FRAMES, W, clamp01, hash, lerp, seq2 } from "./timing";
import { CREAM, HugeLine, Line, TypeOn, W2 } from "./Type";
import { SATOSHI } from "./fonts";

// BuffettV2 - the Buffett piece cut on the reference reel's opening (a WIIVE ad): warm cream-on-black duotone
// footage, giant soft cursive loops, glowing Satoshi type, negative and cream flash frames, a whip, a circle shot,
// four corner marks around a shrunken shot, a cross-processed archive burst and the big edge-blurred type.
// Every shot is real Buffett footage (scripts/buffett2/prep_v2.py cuts and grades it); frames are pure functions of
// time, so scripts/buffett2/render_v2.py can average sub-frames for motion blur and add the reel's grain and halation.
export { V2_FRAMES };

const BLACK = "rgb(3,3,3)";
const FLASH_CREAM = "rgb(235,229,215)";
const FLASH_BIG = "rgb(226,218,182)"; // the flash around the reel's big type is yellower

// ---------------- footage ----------------
// a sequence frame covering the frame at zoom z, with the image point (cx, cy) at the frame centre
const Plate: React.FC<{ name: string; idx: number; z?: number; cx?: number; cy?: number; dx?: number; filter?: string }> = ({ name, idx, z = 1, cx = 0.5, cy = 0.5, dx = 0, filter }) => {
  const s = W * z;
  return (
    <Img
      src={staticFile(seq2(name, idx))}
      style={{ position: "absolute", width: s, height: s, left: W / 2 - cx * s + dx, top: W / 2 - cy * s, maxWidth: "none", filter }}
    />
  );
};

// a shot pulled back into a pool of light: the plate smaller than the frame, its edges feathered into black
const Pool: React.FC<{ name: string; idx: number; z: number; cx?: number; cy?: number }> = ({ name, idx, z, cx = 0.5, cy = 0.5 }) => {
  const s = W * z;
  const mask = "radial-gradient(ellipse 50% 50% at 50% 50%, #000 42%, rgba(0,0,0,0.55) 68%, rgba(0,0,0,0) 97%)";
  return (
    <div style={{ position: "absolute", width: s, height: s, left: W / 2 - cx * s, top: W / 2 - cy * s, WebkitMaskImage: mask, maskImage: mask }}>
      <Img src={staticFile(seq2(name, idx))} style={{ width: s, height: s, maxWidth: "none" }} />
    </div>
  );
};

// the reel's footage sits in a heavy, slightly low vignette
const Vignette: React.FC<{ a?: number; inner?: number; rx?: number; ry?: number; cy?: number }> = ({ a = 0.6, inner = 52, rx = 78, ry = 78, cy = 48 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse ${rx}% ${ry}% at 50% ${cy}%, rgba(0,0,0,0) ${inner}%, rgba(0,0,0,${a}) 100%)` }} />
);

// The warm light that creeps in from below on the dark cards, fitted on the reel's frames as an elliptical Gaussian
// centred near or beyond the bottom-right corner: A is its peak luminance (0-255), x0/y0/sx/sy in frame widths.
type HazeP = { A: number; x0: number; y0: number; sx: number; sy: number; tint?: [number, number, number] };
const GHaze: React.FC<HazeP> = ({ A, x0, y0, sx, sy, tint = [232, 225, 208] }) => {
  const lum = 0.2126 * tint[0] + 0.7152 * tint[1] + 0.0722 * tint[2];
  const stops = Array.from({ length: 19 }, (_, i) => {
    const r = 0.25 * i; // sigmas, out to 4.5 so the ellipse's edge never shows
    const L = A * Math.exp(-0.5 * r * r);
    return `rgba(${tint.join(",")},${Math.min(1, L / lum).toFixed(4)}) ${((i / 18) * 100).toFixed(2)}%`;
  });
  return (
    <AbsoluteFill
      style={{ background: `radial-gradient(ellipse ${(4.5 * sx * W).toFixed(1)}px ${(4.5 * sy * W).toFixed(1)}px at ${(x0 * W).toFixed(1)}px ${(y0 * W).toFixed(1)}px, ${stops.join(", ")})` }}
    />
  );
};
const piecewise = (t: number, pts: [number, number][]) => {
  if (t <= pts[0][0]) return pts[0][1];
  for (let i = 1; i < pts.length; i++) if (t <= pts[i][0]) return lerp(pts[i - 1][1], pts[i][1], (t - pts[i - 1][0]) / (pts[i][0] - pts[i - 1][0]));
  return pts[pts.length - 1][1];
};

// ---------------- the loops ----------------
// Giant soft cursive strokes, traced off the reel's two loop cards (stroke centrelines in frame widths, Catmull-Rom
// through the points). Card 1 (frames 4-23): two stacked tilted ovals sharing a crossbar whose tail tapers off to the
// right, with neighbouring loops at both edges. Card 2 (115-129): a tall narrow ascender loop rising from the bottom
// left, a small bowl at its foot, one stroke climbing to the top right, one running right, a wide loop below.
export type LoopPath = { pts: [number, number][]; taper?: boolean; o?: number };
export const S1: LoopPath[] = [
  { pts: [[0.235, 0.5], [0.255, 0.42], [0.295, 0.33], [0.35, 0.255], [0.42, 0.2], [0.5, 0.16], [0.6, 0.14], [0.68, 0.155], [0.73, 0.2], [0.738, 0.28], [0.72, 0.37], [0.7, 0.44], [0.69, 0.49]] },
  { pts: [[0.235, 0.49], [0.33, 0.478], [0.45, 0.474], [0.57, 0.472], [0.68, 0.474], [0.77, 0.476], [0.86, 0.49]], taper: true },
  { pts: [[0.235, 0.5], [0.222, 0.58], [0.225, 0.67], [0.26, 0.745], [0.33, 0.78], [0.42, 0.79], [0.52, 0.77], [0.6, 0.73], [0.67, 0.67], [0.71, 0.6], [0.715, 0.53], [0.7, 0.49]] },
  { pts: [[-0.04, 0.75], [0.05, 0.705], [0.12, 0.67], [0.18, 0.635], [0.215, 0.59]] },
  { pts: [[0.03, 0.52], [0.055, 0.42], [0.085, 0.32], [0.115, 0.23], [0.15, 0.155], [0.19, 0.1], [0.23, 0.075]] },
  { pts: [[0.7, 0.5], [0.745, 0.41], [0.79, 0.33], [0.85, 0.265], [0.92, 0.215], [0.98, 0.185], [1.05, 0.16]] },
  { pts: [[0.75, 0.56], [0.76, 0.66], [0.79, 0.735], [0.85, 0.78], [0.93, 0.79], [1.03, 0.77]] },
];
export const S2: LoopPath[] = [
  { pts: [[-0.04, 0.9], [0.05, 0.82], [0.14, 0.74], [0.22, 0.66], [0.28, 0.58], [0.31, 0.5], [0.34, 0.4], [0.375, 0.3], [0.415, 0.2], [0.455, 0.12], [0.485, 0.075], [0.505, 0.085], [0.5, 0.16], [0.48, 0.26], [0.455, 0.35], [0.43, 0.44], [0.41, 0.5]] },
  { pts: [[0.41, 0.5], [0.36, 0.52], [0.325, 0.57], [0.34, 0.63], [0.41, 0.665], [0.49, 0.67], [0.545, 0.63], [0.56, 0.57], [0.53, 0.52], [0.46, 0.5], [0.41, 0.5]] },
  { pts: [[0.53, 0.64], [0.56, 0.71], [0.575, 0.78], [0.61, 0.845], [0.67, 0.885], [0.76, 0.9], [0.86, 0.89], [0.94, 0.86], [1.03, 0.81]] },
  { pts: [[0.55, 0.56], [0.6, 0.47], [0.65, 0.385], [0.705, 0.305], [0.77, 0.235], [0.85, 0.17], [0.93, 0.125], [1.03, 0.085]] },
  { pts: [[0.56, 0.575], [0.65, 0.57], [0.75, 0.55], [0.85, 0.525], [0.95, 0.485], [1.04, 0.45]] },
  { pts: [[0.13, -0.02], [0.09, 0.08], [0.05, 0.18], [0.01, 0.3], [-0.02, 0.38]], o: 0.5 },
];

type Pt = [number, number];
const ext = (pts: Pt[]): Pt[] => {
  const n = pts.length;
  return [[2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]], ...pts, [2 * pts[n - 1][0] - pts[n - 2][0], 2 * pts[n - 1][1] - pts[n - 2][1]]];
};
// Catmull-Rom through the points as cubic Beziers, in px
const crD = (pts: Pt[]) => {
  const P = ext(pts);
  let d = `M${(P[1][0] * W).toFixed(1)} ${(P[1][1] * W).toFixed(1)}`;
  for (let i = 1; i < P.length - 2; i++) {
    const [p0, p1, p2, p3] = [P[i - 1], P[i], P[i + 1], P[i + 2]];
    const c1 = [p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6];
    const c2 = [p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6];
    d += `C${(c1[0] * W).toFixed(1)} ${(c1[1] * W).toFixed(1)} ${(c2[0] * W).toFixed(1)} ${(c2[1] * W).toFixed(1)} ${(p2[0] * W).toFixed(1)} ${(p2[1] * W).toFixed(1)}`;
  }
  return d;
};
const crAt = (p0: Pt, p1: Pt, p2: Pt, p3: Pt, t: number): Pt =>
  [0, 1].map((k) => 0.5 * (2 * p1[k] + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t * t + (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t * t * t)) as Pt;

const LoopStroke: React.FC<{ p: LoopPath; width: number }> = ({ p, width }) => {
  const sw = width * W;
  if (!p.taper) return <path d={crD(p.pts)} fill="none" stroke="rgb(214,209,196)" strokeOpacity={p.o ?? 1} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" />;
  // the last segment thins to a point (the crossbar's tail)
  const P = ext(p.pts);
  const n = P.length;
  const tail = Array.from({ length: 11 }, (_, j) => crAt(P[n - 4], P[n - 3], P[n - 2], P[n - 1], j / 10));
  return (
    <>
      <path d={crD(p.pts.slice(0, -1))} fill="none" stroke="rgb(214,209,196)" strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" />
      {tail.slice(0, -1).map((q, j) => (
        <line key={j} x1={q[0] * W} y1={q[1] * W} x2={tail[j + 1][0] * W} y2={tail[j + 1][1] * W} stroke="rgb(214,209,196)" strokeWidth={sw * Math.pow(1 - (j + 0.5) / 10, 0.8)} strokeLinecap="round" />
      ))}
    </>
  );
};

// m: an SVG matrix (a b c d e f, e/f in px) applied to the traced card; the strokes brighten toward the bottom
const Loops: React.FC<{ paths: LoopPath[]; m?: number[]; alpha: number; width: number; blur: number }> = ({ paths, m = [1, 0, 0, 1, 0, 0], alpha, width, blur }) => {
  const mask = "linear-gradient(to bottom, rgba(0,0,0,0.5) 0%, rgba(0,0,0,1) 100%)";
  return (
    <AbsoluteFill style={{ WebkitMaskImage: mask, maskImage: mask, opacity: alpha }}>
      <svg width={W} height={W} style={{ position: "absolute", inset: 0, filter: `blur(${blur}px)`, overflow: "visible" }}>
        <g transform={`matrix(${m.map((v) => v.toFixed(4)).join(" ")})`}>
          {paths.map((p, i) => (
            <LoopStroke key={i} p={p} width={width} />
          ))}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

// 4-23: the name types on over barely-there loops (+2 levels) and a creeping light; at 20 everything lights up and
// jumps back a little (the reel's loops shrink 4.5% and slide left at 20, and again at 22)
const S1_M: Record<string, number[]> = {
  pre: [1, 0, 0, 1, 0, 0],
  lit1: [0.9545, 0.011, -0.0218, 0.991, -0.039 * W, -0.0023 * W],
  lit2: [0.9464, 0.0106, -0.0329, 0.993, -0.054 * W, -0.0032 * W],
};
const NameCard: React.FC<{ t: number; crisp?: boolean }> = ({ t, crisp }) => {
  const f = Math.round(t);
  const lit = f >= C.flare;
  // the light's level in the reel's bottom-right corner, frame by frame, before the flare (peak = level / 0.0442)
  const br = piecewise(t, [[4, 4], [5, 13], [8, 14], [9, 30], [13, 33], [14, 38], [16, 45], [18, 52], [19, 69]]);
  const haze: HazeP = !lit ? { A: Math.max(0, br - 3) / 0.0442, x0: 1.8, y0: 1.7, sx: 0.63, sy: 0.38 } : f < 22 ? { A: 266, x0: 1.3, y0: 1.13, sx: 0.72, sy: 0.31 } : { A: 270, x0: 1.29, y0: 1.14, sx: 0.76, sy: 0.32 };
  return (
    <AbsoluteFill style={{ backgroundColor: BLACK }}>
      <Loops paths={S1} m={f >= 22 ? S1_M.lit2 : lit ? S1_M.lit1 : S1_M.pre} alpha={lit ? 0.1 : 0.012} width={0.056} blur={8} />
      <GHaze {...haze} />
      <TypeOn text="Warren Buffett" t={t} at={C.type} size={71} flare={crisp ? 0 : lit ? lerp(1, 0.85, clamp01((t - C.flare) / 3)) : 0.18} hot={lit && !crisp ? 0.16 : 0} />
    </AbsoluteFill>
  );
};

// 115-129: the second loops card, brighter; "the" small and blown out, then "the Oracle" big with the loops faded back;
// the light swells from the bottom right, the whole frame dims for two frames (125-126), then floods (127-129)
const OracleCard: React.FC<{ t: number }> = ({ t }) => {
  const f = Math.round(t);
  const big = f >= C.cardBig;
  const haze: HazeP =
    f < 119 ? { A: 97, x0: 1.2, y0: 1.1, sx: 0.4, sy: 0.3 }
    : f < 120 ? { A: 119, x0: 1.2, y0: 1.1, sx: 0.4, sy: 0.3 }
    : f < 122 ? { A: 137, x0: 1.2, y0: 1.1, sx: 0.4, sy: 0.3 }
    : f < 124 ? { A: 132, x0: 1.2, y0: 1.1, sx: 0.5, sy: 0.3 }
    : f < 125 ? { A: 189, x0: 1.2, y0: 1.1, sx: 0.6, sy: 0.3 }
    : f < 127 ? { A: 111, x0: 1.2, y0: 1.1, sx: 0.6, sy: 0.3 }
    : f < 129 ? { A: 238, x0: 0.99, y0: 0.99, sx: 0.75, sy: 0.36 }
    : { A: 249, x0: 1.13, y0: 0.98, sx: 1.02, sy: 0.35 };
  return (
    <AbsoluteFill style={{ backgroundColor: BLACK, filter: f === 125 || f === 126 ? "brightness(0.55)" : undefined }}>
      <Loops paths={S2} alpha={big ? 0.07 : 0.28} width={0.066} blur={big ? 16 : 10} />
      <GHaze {...haze} />
      {big ? (
        <Line t={t} size={148} baseline={0.57 * W} words={[{ text: "the", at: C.card, fx: "none", out: 126 }, { text: "Oracle", at: C.cardBig, tau: 7, cloud: { amp: 0.9, hold: 2, fall: 2, sy: 0.41, padT: 0.37, padB: 0.26, sxL: 0.48, sxR: 0.48, pad: 0.22 } }]} />
      ) : (
        <Line t={t} size={71} words={[{ text: "the", at: C.card, tau: 6, cloud: { amp: 0.85, hold: 2, fall: 3.5, sy: 0.75, padT: 0.35, padB: 0.45 } }]} />
      )}
    </AbsoluteFill>
  );
};

// a frame turned negative on cream (the reel's 24: the lit name card inverted; 89: the big circle, half there)
const Negative: React.FC<{ tint: string; amount?: number; base?: string; children: React.ReactNode }> = ({ tint, amount = 1, base = FLASH_CREAM, children }) => (
  <AbsoluteFill style={{ backgroundColor: base }}>
    <AbsoluteFill style={{ opacity: amount }}>
      <AbsoluteFill style={{ filter: "grayscale(1) invert(1)" }}>{children}</AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: tint, mixBlendMode: "multiply" }} />
    </AbsoluteFill>
  </AbsoluteFill>
);

// ---------------- the line over the launch / the circle ----------------
const greatest = (full: boolean): W2[] =>
  full
    ? [
        { text: "The", at: C.corridor, out: 79 },
        { text: "greatest", at: 35, out: 83 },
        { text: "Investor", at: C.punch, fx: "smear", tau: 4.2, cloud: { amp: 1, hold: 1.5, fall: 6, sy: 0.82, padT: 0.2, padB: 0.2, sxL: 0.6, sxR: 1.0, pad: 0.1 } },
      ]
    : [
        { text: "The", at: C.corridor },
        { text: "greatest", at: 35 },
      ];

// "of all time" lands on the figure from behind (the reel has no type here: its voice says "and we have")
const OF_ALL_TIME: W2[] = [
  { text: "of", at: C.behind },
  { text: "all", at: C.behind + 1 },
  { text: "Time", at: C.behind + 2 },
];

// the circle: the reel's Earth floating in black, punched in on the streaking word and again at 84
const disc = (t: number) => {
  const f = Math.round(t);
  if (f >= C.big) return { cx: 0.47, cy: 0.442, r: 0.327 + 0.0006 * (t - C.big) };
  if (f >= C.punch) return { cx: 0.492 - 0.0003 * (t - C.punch), cy: 0.46, r: lerp(0.208, 0.221, (t - C.punch) / 28) };
  return { cx: 0.482 - 0.0002 * (t - C.circle), cy: 0.465, r: 0.183 };
};
const SPECKS = [0, 1, 2, 3, 4].map((i) => ({ x: 0.06 + 0.88 * hash(i * 3.1 + 1), y: 0.08 + 0.84 * hash(i * 7.7 + 2), o: 0.25 + 0.35 * hash(i + 9) }));

const CircleShot: React.FC<{ t: number; text?: boolean }> = ({ t, text = true }) => {
  const { cx, cy, r } = disc(t);
  const D = 2 * r * W;
  const S = D * 1.42 * (1 + 0.0004 * (t - C.circle));
  const mask = "radial-gradient(circle closest-side, #000 96.5%, rgba(0,0,0,0) 100%)";
  return (
    <AbsoluteFill style={{ backgroundColor: BLACK }}>
      {SPECKS.map((s, i) => (
        <div key={i} style={{ position: "absolute", left: s.x * W, top: s.y * W, width: 2.2, height: 2.2, borderRadius: 2, background: `rgba(236,230,216,${s.o})` }} />
      ))}
      <div style={{ position: "absolute", left: cx * W - D / 2, top: cy * W - D / 2, width: D, height: D, overflow: "hidden", WebkitMaskImage: mask, maskImage: mask }}>
        <Img src={staticFile(seq2("circle", t - C.circle))} style={{ position: "absolute", width: S, height: S, left: D / 2 - 0.47 * S, top: D / 2 - 0.47 * S, maxWidth: "none" }} />
        {/* limb darkening: the disc reads as a lit sphere, like the reel's Earth */}
        <AbsoluteFill style={{ background: "radial-gradient(circle closest-side at 46% 44%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.42) 100%)" }} />
      </div>
      {text ? <Line t={t} size={71} words={greatest(true)} /> : null}
    </AbsoluteFill>
  );
};

// ---------------- the corner marks ----------------
const INSET_C = { x: 0.5 * W, y: 0.492 * W };
const Inset: React.FC<{ t: number }> = ({ t }) => {
  const s = lerp(0.505, 0.49, clamp01((t - C.inset) / (C.archive - 1 - C.inset)));
  const sq = (x: number, y: number, soft?: boolean) => (
    <div
      style={{
        position: "absolute",
        left: x - 40,
        top: y - 40,
        width: 80,
        height: 80,
        background: soft ? "rgb(200,195,184)" : "rgb(238,233,221)",
        filter: soft ? "blur(5px)" : "blur(0.8px)",
        opacity: soft ? 0.78 : 1,
      }}
    />
  );
  return (
    <AbsoluteFill style={{ backgroundColor: BLACK }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: W, transformOrigin: `${INSET_C.x}px ${INSET_C.y}px`, scale: s.toFixed(5) }}>
        <AbsoluteFill style={{ overflow: "hidden" }}>
          <Plate name="desk" idx={t - C.desk} z={1.02 + 0.0008 * (t - C.desk)} />
          <Vignette a={1} inner={36} rx={70} ry={66} cy={50} />
        </AbsoluteFill>
        {sq(0, 0)}
        {sq(W, 0)}
        {sq(0, W)}
        {sq(W, W, true)}
        <div style={{ position: "absolute", left: 84, top: 350.2 - 0.885 * 84, fontFamily: SATOSHI, fontWeight: 500, fontSize: 84, lineHeight: "99px", whiteSpace: "pre", color: CREAM }}>
          <Line t={t} size={84} x={0} baseline={0.885 * 84} words={[{ text: "of", at: C.desk, fx: "none" }]} />
          <Line t={t} size={84} x={0} baseline={0.885 * 84 + 99} words={[{ text: "Omaha", at: C.inset, tau: 3.4 }]} />
        </div>
      </div>
    </AbsoluteFill>
  );
};

// ---------------- the frame ----------------
const Black = () => <AbsoluteFill style={{ backgroundColor: BLACK }} />;
const Flash: React.FC<{ color: string }> = ({ color }) => (
  <AbsoluteFill style={{ backgroundColor: color }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 90% at 55% 55%, rgba(0,0,0,0) 55%, rgba(60,50,30,0.07) 100%)" }} />
  </AbsoluteFill>
);

const archive = (t: number) => {
  const f = Math.round(t);
  const piece = (name: string, start: number, end: number, filter?: string) => (
    <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
      <Plate name={name} idx={t - start} z={1.01 + (0.035 * (t - start)) / (end - start)} filter={filter} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 76% 76% at 50% 48%, rgba(40,12,46,0) 52%, rgba(40,12,46,0.5) 82%, rgba(14,4,18,0.85) 100%)" }} />
    </AbsoluteFill>
  );
  if (f === C.archive) return piece("a_cert", C.archive, 178, "grayscale(1) contrast(1.35) brightness(1.04)");
  if (f < 178) return piece("a_cert", C.archive, 178);
  if (f < 182) return piece("a_floor", 178, 182);
  if (f < 186) return piece("a_sign", 182, 186);
  return piece("a_vhs", 186, C.flash3);
};

const HUGE = { text: "$150 billion", size: 276, y: 0.472 * W, color: "rgb(233,227,203)" };
const huge = (t: number) => {
  const f = Math.round(t);
  const [left, start] = f < C.huge2 ? [162, C.huge] : f < C.huge3 ? [-110, C.huge2] : [-425, C.huge3];
  return (
    <AbsoluteFill style={{ backgroundColor: "rgb(15,16,19)" }}>
      {/* the reel's big-type card: a dark blue-grey ground with a faint green-grey light low in the bottom-right corner */}
      <GHaze A={1600 * 0.93} x0={1.8} y0={1.8} sx={0.66} sy={0.35} tint={[200, 222, 193]} />
      <HugeLine text={HUGE.text} left={left + 0.55 * (t - start)} size={HUGE.size} y={HUGE.y} color={HUGE.color} />
    </AbsoluteFill>
  );
};

const Frame: React.FC<{ t: number }> = ({ t }) => {
  const f = Math.round(t);
  if (f < C.type) return <Black />;
  if (f < C.neg1) return <NameCard t={t} />;
  if (f === C.neg1)
    return (
      <Negative tint="rgb(244,238,223)" base="rgb(244,238,223)" amount={0.88}>
        <NameCard t={C.neg1 - 1 + (t - f)} crisp />
      </Negative>
    );
  if (f < C.blowout)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="jet" idx={t - C.jet} z={1.0 + 0.002 * (t - C.jet)} />
        <Vignette a={0.7} />
      </AbsoluteFill>
    );
  if (f < C.corridor)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="blowout" idx={t - C.blowout} z={1.04} />
        <Vignette a={0.3} inner={60} />
      </AbsoluteFill>
    );
  if (f < C.stage)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="corridor" idx={t - C.corridor} z={1.0 + 0.005 * (t - C.corridor)} cy={0.47} />
        <Vignette a={0.7} />
        <Line t={t} size={71} words={greatest(false)} />
      </AbsoluteFill>
    );
  if (f < C.circle)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="stage" idx={t - C.stage} z={1.02 + 0.003 * (t - C.stage)} cx={0.52} />
        <Vignette a={0.55} />
        <Line t={t} size={71} words={greatest(false)} />
      </AbsoluteFill>
    );
  if (f < C.neg2) return <CircleShot t={t} />;
  if (f === C.neg2)
    return (
      <Negative tint="rgb(236,230,216)" amount={0.85}>
        <CircleShot t={C.neg2 - 1 + (t - f)} />
      </Negative>
    );
  if (f < C.burnt) return <Black />;
  if (f < C.black2)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="whip" idx={t - C.burnt} z={1.06} dx={f >= C.whip ? -70 * (t - C.whip - 0.5) : 0} />
      </AbsoluteFill>
    );
  if (f < C.behind) return <Black />;
  if (f < C.hands)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="behind" idx={t - C.behind} z={1.02} />
        <Vignette a={0.62} />
        <Line t={t} size={71} words={OF_ALL_TIME} />
      </AbsoluteFill>
    );
  if (f < C.card)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        {/* the reel's hand-writing shot: high key, and a jump-cut punch-in at 110 */}
        {f < 110 ? <Plate name="hands" idx={t - C.hands} z={1.0 + 0.003 * (t - C.hands)} /> : <Plate name="hands" idx={t - C.hands} z={1.3 + 0.006 * (t - 110)} cx={0.44} cy={0.66} />}
        <Vignette a={0.45} inner={58} />
        {f < 110 ? (
          <>
            {/* the line re-lays itself at the cut onto the dark suit, top left, stacked like the reel's corner-mark text */}
            <Line t={t} size={71} x={0.05 * W} baseline={0.14 * W} words={OF_ALL_TIME.slice(0, 2).map((w) => ({ ...w, out: 108 }))} />
            <Line t={t} size={71} x={0.05 * W} baseline={0.14 * W + 84} words={OF_ALL_TIME.slice(2).map((w) => ({ ...w, out: 109 }))} />
          </>
        ) : null}
      </AbsoluteFill>
    );
  if (f < C.deskwide) return <OracleCard t={t} />;
  if (f < C.flash2)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Pool name="deskwide" idx={t - C.deskwide} z={0.84 + 0.003 * (t - C.deskwide)} cx={0.55} cy={0.42} />
      </AbsoluteFill>
    );
  if (f < C.desk) return <Flash color={FLASH_CREAM} />;
  if (f < C.inset)
    return (
      <AbsoluteFill style={{ backgroundColor: BLACK, overflow: "hidden" }}>
        <Plate name="desk" idx={t - C.desk} z={1.02 + 0.0008 * (t - C.desk)} />
        <Vignette a={1} inner={36} rx={70} ry={66} cy={50} />
        <Line t={t} size={71} x={0.147 * W} baseline={0.35 * W} words={[{ text: "of", at: C.desk }]} />
      </AbsoluteFill>
    );
  if (f < C.archive) return <Inset t={t} />;
  if (f < C.flash3) return archive(t);
  if (f === C.flash3) return <Flash color={FLASH_BIG} />;
  if (f < C.flash4) return huge(t);
  if (f < C.end) return <Flash color={FLASH_BIG} />;
  return <Black />;
};

export const BuffettV2: React.FC<{ subOffset?: number; withAudio?: boolean }> = ({ subOffset, withAudio = true }) => {
  const frame = useCurrentFrame();
  return (
    <>
      <Frame t={frame + (subOffset ?? 0)} />
      {withAudio ? <Audio src={staticFile("buffett/audio/vo_full.mp3")} volume={(fr) => (fr > 246 ? Math.max(0, (V2_FRAMES - fr) / 10) : 1)} /> : null}
    </>
  );
};
