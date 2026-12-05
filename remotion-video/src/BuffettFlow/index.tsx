import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { CREAM, Line, W2, baselineTop, coreStyle, glowLayers } from "../BuffettV2/Type";
import { SATOSHI } from "../BuffettV2/fonts";
import { S1, S2, LoopPath } from "../BuffettV2";
import { clamp01, hash } from "../BuffettV2/timing";
import { CARDS, Cam, CardDef, FLOW_FRAMES, HUB, Pt, SPOKES, TITLE, W, WIRES, Wire, allImages, camCss, camera, cardSrc, cut, inView, polyline, project } from "./board";

// BuffettFlow - the Buffett piece as one continuous motion graphic instead of cuts: a dark board (paper fibres, a dot
// grid, the reel's faint cursive loops) with Buffett's footage pinned on it as cards, the words written beside them, and
// cream lines joining one to the next. The camera never cuts: it opens on his eye, pulls back to the face and the name,
// pans down the board along the lines (the corridor, the stage, his hands, a looping pen stroke to "the Oracle", the
// Berkshire Hathaway sign in Omaha, the cross-processed archive), then pulls right back on the whole board while
// "$150 billion" lights up in the middle and a line runs out from it to every card.
// Same look as BuffettV2 (its duotone footage, Satoshi glow type and finish); every frame is a pure function of time,
// so scripts/buffett2/render_flow.py can average sub-frames for motion blur.
export { FLOW_FRAMES, allImages };

const ss = (x: number) => {
  const c = clamp01(x);
  return c * c * (3 - 2 * c);
};
const ease = (x: number) => {
  const c = clamp01(x);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
};
const INK = "236,230,216";

// ---------------- the board ----------------
const World: React.FC<{ c: Cam; children: React.ReactNode }> = ({ c, children }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: 0, height: 0, transformOrigin: "0 0", transform: camCss(c) }}>{children}</div>
);

// the surface: very dark paper (prep_flow.py --board) and a faint dot grid, drawn only around the view
const Surface: React.FC<{ c: Cam }> = ({ c }) => {
  const G = 64;
  const r = ((W / 2) * Math.SQRT2) / c.z + 2 * G;
  const x0 = Math.floor((c.x - r) / G) * G;
  const x1 = Math.ceil((c.x + r) / G) * G;
  const y0 = Math.floor((c.y - r) / G) * G;
  const y1 = Math.ceil((c.y + r) / G) * G;
  const dot = `rgba(${INK},0.13)`;
  return (
    <World c={c}>
      <Img src={staticFile("buffett_flow/board.jpg")} style={{ position: "absolute", left: -2400, top: -2400, width: 4800, height: 4800, maxWidth: "none" }} />
      <div
        style={{
          position: "absolute",
          left: x0 - G / 2,
          top: y0 - G / 2,
          width: x1 - x0 + G,
          height: y1 - y0 + G,
          backgroundImage: `radial-gradient(circle at ${G / 2}px ${G / 2}px, ${dot} 0px, ${dot} 1.5px, rgba(${INK},0) 2.4px)`,
          backgroundSize: `${G}px ${G}px`,
        }}
      />
    </World>
  );
};

// the reel's giant soft cursive loops (BuffettV2's two loop cards), laid on the board big and faint
const LOOP_SETS: { paths: LoopPath[]; ox: number; oy: number; s: number; a: number }[] = [
  { paths: S1, ox: -1850, oy: -1720, s: 1900, a: 0.055 },
  { paths: S2, ox: -380, oy: 320, s: 1850, a: 0.06 },
];
const LOOP_POLYS = LOOP_SETS.map((set) => set.paths.map((p) => ({ poly: polyline(p.pts.map(([x, y]) => [set.ox + x * set.s, set.oy + y * set.s] as Pt), 10), o: p.o ?? 1 })));
const pathD = (pts: Pt[]) => "M" + pts.map((q) => `${q[0].toFixed(1)} ${q[1].toFixed(1)}`).join(" L");

const BackLoops: React.FC<{ c: Cam }> = ({ c }) => (
  <svg width={W} height={W} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
    {LOOP_SETS.map((set, i) => {
      const sw = 0.056 * set.s * c.z;
      const blur = Math.min(40, 0.009 * set.s * c.z);
      return (
        <g key={i} style={{ filter: `blur(${blur.toFixed(1)}px)` }} opacity={set.a}>
          {LOOP_POLYS[i].map((l, j) => (
            <path key={j} d={pathD(l.poly.pts.map((q) => project(c, q[0], q[1])))} fill="none" stroke={`rgb(${INK})`} strokeOpacity={l.o} strokeWidth={sw} strokeLinecap="round" strokeLinejoin="round" />
          ))}
        </g>
      );
    })}
  </svg>
);

// ---------------- the cards ----------------
const CardView: React.FC<{ c: CardDef; t: number; z: number }> = ({ c, t, z }) => {
  const act = ss((t - c.on) / 8);
  const bright = (0.42 + 0.58 * act) * (1 - 0.16 * ss((t - 204) / 12));
  const scale = 0.985 + 0.015 * act;
  const bw = Math.max(1.1, 1.2 / z);
  const disc = c.kind === "disc";
  const label = c.label ? (
    <div style={{ position: "absolute", left: disc ? c.w * 0.06 : 0, top: disc ? -6 : -40, fontFamily: SATOSHI, fontWeight: 500, fontSize: 22, letterSpacing: "0.16em", lineHeight: 1, color: `rgba(${INK},${(0.22 + 0.3 * act).toFixed(3)})`, whiteSpace: "pre" }}>{c.label}</div>
  ) : null;
  const sq = (x: number, y: number, soft?: boolean) => (
    <div key={`${x},${y}`} style={{ position: "absolute", left: x - 23, top: y - 23, width: 46, height: 46, background: soft ? "rgb(200,195,184)" : "rgb(238,233,221)", filter: soft ? "blur(4px)" : "blur(0.7px)", opacity: (soft ? 0.75 : 1) * (0.35 + 0.65 * act) }} />
  );
  return (
    <div style={{ position: "absolute", left: c.x - c.w / 2, top: c.y - c.h / 2, width: c.w, height: c.h, transform: `rotate(${c.rot}deg) scale(${scale.toFixed(4)})` }}>
      {/* lifts off the board a little */}
      <div style={{ position: "absolute", inset: 0, borderRadius: disc ? "50%" : 3, boxShadow: "0 26px 70px rgba(0,0,0,0.75)" }} />
      <div style={{ position: "absolute", inset: 0, borderRadius: disc ? "50%" : 3, overflow: "hidden", filter: `brightness(${bright.toFixed(4)})` }}>
        <Img src={staticFile(cardSrc(c, t))} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", maxWidth: "none" }} />
        {disc ? (
          // limb darkening: the disc reads as a lit sphere, like the reel's Earth
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(circle closest-side at 46% 44%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.45) 100%)" }} />
        ) : c.kind === "archive" ? (
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 76% 76% at 50% 48%, rgba(40,12,46,0) 52%, rgba(40,12,46,0.45) 82%, rgba(14,4,18,0.8) 100%)" }} />
        ) : (
          <div style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 80% 80% at 50% 48%, rgba(0,0,0,0) 58%, rgba(0,0,0,0.42) 100%)" }} />
        )}
      </div>
      <div style={{ position: "absolute", inset: 0, borderRadius: disc ? "50%" : 3, boxShadow: `inset 0 0 0 ${bw.toFixed(2)}px rgba(${INK},${(0.14 + 0.16 * act).toFixed(3)})` }} />
      {disc ? (
        // a hairline ring around the disc, ticked at the quarters
        <svg width={c.w + 80} height={c.h + 80} style={{ position: "absolute", left: -40, top: -40, overflow: "visible" }}>
          <circle cx={c.w / 2 + 40} cy={c.h / 2 + 40} r={c.w / 2 + 22} fill="none" stroke={`rgba(${INK},0.32)`} strokeWidth={bw} />
          {[0, 90, 180, 270].map((a) => {
            const r0 = c.w / 2 + 14;
            const r1 = c.w / 2 + 34;
            const ca = Math.cos((a * Math.PI) / 180);
            const sa = Math.sin((a * Math.PI) / 180);
            return <line key={a} x1={c.w / 2 + 40 + r0 * ca} y1={c.h / 2 + 40 + r0 * sa} x2={c.w / 2 + 40 + r1 * ca} y2={c.h / 2 + 40 + r1 * sa} stroke={`rgba(${INK},0.5)`} strokeWidth={bw * 1.4} />;
          })}
        </svg>
      ) : null}
      {c.kind === "marks" ? [sq(-34, -34), sq(c.w + 34, -34), sq(-34, c.h + 34), sq(c.w + 34, c.h + 34, true)] : null}
      {label}
    </div>
  );
};

// ---------------- the type ----------------
// the name types on letter by letter (BuffettV2's name card), two lines set left beside the face
const Title: React.FC<{ t: number }> = ({ t }) => {
  const f = Math.round(t);
  const k = TITLE.size / 71;
  const lastAt = TITLE.at + (TITLE.lines.join("").length - 1) * TITLE.rate;
  const flare = t < TITLE.at ? 0 : 0.12 + 0.8 * Math.exp(-Math.max(0, t - lastAt) / 6);
  let start = 0;
  return (
    <>
      {TITLE.lines.map((line, li) => {
        const s0 = start;
        start += line.length;
        const letters = (key: string) =>
          line.split("").map((ch, i) => {
            const age = f - Math.round(TITLE.at + (s0 + i) * TITLE.rate);
            return (
              <span key={`${key}${i}`} style={{ opacity: age < 0 ? 0 : age < 1 ? 0.38 : 1 }}>
                {ch}
              </span>
            );
          });
        return (
          <div key={li} style={{ position: "absolute", left: TITLE.x, top: baselineTop(TITLE.base[li], TITLE.size), fontFamily: SATOSHI, fontWeight: 500, fontSize: TITLE.size, lineHeight: 1, whiteSpace: "pre", letterSpacing: "-0.005em", color: CREAM }}>
            <span style={{ position: "relative", display: "inline-block" }}>
              {glowLayers(letters("g"), flare, k, `t${li}`)}
              <span style={coreStyle(clamp01((flare - 0.45) / 0.5), k, CREAM)}>{letters("c")}</span>
            </span>
          </div>
        );
      })}
    </>
  );
};

// a line of landing words centred on x (y: cap centre, or baseline)
const Centred: React.FC<{ x: number; t: number; size: number; words: W2[]; y?: number; baseline?: number }> = ({ x, ...p }) => (
  <div style={{ position: "absolute", left: x - 3000, top: 0, width: 6000, height: 0 }}>
    <Line t={p.t} size={p.size} words={p.words} y={p.y} baseline={p.baseline} />
  </div>
);

const GREATEST: W2[] = [
  { text: "The", at: 38 },
  { text: "greatest", at: 45 },
  { text: "Investor", at: 64, fx: "smear", tau: 4.2, cloud: { amp: 1, hold: 1.5, fall: 6, sy: 0.82, padT: 0.2, padB: 0.2, sxL: 0.6, sxR: 1.0, pad: 0.1 } },
];
const ALL_TIME: W2[] = [
  { text: "of", at: 88 },
  { text: "all", at: 91 },
  { text: "Time", at: 95 },
];
const ORACLE: W2[] = [
  { text: "the", at: 111, tau: 5 },
  { text: "Oracle", at: 118, tau: 7, cloud: { amp: 0.9, hold: 2, fall: 3, sy: 0.41, padT: 0.37, padB: 0.26, sxL: 0.48, sxR: 0.48, pad: 0.22 } },
];
const BIG: W2[] = [
  { text: "$150", at: 197, tau: 7, cloud: { amp: 0.85, hold: 3, fall: 9, sy: 0.45, padT: 0.3, padB: 0.25, sxL: 0.45, sxR: 0.45, pad: 0.18 } },
  { text: "billion", at: 203, tau: 7, cloud: { amp: 0.8, hold: 3, fall: 9, sy: 0.45, padT: 0.3, padB: 0.25, sxL: 0.45, sxR: 0.45, pad: 0.18 } },
];

const Words: React.FC<{ t: number }> = ({ t }) => (
  <>
    <Title t={t} />
    <Centred x={-1120} t={t} size={84} baseline={350} words={GREATEST} />
    <Line t={t} size={84} x={-340} baseline={806} words={ALL_TIME} />
    <Centred x={330} t={t} size={150} baseline={1200} words={ORACLE} />
    {/* inside the Omaha card's corner marks, set like BuffettV2's */}
    <Line t={t} size={76} x={852} baseline={418} words={[{ text: "of", at: 141 }]} />
    <Line t={t} size={76} x={852} baseline={500} words={[{ text: "Omaha", at: 147, tau: 3.4 }]} />
    <Centred x={HUB.x} t={t} size={HUB.size} y={HUB.y} words={BIG} />
  </>
);

// ---------------- the lines ----------------
const WireView: React.FC<{ w: Wire; c: Cam; t: number }> = ({ w, c, t }) => {
  const p = (t - w.t0) / (w.t1 - w.t0);
  if (p <= 0) return null;
  const { pts, tip } = cut(w.poly, w.kind === "spoke" ? ease(p) : ss(p));
  const scr = pts.map((q) => project(c, q[0], q[1]));
  const d = pathD(scr);
  const zz = Math.min(1.4, Math.max(0.45, c.z));
  const core = w.kind === "loop" ? 4.2 * zz : w.kind === "spoke" ? 1.5 * zz + 0.4 : 2.3 * zz + 0.3;
  const a0 = project(c, w.poly.pts[0][0], w.poly.pts[0][1]);
  const done = p >= 1;
  const end = w.poly.pts[w.poly.pts.length - 1];
  const e = project(c, end[0], end[1]);
  const pop = done ? 1 + 0.9 * Math.exp(-(t - w.t1) / 2.2) : 0;
  const tp = project(c, tip[0], tip[1]);
  const dotR = (w.kind === "spoke" ? 3.2 : 4.4) * zz + 0.6;
  return (
    <g>
      <path d={d} fill="none" stroke={`rgb(${INK})`} strokeOpacity={w.kind === "spoke" ? 0.22 : 0.3} strokeWidth={core * 4} strokeLinecap="round" strokeLinejoin="round" filter="url(#wglow)" />
      <path d={d} fill="none" stroke={`rgb(${INK})`} strokeOpacity={w.kind === "spoke" ? 0.62 : 0.86} strokeWidth={core} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={w.kind === "spoke" ? `${(7 * zz + 2).toFixed(1)} ${(6 * zz + 2).toFixed(1)}` : undefined} />
      {w.kind !== "spoke" ? <circle cx={a0[0]} cy={a0[1]} r={dotR} fill={`rgb(${INK})`} /> : null}
      {!done ? <circle cx={tp[0]} cy={tp[1]} r={core * 1.6} fill="rgb(255,250,238)" filter="url(#wglow)" /> : null}
      {done && w.endDot !== false ? (
        <>
          <circle cx={e[0]} cy={e[1]} r={dotR * pop * 2.4} fill={`rgb(${INK})`} fillOpacity={0.25 * Math.min(1, pop - 1 + 0.3)} filter="url(#wglow)" />
          <circle cx={e[0]} cy={e[1]} r={dotR * Math.min(pop, 1.5)} fill={`rgb(${INK})`} />
        </>
      ) : null}
    </g>
  );
};

const Wires: React.FC<{ c: Cam; t: number }> = ({ c, t }) => (
  <svg width={W} height={W} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
    <defs>
      <filter id="wglow" x="-50%" y="-50%" width="200%" height="200%">
        <feGaussianBlur stdDeviation="3.2" />
      </filter>
    </defs>
    {[...WIRES, ...SPOKES].map((w, i) => (
      <WireView key={i} w={w} c={c} t={t} />
    ))}
  </svg>
);

// ---------------- in front of the board ----------------
// dust in the air between the camera and the board: it moves faster than the board, so the board reads as a surface
const SPECKS = Array.from({ length: 220 }, (_, i) => ({ x: -1800 + 3600 * hash(i * 3.1 + 1), y: -1800 + 3600 * hash(i * 7.7 + 2), d: 1.22 + 0.6 * hash(i * 1.9 + 5), r: 0.7 + 1.5 * hash(i * 5.3 + 3), o: 0.1 + 0.28 * hash(i + 9) }));
const Specks: React.FC<{ c: Cam }> = ({ c }) => (
  <AbsoluteFill>
    {SPECKS.map((s, i) => {
      const [x, y] = project({ ...c, z: c.z * s.d }, s.x, s.y);
      if (x < -30 || y < -30 || x > W + 30 || y > W + 30) return null;
      const r = s.r * Math.sqrt(c.z * s.d);
      return <div key={i} style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", background: `rgba(${INK},${s.o})`, filter: `blur(${((s.d - 1) * 2.2).toFixed(2)}px)` }} />;
    })}
  </AbsoluteFill>
);

// the warm light that creeps in from the bottom right (BuffettV2's haze), a heavy vignette, and the bloom on "$150"
const Light: React.FC<{ c: Cam; t: number }> = ({ c, t }) => {
  const A = 55 + 35 * ss((t - 196) / 18);
  const stops = Array.from({ length: 19 }, (_, i) => {
    const r = 0.25 * i;
    const L = A * Math.exp(-0.5 * r * r);
    return `rgba(232,225,208,${Math.min(1, L / 226).toFixed(4)}) ${((i / 18) * 100).toFixed(2)}%`;
  });
  const bloom = 0.42 * ss((t - 195) / 4) * Math.exp(-Math.max(0, t - 200) / 9);
  const [hx, hy] = project(c, HUB.x, HUB.y);
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse ${(4.5 * 0.7 * W).toFixed(1)}px ${(4.5 * 0.34 * W).toFixed(1)}px at ${(1.32 * W).toFixed(1)}px ${(1.2 * W).toFixed(1)}px, ${stops.join(", ")})`, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 78% 78% at 50% 48%, rgba(0,0,0,0) 50%, rgba(0,0,0,0.62) 100%)" }} />
      {bloom > 0.003 ? (
        <AbsoluteFill style={{ background: `radial-gradient(circle ${(0.75 * W).toFixed(0)}px at ${hx.toFixed(1)}px ${hy.toFixed(1)}px, rgba(255,246,226,${bloom.toFixed(3)}) 0%, rgba(255,246,226,${(bloom * 0.35).toFixed(3)}) 45%, rgba(255,246,226,0) 100%)`, mixBlendMode: "screen" }} />
      ) : null}
    </>
  );
};

const Frame: React.FC<{ t: number }> = ({ t }) => {
  const c = camera(t);
  const fade = t < 3 ? 1 - clamp01(t / 3) : t > FLOW_FRAMES - 10 ? clamp01((t - (FLOW_FRAMES - 10)) / 10) : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "rgb(8,8,8)", overflow: "hidden" }}>
      <Surface c={c} />
      <BackLoops c={c} />
      <World c={c}>
        {CARDS.filter((k) => inView(c, k.x, k.y, k.w / 2 + 60, k.h / 2 + 60)).map((k) => (
          <CardView key={k.id} c={k} t={t} z={c.z} />
        ))}
        <Words t={t} />
      </World>
      <Wires c={c} t={t} />
      <Specks c={c} />
      <Light c={c} t={t} />
      {fade > 0 ? <AbsoluteFill style={{ backgroundColor: "black", opacity: fade }} /> : null}
    </AbsoluteFill>
  );
};

export const BuffettFlow: React.FC<{ subOffset?: number; withAudio?: boolean }> = ({ subOffset, withAudio = true }) => {
  const frame = useCurrentFrame();
  return (
    <>
      <Frame t={frame + (subOffset ?? 0)} />
      {/* the voiceover with the reference-style effects under it (scripts/buffett2/mix_flow.py), faded in the mix */}
      {withAudio ? <Audio src={staticFile("buffett_flow/audio/mix.wav")} /> : null}
    </>
  );
};
