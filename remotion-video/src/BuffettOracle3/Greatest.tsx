import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS } from "./fonts";
import type { TitleLayer } from "./Title";
import { B_CUT, G_START, TYPE_START, clamp01, frameOf, lerp, seq3, table } from "./timing";

// 33-99 "was the greatest investor of all time": reel DgfQe49vPsF's opening (its 0-42) as the first version cut it,
// its red type in white (all Drive clips in black and white, scripts/oracle3/prep_footage.py's g_* shots, which bake
// the two whip pans):
//   33-54  "greatest" big over fast cuts, measured on the reel's "2020 / realestatecrisis": the word 0.59 W wide in
//          the middle, a small light grey subtitle under it; its letters go white-hot two at a time (38-41), all of them
//          through the white flash (42-44, the reel's 8-9: a negative, blown out, the word's glow grown over the whole
//          frame, the word still white beneath it, scripts/oracle3/post_oracle3.py), then plain white again two at a time (45-47)
//   55-99  the subtitle's words typed with a cursor over the interview: centred and pulling back (the reel's 19-27,
//          1.47x to 1.0x), the picture going soft with a faint lift (its 26-27), a cut to 2.1x on "of" (its 28, our 66),
//          the type then running past with the cursor on the reel's path across the frame, "all" and "time" typed on
//          the voice (76-89), held with the cursor until "The" (100; the voiceover's pause after "all time" is cut)
// "greatest" is drawn in post from layer "mask" (its white-hot letters' coverage in red, the plain ones' in green) over
// layer "photo" (the footage and the subtitle): the plain letters flat white, the hot ones burning; layer "full", the
// default, is the Studio preview with a CSS glow. The typing is drawn here, flat white like the reel's red type, in
// layers "photo" and "full" (its "mask" is empty).

const SHOTS: { from: number; seq: string; n: number }[] = [
  { from: 33, seq: "g_desk", n: 7 }, // at his desk: sharp for a frame, then whipped (34-39)
  { from: 40, seq: "g_lobby", n: 3 },
  { from: 42, seq: "g_stage", n: 3 }, // under the white flash: a negative, like the reel's flash shot
  { from: 45, seq: "g_lectern", n: 3 },
  { from: 47, seq: "g_close", n: 3 },
  { from: 49, seq: "g_behind", n: 6 }, // walking away, whipped
];

// the reel's frame for our time in 33-110: its 44 opening frames over our 52
const reelR = (t: number) => (t - G_START) / 1.1818;

const WORD = "greatest";
// the white flash (the reel's 8-9): the negative shot, the word's glow over the whole frame, the subtitle lost in it
const inFlash = (f: number) => f >= 42 && f <= 44;
// letters white-hot: two more each frame from 38, all of them through the flash, then plain again from the left
const hot = (i: number, f: number) => {
  if (f >= 38 && f <= 41) return i < 2 * (f - 37);
  if (inFlash(f)) return true;
  if (f >= 45 && f <= 47) return i >= 2 * (f - 44);
  return false;
};
// the Studio preview's stand-ins for the post glow and the flash's
const HOT_CSS = "0 0 6px #fff, 0 0 18px rgba(255,255,255,0.9), 0 0 50px rgba(255,255,255,0.7), 0 0 120px rgba(255,255,255,0.5)";
const CLOUD_CSS = "0 0 8px #fff, 0 0 60px rgba(255,255,255,0.6), 0 0 200px rgba(255,255,255,0.5), 0 0 600px rgba(255,255,255,0.5)";

const Footage: React.FC<{ src: string; style?: React.CSSProperties }> = ({ src, style }) => (
  <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover", ...style }} />
);

const BigWord: React.FC<{ f: number; layer: TitleLayer }> = ({ f, layer }) =>
  layer === "photo" ? null : (
    <div
      style={{
        position: "absolute",
        left: 0,
        width: 1920,
        top: 640 - 340 * 0.864,
        textAlign: "center",
        fontFamily: SANS,
        fontWeight: 500,
        fontSize: 340,
        lineHeight: 1,
        letterSpacing: "-0.04em",
        whiteSpace: "pre",
      }}
    >
      {WORD.split("").map((c, i) => {
        const h = hot(i, f);
        const color = layer === "mask" ? (h ? "#ff0000" : "#00ff00") : "#fff";
        return (
          <span key={i} style={{ color, textShadow: layer === "full" && h ? (inFlash(f) ? CLOUD_CSS : HOT_CSS) : undefined }}>
            {c}
          </span>
        );
      })}
    </div>
  );

const Subtitle: React.FC = () => (
  <div
    style={{
      position: "absolute",
      left: 0,
      width: 1920,
      top: 794 - 88 * 0.864,
      textAlign: "center",
      fontFamily: SANS,
      fontWeight: 300,
      fontSize: 88,
      lineHeight: 1,
      letterSpacing: "-0.03em",
      wordSpacing: "-0.12em",
      color: "rgb(204,204,202)",
      whiteSpace: "pre",
    }}
  >
    investor of all time
  </div>
);

// ---- the typing ----
const PHRASE = "investor of all time";
// Inter Display Regular at 230 px, tracking -0.02 em: the width of the first n characters (measured with the font)
const PREFIX = [0.0, 42.8, 164.0, 271.5, 385.7, 490.2, 559.4, 678.8, 748.3, 801.2, 922.9, 988.7, 1041.6, 1156.0, 1198.8, 1241.6, 1294.5, 1361.5, 1404.2, 1592.6, 1711.3];
const F = 230;
const CUR_GAP = 0.06 * F;
const CUR_W = 0.055 * F;
// characters on screen from each frame: the first version's (the reel's counts for "real estate crisis" scaled to our
// 20) up to "investor of " (67), then "all" and "time" on the voice (all 76-82, time 84-93)
const TYPED: [number, number][] = [[58, 1], [59, 4], [61, 6], [62, 7], [64, 8], [66, 10], [67, 12], [76, 13], [78, 14], [79, 15], [81, 16], [84, 17], [85, 18], [87, 19], [89, 20]];
const typedAt = (f: number) => {
  let n = 0;
  for (const [ff, c] of TYPED) if (f >= ff) n = c;
  return n;
};
const JUMP = 66;
// after the cut, where the cursor sits across the frame: the reel's 28-41 (fractions of the width) as the first version
// laid them over its 66-82 (reelR); WARP takes our frames to that version's (each letter where that version typed it),
// its drift after the last letter as slow as it was over the longer hold before the pause was cut (cut off at 100)
const CURSOR_X = [0.414, 0.481, 0.48, 0.562, 0.602, 0.622, 0.683, 0.683, 0.7625, 0.758, 0.753, 0.74, 0.727, 0.705];
const WARP: [number, number][] = [[66, 66], [67, 67], [76, 68.5], [78, 70], [79, 70.5], [81, 71], [84, 72], [85, 73], [87, 74], [89, 75], [92, 76], [110, 82]];
const warp = (t: number) => {
  if (t <= WARP[0][0]) return WARP[0][1];
  for (let k = 1; k < WARP.length; k++) {
    const [a, va] = WARP[k - 1];
    const [b, vb] = WARP[k];
    if (t <= b) return va + ((vb - va) * (t - a)) / (b - a);
  }
  return WARP[WARP.length - 1][1];
};
// the cursor: on while typing and held after it, off for the last frame before the cut, as the reel's after "crisis"
// (on for its 36-41, off at 42, cut at 43)
const cursorOn = (f: number) => f < B_CUT - 1;

const Typing: React.FC<{ t: number }> = ({ t }) => {
  // the typing and the cut step frame by frame, like the reel's; the pull-back and the cursor's path move smoothly
  // (at 60 fps too)
  const f = frameOf(t);
  const n = typedAt(f);
  const cut = f >= JUMP;
  const r = reelR(t);
  const s = cut ? 2.1 : lerp(1.47, 1.0, clamp01((r - 19) / 8));
  const size = F * s;
  const base = 540 + 0.258 * size;
  // the line's left edge: centred (with its cursor) before the cut, the cursor on the reel's path after it
  const left = cut ? table(CURSOR_X, 28, reelR(warp(t))) * 1920 - s * (PREFIX[n] + CUR_GAP) : 960 - (s * (PREFIX[n] + CUR_GAP + CUR_W)) / 2;
  // the picture: pulling back with the type, soft from the reel's 26, then 2.1x and very soft after the cut
  const bgBlur = cut ? 13 : 5 * clamp01((r - 26) / 1.2);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: bgBlur > 0.05 ? `blur(${bgBlur.toFixed(2)}px)` : undefined }}>
        <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: "46% 50%" }}>
          <Footage src={seq3("g_type", t - TYPE_START, 56)} />
        </AbsoluteFill>
      </AbsoluteFill>
      <div
        style={{
          position: "absolute",
          left,
          top: base - size * 0.864,
          fontFamily: SANS,
          fontWeight: 400,
          fontSize: size,
          lineHeight: 1,
          letterSpacing: "-0.02em",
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
  );
};

export const Greatest: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer = "full" }) => {
  const f = frameOf(t);
  if (f >= TYPE_START) {
    return layer === "mask" ? <AbsoluteFill style={{ backgroundColor: "#000" }} /> : <Typing t={t} />;
  }
  let shot = SHOTS[0];
  for (const sh of SHOTS) if (f >= sh.from) shot = sh;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {layer === "mask" ? null : (
        <>
          <Footage src={seq3(shot.seq, t - shot.from, shot.n)} />
          {inFlash(f) ? null : <Subtitle />}
        </>
      )}
      <BigWord f={f} layer={layer} />
    </AbsoluteFill>
  );
};
