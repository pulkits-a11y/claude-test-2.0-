import React from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import cam from "./camera.json";

// "His name is Palmer Luckey. At 17, he decides every VR headset on the market sucks, so he builds his own in his
// parents' garage, Oculus Rift."  (VO 22.75-32.25 s of palmer_luckey_vo.mp3)
// Rebuilt on the opening of reel Dg0Usm4uyAT (mosycreate, "Do you know this man?"), measured frame by frame at 1440 px:
//   f2-f11   a cut-out at 1.2x drifts up, a grey band opens behind his chest (f6), the cut-out shrinks 3.4% and is cropped
//            to the card with his hair over its top (f9), then the card photo (f11); words fade up from a blur, sliding
//            left ~13 px, one at a time
//   card 1   the whole picture zooms in slowly (+3%/s, linear) while the type keeps its pixel size and rides the card's
//            edge; here the portrait clicks through Palmer over the years
//   f56-f66  the new line snaps in, the old ones jump up as grey ghosts, the card steps back twice (f57, f60) with no blur,
//            the collage fades in sharp over ~0.2 s
//   collage  lines snap in and the block re-centres in the same frame; the picture keeps zooming (+3%/s) while each
//            photo drifts up at its own constant speed (parallax, not a wobble)
//   f134-f157 an S-curve push into the card (x1.36) under a light defocus; the old type stays put and is covered by the
//            card; Tesla dissolves into Einstein (f142-f153); the new lines fade up from a blur
//   f158-f282 the pan: a slow creep, a peak at the middle, a long soft landing, climbing slightly, the zoom breathing
//            (-3% then +4%); the last wall's words fade up one by one as it lands
//   f284-f304 a push-in of +11% on the whole wall, type included, as the window light comes in
// Type: Inter Display Regular + Inter Bold (newest line bold), paper #d4cdca, ink #38322f.
export const PV_FPS = 30;
export const PV_DUR = 9.5;
export const PV_FRAMES = Math.round(PV_DUR * PV_FPS);
const W = 1920;
const H = 1080;
const PAPER = "#d5cecb";
const INK = "#3a3431";
const INK_BOLD = "#2c2826";
// type sizes are the reel's, mapped by each beat's visible picture height (its letterbox moves)
const TYPE1 = 61.5; // card 1: cap 45 px, baseline to baseline 80
const LINE1 = 80;
const TYPE2 = 69.5; // collage: cap 50.5 px, 91
const LINE2 = 91;
const LINE3 = 100; // card 2 (reel 67 px at 960)
const TYPE3 = 80; // cap 58 px (reel 39 px at 960)
const TYPE4 = 103; // the last wall, inside its group (114 px on screen after the push)
const CARD_W = 550;
const CARD_H = 688;

// ------------------------------------------------------------------------------------------------ timing (seconds)
// (camera.json holds the same moments for the camera)
const T_CUT = 2 / 30; // reel f2: the cut-out appears
const T_BAND = 6 / 30; // f6: the grey band behind his chest
const T_CLIP = 9 / 30; // f9: the cut-out shrinks 3.4% and is cropped to the card; the backdrop fills down
const T_CARD = 11 / 30; // f11: the card photo
const CLICKS = [1.04, 1.2, 1.36, 1.52, 1.68, 1.84]; // the portrait clicks through the years on "Palmer Luckey"
const CLICK_END = 2.0; // back to the official headshot
const PULL = 2.24; // "At 17," snaps in (reel f56) and the pull-back starts (eased over 0.45 s, rendered at 15 fps)
const STEP1 = PULL + 1 / 30; // the brackets turn into crop marks
const PULL_END = 2.69; // the collage framing
const COLLAGE_IN = 2.3; // the collage fades in from a blur over 0.45 s
const PUSH = 5.74; // the push into card 2 (reel f134)
const PUSH_END = PUSH + 0.36; // card 2 settled
const B4X = 2700; // the last wall (the camera's end point in camera.json)
const B4Y = -122;
const K4 = 1.104; // the last wall's group scale (designed at zoom 1.107, seen at 1.0044 after the push)
const LIGHT0 = 8.45; // window light comes in (reel f276-f288), faint
const LIGHT1 = 8.95;

const FONTS: [string, string, string, string][] = [
  ["PVDisp", "palmer_vr/fonts/InterDisplay-Regular.otf", "400", "normal"],
  ["PVText", "palmer_vr/fonts/Inter-Regular.otf", "400", "normal"],
  ["PVBold", "palmer_vr/fonts/Inter-Bold.otf", "700", "normal"],
  ["PVTinos", "dist/fonts/Tinos-Regular.ttf", "400", "normal"],
  ["PVTinosB", "dist/fonts/Tinos-Bold.ttf", "700", "normal"],
  ["PVTinosI", "dist/fonts/Tinos-Italic.ttf", "400", "italic"],
  ["PVCond", "dist/fonts/NotoSerifDisplay-XCondExtraBold.ttf", "800", "normal"],
  ["PVArch", "dist/fonts/Archivo-ExpandedBlack.ttf", "900", "normal"],
  ["PVHand", "palmer/fonts/Nothing_You_Could_Do.ttf", "400", "normal"],
  ["PVType", "palmer/fonts/Special_Elite.ttf", "400", "normal"],
];
const fontHandle = delayRender("Loading fonts for PalmerVR");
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

// ------------------------------------------------------------------------------------------------ easing
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const EASE: Record<string, (x: number) => number> = {
  linear: (x) => clamp(x),
  outCubic: (x) => 1 - Math.pow(1 - clamp(x), 3),
  inCubic: (x) => Math.pow(clamp(x), 3),
  outQuad: (x) => 1 - Math.pow(1 - clamp(x), 2),
  inQuad: (x) => Math.pow(clamp(x), 2),
  outSine: (x) => Math.sin((clamp(x) * Math.PI) / 2),
  inOutSine: (x) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(x)),
  inOutCubic: (x) => {
    const v = clamp(x);
    return v < 0.5 ? 4 * v * v * v : 1 - Math.pow(-2 * v + 2, 3) / 2;
  },
};
const ramp = (t: number, a: number, b: number, e = "linear") => EASE[e]((t - a) / (b - a));
const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
// monotone cubic (PCHIP) through measured points [[u, v], ...]
function pchip(pts: number[][], u: number) {
  const n = pts.length;
  if (u <= pts[0][0]) return pts[0][1];
  if (u >= pts[n - 1][0]) return pts[n - 1][1];
  const h: number[] = [];
  const d: number[] = [];
  for (let i = 0; i < n - 1; i++) {
    h.push(pts[i + 1][0] - pts[i][0]);
    d.push((pts[i + 1][1] - pts[i][1]) / h[i]);
  }
  const m: number[] = new Array(n).fill(0);
  m[0] = d[0];
  m[n - 1] = d[n - 2];
  for (let i = 1; i < n - 1; i++) {
    if (d[i - 1] * d[i] <= 0) m[i] = 0;
    else {
      const w1 = 2 * h[i] + h[i - 1];
      const w2 = h[i] + 2 * h[i - 1];
      m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i]);
    }
  }
  let i = 0;
  while (i < n - 2 && u > pts[i + 1][0]) i++;
  const s = (u - pts[i][0]) / h[i];
  const s2 = s * s;
  const s3 = s2 * s;
  return (2 * s3 - 3 * s2 + 1) * pts[i][1] + (s3 - 2 * s2 + s) * h[i] * m[i] + (-2 * s3 + 3 * s2) * pts[i + 1][1] + (s3 - s2) * h[i] * m[i + 1];
}
// piecewise-linear keys [[t, v], ...]
function keys(k: number[][], t: number) {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) if (t < k[i][0]) return lerp(k[i - 1][1], k[i][1], (t - k[i - 1][0]) / (k[i][0] - k[i - 1][0]));
  return k[k.length - 1][1];
}

// ------------------------------------------------------------------------------------------------ camera
type Seg = [number, number, number, string] | ["set", number, number] | ["table", number, number, number, number[][]];
function channel(segs: Seg[], base: number, t: number, log: boolean) {
  const enc = (v: number) => (log ? Math.log(v) : v);
  let v = enc(base);
  for (const s of segs) {
    if (s[0] === "set") {
      if (t >= (s[1] as number)) {
        v = enc(s[2] as number);
        continue;
      }
      break;
    }
    if (s[0] === "table") {
      const [, t0, t1, to, pts] = s as ["table", number, number, number, number[][]];
      if (t < t0) break;
      if (t >= t1) {
        v = enc(to);
        continue;
      }
      v = v + (enc(to) - v) * pchip(pts, (t - t0) / (t1 - t0));
      break;
    }
    const [t0, t1, to, e] = s as [number, number, number, string];
    if (t < t0) break;
    if (t >= t1) {
      v = enc(to);
      continue;
    }
    v = v + (enc(to) - v) * EASE[e]((t - t0) / (t1 - t0));
    break;
  }
  return log ? Math.exp(v) : v;
}
export function camera(t: number) {
  return {
    z: channel(cam.z as Seg[], cam.base.z, t, true),
    x: channel(cam.x as Seg[], cam.base.x, t, false),
    y: channel(cam.y as Seg[], cam.base.y, t, false),
  };
}
type Cam = ReturnType<typeof camera>;
const toScreen = (c: Cam, bx: number, by: number) => ({ x: W / 2 + (bx - c.x) * c.z, y: H / 2 + (by - c.y) * c.z });
const cardRect = (c: Cam) => {
  const p = toScreen(c, 0, 0);
  const w = CARD_W * c.z;
  const h = CARD_H * c.z;
  return { cx: p.x, cy: p.y, l: p.x - w / 2, r: p.x + w / 2, t: p.y - h / 2, b: p.y + h / 2, w, h };
};

// the push's defocus (screen px; reel f136-f158, measured on the card's edge, less the zoom's own motion blur)
const DEFOCUS = [[0, 0], [0.067, 1.5], [0.133, 3.5], [0.2, 5], [0.27, 5], [0.4, 4], [0.53, 4], [0.6, 3.5], [0.67, 2.5], [0.73, 1.2], [0.8, 0]];
const defocus = (t: number) => (t < PUSH || t > PUSH + 0.8 ? 0 : keys(DEFOCUS, t - PUSH));
// Einstein's share of the dissolve, reel f142-f153 (0.13, 0.45, 0.49, 0.81, 0.9, 1)
const DISSOLVE = [[0.24, 0], [0.267, 0.13], [0.333, 0.45], [0.4, 0.49], [0.433, 0.8], [0.533, 0.9], [0.6, 0.93], [0.633, 1]];
const dissolve = (t: number) => clamp(pchip(DISSOLVE, t - PUSH));

// ------------------------------------------------------------------------------------------------ board pieces
// A print on the wall. The reel's photos never wobble: each drifts at its own constant speed (px/s, deg/s, scale/s).
const Photo: React.FC<{
  src: string; x: number; y: number; w: number; h: number; rot?: number; t: number; t0: number; seed: number;
  drift?: [number, number, number, number]; fadeOut?: [number, number]; blur?: number; radius?: number; shadow?: number; dur?: number; tone?: string; children?: React.ReactNode;
}> = ({ src, x, y, w, h, rot = 0, t, t0, seed, drift, fadeOut, blur = 0, radius = 7, shadow = 0.22, dur = 0.28, tone, children }) => {
  if (t < t0) return null;
  const a = EASE.outQuad((t - t0) / dur);
  const out = fadeOut ? 1 - ramp(t, fadeOut[0], fadeOut[1], "inQuad") : 1;
  const o = a * out;
  if (o <= 0.001) return null;
  const [vx, vy, vr, vs] = drift ?? [(hash(seed * 1.7) - 0.5) * 4, -2 * hash(seed * 2.3), (hash(seed * 3.1) - 0.5) * 0.1, 0.003 * hash(seed * 4.7)];
  const dt = t - t0;
  const b = blur + (1 - a) * 5;
  return (
    <div
      style={{
        position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: o,
        transform: `translate(${vx * dt}px, ${vy * dt}px) rotate(${rot + vr * dt}deg) scale(${(1 + vs * dt) * (1 + (1 - a) * 0.035)})`,
        filter: b > 0.05 ? `blur(${b}px)` : undefined,
        borderRadius: radius, overflow: "hidden",
        boxShadow: `0 ${8 + shadow * 10}px ${22 + shadow * 20}px rgba(48,36,30,${shadow})`,
      }}
    >
      {src ? <Img src={staticFile(`palmer_vr/img/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", display: "block", filter: tone }} /> : null}
      {children}
      {/* a faded print: soft light edge and a hair of warmth */}
      <div style={{ position: "absolute", inset: 0, borderRadius: radius, boxShadow: "inset 0 0 0 3px rgba(236,229,222,0.55), inset 0 0 26px rgba(40,30,24,0.20)" }} />
    </div>
  );
};
const driftFor = (seed: number, vy: [number, number], vs: [number, number], vr = 0.3, vx = 6): [number, number, number, number] => [
  (hash(seed * 1.7) - 0.5) * vx, -lerp(vy[0], vy[1], hash(seed * 2.3)), (hash(seed * 3.1) - 0.5) * vr, lerp(vs[0], vs[1], hash(seed * 4.7)),
];

// name tags on the cards: white boxes that open from their centre (reel f14-f21, f24-f28) and close again (f126-f132)
const Tag: React.FC<{ text: string; t: number; t0: number; t1?: number; top: number; left?: number; right?: number; size?: number }> = ({ text, t, t0, t1, top, left, right, size = 38 }) => {
  if (t < t0) return null;
  const p = EASE.outCubic((t - t0) / 0.2) * (t1 === undefined ? 1 : 1 - EASE.outCubic((t - t1) / 0.2));
  if (p <= 0.002) return null;
  const inset = (1 - p) * 50;
  return (
    <div
      style={{
        position: "absolute", top, left, right, padding: `${size * 0.18}px ${size * 0.45}px ${size * 0.21}px`, background: "#e7e4e1", color: "#1f1c1b",
        fontFamily: "PVText", fontSize: size, lineHeight: 1.0, letterSpacing: "-0.01em", whiteSpace: "pre",
        clipPath: `inset(0 ${inset}% 0 ${inset}%)`, opacity: clamp((t - t0) / 0.05),
      }}
    >
      {text}
    </div>
  );
};

// card 1's photo: the official headshot, or the portraits clicking through the years
function cardPhoto(t: number) {
  if (t < CLICKS[0] || t >= CLICK_END) return "card1.jpg";
  let i = 0;
  while (i < CLICKS.length - 1 && t >= CLICKS[i + 1]) i++;
  return `portrait_${i + 1}.jpg`;
}
const FACE = "53.45% 29.1%"; // card 1's eyes (scripts/palmer_vr/prep_portraits.py): the cut-out scales about them

const Card1: React.FC<{ t: number }> = ({ t }) => {
  if (t < T_CUT || t > PUSH + 0.65) return null;
  // the grey backdrop: a band behind the chest (f6-f8), down to the bottom (f9-f10), the whole card (f11)
  const inset = t < T_BAND ? null : t < T_CLIP ? "inset(32.6% 0 27.2% 0)" : t < T_CARD ? "inset(12.9% 0 0.7% 0)" : "none";
  const src = t < T_CARD ? "card1.jpg" : cardPhoto(t);
  return (
    <div style={{ position: "absolute", left: -CARD_W / 2, top: -CARD_H / 2, width: CARD_W, height: CARD_H }}>
      {inset ? <Img src={staticFile(`palmer_vr/img/${src}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", clipPath: inset === "none" ? undefined : inset }} /> : null}
      {t < T_CARD ? (
        // the cut-out: 1.2x the card's portrait (f2-f8), 1.16x and cropped to the card below its top edge (f9-f10)
        <div style={{ position: "absolute", inset: 0, clipPath: t >= T_CLIP ? "inset(-60% 0 0 0)" : undefined }}>
          <Img
            src={staticFile("palmer_vr/img/card1_cut.png")}
            style={{
              position: "absolute", inset: 0, width: "100%", height: "100%", transformOrigin: FACE, transform: `scale(${t < T_CLIP ? 1.2 : 1.159})`,
              filter: t < T_CUT + 1 / 30 ? "blur(1.6px)" : undefined,
            }}
          />
        </div>
      ) : null}
      <Tag text="Palmer" t={t} t0={0.47} t1={PUSH - 0.27} top={CARD_H - 49 - 2 * 56} left={19} size={40} />
      <Tag text="Luckey" t={t} t0={0.8} t1={PUSH - 0.25} top={CARD_H - 49 - 56} left={19} size={40} />
    </div>
  );
};

// card 2 dissolves in over card 1 (reel f142-f153)
const Card2: React.FC<{ t: number }> = ({ t }) => {
  if (t < PUSH + 0.24) return null;
  const o = dissolve(t);
  return (
    <div style={{ position: "absolute", left: -CARD_W / 2, top: -CARD_H / 2, width: CARD_W, height: CARD_H, opacity: o }}>
      <Img src={staticFile("palmer_vr/img/card2.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />
      <Tag text="Long Beach," t={t} t0={PUSH + 0.42} top={CARD_H - 33 - 2 * 41.5 - 3} right={17} size={30} />
      <Tag text="California" t={t} t0={PUSH + 0.55} top={CARD_H - 33 - 41.5} right={17} size={30} />
    </div>
  );
};

// the old headsets around card 1 ("every VR headset on the market"); reel f100 positions mapped to the board
const COLLAGE: [string, number, number, number, number][] = [
  // top row (cut by the frame's top edge, close above the card so no empty band opens as they rise)
  ["vr_helm_b.jpg", -1150, -600, 510, 534],
  ["famicom3d.jpg", -380, -600, 686, 468],
  ["vb_leds.jpg", 560, -640, 520, 520],
  // left
  ["vb_set.jpg", -800, -20, 532, 705],
  ["vb_visor.jpg", -1350, 420, 480, 560],
  // bottom row
  ["nasa_view.jpg", -620, 640, 510, 634],
  ["vb_ctrl.jpg", 60, 640, 641, 416],
  ["famicom_b.jpg", 760, 680, 541, 517],
  // right, below the type
  ["vr_helm.jpg", 1180, 450, 413, 755],
];
const Collage: React.FC<{ t: number }> = ({ t }) => {
  if (t < COLLAGE_IN || t > PUSH + 0.4) return null;
  // all at once, from a blur (reel f60 0.41 soft, f63 0.81, f66 1.0), slowed to 0.45 s; out under the push's blur
  const p = ramp(t, COLLAGE_IN, COLLAGE_IN + 0.45, "outQuad");
  const o = p * (1 - ramp(t, PUSH + 0.07, PUSH + 0.3));
  if (o <= 0.002) return null;
  const b = 6 * (1 - p);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, opacity: o, filter: b > 0.05 ? `blur(${b}px)` : undefined }}>
      {COLLAGE.map(([src, x, y, w, h], i) => (
        // each photo rises slowly at its own speed (14-26 board px/s) and grows a touch: parallax, never a wobble
        <Photo key={i} src={src} x={x} y={y} w={w} h={h} t={t} t0={COLLAGE_IN} dur={0.001} seed={40 + i} drift={driftFor(40 + i, [14, 26], [0, 0.004], 0.2, 4)} blur={0.7} tone="contrast(0.78) brightness(1.1)" />
      ))}
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ clippings (pan)
const NEWS_TONE: React.CSSProperties = { filter: "grayscale(1) sepia(0.18) contrast(0.92) brightness(0.97)" };
const Rule: React.FC<{ h?: number; mt?: number; mb?: number }> = ({ h = 1.4, mt = 0, mb = 0 }) => (
  <div style={{ height: h, background: "#2b2726", opacity: 0.85, marginTop: mt, marginBottom: mb }} />
);
const Clipping: React.FC<{
  w: number; h: number; masthead: string; date: string; head: string; sub?: string; body: string; photo?: string; photoH?: number; photoPos?: string; photoZoom?: number; headSize?: number; fit?: [number, number];
}> = ({ w, h, masthead, date, head, sub, body, photo, photoH = 220, photoPos, photoZoom = 1, headSize = 46, fit }) => (
  <div style={{ position: "relative", width: w, height: h, overflow: "hidden", color: "#221f1e", transformOrigin: "0 0", transform: fit ? `scale(${fit[0] / w}, ${fit[1] / h})` : undefined, ...NEWS_TONE }}>
    <Img src={staticFile("dist/tex/newsprint.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
    <div style={{ position: "absolute", inset: 0, padding: "18px 22px" }}>
      <div style={{ display: "flex", justifyContent: "space-between", fontFamily: "PVTinos", fontSize: 12, letterSpacing: "0.08em" }}>
        <span>{date}</span>
        <span>PAGE 3</span>
      </div>
      <Rule mt={5} />
      <div style={{ textAlign: "center", fontFamily: "PVArch", fontSize: 25, letterSpacing: "0.02em", margin: "7px 0 5px", lineHeight: 1 }}>{masthead}</div>
      <Rule h={2.2} mb={10} />
      <div style={{ fontFamily: "PVCond", fontSize: headSize, lineHeight: 1.0, textAlign: "center", textTransform: "uppercase" }}>{head}</div>
      {sub ? <div style={{ fontFamily: "PVTinosI", fontSize: 16, lineHeight: 1.25, textAlign: "center", margin: "9px 10px 10px" }}>{sub}</div> : null}
      {photo ? (
        <div style={{ height: photoH, margin: "6px 0 10px", overflow: "hidden", border: "1px solid #2a2626" }}>
          <Img src={staticFile(`palmer_vr/img/${photo}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: photoPos, transformOrigin: photoPos, transform: photoZoom !== 1 ? `scale(${photoZoom})` : undefined }} />
        </div>
      ) : null}
      <div style={{ columnCount: 2, columnGap: 16, columnRule: "1px solid rgba(30,27,28,0.45)", fontFamily: "PVTinos", fontSize: 13.5, lineHeight: 1.32, textAlign: "justify" }}>
        {body} {body}
      </div>
    </div>
  </div>
);

const Notebook: React.FC = () => (
  <div
    style={{
      position: "relative", width: 520, height: 680, overflow: "hidden",
      background: "repeating-linear-gradient(#ece8e2 0px, #ece8e2 33px, #b9c3c9 34px, #ece8e2 35px)",
      fontFamily: "PVHand", color: "#2c3340", fontSize: 27, lineHeight: "35px", padding: "70px 36px 0 70px", boxSizing: "border-box",
      filter: "grayscale(0.85) contrast(0.95)",
    }}
  >
    <div style={{ position: "absolute", left: 54, top: 0, bottom: 0, width: 2, background: "#c98f8f", opacity: 0.7 }} />
    <div>Rift - prototype 6</div>
    <div>FOV ~ 90° h / 110° diag</div>
    <div>2 lenses, one per eye</div>
    <div>warp the image in software</div>
    <div>to undo the lens distortion</div>
    <div>tracker: 1000 Hz</div>
    <svg width="380" height="210" viewBox="0 0 380 210" style={{ marginTop: 14 }}>
      <g fill="none" stroke="#2c3340" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
        <path d="M40 60 L300 52 Q330 52 332 80 L336 150 Q336 176 306 178 L70 184 Q42 184 40 156 Z" />
        <path d="M86 92 a34 30 0 1 0 0.1 0 M206 90 a34 30 0 1 0 0.1 0" />
        <path d="M24 100 Q4 104 8 128 M352 96 Q372 100 368 126" />
        <path d="M150 120 L178 120" />
      </g>
    </svg>
  </div>
);

const Chalkboard: React.FC<{ size?: number }> = ({ size = 96 }) => (
  <div
    style={{
      position: "relative", width: "100%", height: "100%", background: "radial-gradient(ellipse at 40% 40%, #4f4e4b, #353432)",
      display: "flex", alignItems: "center", justifyContent: "center", fontFamily: "PVHand", color: "rgba(232,230,224,0.84)", fontSize: size,
      letterSpacing: "0.02em",
    }}
  >
    110° FOV
  </div>
);

const NEWS_BODY =
  "Unhappy with every headset he could buy, Palmer Luckey started building his own in his parents' garage in Long Beach, California. He collected dozens of old head-mounted displays, took them apart and learned why they failed: narrow views, heavy optics and lag.";
const KICK_BODY =
  "More than 9,500 backers pledged $2,437,429 for the Oculus Rift developer kit, a $300 headset with a 110-degree field of view, built from off-the-shelf parts and a single screen split between the eyes.";

// the wall the camera crosses (reel f175-f240): two columns of clippings and photos, then bare paper before the last wall
const PanBoard: React.FC<{ t: number }> = ({ t }) => {
  if (t < 5.9 || t > 7.7) return null;
  const P = (p: Omit<React.ComponentProps<typeof Photo>, "t" | "drift">) => <Photo {...p} t={t} drift={driftFor(p.seed, [0, 4], [0, 0.004], 0.1, 3)} />;
  const C = (props: React.ComponentProps<typeof Clipping>) => (
    <div style={{ position: "absolute", inset: 0 }}>
      <Clipping {...props} />
    </div>
  );
  return (
    <>
      <P src="" x={1000} y={-300} w={372} h={344} rot={-0.8} t0={5.95} seed={71} shadow={0.16} radius={2}>
        <C w={560} h={518} fit={[372, 344]} masthead="THE COASTLINE CHRONICLE" date="LONG BEACH" head="Local teen builds his own VR headset" body={NEWS_BODY} photo="solder.jpg" photoH={170} headSize={40} />
      </P>
      <P src="bench_wide.jpg" x={980} y={60} w={447} h={351} rot={0.6} t0={5.97} seed={72} />
      <P src="dk1_smile.jpg" x={1030} y={430} w={420} h={235} rot={-0.5} t0={5.99} seed={73} />
      <P src="" x={1330} y={-330} w={300} h={380} rot={0.8} t0={6.01} seed={75} shadow={0.16} radius={2}>
        <C w={420} h={532} fit={[300, 380]} masthead="TECH WEEKLY" date="SEPT. 1, 2012" head="Backers pour $2.4 million into the Rift" body={KICK_BODY} headSize={36} />
      </P>
      <P src="" x={1450} y={90} w={520} h={680} rot={1.2} t0={6.03} seed={77} shadow={0.14} radius={2}>
        <div style={{ position: "absolute", inset: 0 }}>
          <Notebook />
        </div>
      </P>
      <P src="sketch.jpg" x={1350} y={520} w={420} h={236} rot={0.7} t0={6.05} seed={79} />
    </>
  );
};

// ------------------------------------------------------------------------------------------------ the last wall (B4)
const B4Word: React.FC<{ text: string; t: number; t0: number; font: string; size: number; color: string; last?: boolean }> = ({ text, t, t0, font, size, color, last }) => {
  // reel f256-f282: each word fades up in place over ~3 frames
  const p = t < t0 ? 0 : EASE.outQuad((t - t0) / 0.1);
  return (
    <span
      style={{
        display: "inline-block", fontFamily: font, fontSize: size, color, whiteSpace: "pre", opacity: p,
        filter: p > 0 && p < 0.99 ? `blur(${(1 - p) * 2}px)` : undefined, marginRight: last ? 0 : size * 0.27,
      }}
    >
      {text}
    </span>
  );
};
const B4_TEXT_CY = B4Y - 62; // the statement's block centre (line 1's cap top to line 2's baseline)
const LIGHT_BOX = { l: B4X - 1900, t: B4Y - 1210, w: 3600, h: 2400 };
const Finale: React.FC<{ t: number }> = ({ t }) => {
  if (t < 6.5) return null;
  // the reel's last-wall photos float a little on their own (+2%/s growth against the type, a slow rise)
  const P = (p: Omit<React.ComponentProps<typeof Photo>, "t" | "drift">) => <Photo {...p} t={t} dur={0.4} shadow={0.12} drift={driftFor(p.seed, [4, 12], [0.012, 0.022], 0.2)} />;
  const light = ramp(t, LIGHT0, LIGHT1, "inOutSine");
  const words: [string, number][] = [["in", 6.82], ["his", 6.97], ["parents'", 7.07], ["garage", 7.45]]; // on the voice
  const lightMove = `translate(${(t - LIGHT0) * 26}px, ${(t - LIGHT0) * 9}px) scaleX(-1)`;
  // the reel's statement sits in the light: the window's shadows fall around it, faint, and barely touch the type
  const clearPatch = `radial-gradient(ellipse 820px 330px at ${B4X - LIGHT_BOX.l}px ${B4_TEXT_CY - LIGHT_BOX.t}px, rgba(0,0,0,0.2) 0%, rgba(0,0,0,0.26) 50%, #000 100%)`;
  const lightLayer = (src: string, blend: React.CSSProperties["mixBlendMode"], o: number) => (
    <div
      style={{
        position: "absolute", left: LIGHT_BOX.l, top: LIGHT_BOX.t, width: LIGHT_BOX.w, height: LIGHT_BOX.h, mixBlendMode: blend, opacity: o,
        maskImage: clearPatch, WebkitMaskImage: clearPatch,
      }}
    >
      <Img src={staticFile(`palmer_vr/img/${src}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", transform: lightMove }} />
    </div>
  );
  const TONE = "contrast(0.88) brightness(1.07)";
  return (
    <div style={{ position: "absolute", left: 0, top: 0, transformOrigin: `${B4X}px ${B4Y}px`, transform: `scale(${K4})` }}>
      {/* soft photos framing the statement like the reel's f300 wall: two along the top edge, the slate right of the
          first line, a light clipping bottom-left, a photo bottom-right, none touching the type */}
      <P src="dk1_on.jpg" x={B4X - 604} y={B4Y - 392} w={468} h={272} rot={-2.5} t0={6.65} seed={91} blur={4.5} tone={TONE} />
      <P src="desk.jpg" x={B4X - 72} y={B4Y - 431} w={432} h={250} rot={1.5} t0={6.5} seed={92} blur={4.5} tone={TONE} />
      <P src="" x={B4X + 649} y={B4Y - 302} w={396} h={221} rot={2.5} t0={6.6} seed={93} blur={2.2} radius={4}>
        <Chalkboard size={80} />
      </P>
      <P src="" x={B4X - 455} y={B4Y + 329} w={595} h={396} rot={-1} t0={6.45} seed={96} blur={2} radius={2}>
        <div style={{ position: "absolute", inset: 0 }}>
          <Clipping w={760} h={506} fit={[595, 396]} masthead="TECH WEEKLY" date="AUG. 1, 2012" head="Oculus Rift: step into the game" body={KICK_BODY} photo="dk1_front.jpg" photoH={236} photoPos="88% 80%" photoZoom={1.5} headSize={40} />
        </div>
      </P>
      <P src="wear_dk1.jpg" x={B4X + 446} y={B4Y + 306} w={540} h={414} rot={2} t0={6.55} seed={95} blur={3} tone={TONE} />
      {/* window light falling across the wall: faint, and kept off the statement */}
      {light > 0.001 ? (
        <>
          {lightLayer("window_mul.jpg", "multiply", 0.5 * light)}
          {lightLayer("window_light.png", "soft-light", 0.25 * light)}
        </>
      ) : null}
      {/* the statement, centred on the wall: a light line over a bold one, lines left-aligned (reel f300) */}
      <div style={{ position: "absolute", left: B4X, top: B4Y - 84 - TYPE4 * 0.8635, transform: "translateX(-50%)", lineHeight: 1, whiteSpace: "nowrap" }}>
        <div style={{ height: 117.5 }}>
          {words.map(([w, t0], i) => (
            <B4Word key={w} text={w} t={t} t0={t0} font="PVDisp" size={TYPE4} color="#504b48" last={i === words.length - 1} />
          ))}
        </div>
        <div>
          <B4Word text="Oculus" t={t} t0={8.33} font="PVBold" size={TYPE4} color="#262321" />
          <B4Word text="Rift" t={t} t0={8.55} font="PVBold" size={TYPE4} color="#262321" last />
        </div>
      </div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ screen-space type
type Line = { sec: number; words: [string, number][] };
const LINES: Line[] = [
  { sec: 1, words: [["His", 0.24]] },
  { sec: 1, words: [["name", 0.36], ["is", 0.56]] },
  { sec: 1, words: [["Palmer", 1.02], ["Luckey.", 1.18]] },
  { sec: 2, words: [["At 17,", 2.24]] },
  { sec: 2, words: [["he decides", 2.98]] },
  { sec: 2, words: [["every VR headset", 3.7]] },
  { sec: 2, words: [["on the market", 4.47]] },
  { sec: 2, words: [["sucks.", 5.17]] },
  { sec: 3, words: [["So he", 6.0]] },
  { sec: 3, words: [["builds", 6.17]] },
  { sec: 3, words: [["his own.", 6.38]] },
];
const t0Of = (l: Line) => l.words[0][1];
const SEC1 = LINES.filter((l) => l.sec === 1);
const SEC2 = LINES.filter((l) => l.sec === 2);
const SEC3 = LINES.filter((l) => l.sec === 3);
// the collage block sits lower while it is short: its centre level with the card's for one line, ~64 px above it by four
// (reel f57 / f62 / f100); screen px per line count
const LIFT2 = [57.5, 19.4, 9, 2.4, -2];
const shown2 = (t: number) => SEC2.filter((l) => t0Of(l) <= t).length;
const sec2Off = (k: number, j: number) => (j - (k - 1) / 2) * LINE2 + LIFT2[Math.min(k, LIFT2.length) - 1];

type Style = { opacity: number; blur: number; dx: number; dy: number };
// how a word arrives, per section (reel): card 1 fades up from a blur sliding left ~13 px over 4 frames; the collage's
// lines snap in within a frame; card 2's fade up from a blur over ~4-5 frames
function arrive(sec: number, t: number, t0: number): Style {
  if (sec === 1) {
    const p = EASE.outQuad((t - t0) / 0.133);
    return { opacity: p, blur: (1 - p) * 4, dx: (1 - p) * 13, dy: 0 };
  }
  if (sec === 2) return { opacity: t >= t0 ? 1 : 0, blur: 0, dx: 0, dy: 0 };
  const p = EASE.outQuad((t - t0) / 0.15);
  return { opacity: p, blur: (1 - p) * 5, dx: 0, dy: 0 };
}

const TextLine: React.FC<{ words: [string, number][]; t: number; sec: number; x: number; y: number; size: number; bold: boolean; align: "left" | "right"; opacity?: number; color?: string }> = ({ words, t, sec, x, y, size, bold, align, opacity = 1, color }) => (
  <div
    style={{
      position: "absolute", left: align === "left" ? x : undefined, right: align === "right" ? W - x : undefined, top: y - 0.8635 * size,
      fontFamily: bold ? "PVBold" : "PVDisp", fontSize: size, lineHeight: 1, letterSpacing: bold ? "-0.012em" : "-0.006em",
      color: color ?? (bold ? INK_BOLD : INK), whiteSpace: "pre", opacity,
    }}
  >
    {words.map(([w, t0], i) => {
      if (t < t0) return null;
      const s = arrive(sec, t, t0);
      return (
        <React.Fragment key={i}>
          {i ? " " : ""}
          <span style={{ display: "inline-block", opacity: s.opacity, filter: s.blur > 0.05 ? `blur(${s.blur}px)` : undefined, transform: s.dx || s.dy ? `translate(${s.dx}px, ${s.dy}px)` : undefined }}>{w}</span>
        </React.Fragment>
      );
    })}
  </div>
);

const TypeLayer: React.FC<{ t: number; c: Cam; secs: number[] }> = ({ t, c, secs }) => {
  const out: React.ReactNode[] = [];
  const r = cardRect(c);
  // the collage type keeps its place through the pull-back's steps and through the push (where the card covers it)
  const r2 = t < PULL_END ? cardRect(camera(PULL_END)) : t >= PUSH ? cardRect(camera(PUSH)) : r;
  const k2 = shown2(t);
  const anchor2 = (j: number) => r2.cy - 41.5 + sec2Off(Math.max(1, k2), j);
  if (secs.includes(1)) {
    if (t < PULL) {
      // card 1: anchored to the card's right edge, in screen px (the type keeps its size while the picture zooms)
      const anchor1 = r.t + 0.153 * r.h + 45;
      SEC1.forEach((ln, j) => {
        if (t < t0Of(ln)) return;
        out.push(<TextLine key={`1-${j}`} words={ln.words} t={t} sec={1} x={r.r + 35} y={anchor1 + j * LINE1} size={TYPE1} bold={j === SEC1.length - 1} align="left" />);
      });
    } else if (t < t0Of(SEC2[2])) {
      // reel f56: the last two lines jump up as grey ghosts over the new one ("You know" ~0.4, "This man?" ~0.45);
      // the upper goes with the second new line, the lower fades to ~0.2 then goes with the third (f59, f71)
      const ghosts: [number, number][] = [[1, t < t0Of(SEC2[1]) ? 0.4 : 0], [2, t < t0Of(SEC2[1]) ? 0.45 : 0.2]];
      ghosts.forEach(([j, o]) => {
        if (o <= 0) return;
        const y = anchor2(0) - (SEC1.length - j) * LINE2 - 36;
        out.push(<TextLine key={`g-${j}`} words={SEC1[j].words} t={99} sec={2} x={r2.r + 28} y={y} size={TYPE2} bold={false} align="left" opacity={o} />);
      });
    }
  }
  if (secs.includes(2) && t >= PULL && t < PUSH + 0.42) {
    const fade = 1 - ramp(t, PUSH + 0.07, PUSH + 0.4);
    SEC2.forEach((ln, j) => {
      if (t < t0Of(ln)) return;
      out.push(<TextLine key={`2-${j}`} words={ln.words} t={t} sec={2} x={r2.r + 28} y={anchor2(j)} size={TYPE2} bold={j === k2 - 1} align="left" opacity={fade} />);
    });
  }
  if (secs.includes(3) && t >= t0Of(SEC3[0])) {
    // card 2: right-aligned 9 px left of the card, the block centred 151 px below its centre (reel f170), placed where the card settles (reel f143: the words arrive while
    // the card is still growing), then riding with it
    const r3 = t < PUSH_END ? cardRect(camera(PUSH_END)) : r;
    const shown3 = SEC3.filter((l) => t0Of(l) <= t).length;
    SEC3.forEach((ln, j) => {
      if (t < t0Of(ln)) return;
      out.push(<TextLine key={`3-${j}`} words={ln.words} t={t} sec={3} x={r3.l - 9} y={r3.cy + 180 + (j - 1) * LINE3} size={TYPE3} bold={j === shown3 - 1} align="right" />);
    });
  }
  return <>{out}</>;
};

// viewfinder brackets around the card: framing corners (from f9), crop marks after the pull-back (f57), framing corners
// again from the push (f136), growing with card 2
const Brackets: React.FC<{ t: number; c: Cam }> = ({ t, c }) => {
  const r = cardRect(c);
  let o: number;
  let gap: number;
  let arm: number;
  let inward: boolean;
  if (t < STEP1) {
    o = ramp(t, T_CLIP, T_CARD);
    gap = 10;
    arm = 42;
    inward = true;
  } else if (t < PUSH + 0.067) {
    o = 1;
    gap = 27;
    arm = 30;
    inward = false;
  } else {
    o = 1;
    const k = c.z / 0.87;
    gap = 28.5 * k;
    arm = 33 * k;
    inward = true;
  }
  if (o <= 0.002 || r.r < -100 || r.l > W + 100) return null;
  const corners: [number, number, number, number][] = [
    [r.l - gap, r.t - gap, 1, 1],
    [r.r + gap, r.t - gap, -1, 1],
    [r.l - gap, r.b + gap, 1, -1],
    [r.r + gap, r.b + gap, -1, -1],
  ];
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: o }}>
      <g stroke="#3b3734" strokeWidth={3.9} fill="none" strokeLinecap="square">
        {corners.map(([x, y, sx, sy], i) => {
          const dx = (inward ? sx : -sx) * arm;
          const dy = (inward ? sy : -sy) * arm;
          return <path key={i} d={`M${x + dx} ${y} L${x} ${y} L${x} ${y + dy}`} />;
        })}
      </g>
    </svg>
  );
};

// ------------------------------------------------------------------------------------------------ finish
const Grain: React.FC<{ f: number }> = ({ f }) => (
  <AbsoluteFill
    style={{
      backgroundImage: `url(${staticFile("dist/tex/grain.png")})`, backgroundSize: "512px 512px",
      backgroundPosition: `${Math.round(hash(f) * 512)}px ${Math.round(hash(f + 0.5) * 512)}px`, mixBlendMode: "overlay", opacity: 0.11,
    }}
  />
);

function paperColour(t: number) {
  // the reel's first frames: white, a warm flash, then the grey paper (f0-f14)
  const k: [number, number[]][] = [
    [0.0, [255, 255, 250]], [0.1, [255, 252, 246]], [0.17, [253, 243, 228]], [0.23, [248, 230, 214]], [0.27, [228, 214, 198]],
    [0.33, [219, 208, 196]], [0.45, [214, 206, 199]], [0.7, [213, 206, 203]],
  ];
  if (t >= k[k.length - 1][0]) return PAPER;
  let i = 0;
  while (i < k.length - 2 && t >= k[i + 1][0]) i++;
  const [ta, ca] = k[i];
  const [tb, cb] = k[i + 1];
  const p = clamp((t - ta) / (tb - ta));
  const c = ca.map((v, j) => Math.round(lerp(v, cb[j], p)));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

const Board: React.FC<{ c: Cam; children: React.ReactNode }> = ({ c, children }) => (
  <AbsoluteFill style={{ transformOrigin: "0 0", transform: `translate(${W / 2}px, ${H / 2}px) scale(${c.z}) translate(${-c.x}px, ${-c.y}px)` }}>{children}</AbsoluteFill>
);

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const c = camera(t);
  const blur = defocus(t);
  const texO = ramp(t, 0.12, 0.45);
  return (
    <AbsoluteFill style={{ backgroundColor: paperColour(t), filter: blur > 0.05 ? `blur(${blur}px)` : undefined }}>
      {/* the wall: paper, collage, clippings, the last wall */}
      <Board c={c}>
        <div style={{ position: "absolute", left: -2400, top: -1700, width: 10600, height: 3400, backgroundColor: paperColour(t) }} />
        <Collage t={t} />
        <PanBoard t={t} />
        <Finale t={t} />
      </Board>
      {/* the collage's type sits under the cards: the growing card covers it in the push (reel f138-f146) */}
      <TypeLayer t={t} c={c} secs={[2]} />
      <Board c={c}>
        <Card1 t={t} />
        <Card2 t={t} />
      </Board>
      {/* the paper's own texture over the whole wall, photos and cards included (moves with the wall) */}
      <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: 0.9 * texO }}>
        <Board c={c}>
          <Img src={staticFile("palmer_vr/img/paper_mul.jpg")} style={{ position: "absolute", left: -2000, top: -1350, width: 9600, height: 2700 }} />
        </Board>
      </AbsoluteFill>
      <TypeLayer t={t} c={c} secs={[1, 3]} />
      <Brackets t={t} c={c} />
    </AbsoluteFill>
  );
};

// subOffset (frames): draw one exact sub-frame (scripts/palmer_vr/render.py averages them for motion blur)
export const PalmerVR: React.FC<{ subOffset?: number; withAudio?: boolean }> = ({ subOffset = 0, withAudio = true }) => {
  const frame = useCurrentFrame();
  const t = (frame + subOffset) / PV_FPS;
  const vig = 0.2 * ramp(t, LIGHT0, LIGHT1, "inOutSine");
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <Scene t={t} />
      {/* the reel's overall softness: a blurred copy of the frame at low opacity */}
      <AbsoluteFill style={{ backdropFilter: "blur(9px)", WebkitBackdropFilter: "blur(9px)", opacity: 0.2 }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 70% at 50% 50%, rgba(0,0,0,0) 50%, rgba(46,36,32,${vig}) 100%)` }} />
      <Grain f={Math.round((frame + subOffset) * 2)} />
      {withAudio ? <Audio src={staticFile("palmer_vr/vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
