import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS } from "./fonts";
import type { TitleLayer } from "./Title";
import { GlowLine, GlowWord } from "./GlowType";
import { TYPE_START, clamp01, frameOf, seq3, seq3x2, table } from "./timing";

// 33-110 "was the greatest investor of all time": reel DgfQe49vPsF's opening (its 0-42) with Buffett in its pictures
// (Drive clips in the reel's airy black and white, scripts/oracle3/prep_footage.py, which bakes its whip pans), its red
// type in white, and every word on the voice:
//   33-44  "was the" in "greatest"'s type and animation (GlowType.tsx), a word at a time (was 33, the 37), over the
//          reel's first cuts: a shot held three frames then whip-panned away, twice (its 0-3)
//   45-63  "greatest", the reel's "2020", bigger: its letters white-hot two at a time (45-48), the white flash (49-51,
//          post_oracle3.py), plain white again two at a time (52-56); under it the reel's cuts, a frame each of two
//          whips, two-frame shots, the flash's busy shot, and its second whip pan (57-63)
//   64-110 "investor of all time" typed with a cursor on the voice's syllables, as the reel types "real estate crisis"
//          (its 19-42), in "greatest"'s type: the line centred and pulling back (1.27x to 1x, slowing), the picture and
//          type going soft in the pause inside "investor" (its 26-27), then a fast, smooth push-in (73.5-80) to 2.1x
//          onto the cursor, where the reel jumps in one frame (its 28), the type then running off the left edge with the
//          cursor on the reel's own path across the frame and the picture far out of focus; all typed by 96, then the
//          cursor blinks and the camera settles until "The" (111). The picture is one moving shot: Buffett walking
//          into a diner, the camera backing away in front of him
// The glowing words are drawn in post from layer "mask" (the white-hot letters' coverage in red, the plain ones' in
// green) over layer "photo" (the footage), so the footage's halation never touches the plain letters: they stay flat,
// like the reel's red ones, and the hot ones burn; layer "full", the default, is the Studio preview with a CSS glow.
// The typing is drawn here, flat white like the reel's red type, in layers "photo" and "full" (its "mask" is empty).

// x2: the sequence has two frames per frame (a whip pan, smooth at 60 fps)
const SHOTS: { from: number; seq: string; n: number; x2?: boolean }[] = [
  { from: 33, seq: "g_a", n: 6, x2: true }, // in his office among the framed pictures: held, then whipped (36-38)
  { from: 39, seq: "g_b", n: 7, x2: true }, // in his file room: held, then whipped (42-45)
  { from: 46, seq: "g_c", n: 1, x2: true }, // a frame of another whip, past the Berkshire Hathaway sign
  { from: 47, seq: "g_d", n: 2 }, // with fans by the window
  { from: 49, seq: "g_e", n: 3 }, // the Medal of Freedom: the white flash
  { from: 52, seq: "g_f", n: 2 }, // driving past Kiewit Plaza
  { from: 54, seq: "g_g", n: 3 }, // under his own poster at the furniture mart
  { from: 57, seq: "g_h", n: 7, x2: true }, // walking away down the corridor, whipped
];

// the words, on the voice; sizes and baselines: "greatest" as the reel's "2020" a fifth bigger (0.72 W wide, its
// x-height on the frame's centre line), "was the" a little smaller on the same centre line
const WAS_THE: GlowWord[] = [
  { text: "was", at: 33 },
  { text: "the", at: 37 },
];
const GREATEST: GlowWord[] = [{ text: "greatest", at: 45 }];

const Words: React.FC<{ f: number; layer: TitleLayer }> = ({ f, layer }) =>
  f < 45 ? (
    <GlowLine words={WAS_THE} f={f} layer={layer} size={330} base={625} />
  ) : (
    <GlowLine words={GREATEST} f={f} layer={layer} size={410} base={650} />
  );

const Footage: React.FC<{ src: string }> = ({ src }) => (
  <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover" }} />
);

// ---- the typing ----
const PHRASE = "investor of all time";
// Inter Display Medium at 230 px, tracking -0.04 em ("greatest"'s type): the width of the first n characters as
// Chrome lays them out, trailing tracking included
const PREFIX = [
  0, 41.2, 160.7, 267.1, 378.7, 482.2, 551.1, 668.6, 737.5, 783.1, 902.6, 968.7, 1014.3, 1126.9, 1168.1, 1209.3, 1254.9, 1321.7,
  1362.9, 1550.1, 1666.1,
];
const F = 230; // the type's size at the end of the pull-back (page px)
const CUR_GAP = 0.06 * F;
const CUR_W = 0.055 * F;
// characters on screen from each frame, on the voice: in (63-67), ves (69-71), the pause (72-75), tor (76-82),
// of (84-86), all (87-93), time (94-99)
const TYPED: [number, number][] = [
  [65, 1],
  [66, 2],
  [68, 3],
  [69, 4],
  [70, 5],
  [76, 6],
  [78, 7],
  [79, 8],
  [83, 9],
  [84, 10],
  [85, 11],
  [86, 12],
  [87, 13],
  [88, 14],
  [90, 15],
  [93, 16],
  [94, 17],
  [95, 19],
  [96, 20],
];
const typedAt = (f: number) => {
  let n = 0;
  for (const [ff, c] of TYPED) if (f >= ff) n = c;
  return n;
};
// the cursor: on while typing, then blinking like a caret, 8 frames off and 8 on (0.27 s each): off 98-105, on 106-
const cursorOn = (f: number) => f < 98 || Math.floor((f - 98) / 8) % 2 === 1;
// the pull-back: 1.27x to 1x over 64-75, slowing (the reel's 0.955 ... 0.983 a frame at 24 fps)
const PULL = Math.log(1.27);
const Q = 0.9;
const pullAt = (t: number) => {
  const k = Math.min(11, Math.max(0, t - TYPE_START));
  return Math.exp((PULL * (Math.pow(Q, k) - Math.pow(Q, 11))) / (1 - Math.pow(Q, 11)));
};
// the push-in onto the cursor: the reel's one-frame jump (its 28, our 76) as a fast, smooth move from the pause inside
// "investor" to the end of the word, with no jolt at either end (smootherstep), motion-blurred by the final render
const PUSH_FROM = 73.5;
const PUSH_TO = 80;
const PUSH_SCALE = 2.1;
const smootherstep = (u: number) => u * u * u * (u * (6 * u - 15) + 10);
const pushAt = (t: number) => smootherstep(clamp01((t - PUSH_FROM) / (PUSH_TO - PUSH_FROM)));
// after the push, where the cursor sits across the frame on the reel's 28-41 (fractions of the width), spread over
// our 76-97; its last steps eased so the line ends with "all time" whole in the frame (the reel's drifts on, 0.74,
// 0.727, 0.705, and cuts away); then the camera keeps drifting the same way and settles (time constant 4 frames)
const PATH_FROM = 76;
const PATH_TO = 97;
const CURSOR_X = [0.414, 0.481, 0.48, 0.562, 0.602, 0.622, 0.683, 0.683, 0.7625, 0.758, 0.753, 0.749, 0.746, 0.744];
const SETTLE = 4;
const cursorX = (t: number) => {
  const step = (PATH_TO - PATH_FROM) / (CURSOR_X.length - 1);
  if (t <= PATH_TO) return table(CURSOR_X, 0, (t - PATH_FROM) / step) * 1920;
  const v = (CURSOR_X[CURSOR_X.length - 1] - CURSOR_X[CURSOR_X.length - 2]) / step; // its last speed, per frame
  return (CURSOR_X[CURSOR_X.length - 1] + v * SETTLE * (1 - Math.exp(-(t - PATH_TO) / SETTLE))) * 1920;
};

const Typing: React.FC<{ t: number }> = ({ t }) => {
  // the typing steps frame by frame, like the reel's; the pull-back, the push-in and the cursor's path move smoothly
  // (at 60 fps too)
  const f = frameOf(t);
  const n = typedAt(f);
  const e = pushAt(t);
  const pre = pullAt(t);
  const s = pre * Math.pow(PUSH_SCALE / pre, e);
  const size = F * s;
  // the line's left edge: centred before the push, the cursor on the reel's path after it
  const centred = 960 - (s * (PREFIX[n] + CUR_GAP + CUR_W)) / 2;
  const onCursor = cursorX(t) - s * (PREFIX[n] + CUR_GAP);
  const left = centred + (onCursor - centred) * e;
  const base = 540 + 0.258 * size;
  // the picture: pulling back with the type and going soft (the reel's 26-27), then pushed in and far out of focus
  const soft = clamp01((t - 72.5) / 1.5);
  const bgBlur = 5 * soft + 8 * e;
  const typeBlur = 2 * soft * (1 - e);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: bgBlur > 0.05 ? `blur(${bgBlur.toFixed(2)}px)` : undefined }}>
        <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: `${50 - 4 * e}% 50%` }}>
          <Footage src={seq3("g_i", t - TYPE_START, 48)} />
        </AbsoluteFill>
      </AbsoluteFill>
      {/* a soft dark bed across the middle, so the white type reads on the diner's white walls */}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 62% 34% at 50% 50%, rgba(0,0,0,0.3), rgba(0,0,0,0.14) 55%, rgba(0,0,0,0) 100%)" }} />
      <AbsoluteFill style={{ filter: typeBlur > 0.05 ? `blur(${typeBlur.toFixed(2)}px)` : undefined }}>
        <div
          style={{
            position: "absolute",
            left,
            top: base - size * 0.864,
            fontFamily: SANS,
            fontWeight: 500,
            fontSize: size,
            lineHeight: 1,
            letterSpacing: "-0.04em",
            color: "#fff",
            whiteSpace: "pre",
          }}
        >
          {PHRASE.slice(0, n)}
        </div>
        {cursorOn(f) ? (
          <div
            style={{
              position: "absolute",
              left: left + s * (PREFIX[n] + CUR_GAP),
              top: base - 0.8 * size,
              width: CUR_W * s,
              height: 0.95 * size,
              background: "#fff",
            }}
          />
        ) : null}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const Greatest: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer = "full" }) => {
  const f = frameOf(t);
  if (f >= TYPE_START) {
    return layer === "mask" ? <AbsoluteFill style={{ backgroundColor: "#000" }} /> : <Typing t={t} />;
  }
  let shot = SHOTS[0];
  for (const sh of SHOTS) if (f >= sh.from) shot = sh;
  const src = shot.x2 ? seq3x2(shot.seq, t - shot.from, shot.n) : seq3(shot.seq, t - shot.from, shot.n);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {layer === "mask" ? null : <Footage src={src} />}
      <Words f={f} layer={layer} />
    </AbsoluteFill>
  );
};
