import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS, SERIF, SERIF_UP } from "./fonts";
import type { TitleLayer } from "./Title";
import { M_START, frameOf, seq3 } from "./timing";
import CD from "./countdown.json";

// 165-255 "a man worth around $150 billion", on David Rubenstein's Bloomberg interview with Buffett (not the
// references' footage; scripts/oracle3/prep_footage.py paints out its bug and grades it):
// 165-194 "a man worth around": reel DgieV0Zvmvn's opening ("If I died / tonight ...") grammar, measured on the reel:
//   - the two-shot (its 0-11): clean, then inverted tiles a frame pair each: a square on his face, the top-left block,
//     the top-middle block (inverted = the picture's colours flipped; two overlapping tiles flip back)
//   - the single over Rubenstein's shoulder (its 12-17): the whole frame inverted with the first words, a square on
//     his face and a block left the right way round; then the right way round with an inverted block at the bottom;
//     a square on his face once more just before the cut (the reel's, before its punch-in)
//   - the words with the voice on the dark right: a bold grotesk on the first line, the italic serif under it, white
//     with a white halo
//   The vignette is here, under the words (the reel's words stay bright in its black); the halation, softness,
//   scanlines and grain are scripts/oracle3/post_oracle3.py's.
// 195-255 "one hundred and fifty billion": the user's countdown reference (countdown.json): a white flash (195-196)
//   cut to a dark, soft close-up (Buffett talking, held still in the frame) and the number rolling up from "$1 billion"
//   to "$150 billion" in the upright Instrument Serif, 12 steps a second, each line stretched tall and smeared along
//   the roll, cut off by a hard window, settling on "billion" (232) with its white glow. Under it the picture is cut
//   like an edit, a white click on each cut: the close-up, Buffett over Rubenstein's shoulder on "fifty" (217), a
//   punch-in on his face on "billion" (231). The final render draws the number and the clicks in post from layer
//   "mask" (the number red and unclipped) over layer "photo" (the picture); layer "full", the default, is the Studio
//   preview (no smear).
// v: the reel's vignette on each shot (a Gaussian fall-off in px from a centre): the two-shot's gentle and centred, the
// single's centred on Buffett and falling to black at the right, where the words sit (and Rubenstein's head)
type Shot = { from: number; seq: string; n: number; v: [number, number, number] };
const SHOTS: Shot[] = [
  { from: 165, seq: "m_two", n: 9, v: [960, 450, 1130] },
  { from: 174, seq: "m_single", n: 21, v: [660, 430, 560] },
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
const FACE_TWO: Box = [0.14, 0.115, 0.27, 0.345]; // Buffett's face in the two-shot
const FACE_SINGLE: Box = [0.258, 0.095, 0.343, 0.245]; // and in the single
const TILES: Record<number, Box[]> = {
  168: [FACE_TWO],
  169: [FACE_TWO],
  170: [[0, 0, 0.32, 0.33]],
  171: [[0, 0, 0.32, 0.33]],
  172: [[0.32, 0, 0.67, 0.33]],
  173: [[0.32, 0, 0.67, 0.33]],
  174: [FACE_SINGLE, [0.675, 0.33, 1, 0.63]],
  175: [FACE_SINGLE, [0.675, 0.33, 1, 0.63]],
  176: [[0, 0.33, 0.135, 0.63]],
  177: [[0, 0.33, 0.135, 0.63]],
  178: [[0.33, 0.72, 0.67, 1]],
  179: [[0.33, 0.72, 0.67, 1]],
  192: [[0.24, 0.05, 0.36, 0.27]],
  193: [[0.24, 0.05, 0.36, 0.27]],
};
const FULL = new Set([174, 175, 176, 177]);

// the words: line 1 in the bold grotesk (the reel's "If I died"), line 2 in the italic serif ("tonight"); sizes and
// places from the reel at 1080 px; each on its word in the voice (a man 169.5, worth 177, around 186.5)
const L1 = { x: 906, base: 232, size: 126 };
const L2 = { x: 918, base: 356, size: 167 };
const words = (f: number): { l1?: string; l2?: string } => {
  if (f < 174) return {};
  if (f < 178) return { l1: "A man" };
  if (f < 187) return { l1: "A man worth" };
  return { l1: "A man worth", l2: "around" };
};

const GLOW = "0 0 3px rgba(255,255,255,0.55), 0 0 12px rgba(255,255,255,0.34), 0 0 30px rgba(255,255,255,0.2), 0 0 60px rgba(255,255,255,0.12)";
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

const Interview: React.FC<{ f: number }> = ({ f }) => {
  let shot = SHOTS[0];
  for (const s of SHOTS) if (f >= s.from) shot = s;
  const w = words(f);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ isolation: "isolate" }}>
        <Img src={staticFile(seq3(shot.seq, f - shot.from, shot.n))} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} />
        <AbsoluteFill style={{ background: vignette(shot.v) }} />
        {w.l1 ? <Line text={w.l1} {...L1} /> : null}
        {w.l2 ? <Line text={w.l2} {...L2} serif /> : null}
        {FULL.has(f) ? flip([0, 0, 1, 1], "full") : null}
        {(TILES[f] ?? []).map((b, i) => flip(b, `t${i}`))}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---- the countdown ----
// the roll's step at frame f: [from, position, smear px]
const stepAt = (f: number) => {
  let st = CD.steps[0];
  for (const s of CD.steps) if (f >= s[0]) st = s;
  return st;
};
// Instrument Serif's line box one em tall puts the baseline 0.84 em down
const N = CD.number;
const PREVIEW_GLOW = "0 0 4px rgba(255,255,255,0.5), 0 0 10px rgba(255,255,255,0.3), 0 0 24px rgba(255,255,255,0.22)";
// the picture under the number at frame f: [from, sequence, frames]
const shotAt = (f: number) => {
  let sh = CD.shots[0];
  for (const x of CD.shots) if (f >= (x[0] as number)) sh = x;
  return { from: sh[0] as number, seq: sh[1] as string, n: sh[2] as number };
};
// how far the picture is flashed towards white at t: the latest cut's click, falling off (post_oracle3.py's cd_click)
export const clickAt = (t: number) => {
  let k = 0;
  for (const c of CD.clicks.at) if (t >= c) k = CD.clicks.amp * Math.exp(-(t - c) / CD.clicks.tau);
  return k;
};

const Countdown: React.FC<{ t: number; layer: TitleLayer }> = ({ t, layer }) => {
  const f = frameOf(t);
  const [, s, stretch] = stepAt(f);
  const mask = layer === "mask";
  const photo = layer === "photo";
  const lines =
    f < CD.numberFrom
      ? []
      : CD.values
          .map((v, k) => ({ text: v + CD.suffix, base: N.base + (k - s) * N.pitch }))
          .filter((l) => l.base > -200 && l.base < 1400); // the strip unclipped in the mask (post smears it, then cuts the window)
  const [top, bottom] = CD.window;
  const number = (
    <div style={mask ? undefined : { position: "absolute", inset: 0, clipPath: `inset(${top}px 0 ${1080 - bottom}px 0)` }}>
      {lines.map((l) => (
        <div
          key={l.text}
          style={{
            position: "absolute",
            left: 0,
            width: 1920,
            top: l.base - 0.84 * N.size,
            // stretched round the middle of its figures (0.37 em above the baseline, 0.47 em down the line box)
            transform: `translateX(${N.shift}px) scaleY(${stretch})`,
            transformOrigin: `50% ${0.47 * N.size}px`,
            textAlign: "center",
            fontFamily: SERIF_UP,
            fontSize: N.size,
            lineHeight: 1,
            letterSpacing: `${N.tracking}px`,
            whiteSpace: "pre",
            color: mask ? "#ff0000" : INK,
            mixBlendMode: mask ? "screen" : undefined,
            textShadow: mask ? undefined : PREVIEW_GLOW,
          }}
        >
          {l.text}
        </div>
      ))}
    </div>
  );
  const shot = shotAt(f);
  const click = clickAt(t);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {mask ? null : <Img src={staticFile(seq3(shot.seq, t - shot.from, shot.n))} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} />}
      {photo ? null : (
        <>
          {/* the preview's clicks and flash (the final render's are post_oracle3.py's): the clicks under the number */}
          {!mask && click > 0.003 ? <AbsoluteFill style={{ background: `rgba(235,235,235,${click.toFixed(3)})` }} /> : null}
          {number}
          {!mask && CD.flash.includes(f) ? <AbsoluteFill style={{ background: "rgba(210,210,210,0.8)" }} /> : null}
        </>
      )}
    </AbsoluteFill>
  );
};

export const Meeting: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer = "full" }) => {
  const f = frameOf(t);
  if (f >= CD.start) return <Countdown t={t} layer={layer} />;
  return layer === "mask" ? <AbsoluteFill style={{ backgroundColor: "#000" }} /> : <Interview f={f} />;
};

export { M_START };
