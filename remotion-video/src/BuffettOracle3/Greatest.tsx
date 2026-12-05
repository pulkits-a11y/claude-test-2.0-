import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS } from "./fonts";
import { G_START, TYPE_START, clamp01, frameOf, lerp, reelR, seq3, table } from "./timing";

// 33-83 "was the greatest investor": reel DgfQe49vPsF's opening (its 0-42) with Buffett in its pictures (all Drive
// clips, black and white, scripts/oracle3/prep_footage.py; its two whip pans are baked there).
//   33-54  the big red word over fast cuts, measured on the reel's "2020 / realestatecrisis": the word 0.59 W wide in
//          the middle, red #CF0008, a small light grey subtitle under it; its letters go white-hot with a bloom two at
//          a time (our 38-41), the white flash (42-44, scripts/oracle3/post_oracle3.py), then back to red two at a
//          time (45-48)
//   55-83  the subtitle's words typed in red with a cursor over the interview: centred and pulling back (the reel's
//          19-27, 1.47x to 1.0x), the picture going soft from its 26, a jump to 2.1x (its 28, our 66), the type then
//          running past with the cursor on the reel's own path across the frame, and a whip away to the left (its 41-42)
const RED = "#CF0008";

const SHOTS: { from: number; seq: string; n: number }[] = [
  { from: 33, seq: "g_desk", n: 7 }, // at his desk: sharp for a frame, then whipped (34-39)
  { from: 40, seq: "g_lobby", n: 3 },
  { from: 42, seq: "g_stage", n: 3 }, // under the white flash
  { from: 45, seq: "g_lectern", n: 3 },
  { from: 47, seq: "g_close", n: 3 },
  { from: 49, seq: "g_behind", n: 6 }, // walking away, whipped
];

const WORD = "greatest";
// letters white-hot: two more each frame from 38, all of them through the flash, then back to red from the left
const hot = (i: number, f: number) => {
  if (f >= 38 && f <= 41) return i < 2 * (f - 37);
  if (f >= 42 && f <= 44) return true;
  if (f >= 45 && f <= 47) return i >= 2 * (f - 44);
  return false;
};
const HOT_GLOW = "0 0 4px #fff, 0 0 12px rgba(255,255,255,0.95), 0 0 30px rgba(255,255,255,0.8)";
// the reel's white-hot letters bloom far past their edges (its 4-7: the background ~80 levels brighter right by the
// letters, still ~40 brighter 300 px away at our size): blurred copies of the hot letters, screened under the word
const BLOOM: [number, number][] = [
  [16, 0.95],
  [45, 0.85],
  [110, 0.8],
  [220, 0.7],
];

const Footage: React.FC<{ src: string; style?: React.CSSProperties }> = ({ src, style }) => (
  <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover", ...style }} />
);

const wordStyle: React.CSSProperties = {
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
};

const BigWord: React.FC<{ f: number }> = ({ f }) => (
  <>
    {WORD.split("").some((_, i) => hot(i, f))
      ? BLOOM.map(([r, o]) => (
          <div key={r} style={{ ...wordStyle, filter: `blur(${r}px)`, opacity: o, mixBlendMode: "screen" }}>
            {WORD.split("").map((c, i) => (
              <span key={i} style={{ color: hot(i, f) ? "#fff" : "transparent" }}>
                {c}
              </span>
            ))}
          </div>
        ))
      : null}
    <div style={wordStyle}>
      {WORD.split("").map((c, i) => {
        const h = hot(i, f);
        return (
          <span key={i} style={{ color: h ? "#fff" : RED, textShadow: h ? HOT_GLOW : undefined }}>
            {c}
          </span>
        );
      })}
    </div>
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
  </>
);

// ---- the typing ----
const PHRASE = "investor of all time";
// Inter Display Regular at 230 px, tracking -0.02 em: the width of the first n characters (measured with the font)
const PREFIX = [0.0, 42.8, 164.0, 271.5, 385.7, 490.2, 559.4, 678.8, 748.3, 801.2, 922.9, 988.7, 1041.6, 1156.0, 1198.8, 1241.6, 1294.5, 1361.5, 1404.2, 1592.6, 1711.3];
const F = 230;
const CUR_GAP = 0.06 * F;
const CUR_W = 0.055 * F;
// characters on screen from each of our frames: the reel's counts for "real estate crisis" scaled to our 20
const TYPED: [number, number][] = [[58, 1], [59, 4], [61, 6], [62, 7], [64, 8], [66, 10], [67, 12], [70, 14], [71, 16], [72, 17], [73, 18], [75, 20]];
const typedAt = (f: number) => {
  let n = 0;
  for (const [ff, c] of TYPED) if (f >= ff) n = c;
  return n;
};
const JUMP = 66;
// after the jump, where the cursor sits across the frame on the reel's frames 28-41 (fractions of the width)
const CURSOR_X = [0.414, 0.481, 0.48, 0.562, 0.602, 0.622, 0.683, 0.683, 0.7625, 0.758, 0.753, 0.74, 0.727, 0.705];
// the whip away: how far everything has gone left (px), our 81-84
const WHIP = [0, 40, 360, 1150, 2200];

const scaleAt = (f: number) => {
  if (f >= JUMP) return 2.1;
  const r = reelR(f);
  return lerp(1.47, 1.0, clamp01((r - 19) / 8));
};

// the type's left edge on screen at an integer frame
const textLeftAt = (f: number) => {
  const n = typedAt(f);
  const s = scaleAt(f);
  if (f < JUMP) return 960 - (s * (PREFIX[n] + CUR_GAP + CUR_W)) / 2;
  const cx = table(CURSOR_X, 28, reelR(f)) * 1920;
  return cx - s * (PREFIX[n] + CUR_GAP);
};

const Typing: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  const n = typedAt(f);
  // the reel's typing frames are crisp: the type and its scale step frame by frame; only the whip away (81-83)
  // moves inside a frame, for its motion blur
  const s = scaleAt(f);
  const whip = table(WHIP, 81, t);
  const left = textLeftAt(f) - whip;
  const size = F * s;
  const base = 540 + 0.258 * size;
  const r = reelR(f);
  // the picture: pulling back with the type, soft from the reel's 26, then 2.1x and very soft after the jump
  const bgScale = f >= JUMP ? 2.1 : s;
  const bgBlur = f >= JUMP ? 13 : 5 * clamp01((r - 26) / 1.2);
  const cursorOn = f <= 82;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: bgBlur > 0.05 ? `blur(${bgBlur.toFixed(2)}px)` : undefined }}>
        <AbsoluteFill style={{ transform: `translateX(${-whip}px) scale(${bgScale})`, transformOrigin: "46% 50%" }}>
          <Footage src={seq3("g_type", f - TYPE_START, 32)} />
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
          color: RED,
          whiteSpace: "pre",
        }}
      >
        {PHRASE.slice(0, n)}
      </div>
      {cursorOn ? (
        <div
          style={{
            position: "absolute",
            left: left + s * (PREFIX[n] + CUR_GAP),
            top: base - 0.8 * size,
            width: CUR_W * s,
            height: 0.95 * size,
            background: RED,
          }}
        />
      ) : null}
    </AbsoluteFill>
  );
};

export const Greatest: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  if (f >= TYPE_START) return <Typing t={t} />;
  let shot = SHOTS[0];
  for (const s of SHOTS) if (f >= s.from) shot = s;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <Footage src={seq3(shot.seq, f - shot.from, shot.n)} />
      <BigWord f={f} />
    </AbsoluteFill>
  );
};

export { G_START };
