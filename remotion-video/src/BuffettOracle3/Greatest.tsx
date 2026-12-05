import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS } from "./fonts";
import type { TitleLayer } from "./Title";
import { TYPE_START, clamp01, frameOf, seq3, seq3x2, table } from "./timing";

// 33-98 "was the greatest investor of all time": reel DgfQe49vPsF's opening (its 0-42) shot for shot, with Buffett in
// its pictures (Drive clips in the reel's airy black and white, scripts/oracle3/prep_footage.py, which bakes its whip
// pans), its red type in white, and every word on the voice:
//   33-44  "was the": the reel's small subtitle under where the big word goes, a word at a time (was 33, the 37), over
//          its first cuts: a shot held three frames then whip-panned away, twice (its 0-3)
//   45-63  "greatest", the reel's "2020": the whole word on with the voice; its letters go white-hot two at a time
//          (45-48, the reel's 4-7), the white flash (49-51, its 8-9, post_oracle3.py), then plain white again two at a
//          time (52-56, its 10-13); under it the reel's cuts, a frame each of two whips, two-frame shots, the flash's
//          busy shot, and its second whip pan (57-63, its 14-18)
//   64-98  "investor of all time" typed with a cursor on the voice's syllables, the reel's 19-42: the line centred and
//          pulling back (1.27x to 1x, slowing), the picture and type going soft (73-75, its 26-27), the jump to 2.1x
//          onto the cursor in the pause inside "investor" (76, its 28), the type then running off the left edge with
//          the cursor on the reel's own path across the frame, the picture far out of focus; the cursor gone on the
//          last frame (98, its 42), and a straight cut to the article (News.tsx)
// "greatest" is drawn in post from layer "mask" (the white-hot letters' coverage in red, the plain ones' in green) over
// layer "photo" (the footage and the subtitle), so the footage's halation never touches the plain letters: they stay
// flat, like the reel's red ones, and the hot ones burn; layer "full", the default, is the Studio preview with a CSS
// glow.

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

const WORD = "greatest";
export const WORD_FROM = 45; // the frames with "greatest" (drawn in post from layer "mask")
export const WORD_TO = 63;
// a letter white-hot at frame f (otherwise plain white): the reel's sweep over "2020" two letters a step
const COOL_FROM = [2, 4, 6, 6]; // 52-55: the letters already plain again, from the left
const hotAt = (i: number, f: number) => {
  if (f >= 45 && f <= 48) return i < 2 * (f - 44); // gr, grea, greate, greatest
  if (f >= 49 && f <= 51) return true; // the flash
  if (f >= 52 && f <= 55) return i >= COOL_FROM[f - 52];
  return false;
};

// the subtitle's words, on the voice
const SUB: [string, number][] = [
  ["was", 33],
  ["the", 37],
];

const Footage: React.FC<{ src: string; style?: React.CSSProperties }> = ({ src, style }) => (
  <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover", ...style }} />
);

// the reel's "2020 / realestatecrisis", measured at 1080p: a grotesk 0.59 W wide with its baseline at 640, a light
// grey subtitle 88 px high with its baseline at 794. "greatest" is set a fifth bigger than the reel's 340 px (0.7 W
// wide, by request), its x-height on the same centre line, the subtitle moved down clear of its "g"
const WORD_SIZE = 410;
const WORD_BASE = 650;
const wordStyle: React.CSSProperties = {
  position: "absolute",
  left: 0,
  width: 1920,
  top: WORD_BASE - WORD_SIZE * 0.864,
  textAlign: "center",
  fontFamily: SANS,
  fontWeight: 500,
  fontSize: WORD_SIZE,
  lineHeight: 1,
  letterSpacing: "-0.04em",
  whiteSpace: "pre",
};
const subStyle: React.CSSProperties = {
  position: "absolute",
  left: 0,
  width: 1920,
  top: 812 - 88 * 0.864,
  textAlign: "center",
  fontFamily: SANS,
  fontWeight: 300,
  fontSize: 88,
  lineHeight: 1,
  letterSpacing: "-0.03em",
  color: "rgb(214,214,212)",
  whiteSpace: "pre",
};
// the Studio preview's stand-in for the post glow
const HOT_CSS = "0 0 6px #fff, 0 0 18px rgba(255,255,255,0.9), 0 0 50px rgba(255,255,255,0.7), 0 0 120px rgba(255,255,255,0.5)";

const Subtitle: React.FC<{ f: number }> = ({ f }) => (
  <div style={subStyle}>
    {SUB.map(([w, from], i) => (
      <span key={w} style={{ opacity: f >= from ? 1 : 0 }}>
        {i ? " " : ""}
        {w}
      </span>
    ))}
  </div>
);

// layer "photo": no letters (post draws them); "mask": the white-hot letters red, the plain ones green; "full": both,
// with a CSS glow on the hot ones (the Studio preview)
const BigWord: React.FC<{ f: number; layer: TitleLayer }> = ({ f, layer }) =>
  layer === "photo" || f < WORD_FROM ? null : (
    <div style={wordStyle}>
      {WORD.split("").map((c, i) => {
        const hot = hotAt(i, f);
        const color = layer === "mask" ? (hot ? "#ff0000" : "#00ff00") : "#fff";
        return (
          <span key={i} style={{ color, textShadow: layer === "full" && hot ? HOT_CSS : undefined }}>
            {c}
          </span>
        );
      })}
    </div>
  );

// ---- the typing ----
const PHRASE = "investor of all time";
// Inter Display Regular at 230 px, tracking -0.02 em: the width of the first n characters (measured with the font)
const PREFIX = [0.0, 42.8, 164.0, 271.5, 385.7, 490.2, 559.4, 678.8, 748.3, 801.2, 922.9, 988.7, 1041.6, 1156.0, 1198.8, 1241.6, 1294.5, 1361.5, 1404.2, 1592.6, 1711.3];
const F = 230; // the type's size at the end of the pull-back (page px)
const CUR_GAP = 0.06 * F;
const CUR_W = 0.055 * F;
// characters on screen from each frame, on the voice: in (63-67), ves (69-71), the pause (74-75), tor (76-82),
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
const JUMP = 76; // the reel's 28
const CURSOR_OFF = 98; // the reel's 42
// the pull-back: 1.27x to 1x over 64-75, slowing (the reel's 0.955 ... 0.983 a frame at 24 fps)
const PULL = Math.log(1.27);
const Q = 0.9;
const pullAt = (t: number) => {
  const k = Math.min(11, Math.max(0, t - TYPE_START));
  return Math.exp((PULL * (Math.pow(Q, k) - Math.pow(Q, 11))) / (1 - Math.pow(Q, 11)));
};
const JUMP_SCALE = 2.1;
// after the jump, where the cursor sits across the frame on the reel's 28-41 (fractions of the width), spread over
// our 76-97
const CURSOR_X = [0.414, 0.481, 0.48, 0.562, 0.602, 0.622, 0.683, 0.683, 0.7625, 0.758, 0.753, 0.74, 0.727, 0.705];
const cursorX = (t: number) => table(CURSOR_X, 0, ((t - JUMP) * (CURSOR_X.length - 1)) / (97 - JUMP)) * 1920;

const Typing: React.FC<{ t: number }> = ({ t }) => {
  // the reel's typing steps frame by frame; its pull-back and the cursor's path move smoothly (at 60 fps too)
  const f = frameOf(t);
  const n = typedAt(f);
  const jumped = f >= JUMP;
  const s = jumped ? JUMP_SCALE : pullAt(t);
  const size = F * s;
  const left = jumped ? cursorX(t) - s * (PREFIX[n] + CUR_GAP) : 960 - (s * (PREFIX[n] + CUR_GAP + CUR_W)) / 2;
  const base = 540 + 0.258 * size;
  // the picture: pulling back with the type and going soft (the reel's 26-27), then 2.1x and far out of focus
  const bgBlur = jumped ? 13 : 5 * clamp01((t - 73.25) / 1.25);
  const typeBlur = jumped ? 0 : 2 * clamp01((t - 73.5) / 1);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: bgBlur > 0.05 ? `blur(${bgBlur.toFixed(2)}px)` : undefined }}>
        <AbsoluteFill style={{ transform: `scale(${s})`, transformOrigin: jumped ? "46% 50%" : "50% 50%" }}>
          <Footage src={seq3("g_i", t - TYPE_START, 35)} />
        </AbsoluteFill>
      </AbsoluteFill>
      <AbsoluteFill style={{ filter: typeBlur > 0.05 ? `blur(${typeBlur.toFixed(2)}px)` : undefined }}>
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
        {f < CURSOR_OFF ? (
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
  for (const s of SHOTS) if (f >= s.from) shot = s;
  const src = shot.x2 ? seq3x2(shot.seq, t - shot.from, shot.n) : seq3(shot.seq, t - shot.from, shot.n);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {layer === "mask" ? null : (
        <>
          <Footage src={src} />
          <Subtitle f={f} />
        </>
      )}
      <BigWord f={f} layer={layer} />
    </AbsoluteFill>
  );
};
