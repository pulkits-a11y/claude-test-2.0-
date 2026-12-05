import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { SANS, SERIF } from "./fonts";
import { frameOf, table } from "./timing";
import T from "./title.json";

// 0-32 "Warren Buffett": reel DgfQe49vPsF's "Ari Rastegar / American investor" card (its 551-577), mirrored: the photo
// (Buffett in colour on the black-and-white vault, scripts/oracle3/prep_title.py) with Buffett on the right and the name
// on the left. Everything is measured frame by frame on the reel (the numbers are in title.json):
//   - our frame f shows the reel's frame round(551 + 0.7992 f): the card holds on the reel's own 24 fps frames, with no
//     motion blur anywhere (the reel's slide is as sharp at 37 px a frame as at rest), so it steps like the reel;
//   - the card slides left and settles while its 6 % zoom eases out; the words ride on it;
//   - the words come one after another, 3 reel frames apart: "Warren" (555), "American investor" (558), "Buffett" (561).
//     Each slides in on its own from 33 px (720p) to the right with the same ease-out and fades in by steps: "Warren"
//     flashes in see-through with a bright glow round its outline, brighter on the next frame, dips, then fills;
//     the subtitle is half on and then on; "Buffett" comes up see-through and fills over 8 frames while its glow grows;
//   - the glow is a wide white halo (a sum of Gaussians, title.json) that lifts the dark vault round the words.
// The final render draws the glow in post (scripts/oracle3/post_oracle3.py) from two passes of this card: layer "photo"
// (the card without the words) and layer "mask" (each word's coverage in its own channel: Warren red, Buffett green,
// the subtitle blue). Layer "full", the default, is the Studio preview: the words with their fades and a CSS glow.
export type TitleLayer = "full" | "photo" | "mask";

export const reelFrame = (f: number) => Math.round(T.reel.first + T.reel.perFrame * f);

const at = (v: readonly number[], k: number) => v[Math.min(Math.max(k, 0), v.length - 1)];

// the landed card: the photo 2490 px wide, its top on the frame's top, his face at x 0.605, y 0.32
const PHOTO = { left: -556, top: 0, width: 2490, height: Math.round((2490 * 1463) / 2600) };

// the name block, left-aligned, its right end ~0.04 W left of his face (the reel's "Rastegar" starts as far right of
// its man's face). Cap heights from the reel: first name 105 px, surname 130 px, subtitle 27 px (at 1080p).
const NAME_X = 460;
type WordKey = "warren" | "buffett" | "subtitle";
const WORDS: {
  key: WordKey;
  text: string;
  x: number;
  base: number;
  size: number;
  family: string;
  italic: boolean;
  weight: number;
  tracking?: string;
  wordSpacing?: string;
  mask: string;
}[] = [
  { key: "warren", text: "Warren", x: NAME_X + 20, base: 449, size: 147, family: SERIF, italic: true, weight: 400, mask: "#ff0000" },
  { key: "subtitle", text: "American investor", x: NAME_X + 8, base: 621, size: 37, family: SANS, italic: false, weight: 300, tracking: "-0.045em", wordSpacing: "-0.06em", mask: "#0000ff" },
  { key: "buffett", text: "Buffett", x: NAME_X, base: 579, size: 176, family: SERIF, italic: true, weight: 400, mask: "#00ff00" },
];

// a line box exactly one em tall puts the baseline at (ascent - (ascent + descent - 1) / 2) em: place it on the
// measured baseline with the font's own ascent (Instrument Serif 0.99 / 0.31, Inter 0.969 / 0.241)
const topOf = (base: number, size: number, family: string) =>
  base - size * (family === SERIF ? 0.99 - (0.99 + 0.31 - 1) / 2 : 0.969 - (0.969 + 0.241 - 1) / 2);

// the Studio preview's stand-in for the post glow, scaled by the word's glow strength
const cssGlow = (g: number) =>
  [
    [3, 0.4],
    [12, 0.3],
    [40, 0.22],
    [110, 0.16],
  ]
    .map(([r, a]) => `0 0 ${r}px rgba(255,255,255,${Math.min(1, a * g).toFixed(3)})`)
    .join(", ");

export const Title: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer = "full" }) => {
  const n = reelFrame(frameOf(t));
  const dx = table(T.card.dx720, T.reel.first, n) * 1.5;
  // the reel eases its card out by 6 % once the words are on (its 569-577); here the card holds its scale and cuts
  // straight to "was the" (T.card.scale is kept in title.json for reference)
  const s = T.card.scaleBefore;
  const mask = layer === "mask";

  return (
    <AbsoluteFill style={{ backgroundColor: mask ? "#000" : "#111", overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `translateX(${dx}px) translate(960px, 540px) scale(${s}) translate(-960px, -540px)` }}>
        {mask ? null : (
          <Img src={staticFile("buffett_oracle3/title/buffett.jpg")} style={{ position: "absolute", ...PHOTO, maxWidth: "none" }} />
        )}
        {layer === "photo"
          ? null
          : WORDS.map((w) => {
              const tw = T.words[w.key];
              const k = n - tw.start;
              if (k < 0) return null;
              const fill = at(tw.fill, k);
              const glow = tw.glow ? at(tw.glow, k) : fill;
              const c = Math.round(255 * tw.core);
              return (
                <div
                  key={w.key}
                  style={{
                    position: "absolute",
                    left: w.x + at(T.slide720, k) * 1.5,
                    top: topOf(w.base, w.size, w.family),
                    fontFamily: w.family,
                    fontWeight: w.weight,
                    fontStyle: w.italic ? "italic" : "normal",
                    fontSize: w.size,
                    lineHeight: 1,
                    whiteSpace: "pre",
                    letterSpacing: w.tracking,
                    wordSpacing: w.wordSpacing,
                    color: mask ? w.mask : `rgb(${c},${c},${c})`,
                    mixBlendMode: mask ? "screen" : undefined,
                    opacity: mask ? 1 : fill,
                    textShadow: mask ? undefined : cssGlow(glow * tw.gain * 0.75),
                  }}
                >
                  {w.text}
                </div>
              );
            })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
