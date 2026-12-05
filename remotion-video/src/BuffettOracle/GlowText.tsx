import React from "react";
import { staticFile } from "remotion";
import { clamp01, easeOut } from "./timing";
import { GLOW_FONT } from "./fonts";

// The reel's caption look: a heavy rounded sans in white, a soft white halo that sits only OUTSIDE the letters,
// and a worn-print speckle that punches small holes through the letters so the picture shows through.
const NUNITO = GLOW_FONT;

// one SVG filter for every glowing word: blur the letter shapes, cut the letters out of the blur, tint it white
export const GlowDefs: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      <filter id="boGlow" x="-40%" y="-80%" width="180%" height="260%" colorInterpolationFilters="sRGB">
        <feGaussianBlur in="SourceAlpha" stdDeviation="6" result="b1" />
        <feGaussianBlur in="SourceAlpha" stdDeviation="20" result="b2" />
        <feComponentTransfer in="b1" result="b1s">
          <feFuncA type="linear" slope="1.5" />
        </feComponentTransfer>
        <feComponentTransfer in="b2" result="b2s">
          <feFuncA type="linear" slope="0.75" />
        </feComponentTransfer>
        <feMerge result="halo0">
          <feMergeNode in="b2s" />
          <feMergeNode in="b1s" />
        </feMerge>
        <feComposite in="halo0" in2="SourceAlpha" operator="out" result="halo" />
        <feFlood floodColor="#ffffff" result="white" />
        <feComposite in="white" in2="halo" operator="in" result="glow" />
        <feMerge>
          <feMergeNode in="glow" />
          <feMergeNode in="SourceGraphic" />
        </feMerge>
      </filter>
    </defs>
  </svg>
);

export type GlowWord = { text: string; at: number };

// one word: fades and sharpens in over 4 frames from its voiceover onset (the reel's blur-in), holding its place before
export const Word: React.FC<{ w: GlowWord; t: number; size: number; gap?: number }> = ({ w, t, size, gap = 0.26 }) => {
  const p = easeOut(clamp01((t - w.at + 0.5) / 4));
  return (
    <span
      style={{
        display: "inline-block",
        opacity: p,
        filter: p >= 1 ? "url(#boGlow)" : `url(#boGlow) blur(${((1 - p) * 14).toFixed(2)}px)`,
        scale: (1.08 - 0.08 * p).toFixed(4),
        WebkitMaskImage: `url(${staticFile("buffett/tex/speckle.png")})`,
        maskImage: `url(${staticFile("buffett/tex/speckle.png")})`,
        WebkitMaskSize: `${Math.round(size * 3.2)}px`,
        maskSize: `${Math.round(size * 3.2)}px`,
        WebkitMaskRepeat: "repeat",
        maskRepeat: "repeat",
        // the mask must not clip the halo: pad the box so the glow has room inside it
        padding: "0.35em 0.3em",
        margin: `-0.35em ${(gap - 0.3).toFixed(3)}em -0.35em -0.3em`,
      }}
    >
      {w.text}
    </span>
  );
};

// lines of glowing words, each word revealed at its own frame
export const GlowLines: React.FC<{ lines: GlowWord[][]; t: number; size: number; align: "left" | "right" | "center"; lineHeight?: number }> = ({ lines, t, size, align, lineHeight = 0.98 }) => (
  <div style={{ fontFamily: NUNITO, fontWeight: 900, fontSize: size, lineHeight, color: "#ffffff", textAlign: align, letterSpacing: "-0.012em", whiteSpace: "nowrap" }}>
    {lines.map((line, i) => (
      <div key={i}>
        {line.map((w, k) => (
          <Word key={k} w={w} t={t} size={size} gap={k === line.length - 1 ? 0 : 0.24} />
        ))}
      </div>
    ))}
  </div>
);

// a word assembled from letters that flicker on in a scattered order (the reel's "Participate" build)
export const FlickerWord: React.FC<{ text: string; t: number; start: number; end: number; size: number; seed: number }> = ({ text, t, start, end, size, seed }) => {
  const letters = text.split("");
  return (
    <div style={{ fontFamily: NUNITO, fontWeight: 900, fontSize: size, lineHeight: 1, color: "#ffffff", whiteSpace: "nowrap", letterSpacing: "-0.01em" }}>
      {letters.map((ch, i) => {
        const h = (n: number) => {
          const x = Math.sin((i + 1) * 91.7 + n * 12.9898 + seed * 7.3) * 43758.5453;
          return x - Math.floor(x);
        };
        const lock = start + 3 + h(0.5) * (end - start - 3); // from here the letter stays on
        const f = Math.floor(t + 0.5);
        const ramp = clamp01((f - start) / (end - start));
        const on = f >= lock || (f >= start && h(f) < 0.18 + 0.6 * ramp);
        return (
          <span
            key={i}
            style={{
              display: "inline-block",
              opacity: on ? 1 : 0,
              filter: "url(#boGlow)",
              WebkitMaskImage: `url(${staticFile("buffett/tex/speckle.png")})`,
              maskImage: `url(${staticFile("buffett/tex/speckle.png")})`,
              WebkitMaskSize: `${Math.round(size * 3.2)}px`,
              maskSize: `${Math.round(size * 3.2)}px`,
              padding: "0.35em 0.12em",
              margin: "-0.35em -0.12em",
            }}
          >
            {ch}
          </span>
        );
      })}
    </div>
  );
};
