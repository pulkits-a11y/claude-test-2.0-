import React from "react";
import { AbsoluteFill, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { FACE_H, FACE_W, clamp, hash, easeOutCubic } from "./engine";
import { MosaicView } from "./Mosaic";
import { Cam, Card, DURATION, Hand, Sketch, TL, camAt, getTimeline, layoutAt } from "./timeline";
import { Version } from "./copy";

// "Parasyte: The Grey"-style fragmented-face title sequence for Palmer Luckey.
// 1920x1080, 30 fps, 1025 frames (34.17 s). Two versions: "palmer" and "stark" (Palmer -> Tony Stark -> Iron Man).
export { DURATION };

const FONTS: [string, string, string][] = [
  ["DNoto", "Noto_Sans_wght-700.ttf", "700"],
  ["DNotoM", "Noto_Sans_wght-500.ttf", "500"],
  ["DRobotoC", "Roboto_Condensed_wght-400.ttf", "400"],
  ["DHand", "Nothing_You_Could_Do.ttf", "400"],
  ["DType", "Special_Elite.ttf", "400"],
  ["DBodoni", "Bodoni_Moda_wght-900.ttf", "900"],
];
const fontHandle = delayRender("Loading fonts for PalmerTitles");
Promise.all(
  FONTS.map(([family, file, weight]) => {
    const face = new FontFace(family, `url(${staticFile(`palmer/fonts/${file}`)}) format("truetype")`, { weight });
    return face.load().then(() => document.fonts.add(face));
  }),
)
  .then(() => continueRender(fontHandle))
  .catch((e) => {
    console.error(e);
    continueRender(fontHandle);
  });

const INK = "#151a1b";
const worldTransform = (c: Cam) => `translate(960px, 540px) rotate(${c.r.toFixed(3)}deg) scale(${c.z.toFixed(5)}) translate(${(-c.cx).toFixed(3)}px, ${(-c.cy).toFixed(3)}px)`;

// screen position at the anchor camera -> world position (moves with the world afterwards)
const anchor = (tl: TL, fa: number, sx: number, sy: number) => {
  const c = camAt(tl, fa);
  return { x: c.cx + (sx - 960) / c.z, y: c.cy + (sy - 540) / c.z, k: 1 / c.z };
};

const CardView: React.FC<{ tl: TL; c: Card }> = ({ tl, c }) => {
  const a = anchor(tl, c.fa, c.sx, c.sy);
  return (
    <div style={{ position: "absolute", left: a.x, top: a.y, transformOrigin: "0 0", transform: `scale(${a.k})` }}>
      <div style={{ position: "absolute", top: 0, ...(c.align === "left" ? { left: 0 } : { right: 0 }), textAlign: c.align, whiteSpace: "nowrap", color: INK }}>
        {c.lines.map((l, i) => (
          <div
            key={i}
            style={
              l.style === "big"
                ? { fontFamily: "DNoto", fontWeight: 700, fontSize: 58, lineHeight: "64px", letterSpacing: "0.01em" }
                : l.style === "small"
                  ? { fontFamily: "DRobotoC", fontSize: 26, lineHeight: "30px", letterSpacing: "0.07em", marginTop: 2 }
                  : { fontFamily: "DNotoM", fontWeight: 500, fontSize: 22, lineHeight: "30px", letterSpacing: "0.12em", marginBottom: 2, opacity: 0.85 }
            }
          >
            {l.text}
          </div>
        ))}
      </div>
    </div>
  );
};

const HandView: React.FC<{ tl: TL; h: Hand; t: number }> = ({ tl, h, t }) => {
  const a = anchor(tl, h.fa, h.sx, h.sy);
  return (
    <div style={{ position: "absolute", left: a.x, top: a.y, transformOrigin: "0 0", transform: `scale(${a.k}) rotate(${h.rot}deg)`, opacity: h.op }}>
      {h.words.map((w, i) => {
        const p = clamp((t - h.f0 - i * h.per) / h.per);
        if (p <= 0) return null;
        return (
          <div key={i} style={{ position: "absolute", left: i * h.size * 0.35, top: i * h.size * 1.05, whiteSpace: "nowrap", fontFamily: "DHand", fontSize: h.size, color: "#2a2f30", clipPath: `inset(-20% ${((1 - p) * 100).toFixed(1)}% -20% -5%)` }}>
            {w}
          </div>
        );
      })}
    </div>
  );
};

const SketchView: React.FC<{ tl: TL; s: Sketch }> = ({ tl, s }) => {
  const a = anchor(tl, s.fa, s.sx, s.sy);
  return (
    <div style={{ position: "absolute", left: a.x, top: a.y, transformOrigin: "0 0", transform: `scale(${a.k}) rotate(${s.rot}deg)` }}>
      <Img src={staticFile(`palmer/hw/${s.id}_sk.jpg`)} style={{ position: "absolute", left: -s.w / 2, top: (-s.w * 0.5625) / 2, width: s.w, height: s.w * 0.5625, opacity: s.op, mixBlendMode: "multiply", filter: "grayscale(1) contrast(1.4)", WebkitMaskImage: "radial-gradient(ellipse 50% 50% at 50% 50%, #000 35%, transparent 72%)", maskImage: "radial-gradient(ellipse 50% 50% at 50% 50%, #000 35%, transparent 72%)" }} />
    </div>
  );
};

const HeaderView: React.FC<{ tl: TL; fa: number; lines: string[] }> = ({ tl, fa, lines }) => {
  const a = anchor(tl, fa, 70, 70);
  return (
    <div style={{ position: "absolute", left: a.x, top: a.y, transformOrigin: "0 0", transform: `scale(${a.k})`, fontFamily: "DType", fontSize: 15, lineHeight: "20px", color: "#22282a", opacity: 0.55, whiteSpace: "nowrap" }}>
      {lines.map((l, i) => (
        <div key={i}>{l}</div>
      ))}
      <div style={{ width: 150, height: 1, background: "#22282a", marginTop: 6, opacity: 0.6 }} />
    </div>
  );
};

// ---------------- title: letters assembled from pieces ----------------
const PIECES = ["inset(0 0 62% 0)", "inset(38% 0 30% 0)", "inset(70% 0 0 0)"];
const TitleView: React.FC<{ tl: TL; t: number }> = ({ tl, t }) => {
  const f0 = tl.titleF;
  const big = tl.title.big.split("");
  const small = tl.title.small.split("");
  const zoom = 1 - 0.115 * clamp((t - f0) / (DURATION - f0));
  const at = (i: number, j: number, n: number, a: number, b: number) => f0 + a + Math.floor(hash(i * 7.31 + j * 1.77 + n) * (b - a));
  return (
    <AbsoluteFill style={{ transform: `scale(${zoom.toFixed(5)})` }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 395, textAlign: "center", whiteSpace: "nowrap", fontFamily: "DBodoni", fontWeight: 900, fontSize: 164, lineHeight: "190px", letterSpacing: "0.03em", color: "#0d1112" }}>
        {big.map((ch, i) => (
          <span key={i} style={{ position: "relative", display: "inline-block", minWidth: ch === " " ? 52 : undefined }}>
            <span style={{ visibility: "hidden" }}>{ch === " " ? " " : ch}</span>
            {ch === " "
              ? null
              : PIECES.map((cp, j) => (t >= at(i, j, 1, 0, 15) ? <span key={j} style={{ position: "absolute", left: 0, top: 0, clipPath: cp }}>{ch}</span> : null))}
          </span>
        ))}
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 596, textAlign: "center", whiteSpace: "nowrap", fontFamily: "DNoto", fontWeight: 700, fontSize: 50, letterSpacing: "0.3em", color: "#0d1112" }}>
        {small.map((ch, i) => (
          <span key={i} style={{ position: "relative", display: "inline-block" }}>
            <span style={{ visibility: "hidden" }}>{ch === " " ? " " : ch}</span>
            {ch === " " ? null : ["inset(0 52% 0 0)", "inset(0 0 0 48%)"].map((cp, j) => (t >= at(i, j, 2, 9, 20) ? <span key={j} style={{ position: "absolute", left: 0, top: 0, clipPath: cp }}>{ch}</span> : null))}
          </span>
        ))}
      </div>
      {t >= f0 + 12 ? (
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0 }}>
          <line x1={620} y1={380} x2={760} y2={610} stroke="rgba(235,238,238,0.75)" strokeWidth={1.4} />
          <line x1={1090} y1={400} x2={1180} y2={560} stroke="rgba(235,238,238,0.6)" strokeWidth={1.1} />
          <line x1={1280} y1={470} x2={1400} y2={505} stroke="rgba(235,238,238,0.55)" strokeWidth={1} />
        </svg>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------------- the frame ----------------
const Frame: React.FC<{ version: Version; t: number }> = ({ version, t }) => {
  const tl = getTimeline(version);
  const cam = camAt(tl, t);
  const L = layoutAt(tl, t);
  const hot = tl.hot.some(([a, b]) => t >= a - 0.5 && t < b - 0.5);
  const fi = Math.floor(t + 0.5);
  // paper drifts a little with the camera (parallax) so its texture stays crisp at any zoom
  const px = -((cam.cx - 500) * 0.06 * cam.z) % 300, py = -((cam.cy - 625) * 0.06 * cam.z) % 200;
  return (
    <AbsoluteFill style={{ backgroundColor: "#a9abab", overflow: "hidden" }}>
      <Img src={staticFile("palmer/tex/paper.jpg")} style={{ position: "absolute", left: -340 + px, top: -210 + py, width: 2600, height: 1500, maxWidth: "none" }} />
      {hot ? (
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 46% 52% at 50% 50%, rgba(255,255,255,1) 0%, rgba(255,255,255,0.92) 16%, rgba(255,255,255,0.55) 38%, rgba(255,255,255,0.12) 62%, rgba(255,255,255,0) 80%)" }} />
      ) : null}
      {/* world */}
      <div style={{ position: "absolute", left: 0, top: 0, width: FACE_W, height: FACE_H, transformOrigin: "0 0", transform: worldTransform(cam) }}>
        {tl.sketches.filter((s) => t >= s.f0 - 0.5 && t < s.f1 - 0.5).map((s, i) => <SketchView key={"s" + i} tl={tl} s={s} />)}
        {tl.hands.filter((h) => t >= h.f0 - 0.5 && t < h.f1 - 0.5).map((h, i) => <HandView key={"h" + i} tl={tl} h={h} t={t} />)}
        {tl.header.filter((h) => t >= h.f0 - 0.5 && t < h.f1 - 0.5).map((h, i) => <HeaderView key={"t" + i} tl={tl} fa={h.fa} lines={h.lines} />)}
        <MosaicView L={L} />
        {tl.cards.filter((c) => t >= c.f0 - 0.5 && t < c.f1 - 0.5).map((c, i) => <CardView key={"c" + i} tl={tl} c={c} />)}
      </div>
      {t >= tl.titleF - 0.5 ? <TitleView tl={tl} t={t} /> : null}
      {/* vignette: dark paper edges everywhere (the white-hot centre sits under the world, above the paper) */}
      <AbsoluteFill style={{ background: hot ? "radial-gradient(ellipse 72% 78% at 50% 50%, rgba(0,0,0,0) 30%, rgba(0,0,0,0.38) 62%, rgba(0,0,0,0.72) 86%, rgba(0,0,0,0.86) 100%)" : "radial-gradient(ellipse 66% 72% at 50% 47%, rgba(0,0,0,0) 22%, rgba(0,0,0,0.2) 44%, rgba(0,0,0,0.56) 70%, rgba(0,0,0,0.9) 100%)" }} />
      {/* film damage + grain */}
      <AbsoluteFill style={{ opacity: 0.5, transform: `translate(${(hash(Math.floor(fi / 2)) * 300 - 150).toFixed(1)}px, ${(hash(Math.floor(fi / 2) + 9) * 200 - 100).toFixed(1)}px)` }}>
        <Img src={staticFile(`palmer/tex/scratch${Math.floor(fi / 2) % 3}.png`)} style={{ position: "absolute", left: -340, top: -210, width: 2600, height: 1500, maxWidth: "none" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile(`palmer/tex/grain${fi % 4}.png`)})`, backgroundSize: "960px 540px", backgroundPosition: `${Math.round(hash(fi) * 960)}px ${Math.round(hash(fi + 0.5) * 540)}px`, mixBlendMode: "overlay", opacity: 0.22 }} />
    </AbsoluteFill>
  );
};

export const PalmerTitles: React.FC<{ version?: Version; subOffset?: number }> = ({ version = "palmer", subOffset }) => {
  const frame = useCurrentFrame();
  return <Frame version={version} t={frame + (subOffset ?? 0)} />;
};
export const easeOut = easeOutCubic;
