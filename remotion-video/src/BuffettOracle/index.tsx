import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import { BO_FRAMES, D_START, SHOT_A_END, SHOT_B_END, STATIC_FROM, VO, bezier, clamp01, easeOut, keys, seqFrame } from "./timing";
import { FlickerWord, GlowDefs, GlowLines } from "./GlowText";
import { CollageBoard } from "./Collage";
import { UI_FONT } from "./fonts";

// "Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion."
// Rebuilt from the reference reel's section at 4.7-9.0 s:
// A  a framed card on a light design canvas zooms past full screen while the name assembles from flickering letters;
// B  glowing, worn-print words write on with the voice while the footage cuts between three interviews;
// C  a hard cut to black: one tile, a T, a plus, then a rushing collage of video tiles on an inward-curved screen
//    (scripts/buffett/post_collage.py adds the curve, fringes, stripes and glitches), which curves away;
// D  the next set looms up out of the dark in black and white, a label writes on, the man flashes white and comes
//    back in colour, paint spills blue, orange and red; TV static out.
// 1920x1080, 30 fps, 256 frames.
export { BO_FRAMES };

// ---------------- A: the design canvas, the card and the zoom ----------------
const CARD = { x: 510, y: 287, w: 900, h: 506 };
const ZOOM_EASE = bezier(0.18, 0.62, 0.28, 1);
const cardScale = (t: number) => {
  const z = clamp01((t - VO.buffett) / 6);
  const full = 1920 / CARD.w;
  const push = clamp01((t - VO.buffett - 6) / (SHOT_A_END - VO.buffett - 6));
  return Math.exp(Math.log(full * 1.1) * ZOOM_EASE(z)) * (1 + 0.06 * push);
};

const ShotA: React.FC<{ t: number }> = ({ t }) => {
  const s = cardScale(t);
  const warrenP = clamp01((t - VO.warren + 0.5) / 2);
  return (
    <AbsoluteFill style={{ backgroundColor: "#e5e5e3", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "960px 540px", scale: s.toFixed(5) }}>
        {[CARD.x, CARD.x + CARD.w].map((x) => (
          <div key={`v${x}`} style={{ position: "absolute", left: x - 1, top: -2000, width: 2, height: 5000, background: "#c4c4c2" }} />
        ))}
        {[CARD.y, CARD.y + CARD.h].map((y) => (
          <div key={`h${y}`} style={{ position: "absolute", left: -3000, top: y - 1, width: 8000, height: 2, background: "#c4c4c2" }} />
        ))}
        <div style={{ position: "absolute", left: CARD.x, top: CARD.y, width: CARD.w, height: CARD.h, overflow: "hidden", boxShadow: "0 2px 10px rgba(0,0,0,0.18)" }}>
          <Img src={staticFile(seqFrame("h2012", 6 + t, 72))} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        </div>
        {[[CARD.x, CARD.y], [CARD.x + CARD.w, CARD.y], [CARD.x, CARD.y + CARD.h], [CARD.x + CARD.w, CARD.y + CARD.h]].map(([x, y]) => (
          <div key={`${x},${y}`} style={{ position: "absolute", left: x - 6, top: y - 6, width: 12, height: 12, background: "#111" }} />
        ))}
        <div style={{ position: "absolute", left: 0, right: 0, top: CARD.y - 70, textAlign: "center", fontFamily: UI_FONT, fontWeight: 800, fontSize: 40, color: "#111", letterSpacing: "-0.01em", opacity: warrenP, scale: (0.9 + 0.1 * warrenP).toFixed(4) }}>
          Warren
        </div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 520, display: "flex", justifyContent: "center" }}>
        <FlickerWord text="Buffett" t={t} start={VO.buffett} end={VO.buffett + 13} size={168} seed={3} />
      </div>
    </AbsoluteFill>
  );
};

// ---------------- B: three interviews under the write-on ----------------
const B_CUTS = [
  { from: SHOT_A_END, seq: "hero_rub", n: 108, start: 12, origin: "1500px 420px", flip: false },
  { from: 60, seq: "hbo_cu", n: 41, start: 3, origin: "1240px 160px", flip: false },
  // mirrored about the frame's centre line so the picture still covers the frame, and he sits left of the caption
  { from: VO.of1, seq: "bloom_cu", n: 39, start: 2, origin: "960px 300px", flip: true },
];

const ShotB: React.FC<{ t: number }> = ({ t }) => {
  const idx = B_CUTS.findIndex((c, i) => t >= c.from - 0.5 && (i === B_CUTS.length - 1 || t < B_CUTS[i + 1].from - 0.5));
  const c = B_CUTS[Math.max(0, idx)];
  const end = idx < B_CUTS.length - 1 ? B_CUTS[idx + 1].from : SHOT_B_END;
  // each cut lands with a quick punch-in, then a slow push
  const lt = t - c.from;
  const s = 1.17 - 0.06 * easeOut(clamp01(lt / 6)) + 0.035 * clamp01(lt / (end - c.from));
  const p = clamp01((t - SHOT_A_END) / (SHOT_B_END - SHOT_A_END));
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <Img
        src={staticFile(seqFrame(c.seq, c.start + lt, c.n))}
        style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: c.origin, scale: c.flip ? `${(-s).toFixed(5)} ${s.toFixed(5)}` : s.toFixed(5) }}
      />
      <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 45%, rgba(10,6,4,0.34) 100%)" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 80% at 42% 45%, rgba(0,0,0,0) 55%, rgba(0,0,0,0.42) 100%)" }} />
      <div style={{ position: "absolute", right: 120, top: 286, scale: (1 + 0.035 * p).toFixed(4), transformOrigin: "100% 50%" }}>
        <GlowLines
          t={t}
          size={104}
          align="right"
          lines={[
            [{ text: "The", at: VO.the }, { text: "Greatest", at: VO.greatest }],
            [{ text: "Investor", at: VO.investor }],
            [{ text: "of", at: VO.of1 }, { text: "All", at: VO.all }, { text: "Time", at: VO.time }],
          ]}
        />
      </div>
    </AbsoluteFill>
  );
};

// ---------------- D: the set in black and white, the label, the flash, the colour, the paint ----------------
const LabelWord: React.FC<{ text: string; at: number; t: number; weight: number }> = ({ text, at, t, weight }) => {
  const p = easeOut(clamp01((t - at + 0.5) / 4));
  return <span style={{ display: "inline-block", fontWeight: weight, opacity: p, filter: p < 1 ? `blur(${((1 - p) * 10).toFixed(2)}px)` : undefined, marginRight: "0.22em" }}>{text}</span>;
};

const ShotD: React.FC<{ t: number }> = ({ t }) => {
  const f = Math.floor(t + 0.5);
  const lt = t - D_START;
  const idx = 2 + lt;
  // out of the dark: a fast pull-back with the picture coming up from black, then a slow push
  const loom = bezier(0.1, 0.7, 0.25, 1)(clamp01(lt / 8));
  const s = 1.34 - 0.27 * loom + 0.06 * clamp01((t - D_START - 8) / (STATIC_FROM - D_START - 8));
  const light = keys([[D_START, 0.05], [D_START + 2, 0.25], [D_START + 6, 1]], t);
  const blur = keys([[D_START, 14], [D_START + 6, 0]], t);
  const paint = (name: string, from: number, n: number) =>
    f >= from ? <Img src={staticFile(`buffett/paint/d_${name}_col_${String(Math.min(n - 1, f - from)).padStart(2, "0")}.png`)} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} /> : null;
  const flash = f >= 180 && f <= 181;
  const colour = clamp01((t - 181.5) / 2);
  const labelIn = easeOut(clamp01((t - 172.5) / 3));
  const punch = 1 + 0.05 * (1 - easeOut(clamp01((t - VO.billion + 0.5) / 4))) * (t >= VO.billion - 0.5 ? 1 : 0);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, transformOrigin: "1000px 430px", scale: s.toFixed(5), filter: `brightness(${light.toFixed(3)})${blur > 0.05 ? ` blur(${blur.toFixed(2)}px)` : ""}` }}>
        <Img src={staticFile(seqFrame("desk_bw", idx, 95))} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080 }} />
        {paint("blue", 180, 14)}
        {colour > 0 ? <Img src={staticFile(seqFrame("desk_cut", idx, 95, "webp"))} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: colour }} /> : null}
        {flash ? (
          <Img src={staticFile(seqFrame("desk_white", idx, 95, "png"))} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, filter: "drop-shadow(0 0 14px #fff) drop-shadow(0 0 38px rgba(255,255,255,0.8))" }} />
        ) : null}
        {paint("orange", 184, 14)}
        {paint("red", 199, 8)}
      </div>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 72% 78% at 50% 46%, rgba(0,0,0,0) 52%, rgba(0,0,0,0.5) 100%)" }} />
      {/* the label: a dark translucent box, white grotesque words writing on */}
      <div style={{ position: "absolute", left: 1120 - 345, top: 350, width: 690, height: 124, background: "rgba(4,13,24,0.9)", opacity: labelIn, scale: ((0.96 + 0.04 * labelIn) * punch).toFixed(4), display: "flex", alignItems: "center", justifyContent: "center", fontFamily: UI_FONT, fontSize: 66, color: "#fff", letterSpacing: "-0.015em", whiteSpace: "nowrap" }}>
        <LabelWord text="worth" at={VO.worth} t={t} weight={500} />
        <LabelWord text="$150" at={VO.hundred} t={t} weight={800} />
        <LabelWord text="Billion" at={VO.billion} t={t} weight={800} />
      </div>
      {f >= STATIC_FROM ? <Img src={staticFile(`buffett/tex/static_${f % 4}.png`)} style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, opacity: f === STATIC_FROM ? 0.7 : 1 }} /> : null}
    </AbsoluteFill>
  );
};

// ---------------- the frame ----------------
// post=true (final render): the collage is drawn flat and post_collage.py adds its screen; post=false (Studio preview)
// shows the two invert frames in CSS so the preview reads close to the render.
const Frame: React.FC<{ t: number; post: boolean }> = ({ t, post }) => {
  const f = Math.floor(t + 0.5);
  let shot: React.ReactNode;
  if (t < SHOT_A_END - 0.5) shot = <ShotA t={t} />;
  else if (t < SHOT_B_END - 0.5) shot = <ShotB t={t} />;
  else if (t < D_START - 0.5)
    shot = (
      <AbsoluteFill style={{ filter: !post && (f === 120 || f === 126) ? "invert(1)" : undefined }}>
        <CollageBoard t={t} />
      </AbsoluteFill>
    );
  else shot = <ShotD t={t} />;
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <GlowDefs />
      {/* keeps the speckle texture decoded before any frame that masks with it */}
      <Img src={staticFile("buffett/tex/speckle.png")} style={{ position: "absolute", width: 1, height: 1, opacity: 0 }} />
      {shot}
    </AbsoluteFill>
  );
};

export const BuffettOracle: React.FC<{ subOffset?: number; withAudio?: boolean; post?: boolean }> = ({ subOffset, withAudio = true, post = false }) => {
  const frame = useCurrentFrame();
  return (
    <>
      <Frame t={frame + (subOffset ?? 0)} post={post} />
      {withAudio ? <Audio src={staticFile("buffett/audio/mix.wav")} /> : null}
    </>
  );
};
