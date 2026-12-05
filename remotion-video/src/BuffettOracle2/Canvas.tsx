import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { A_CUT, VO, ZOOM_AT, clamp01, frameOf, seq } from "./timing";
import { GlyphSet, fadeUp, flicker } from "./Type";
import { CAPTION_FONT } from "./fonts";

// A (frames 0-110): the reel's design canvas, measured on its frames 0-197.
// A light grey canvas; a card grows out of it with its guides and corner handles while a small black caption rides its
// top edge and a big black stamped word flickers on under it, rising as it settles ("Warren / BUFFETT"); a cut keeps the
// card and swaps the words, the new big word coming up out of a grey blur ("was the / GREATEST"); then the camera dives
// into the card (no ease-in, biggest step first, guides and handles a frame behind) and the footage holds full frame
// while a glowing word flickers on in the middle ("Investor"), replaced by a right-aligned pair of lines ("of All /
// Time"). The opening frames 0, 2 and 4 are inverted (INVERT_FRAMES, applied in the render's post pass).

// the card at rest, from the reel at 720p (x 358-922, y 158-560), scaled to 1080p
const CW = 846;
const CH = 603;
const CX = 960;
const CY = 538.5;
const CANVAS = "#e6e6e6";

// the card grows (the reel's 0-30, measured): s = 1 - 0.665 exp(-(f - 1) / 8.3); it is already there at a third of its
// size on the first frame and holds that size for a frame before growing (the reel's 0 and 1: 0.34, 0.355)
const growth = (t: number) => Math.min(1, 1 - 0.665 * Math.exp(-(Math.max(t, 1) - 1) / 8.3));
// the dive (the reel's 141-148: 1, 1.46, 1.79, 1.98, 2.10, 2.18, 2.24, 2.27): exponential ease-out, no ease-in,
// ending with the card's width just past the frame's
const dive = (t: number) => (t <= ZOOM_AT ? 1 : 1 + 1.33 * (1 - Math.exp(-(t - ZOOM_AT) / 2.3)));
const LAG = 1.1; // frames the guides and handles trail the dive by

const DASH_H = "repeating-linear-gradient(to right, rgba(0,0,0,0.78) 0 6px, rgba(0,0,0,0) 6px 11px)";
const DASH_V = "repeating-linear-gradient(to bottom, rgba(0,0,0,0.78) 0 6px, rgba(0,0,0,0) 6px 11px)";

const Caption: React.FC<{ words: { text: string; at: number }[]; baseline: number; t: number }> = ({ words, baseline, t }) => (
  <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
    <text x={960} y={baseline} textAnchor="middle" fontFamily={CAPTION_FONT} fontWeight={700} fontSize={120} letterSpacing={-2.5} fill="#111">
      {words.map((w, i) => (
        <tspan key={i} fillOpacity={fadeUp(t, w.at, 3)}>
          {(i ? " " : "") + w.text}
        </tspan>
      ))}
    </text>
  </svg>
);

export const Canvas: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  const g = growth(t);
  const s = g * dive(t); // the card
  const gs = g * dive(t - LAG); // the guides and handles
  const second = f >= A_CUT;
  const diving = f >= ZOOM_AT;

  // the card's footage: the two-shot while he talks with his hands, then (cut) the close-up it dives into
  const src = second ? seq("a_cu", f - A_CUT, 80) : seq("a_wide", f, 34);
  const w = CW * s;
  const h = CH * s;

  const top = CY - (CH * g) / 2; // the caption rides the card's top edge while it grows
  const gx0 = CX - (CW * gs) / 2;
  const gx1 = CX + (CW * gs) / 2;
  const gy0 = CY - (CH * gs) / 2;
  const gy1 = CY + (CH * gs) / 2;
  const handles: [number, number][] = [
    [CX - (CW / 2) * dive(t - LAG), gy0], // the reel's top-left handle sits ahead of the card, at its resting left edge
    [gx1, gy0],
    [gx0, gy1],
    [gx1, gy1],
  ];

  return (
    <AbsoluteFill style={{ backgroundColor: CANVAS, overflow: "hidden" }}>
      <div style={{ position: "absolute", left: CX - w / 2, top: CY - h / 2, width: w, height: h, overflow: "hidden" }}>
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: second ? "50% 50%" : "38% 50%" }} />
      </div>
      {/* the guides: thin dashed lines through the card's edges, across the whole frame */}
      {[gy0, gy1].map((y, i) => (
        <div key={`h${i}`} style={{ position: "absolute", left: 0, top: y - 0.75, width: 1920, height: 1.5, background: DASH_H }} />
      ))}
      {[gx0, gx1].map((x, i) => (
        <div key={`v${i}`} style={{ position: "absolute", left: x - 0.75, top: 0, width: 1.5, height: 1080, background: DASH_V }} />
      ))}
      {handles.map(([x, y], i) => (
        <div key={`k${i}`} style={{ position: "absolute", left: x - 5, top: y - 5, width: 10, height: 10, background: "#0b0b0b" }} />
      ))}

      {/* the words on the canvas: gone the moment the camera dives */}
      {!diving && !second ? (
        <>
          <Caption words={[{ text: "Warren", at: -2 }]} baseline={top - 16} t={t} /* on from the first frame, like the reel's "Do we" */ />
          <GlyphSet set="buffett" x={960} y={1008 + 63 * Math.exp(-Math.max(0, t - 12) / 7.5)} alpha={(i) => flicker(f, 12, 27, i, 3)} />
        </>
      ) : null}
      {!diving && second ? (
        <>
          <Caption words={[{ text: "was", at: VO.was }, { text: "the", at: VO.the }]} baseline={top - 16} t={t} />
          <GreatestWord t={t} />
        </>
      ) : null}

      {/* over the footage once the camera is in: the glowing word in the middle, then the right-aligned lines */}
      {diving ? (
        <>
          <GlyphSet
            set="investor"
            x={960}
            y={590}
            alpha={(i) => flicker(f, ZOOM_AT + 1, ZOOM_AT + 15, i, 7) * clamp01((VO.of1 + 1.5 - t) / 2)}
          />
          <GlyphSet set="alltime" x={1850} y={318} alpha={(i, wd) => fadeUp(t, [VO.of1, VO.all, VO.time][wd], 2)} />
        </>
      ) : null}
    </AbsoluteFill>
  );
};

// GREATEST comes up out of a pale blur in about eight frames, rising a little (the reel's CYNICISM, its 80-88)
const GreatestWord: React.FC<{ t: number }> = ({ t }) => {
  const p = clamp01((t - (VO.greatest - 1)) / 8);
  const e = 1 - (1 - p) * (1 - p);
  if (p <= 0) return null;
  return (
    <GlyphSet
      set="greatest"
      x={960}
      y={1008 + 12 * Math.exp(-Math.max(0, t - VO.greatest) / 4)}
      alpha={() => 0.18 + 0.82 * e}
      style={{ filter: e < 0.999 ? `blur(${((1 - e) * 11).toFixed(2)}px)` : undefined }}
    />
  );
};
