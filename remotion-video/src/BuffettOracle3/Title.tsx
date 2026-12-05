import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS, SERIF } from "./fonts";
import { clamp01, easeOut, frameOf, lerp, table } from "./timing";

// 0-32 "Warren Buffett": reel DgfQe49vPsF's "Ari Rastegar / American investor" card (its 551-577), at real time
// (its frame n = 551 + 0.7992 t), mirrored: the photo (Buffett in colour on the black-and-white vault, prepared by
// scripts/oracle3/prep_title.py) with Buffett on the right and the name on the left, glued to the photo while the
// whole card slides left and settles. Measured on the reel at 720p:
//   - the slide: the content's offset to the right, an ease-out with a long tail over its 26 frames;
//   - the zoom: 6 % larger until its 569, easing to 1.0 at its 577;
//   - the type: an italic serif (Instrument Serif Italic matches it), its first name smaller, the surname 1.2x, a small
//     tightly-tracked grotesk under them; light grey cores (~220 on a ~50 background) in a soft halo with a long tail;
//   - the entrance: the first name is a soft blurred bloom that flickers (its 555-559: 45, 62, 28, 40, 50 %), then
//     sharpens and brightens (its 560-566); the surname comes up as a soft glow from its 561 and is sharp by 566-569;
//     the subtitle fades in over its 558-568.
const DX = [353.0, 315.5, 279.6, 246.4, 216.4, 189.6, 165.5, 144.4, 125.1, 108.5, 93.8, 80.2, 68.2, 57.7, 48.4, 39.9, 32.6, 26.6, 20.8, 15.8, 11.6, 8.4, 5.6, 3.3, 1.8, 0.6, 0];
const SC = [1.0608, 1.0588, 1.0576, 1.0529, 1.0482, 1.0417, 1.0308, 1.0168, 1.0];

// the landed card: the photo 2490 px wide, its top on the frame's top, his face at x 0.605, y 0.32
const PHOTO = { left: -556, top: 0, width: 2490, height: Math.round((2490 * 1463) / 2600) };

// the name block, left-aligned, its right end ~0.04 W left of his face (the reel's "Rastegar" starts as far right of
// its man's face). Sizes from the reel: first-name caps 106 px, surname caps 127 px, subtitle caps 27 px.
const NAME_X = 500;
const WARREN = { x: NAME_X + 20, base: 449, size: 147 };
const BUFFETT = { x: NAME_X, base: 579, size: 176 };
const SUB = { x: NAME_X + 8, base: 621, size: 37 };

// the reel's halo: ~0.3 of the core's brightness right at the edge, half of that at ~25 px, a long faint tail
const GLOW =
  "0 0 3px rgba(255,255,255,0.42), 0 0 14px rgba(255,255,255,0.32), 0 0 34px rgba(255,255,255,0.24), 0 0 70px rgba(255,255,255,0.14)";
const CORE = "rgb(234,233,228)";

// "Warren": the reel's flicker on its 555-559 (our 5-10), then it sharpens and brightens
const WARREN_FLICKER: Record<number, number> = { 5: 0.45, 6: 0.62, 7: 0.28, 8: 0.4, 9: 0.45, 10: 0.5 };

const Word: React.FC<{
  text: string;
  x: number;
  base: number;
  size: number;
  family: string;
  weight?: number;
  italic?: boolean;
  opacity: number;
  blur: number;
  glow?: string;
  color?: string;
  tracking?: string;
  wordSpacing?: string;
}> = ({ text, x, base, size, family, weight = 400, italic, opacity, blur, glow = GLOW, color = CORE, tracking, wordSpacing }) => {
  if (opacity <= 0.003) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        // a line box exactly one em tall puts the baseline at (ascent - (ascent + descent - 1) / 2) em: place it on the
        // measured baseline instead with an explicit line-height of 1 and the font's own ascent (Instrument Serif
        // 0.99 / 0.31, Inter 0.969 / 0.241)
        top: base - size * (family === SERIF ? 0.99 - (0.99 + 0.31 - 1) / 2 : 0.969 - (0.969 + 0.241 - 1) / 2),
        fontFamily: family,
        fontWeight: weight,
        fontStyle: italic ? "italic" : "normal",
        fontSize: size,
        lineHeight: 1,
        whiteSpace: "pre",
        color,
        letterSpacing: tracking,
        wordSpacing,
        textShadow: glow,
        opacity,
        filter: blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : undefined,
      }}
    >
      {text}
    </div>
  );
};

export const Title: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  const n = 551 + 0.7992 * t;
  const dx = table(DX, 551, n) * 1.5;
  const s = n < 569 ? 1.06 : table(SC, 569, n);

  // first name: flicker, then from our 10 it sharpens and brightens to full by 19
  let wA = 0, wB = 0;
  if (f in WARREN_FLICKER) {
    wA = WARREN_FLICKER[f];
    wB = 9;
  } else if (f > 10) {
    const u = easeOut(clamp01((t - 10) / 9));
    wA = lerp(0.5, 1, u);
    wB = lerp(9, 0, u);
  }
  // surname: a soft glow from our 12.5, sharp by ~20
  const u2 = clamp01((t - 12.5) / 8.5);
  const bA = t < 12.5 ? 0 : lerp(0.32, 1, easeOut(u2));
  const bB = lerp(11, 0, easeOut(clamp01((t - 12.5) / 8)));
  const sA = clamp01((t - 9) / 12);

  return (
    <AbsoluteFill style={{ backgroundColor: "#111", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translateX(${dx}px) translate(960px, 540px) scale(${s}) translate(-960px, -540px)` }}>
        <Img src={staticFile("buffett_oracle3/title/buffett.jpg")} style={{ position: "absolute", ...PHOTO, maxWidth: "none" }} />
        <Word text="Warren" {...WARREN} family={SERIF} italic opacity={wA} blur={wB} />
        <Word text="Buffett" {...BUFFETT} family={SERIF} italic opacity={bA} blur={bB} />
        <Word
          text="American investor"
          {...SUB}
          family={SANS}
          weight={300}
          opacity={sA}
          blur={0}
          tracking="-0.045em"
          wordSpacing="-0.06em"
          glow="0 0 3px rgba(255,255,255,0.3), 0 0 16px rgba(255,255,255,0.18)"
          color="rgb(226,226,222)"
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
