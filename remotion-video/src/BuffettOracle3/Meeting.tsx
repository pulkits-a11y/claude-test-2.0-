import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS, SERIF } from "./fonts";
import { M_START, frameOf, seq3 } from "./timing";

// 165-255 "a man worth around $150 billion": reel DgieV0Zvmvn's opening ("If I died / tonight ... I think the stock
// would go up. / Tomorrow") on the 2023 Berkshire meeting (scripts/oracle3/prep_footage.py: subtitles, source line and
// watermark painted out, the reel's navy grade). Measured on the reel, frame by frame:
//   - its 0-11, the two-shot: clean, then inverted tiles a frame pair each: a square on his face, the top-left block,
//     the top-middle block (inverted = the picture's colours flipped; two overlapping tiles flip back). Ours is three
//     frames shorter (165-173, clean for 3), so the first words come ~5 frames after "a man" (169) as the reel's do
//   - its 12-15, the single: the whole frame inverted with the first words, a square and a block left the right way
//     round; 16-17 the right way round with an inverted block at the bottom (our 174-179)
//   - the words come in with the voice on the right half: a bold grotesk on the first line, the italic serif under it
//     (white, a soft halo), a blank gap of two frames, then the next phrase; an inverted square on his face just
//     before the cut to a punch-in, where the last word sits larger in the serif, and once more four frames in
// The vignette is here, under the words (the reel's words stay bright in its black); the halation, softness,
// scanlines and grain are scripts/oracle3/post_oracle3.py's.
// v: the reel's vignette on each shot, under the words (a Gaussian fall-off in px from a centre, measured on its
// curtain): the two-shot's is gentle and centred (its edges half the middle), the single's and the punch-in's are
// centred on the man and fall to black at the right, where the words sit
// lift: the reel's levels on its finished frames (its faces ~(182,131,84) in the single, ~(192,151,98) in the two-shot)
type Shot = { from: number; seq: string; n: number; s: number; x: number; y: number; v: [number, number, number]; lift: string };
const SHOTS: Shot[] = [
  // the two-shot: both men in, heads at 0.19 H like the reel's; the close-ups are framed like the reel's single and
  // punch-in in scripts/oracle3/prep_footage.py (his head 0.15 W at x 0.26-0.40, then 0.20 W at 0.24-0.44)
  { from: 165, seq: "m_wide", n: 14, s: 1, x: 0, y: -140, v: [960, 486, 1130], lift: "brightness(1.25) contrast(1.15)" },
  { from: 174, seq: "m_close", n: 56, s: 1, x: 0, y: 0, v: [720, 486, 555], lift: "brightness(1.2)" },
  { from: 231, seq: "m_punch", n: 27, s: 1, x: 0, y: 0, v: [790, 486, 600], lift: "brightness(1.2)" },
];
const vignette = ([cx, cy, sigma]: [number, number, number]) => {
  const stops = Array.from({ length: 15 }, (_, i) => {
    const d = i * sigma * 0.2;
    return `rgba(0,0,0,${(1 - Math.exp(-((d / sigma) ** 2))).toFixed(3)}) ${d.toFixed(0)}px`;
  });
  return `radial-gradient(circle at ${cx}px ${cy}px, ${stops.join(", ")})`;
};

type Box = [number, number, number, number]; // x0, y0, x1, y1 as fractions of the frame
// inverted tiles per frame; a frame listed in FULL is inverted whole first, so its tiles come back the right way round
const TILES: Record<number, Box[]> = {
  168: [[0.115, 0.17, 0.245, 0.4]],
  169: [[0.115, 0.17, 0.245, 0.4]],
  170: [[0, 0, 0.32, 0.33]],
  171: [[0, 0, 0.32, 0.33]],
  172: [[0.32, 0, 0.67, 0.33]],
  173: [[0.32, 0, 0.67, 0.33]],
  174: [[0.25, 0.15, 0.335, 0.3], [0.675, 0.33, 1, 0.63]],
  175: [[0.25, 0.15, 0.335, 0.3], [0.675, 0.33, 1, 0.63]],
  176: [[0, 0.33, 0.135, 0.63]],
  177: [[0, 0.33, 0.135, 0.63]],
  178: [[0.33, 0.72, 0.67, 1]],
  179: [[0.33, 0.72, 0.67, 1]],
  227: [[0.24, 0.14, 0.42, 0.44]],
  228: [[0.24, 0.14, 0.42, 0.44]],
  236: [[0.21, 0.08, 0.45, 0.5]],
  237: [[0.21, 0.08, 0.45, 0.5]],
};
const FULL = new Set([174, 175, 176, 177]);

// the words: line 1 in the bold grotesk (the reel's "If I died" / "I think the stock"), line 2 in the serif ("tonight"),
// and the punch-in's word large in the serif ("Tomorrow"). Sizes and places from the reel at 1080 px.
const L1 = { x: 906, base: 232, size: 126 };
const L2 = { x: 918, base: 356, size: 167 };
const BIG = { x: 1018, base: 374, size: 245 };
const words = (f: number): { l1?: string; l2?: string; big?: string } => {
  if (f < 174) return {};
  if (f < 178) return { l1: "A man" };
  if (f < 187) return { l1: "A man worth" };
  if (f < 195) return { l1: "A man worth", l2: "around" };
  if (f < 197) return {};
  if (f < 231) return { l1: "$150" };
  return { big: "billion" };
};

const GLOW = "0 0 3px rgba(255,255,255,0.55), 0 0 12px rgba(255,255,255,0.34), 0 0 30px rgba(255,255,255,0.2), 0 0 60px rgba(190,205,255,0.12)";
const INK = "rgb(246,244,240)";

const Line: React.FC<{ text: string; x: number; base: number; size: number; serif?: boolean }> = ({ text, x, base, size, serif }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: base - size * (serif ? 0.84 : 0.864),
      fontFamily: serif ? SERIF : SANS,
      fontStyle: serif ? "italic" : "normal",
      fontWeight: serif ? 400 : 700,
      fontSize: size,
      lineHeight: 1,
      letterSpacing: serif ? "-0.01em" : "-0.055em",
      whiteSpace: "pre",
      color: INK,
      textShadow: GLOW,
    }}
  >
    {text}
  </div>
);

const flip = (b: Box, key: string) => (
  <div
    key={key}
    style={{
      position: "absolute",
      left: Math.round(b[0] * 1920),
      top: Math.round(b[1] * 1080),
      width: Math.round((b[2] - b[0]) * 1920),
      height: Math.round((b[3] - b[1]) * 1080),
      background: "#fff",
      mixBlendMode: "difference",
    }}
  />
);

export const Meeting: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  let shot = SHOTS[0];
  for (const s of SHOTS) if (f >= s.from) shot = s;
  const w = words(f);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ isolation: "isolate" }}>
        <Img
          src={staticFile(seq3(shot.seq, f - shot.from, shot.n))}
          style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "0 0", transform: `translate(${shot.x}px, ${shot.y}px) scale(${shot.s})`, filter: shot.lift }}
        />
        <AbsoluteFill style={{ background: vignette(shot.v) }} />
        {w.l1 ? <Line text={w.l1} {...L1} /> : null}
        {w.l2 ? <Line text={w.l2} {...L2} serif /> : null}
        {w.big ? <Line text={w.big} {...BIG} serif /> : null}
        {FULL.has(f) ? flip([0, 0, 1, 1], "full") : null}
        {(TILES[f] ?? []).map((b, i) => flip(b, `t${i}`))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export { M_START };
