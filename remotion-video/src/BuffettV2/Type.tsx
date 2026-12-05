import React from "react";
import { AbsoluteFill } from "remotion";
import { W, clamp01 } from "./timing";
import { SATOSHI } from "./fonts";

// The reel's type, measured off its frames: Satoshi Medium in warm cream, 71 px for lines (cap centre at 0.5 of the
// frame), 148 px on the loops card, 42 px inside the corner marks, ~276 px for the big type. Every new word lands hot:
// out of focus and a little whiter, over its own wide light (screened, so it brightens toward the reel's cream white
// without clipping into a hard outline), and sharpens over ~6 frames. On the loops card and on the streaking word that
// light is a bright cloud held for 2-3 frames; one word lands smeared sideways instead. At a cut the line re-lays itself
// out (it is set as the whole sentence, unspoken words invisible); words leave left to right in ~3-frame fades.
export const CREAM = "rgb(241,236,224)";
const GLOW = "rgb(255,249,237)";
const HOT = "rgb(255,251,243)";

// Satoshi's metrics with line-height 1em: baseline 0.885 em below the box top, cap centre 0.5235 em
export const capCentreTop = (y: number, size: number) => y - 0.5235 * size;
export const baselineTop = (y: number, size: number) => y - 0.885 * size;

// `cloud`: the patch of light some words throw around themselves in the reel (on the loops card, and the streaking word):
// `amp` is its peak (alpha of warm white, added), held for `hold` frames, gone `fall` frames later
export type Cloud = { amp: number; hold: number; fall: number; sy?: number; sxL?: number; sxR?: number; pad?: number; padT?: number; padB?: number };
export type W2 = { text: string; at: number; fx?: "glow" | "smear" | "none"; out?: number; tau?: number; cloud?: Cloud };

const smoothstep = (x: number) => {
  const c = clamp01(x);
  return c * c * (3 - 2 * c);
};
export const holdFall = (a: number, hold: number, fall: number) => 1 - smoothstep((a - hold) / fall);
// normal CDF (Abramowitz-Stegun erf), for the cloud's soft edges
const PHI = (z: number) => {
  const x = Math.abs(z) / Math.SQRT2;
  const k = 1 / (1 + 0.3275911 * x);
  const e = 1 - ((((1.061405429 * k - 1.453152027) * k + 1.421413741) * k - 0.284496736) * k + 0.254829592) * k * Math.exp(-x * x);
  return 0.5 * (1 + Math.sign(z) * e);
};

// The cloud, measured on the reel's "never"/"been" (loops card) and "Faster": a lit box around the word's ink (ascender
// top to baseline, padded by padT/padB above and below and pad at the sides) seen through a Gaussian blur (sy vertically;
// sxL/sxR at the two ends, the streaking word trailing a longer tail to the right), so it is flat and bright on the word
// and falls off over ~0.4-0.8 em. Screened over the frame. Drawn with gradients (exact, no blur filter); two nested masks
// give the two ends.
const CLOUD_RGB = "255,246,228";
const ASC = 0.165; // ascender/cap top, em below the line box top (line-height 1)
const BASE = 0.885; // baseline
const LightCloud: React.FC<{ c: Cloud; amp: number }> = ({ c, amp }) => {
  const { sy = 0.6, sxL = 0.6, sxR = 0.6, pad = 0.15, padT = 0.3, padB = 0.3 } = c;
  const y0 = ASC - padT;
  const y1 = BASE + padB;
  const top = y0 - 3 * sy;
  const h = y1 - y0 + 6 * sy;
  const v = Array.from({ length: 33 }, (_, i) => {
    const y = top + (h * i) / 32;
    const a = amp * (PHI((y - y0) / sy) - PHI((y - y1) / sy));
    return `rgba(${CLOUD_RGB},${a.toFixed(4)}) ${((i / 32) * 100).toFixed(2)}%`;
  }).join(", ");
  const ramp = (s: number, dir: "right" | "left") =>
    `linear-gradient(to ${dir}, ${Array.from({ length: 13 }, (_, i) => {
      const u = (6 * s * i) / 12;
      return `rgba(0,0,0,${PHI((u - 3 * s) / s).toFixed(4)}) ${u.toFixed(3)}em`;
    }).join(", ")}, #000 ${(6 * s).toFixed(3)}em)`;
  const mL = ramp(sxL, "right");
  const mR = ramp(sxR, "left");
  return (
    <span aria-hidden style={{ position: "absolute", left: `${-(pad + 3 * sxL)}em`, right: `${-(pad + 3 * sxR)}em`, top: `${top}em`, height: `${h}em`, mixBlendMode: "screen", WebkitMaskImage: mL, maskImage: mL }}>
      <span style={{ position: "absolute", inset: 0, background: `linear-gradient(to bottom, ${v})`, WebkitMaskImage: mR, maskImage: mR }} />
    </span>
  );
};

const rgbOf = (c: string) => (c.match(/[\d.]+/g) ?? ["0", "0", "0"]).slice(0, 3).map(Number);
const mixRgb = (a: string, b: string, x: number) => {
  const A = rgbOf(a);
  const B = rgbOf(b);
  return `rgb(${A.map((v, i) => Math.round(v + (B[i] - v) * x)).join(",")})`;
};

// blurred copies that add light, screened over the frame (they brighten toward white without clipping, so the letters
// on top stay readable inside their own light, as in the reel). Fitted on the reel's landing words, almost all of the
// glow is wide (sigma 0.2-1.4 em): no tight halo, which reads as a fat bubble outline.
const GLOW_LAYERS: [number, number][] = [
  [4, 0.8],
  [12, 0.8],
  [30, 0.8],
  [55, 0.7],
  [100, 0.5],
];
export const glowLayers = (text: React.ReactNode, g: number, k: number, key = "g") =>
  g > 0.004
    ? GLOW_LAYERS.map(([r, m], i) => (
        <span
          key={`${key}${i}`}
          aria-hidden
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            whiteSpace: "pre",
            color: GLOW,
            filter: `blur(${(r * k).toFixed(2)}px)`,
            opacity: Math.min(1, g * m),
            mixBlendMode: "screen",
          }}
        >
          {text}
        </span>
      ))
    : null;

// the word itself while hot: out of focus and a little whiter (the reel's landing words go soft, not bold), drawn over its light
export const coreStyle = (hot: number, k: number, color: string): React.CSSProperties => ({
  position: "relative",
  color: hot > 0.02 ? mixRgb(color, HOT, 0.8 * hot) : color,
  filter: hot > 0.02 ? `blur(${((0.3 + 3.6 * hot) * Math.pow(k, 0.25)).toFixed(2)}px)` : undefined,
});
const hotOf = (g: number) => clamp01((g - 0.25) / 0.75);

let smearId = 0;

export const GlowWord: React.FC<{ w: W2; t: number; size: number; flare?: number; dim?: number; color?: string }> = ({ w, t, size, flare = 0, dim = 1, color = CREAM }) => {
  const f = Math.round(t);
  if (f < w.at) return <span style={{ opacity: 0 }}>{w.text}</span>; // keeps the line's layout
  const a = Math.max(0, t - w.at);
  const out = w.out === undefined ? 1 : 1 - clamp01((t - w.out) / 3);
  if (out <= 0) return <span style={{ opacity: 0 }}>{w.text}</span>;
  const fx = w.fx ?? "glow";
  const k = size / 71;
  // a smeared word lands as if whipped in sideways (the reel's "Faster"): the glowing word itself blurred along the line,
  // held soft for ~3 frames under its cloud, then sharpening
  const smear = fx === "smear" ? holdFall(a, w.cloud?.hold ?? 3, w.cloud?.fall ?? 4) : 0;
  const g = Math.max(fx === "none" ? 0 : Math.exp(-a / (w.tau ?? (fx === "smear" ? 5 : 3.2))), 0.95 * smear, flare);
  const cloud = w.cloud ? w.cloud.amp * holdFall(a, w.cloud.hold, w.cloud.fall) : 0;
  const id = `smear${smearId++}`;
  const sx = 5 * smear * k;
  return (
    <span style={{ position: "relative", display: "inline-block", opacity: out }}>
      {cloud > 0.004 && w.cloud ? <LightCloud c={w.cloud} amp={cloud} /> : null}
      {smear > 0.02 ? (
        <svg width={0} height={0} style={{ position: "absolute" }}>
          <filter id={id} x="-60%" y="-60%" width="220%" height="220%">
            <feGaussianBlur stdDeviation={`${sx.toFixed(2)} ${(0.4 * k + 0.9 * smear * k).toFixed(2)}`} />
          </filter>
        </svg>
      ) : null}
      <span style={{ position: "relative", display: "inline-block", filter: smear > 0.02 ? `url(#${id})` : undefined }}>
        {/* the small patch of light a hot word throws around itself (words without a cloud) */}
        {g > 0.05 && !w.cloud ? (
          <span
            aria-hidden
            style={{
              position: "absolute",
              left: "-0.75em",
              right: "-0.75em",
              top: "-0.33em",
              height: "1.7em",
              background: "radial-gradient(ellipse 50% 50% at 50% 50%, rgba(255,246,228,0.5) 0%, rgba(255,246,228,0.22) 45%, rgba(255,246,228,0) 100%)",
              filter: `blur(${(10 * k).toFixed(1)}px)`,
              opacity: Math.min(1, g * g * 0.9),
              mixBlendMode: "screen",
            }}
          />
        ) : null}
        {glowLayers(w.text, g, k)}
        <span style={{ ...coreStyle(hotOf(g), k, color), opacity: dim }}>{w.text}</span>
      </span>
    </span>
  );
};

// one line of words; `x` (left edge) or centred; `y` is the cap centre unless `baseline` is given
export const Line: React.FC<{ words: W2[]; t: number; size: number; x?: number; y?: number; baseline?: number; flare?: number; dim?: number; color?: string }> = ({ words, t, size, x, y = W / 2, baseline, flare, dim, color }) => {
  const top = baseline !== undefined ? baselineTop(baseline, size) : capCentreTop(y, size);
  return (
    <div
      style={{
        position: "absolute",
        top,
        left: x ?? 0,
        right: x === undefined ? 0 : undefined,
        textAlign: x === undefined ? "center" : "left",
        fontFamily: SATOSHI,
        fontWeight: 500,
        fontSize: size,
        lineHeight: 1,
        whiteSpace: "pre",
        letterSpacing: "-0.005em",
      }}
    >
      {words.map((w, i) => (
        <React.Fragment key={i}>
          {i > 0 ? " " : null}
          <GlowWord w={w} t={t} size={size} flare={flare} dim={dim} color={color} />
        </React.Fragment>
      ))}
    </div>
  );
};

// letter-by-letter type-on at the final, centred layout (the reel's "Connection": a letter every ~0.8 frame, the newest dim)
export const TypeOn: React.FC<{ text: string; t: number; at: number; size: number; y?: number; flare?: number; hot?: number; rate?: number }> = ({ text, t, at, size, y = W / 2, flare = 0, hot = 0, rate = 0.8 }) => {
  const f = Math.round(t);
  const k = size / 71;
  const shown = text.split("").map((ch, i) => {
    const age = f - Math.round(at + i * rate);
    return age < 0 ? 0 : age < 1 ? 0.38 : 1;
  });
  const letters = (key: string) =>
    text.split("").map((ch, i) => (
      <span key={`${key}${i}`} style={{ opacity: shown[i] }}>
        {ch}
      </span>
    ));
  return (
    <div style={{ position: "absolute", top: capCentreTop(y, size), left: 0, right: 0, textAlign: "center", fontFamily: SATOSHI, fontWeight: 500, fontSize: size, lineHeight: 1, whiteSpace: "pre", letterSpacing: "-0.005em" }}>
      <span style={{ position: "relative", display: "inline-block" }}>
        {glowLayers(letters("g"), flare, k, "t")}
        <span style={coreStyle(hot, k, CREAM)}>{letters("c")}</span>
      </span>
    </div>
  );
};

// The reel's big type: one line far wider than the frame, seen in jump-cut framings, sharp in the middle and
// melting into lens blur toward both edges, with a soft halo. `left` is the line's left edge in px.
const BANDS: [number, number[]][] = [
  // blur px, weight at x = 0, .05, .14, .24, .32, .5, .68, .76, .86, .95, 1 of the frame (weights sum to 1 at every x)
  [0, [0, 0, 0, 0, 1, 1, 1, 0, 0, 0, 0]],
  [6, [0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]],
  [13, [0, 0, 1, 0, 0, 0, 0, 0, 1, 0, 0]],
  [24, [1, 1, 0, 0, 0, 0, 0, 0, 0, 1, 1]],
];
const XS = [0, 0.05, 0.14, 0.24, 0.32, 0.5, 0.68, 0.76, 0.86, 0.95, 1];

export const HugeLine: React.FC<{ text: string; left: number; size: number; y: number; color: string }> = ({ text, left, size, y, color }) => (
  <>
    {BANDS.map(([blur, wts]) => {
      const stops = XS.map((x, i) => `rgba(0,0,0,${wts[i]}) ${(x * 100).toFixed(1)}%`).join(", ");
      const mask = `linear-gradient(to right, ${stops})`;
      return (
        <AbsoluteFill key={blur} style={{ WebkitMaskImage: mask, maskImage: mask }}>
          <div
            style={{
              position: "absolute",
              left,
              top: capCentreTop(y, size),
              fontFamily: SATOSHI,
              fontWeight: 500,
              fontSize: size,
              lineHeight: 1,
              whiteSpace: "pre",
              color,
              letterSpacing: "-0.01em",
              filter: blur ? `blur(${blur}px)` : undefined,
              textShadow: `0 0 ${(size * 0.07).toFixed(1)}px rgba(236,228,196,0.33)`,
            }}
          >
            {text}
          </div>
        </AbsoluteFill>
      );
    })}
  </>
);
