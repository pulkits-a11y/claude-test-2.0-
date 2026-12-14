import React from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";

// The Palmer Luckey edit's opening (1920x1080, 60 fps, 5.93 s), built on three references:
//   reel DgnPgKytZAl (a Max Verstappen edit): a fast montage, then his line captioned word by word in glowing white bold
//     italic caps, small over B-roll and streak frames, bigger over the speaker, carried into the next shot top left;
//   reel DggdbJ-Kz5O: hyper-fast cuts with stutter blurs, glitch slices, inverted and red frames, white flashes;
//   carousel DgKRwiTCJlQ (the "Shutter Blur" tutorial): 10 frames each side of a cut nested, luma keyed (threshold 100,
//     cutoff 35), a vertical Directional Blur held every 2 frames at 0, 20, 10, 20, 5, 100 (on the cut), 20, 30, 10, 20, 0,
//     chromatic aberration 30, brightness and contrast +50, a flash on top, a vinyl whoosh on the cut.
// 0-1.0 s   the montage: Palmer on his boat, the shutter blur into the Fury taking off into the sun, then a box flash
//           (Palmer), a glitch (his boat), the red operator, an inverted frame (Palmer, arms up), a flash
// 1.0-1.98  "we were competing against": Palmer (Sean Ryan Show, cropped left of the clip's burned-in captions)
// 1.98-4.61 "Northrop Grumman, Lockheed Martin, and Boeing": the competitors as a table over the Fury hangar's door
//           opening on a slit of light, one row per name
// 4.61-5.14 "we beat": straight back to Palmer, the table small top left like the reference's carried caption
// 5.14-5.93 "all of them": the table over the Fury in its hangar, each name struck on "all", "of", "them"; a flash out
export const PO_FPS = 60;
export const PO_DUR = 5.933;
export const PO_FRAMES = Math.round(PO_DUR * PO_FPS);
const W = 1920;
const H = 1080;

const FONTS: [string, string, string, string][] = [
  ["POCap", "palmer_open/fonts/InterDisplay-ExtraBoldItalic.otf", "800", "italic"],
  ["POCapB", "palmer_open/fonts/InterDisplay-BoldItalic.otf", "700", "italic"],
  ["POCapM", "palmer_open/fonts/InterDisplay-MediumItalic.otf", "500", "italic"],
];
const fontHandle = delayRender("Loading fonts for PalmerOpen");
Promise.all(
  FONTS.map(([family, file, weight, style]) => {
    const face = new FontFace(family, `url(${staticFile(file)})`, { weight, style });
    return face.load().then(() => document.fonts.add(face));
  }),
)
  .then(() => continueRender(fontHandle))
  .catch((err) => {
    console.error("Font load failed", err);
    continueRender(fontHandle);
  });

// ------------------------------------------------------------------------------------------------ timing (seconds)
const CUT1 = 1 / 3; // the shutter-blur cut (frame 10 at 30 fps): Palmer on his boat -> the Fury taking off
const M3 = 2 / 3; // box flash: Palmer
const M4 = M3 + 0.1; // glitch: his boat
const M5 = M4 + 0.1; // the red operator
const M6 = M5 + 1 / 15; // inverted: Palmer, arms up
const Q1 = 1.0; // the voice starts: "we were competing against"
const TABLE = 1.98; // "Northrop Grumman, Lockheed Martin, and Boeing"
const Q3 = 4.61; // "we beat"
const STRIKE = 5.14; // "all of them"
const END = 5.88; // the flash out
// when each word is said (public/palmer_open/audio/vo.wav starts at Q1; scripts/palmer_open/prep.py)
const WD = { we: 1.03, were: 1.12, competing: 1.24, against: 1.61, northrop: 2.06, lockheed: 3.1, boeing: 4.16, we2: 4.64, beat: 4.87, all: 5.14, of: 5.4, them: 5.61 };

const SEQ_N: Record<string, number> = { m1_deck: 10, m2_fury: 10, m3_mcu: 3, m4_boat: 3, m5_red: 2, m6_arms: 2, q1: 30, bg: 80, q3: 24, bg2: 26 };
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const outCubic = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
// the shot's frame at t (30 fps sequences, held), and its file
const idxOf = (name: string, t: number, t0: number) => clamp(Math.floor((t - t0) * 30 + 1e-6), 0, SEQ_N[name] - 1);
const seq = (name: string, i: number) => staticFile(`palmer_open/seq/${name}/f${String(i).padStart(3, "0")}.jpg`);
// a 1/30 s or 1/15 s step counter from t0 (the references' effects hold for one or two frames)
const step30 = (t: number, t0: number) => Math.floor((t - t0) * 30 + 1e-6);

const FULL: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: "cover" };

// ------------------------------------------------------------------------------------------------ the shutter blur
// (baked into seq/sb by scripts/palmer_open/prep.py: the carousel's amounts 0, 20, 10, 20, 5, 100, 20, 30, 10, 20, 0)
// the flash transition on the cut (an exposure flash: up over ~2 frames, down over ~5)
const flash1 = (t: number) => (t < CUT1 ? 0.5 * Math.pow(clamp((t - (CUT1 - 0.07)) / 0.07), 2) : 0.5 * Math.exp(-(t - CUT1) / 0.065));

// ------------------------------------------------------------------------------------------------ glitch, RGB split
const ChannelFilters: React.FC = () => (
  <svg width={0} height={0} style={{ position: "absolute" }}>
    <defs>
      <filter id="po-r" colorInterpolationFilters="sRGB">
        <feColorMatrix type="matrix" values="1 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 1 0" />
      </filter>
      <filter id="po-g" colorInterpolationFilters="sRGB">
        <feColorMatrix type="matrix" values="0 0 0 0 0  0 1 0 0 0  0 0 0 0 0  0 0 0 1 0" />
      </filter>
      <filter id="po-b" colorInterpolationFilters="sRGB">
        <feColorMatrix type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 1 0 0  0 0 0 1 0" />
      </filter>
    </defs>
  </svg>
);
// the picture split into its channels, red and blue pushed apart, and cut into bands that slip sideways
const Glitch: React.FC<{ src: string; split: number; bands: number; seed: number }> = ({ src, split, bands, seed }) => {
  const rows = Array.from({ length: bands }, (_, i) => {
    const y0 = Math.floor(hash(seed + i * 3.1) * H);
    const h = 18 + Math.floor(hash(seed + i * 7.7) * 120);
    const dx = (hash(seed + i * 11.3) - 0.5) * 260;
    return { y0, h, dx };
  });
  const layer = (dx: number) => (
    <>
      <Img src={src} style={{ ...FULL, filter: "url(#po-r)", transform: `translateX(${dx + split}px)`, mixBlendMode: "screen" }} />
      <Img src={src} style={{ ...FULL, filter: "url(#po-g)", transform: `translateX(${dx}px)`, mixBlendMode: "screen" }} />
      <Img src={src} style={{ ...FULL, filter: "url(#po-b)", transform: `translateX(${dx - split}px)`, mixBlendMode: "screen" }} />
    </>
  );
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ isolation: "isolate" }}>{layer(0)}</AbsoluteFill>
      {rows.map((r, i) => (
        <div key={i} style={{ position: "absolute", left: 0, top: r.y0, width: W, height: r.h, overflow: "hidden", isolation: "isolate", backgroundColor: "#000" }}>
          <div style={{ position: "absolute", left: 0, top: -r.y0, width: W, height: H }}>{layer(r.dx)}</div>
        </div>
      ))}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ the montage
const Montage: React.FC<{ t: number }> = ({ t }) => {
  if (t < M3) {
    // the shutter blur, baked as the carousel builds it (scripts/palmer_open/prep.py): Palmer on his boat, the stutter
    // building in his highlights, the 100 on the cut into the Fury taking off into the sun, then stepping down
    const k = clamp(Math.floor(t * 30 + 1e-6), 0, 19);
    const sc = t < CUT1 ? 1.0 + 0.05 * (t / CUT1) : 1.08 - 0.06 * outCubic((t - CUT1) / 0.3);
    return <Img src={staticFile(`palmer_open/seq/sb/f${String(k).padStart(3, "0")}.jpg`)} style={{ ...FULL, transform: `scale(${sc})` }} />;
  }
  if (t < M4) {
    // box flash: Palmer in a white-framed box on black for a frame, then full frame inside white frames
    const k = step30(t, M3);
    const src = seq("m3_mcu", idxOf("m3_mcu", t, M3));
    if (k === 0) {
      return (
        <AbsoluteFill style={{ backgroundColor: "#000" }}>
          <div style={{ position: "absolute", left: W * 0.27, top: H * 0.25, width: W * 0.46, height: H * 0.5, overflow: "hidden", outline: "5px solid #fff", boxShadow: "0 0 30px rgba(255,255,255,0.6)" }}>
            <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover", transform: "scale(1.6)" }} />
          </div>
        </AbsoluteFill>
      );
    }
    return (
      <AbsoluteFill>
        <Img src={src} style={{ ...FULL, transform: `scale(${1.04 - 0.02 * k})` }} />
        {k === 1
          ? [0.14, 0.27].map((m, i) => (
              <div key={i} style={{ position: "absolute", left: W * m, top: H * m, width: W * (1 - 2 * m), height: H * (1 - 2 * m), border: "4px solid rgba(255,255,255,0.95)", boxShadow: "0 0 22px rgba(255,255,255,0.5)" }} />
            ))
          : null}
      </AbsoluteFill>
    );
  }
  if (t < M5) {
    // glitch: his boat, split and slipping for a frame, settling over the next
    const k = step30(t, M4);
    const src = seq("m4_boat", idxOf("m4_boat", t, M4));
    const sc = 1.0 + 0.1 * clamp((t - M4) / 0.1);
    if (k >= 2) return <Img src={src} style={{ ...FULL, transform: `scale(${sc})` }} />;
    return (
      <AbsoluteFill style={{ transform: `scale(${sc})` }}>
        <Glitch src={src} split={k === 0 ? 22 : 9} bands={k === 0 ? 9 : 4} seed={k * 17 + 3} />
      </AbsoluteFill>
    );
  }
  if (t < M6) {
    const src = seq("m5_red", idxOf("m5_red", t, M5));
    const sc = 1.1 - 0.08 * clamp((t - M5) / (M6 - M5));
    return <Img src={src} style={{ ...FULL, transform: `scale(${sc})`, filter: "contrast(1.25) saturate(1.3)" }} />;
  }
  // Palmer, arms up: one inverted frame, then the picture under a white flash
  const k = step30(t, M6);
  const src = seq("m6_arms", idxOf("m6_arms", t, M6));
  return (
    <AbsoluteFill>
      <Img src={src} style={{ ...FULL, filter: k === 0 ? "invert(1) contrast(1.4) grayscale(0.4)" : "contrast(1.15)" }} />
      {k >= 1 ? <AbsoluteFill style={{ backgroundColor: "#fff", opacity: 0.55 + 0.35 * clamp((t - M6 - 1 / 30) / (1 / 30)) }} /> : null}
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ captions
// glowing white bold italic caps, word by word: each word fades up from a blur over two frames
const glow = (a = 1) => `0 0 3px rgba(255,255,255,${0.85 * a}), 0 0 12px rgba(255,255,255,${0.55 * a}), 0 0 30px rgba(255,255,255,${0.3 * a})`;
const Words: React.FC<{ t: number; words: [string, number][]; x: number; y: number; size: number; font?: string; alpha?: number; anchor?: "left" | "center" }> = ({ t, words, x, y, size, font = "POCap", alpha = 1, anchor = "left" }) => (
  <div
    style={{
      position: "absolute", left: anchor === "left" ? x : undefined, width: anchor === "center" ? W : undefined, top: y - 0.82 * size, textAlign: anchor,
      fontFamily: font, fontStyle: "italic", fontSize: size, lineHeight: 1, color: "#fff", letterSpacing: "-0.01em", whiteSpace: "pre", textShadow: glow(alpha), opacity: alpha,
    }}
  >
    {words.map(([w, t0], i) => {
      const p = t < t0 ? 0 : clamp((Math.floor((t - t0) * 30 + 1e-6) + 1) / 2);
      return (
        <span key={i} style={{ display: "inline-block", opacity: p, filter: p < 1 ? `blur(${(1 - p) * 6}px)` : undefined, marginRight: i < words.length - 1 ? size * 0.24 : 0 }}>
          {w}
        </span>
      );
    })}
  </div>
);

// ------------------------------------------------------------------------------------------------ the table ("chart")
const ROWS: [string, number][] = [["NORTHROP GRUMMAN", WD.northrop], ["LOCKHEED MARTIN", WD.lockheed], ["BOEING", WD.boeing]];
const STRIKES = [WD.all, WD.of, WD.them];
const ROW_X = 170;
const ROW_Y = [500, 650, 800];
const ROW_SIZE = 104;
const ROW_LEN = [1132, 968, 382]; // each name's width at ROW_SIZE (Inter Display ExtraBold Italic, measured)
const Table: React.FC<{ t: number; strike: boolean }> = ({ t, strike }) => (
  <>
    {ROWS.map(([name, t0], i) => {
      if (t < t0) return null;
      // in three steps (the references' low frame rate): from the left and a blur
      const p = clamp((Math.floor((t - t0) * 15 + 1e-6) + 1) / 3);
      const s = strike ? STRIKES[i] : 99;
      const sp = t < s ? 0 : clamp((Math.floor((t - s) * 30 + 1e-6) + 1) / 3); // the strike draws across in three frames
      const rule = outCubic((t - t0) / 0.35);
      return (
        <React.Fragment key={name}>
          <div
            style={{
              position: "absolute", left: ROW_X + (1 - p) * -50, top: ROW_Y[i] - 0.82 * ROW_SIZE, fontFamily: "POCap", fontStyle: "italic", fontSize: ROW_SIZE, lineHeight: 1,
              color: "#fff", letterSpacing: "-0.015em", whiteSpace: "pre", textShadow: glow(sp >= 1 ? 0.5 : 1), opacity: p * (sp >= 1 ? 0.42 : 1), filter: p < 1 ? `blur(${(1 - p) * 9}px)` : undefined,
            }}
          >
            {name}
          </div>
          <div style={{ position: "absolute", left: ROW_X, top: ROW_Y[i] + 30, width: 1300 * rule, height: 2, backgroundColor: "rgba(255,255,255,0.32)" }} />
          <div style={{ position: "absolute", left: ROW_X - 6, top: ROW_Y[i] + 30, fontFamily: "POCapM", fontStyle: "italic", fontSize: 22, color: "rgba(255,255,255,0.55)", transform: "translateY(10px)", opacity: rule }}>{`0${i + 1}`}</div>
          {sp > 0 ? (
            <div
              style={{
                position: "absolute", left: ROW_X - 14, top: ROW_Y[i] - 0.3 * ROW_SIZE - 7, width: (ROW_LEN[i] + 30) * sp, height: 14, backgroundColor: "#ff2b2b",
                boxShadow: "0 0 12px rgba(255,43,43,0.9), 0 0 34px rgba(255,43,43,0.55)", transform: "rotate(-1.2deg)", transformOrigin: "0 50%",
              }}
            />
          ) : null}
        </React.Fragment>
      );
    })}
  </>
);
// the same table small, top left, over Palmer (like the reference's caption carried into the speaker's shot)
const MiniTable: React.FC<{ t: number }> = ({ t }) => (
  <>
    {ROWS.map(([name], i) => (
      <div key={name} style={{ position: "absolute", left: 120, top: 92 + i * 44, fontFamily: "POCap", fontStyle: "italic", fontSize: 36, lineHeight: 1, color: "#fff", whiteSpace: "pre", textShadow: glow(0.8), opacity: 0.9 }}>
        {name}
      </div>
    ))}
  </>
);

// light streaks across the frame for a cut (the reference's streak frames)
const Streaks: React.FC<{ t: number; t0: number; hue: number }> = ({ t, t0, hue }) => {
  const u = (t - t0) / 0.1;
  if (u < 0 || u > 1) return null;
  return (
    <AbsoluteFill style={{ mixBlendMode: "screen", opacity: Math.sin(Math.PI * u) }}>
      <svg width={W} height={H}>
        <defs>
          <filter id={`po-st${t0}`} x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="18 3" />
          </filter>
        </defs>
        <g filter={`url(#po-st${t0})`} transform={`rotate(-24 960 540) translate(${(u - 0.5) * 900} 0)`}>
          {Array.from({ length: 26 }, (_, i) => {
            const y = -300 + hash(i * 3.3 + t0) * 1700;
            const x = -400 + hash(i * 5.1 + t0) * 2400;
            const len = 200 + hash(i * 7.9 + t0) * 700;
            const light = 70 + hash(i * 9.7 + t0) * 30;
            return <rect key={i} x={x} y={y} width={len} height={3 + hash(i * 2.2) * 9} fill={`hsl(${hue + hash(i) * 40}, 90%, ${light}%)`} />;
          })}
        </g>
      </svg>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ the film
const Grain: React.FC<{ f: number }> = ({ f }) => (
  <AbsoluteFill
    style={{
      backgroundImage: `url(${staticFile("dist/tex/grain.png")})`, backgroundSize: "512px 512px",
      backgroundPosition: `${Math.round(hash(f) * 512)}px ${Math.round(hash(f + 0.5) * 512)}px`, mixBlendMode: "overlay", opacity: 0.13,
    }}
  />
);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  if (t < Q1) return <Montage t={t} />;
  if (t < TABLE) {
    // "we were competing against": Palmer, a punch-in that settles, then a slow push
    const src = seq("q1", idxOf("q1", t, Q1));
    const sc = 1.12 - 0.12 * outCubic((t - Q1) / 0.22) + 0.03 * clamp((t - Q1) / (TABLE - Q1));
    return (
      <AbsoluteFill>
        <Img src={src} style={{ ...FULL, transform: `scale(${sc})`, transformOrigin: "62% 40%", filter: "contrast(1.08) saturate(0.92)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.45) 0%, rgba(0,0,0,0) 45%)" }} />
        <Words t={t} words={[["WE", WD.we], ["WERE", WD.were], ["COMPETING", WD.competing], ["AGAINST", WD.against]]} x={110} y={850} size={58} />
      </AbsoluteFill>
    );
  }
  if (t < Q3) {
    // the competitors: a table over the hangar door opening on a slit of light
    const src = seq("bg", idxOf("bg", t, TABLE));
    const sc = 1.0 + 0.06 * clamp((t - TABLE) / (Q3 - TABLE));
    const pulses = [WD.northrop, WD.lockheed, WD.boeing].reduce((acc, t0) => acc + (t >= t0 ? 0.32 * Math.exp(-(t - t0) / 0.07) : 0), 0);
    return (
      <AbsoluteFill style={{ backgroundColor: "#000" }}>
        <Img src={src} style={{ ...FULL, transform: `scale(${sc})`, filter: `brightness(${0.55 + pulses}) contrast(1.15) saturate(0.55)` }} />
        <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.55) 0%, rgba(0,0,0,0.1) 70%)" }} />
        <Words t={t} words={[["WE", -1], ["WERE", -1], ["COMPETING", -1], ["AGAINST", -1]]} x={ROW_X} y={330} size={34} font="POCapB" alpha={0.8} />
        <Table t={t} strike={false} />
      </AbsoluteFill>
    );
  }
  if (t < STRIKE) {
    // "we beat": Palmer again, the table small top left
    const src = seq("q3", idxOf("q3", t, Q3));
    const sc = 1.1 - 0.1 * outCubic((t - Q3) / 0.18);
    return (
      <AbsoluteFill>
        <Img src={src} style={{ ...FULL, transform: `scale(${sc})`, transformOrigin: "60% 40%", filter: "contrast(1.08) saturate(0.92)" }} />
        <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.5) 0%, rgba(0,0,0,0) 50%)" }} />
        <MiniTable t={t} />
        <Words t={t} words={[["WE", WD.we2], ["BEAT", WD.beat]]} x={110} y={900} size={150} />
      </AbsoluteFill>
    );
  }
  // "all of them": the table over the Fury in its hangar, one name struck on each word
  const src = seq("bg2", idxOf("bg2", t, STRIKE));
  const hit = STRIKES.reduce((acc, s) => acc + (t >= s ? Math.exp(-(t - s) / 0.06) : 0), 0);
  const k = STRIKES.filter((s) => t >= s && t < s + 2 / 30).length ? step30(t, STRIKES.filter((s) => t >= s).slice(-1)[0]) : -1;
  const shake = k >= 0 && k < 2 ? (k === 0 ? 9 : -5) : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Img src={src} style={{ ...FULL, transform: `scale(${1.04 + 0.03 * clamp((t - STRIKE) / 0.8)})`, filter: `brightness(${0.42 + 0.3 * hit}) contrast(1.2) saturate(0.5)` }} />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0.15) 70%)" }} />
      <AbsoluteFill style={{ transform: `translate(${shake}px, ${-shake * 0.4}px)` }}>
        <Words t={t} words={[["WE", -1], ["BEAT", -1], ["ALL", WD.all], ["OF", WD.of], ["THEM", WD.them]]} x={ROW_X} y={330} size={50} />
        <Table t={t} strike />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const PalmerOpen: React.FC<{ withAudio?: boolean }> = ({ withAudio = true }) => {
  const frame = useCurrentFrame();
  const t = frame / PO_FPS;
  // flashes: the shutter-blur cut, out of the montage, into the table, back to Palmer, the strikes, the end
  let white = t < M3 ? flash1(t) : 0;
  if (t >= Q1) white += 0.6 * Math.exp(-(t - Q1) / 0.06);
  if (t >= TABLE) white += 0.5 * Math.exp(-(t - TABLE) / 0.05);
  if (t >= Q3) white += 0.45 * Math.exp(-(t - Q3) / 0.05);
  if (t >= STRIKE) white += 0.35 * Math.exp(-(t - STRIKE) / 0.05);
  if (t >= END) white += 0.9 * clamp((t - END) / 0.04);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <ChannelFilters />
      <Scene t={t} />
      <Streaks t={t} t0={TABLE - 0.05} hue={200} />
      <Streaks t={t} t0={Q3 - 0.05} hue={265} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 70% at 50% 50%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.38) 100%)" }} />
      {white > 0.002 ? <AbsoluteFill style={{ backgroundColor: "#fff", opacity: clamp(white) }} /> : null}
      <Grain f={frame} />
      {withAudio ? <Audio src={staticFile("palmer_open/audio/mix.wav")} /> : null}
    </AbsoluteFill>
  );
};
