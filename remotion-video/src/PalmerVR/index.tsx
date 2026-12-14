import React from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import cam from "./camera.json";

// "His name is Palmer Luckey. At 17, he decides every VR headset on the market sucks, so he builds his own in his
// parents' garage, Oculus Rift."  (VO 22.75-32.25 s of palmer_luckey_vo.mp3)
// Rebuilt on the opening of reel Dg0Usm4uyAT (mosycreate, "Do you know this man?"): one camera over one paper board.
//   card 1 (portrait, viewfinder brackets, name tags) -> fast pull-back to a collage of old VR headsets while the
//   lines build ("He / Had / hundreds / of inventions!") -> push into a defocus, card 2 resolves -> a long eased pan
//   across clippings -> a two-line statement on the wall with soft, floating photos and window light.
// Measured from the reel: Inter Display Regular + Inter Bold (newest line bold; the last wall's light line is upright,
// as asked, where the reel's is italic), paper #d4cdca, text #38322f, screen-space type next to a zooming board,
// background drifting up ~20 px/s behind the locked card, crop-mark brackets after the pull-back, easeInOutCubic pan,
// 4-frame word fades.
export const PV_FPS = 30;
export const PV_DUR = 9.5;
export const PV_FRAMES = Math.round(PV_DUR * PV_FPS);
const W = 1920;
const H = 1080;
const PAPER = "#d5cecb";
const INK = "#3a3431";
const INK_BOLD = "#2c2826";
// type sizes are the reel's, mapped by each beat's picture height (reel px x 1080 / visible picture height)
// type sizes are the reel's mapped by its visible picture height (its letterbox moves): x1.69 on card 1 (640 px
// picture), x1.875 in the collage (576), x2.11 on card 2 (511), x2.0 on the last wall (538)
const TYPE1 = 61.5; // card 1: cap 45 px (reel 26.5 px), baseline to baseline 80 (47.5)
const LINE1 = 80;
const TYPE2 = 69.5; // collage: cap 50.5 px (reel 27 px at a shorter picture), 91 (48.5)
const LINE2 = 91;
const LINE3 = 141.5; // card 2: reel 67 px
const TYPE3 = 113; // card 2: cap 82 px (reel 39 px) - the reel's second card has much bigger type
const TYPE4 = 103; // the last wall, board px (114 px on screen at the end of the push; reel 57 px)
const CARD_W = 550;
const CARD_H = 688;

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

// ------------------------------------------------------------------------------------------------ easing + noise
const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const EASE: Record<string, (x: number) => number> = {
  linear: (x) => clamp(x),
  outCubic: (x) => 1 - Math.pow(1 - clamp(x), 3),
  inCubic: (x) => Math.pow(clamp(x), 3),
  outQuad: (x) => 1 - Math.pow(1 - clamp(x), 2),
  inQuad: (x) => Math.pow(clamp(x), 2),
  outQuart: (x) => 1 - Math.pow(1 - clamp(x), 4),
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
// slow, smooth drift in [-1, 1] (three incommensurate sines; no jitter)
function drift(t: number, seed: number, speed = 1) {
  let v = 0;
  let n = 0;
  for (let i = 0; i < 3; i++) {
    const f = (0.06 + hash(seed * 7.3 + i * 13.1) * 0.12) * (i + 1) * speed;
    const p = hash(seed * 3.1 + i * 5.7) * Math.PI * 2;
    v += Math.sin(2 * Math.PI * f * t + p) / (i + 1);
    n += 1 / (i + 1);
  }
  return v / n;
}

// ------------------------------------------------------------------------------------------------ camera
type Seg = [number, number, number, string] | ["set", number, number];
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

// ------------------------------------------------------------------------------------------------ timing (seconds)
const SWAP = 6.125; // card 1 -> card 2 under the defocus
const PULL = 2.18; // pull-back to the collage
// background drift behind the locked card (reel: the collage creeps up ~20 px/s at 960 while the card stays put)
function bgDrift(t: number) {
  const v = (x: number) => clamp((x - 2.2) / 0.3) * clamp((6.2 - x) / 0.3); // trapezoid velocity
  let s = 0;
  const step = 0.02;
  for (let x = 2.2; x < Math.min(t, 6.2); x += step) s += v(x + step / 2) * step;
  return -s * 44; // board px per second at full speed
}
const defocus = (t: number) =>
  t < 5.82 ? 0 : t < 6.05 ? 16 * EASE.inQuad((t - 5.82) / 0.23) : t < 6.2 ? 16 : t < 6.44 ? 16 * (1 - EASE.outCubic((t - 6.2) / 0.24)) : 0;

// ------------------------------------------------------------------------------------------------ board pieces
const Photo: React.FC<{
  src: string; x: number; y: number; w: number; h: number; rot?: number; t: number; t0: number; seed: number;
  fadeOut?: [number, number]; blur?: number; radius?: number; float?: number; shadow?: number; dur?: number; tone?: string; children?: React.ReactNode;
}> = ({ src, x, y, w, h, rot = 0, t, t0, seed, fadeOut, blur = 0, radius = 7, float = 1, shadow = 0.22, dur = 0.28, tone, children }) => {
  if (t < t0) return null;
  const a = EASE.outQuad((t - t0) / dur);
  const out = fadeOut ? 1 - ramp(t, fadeOut[0], fadeOut[1], "inQuad") : 1;
  const o = a * out;
  if (o <= 0.001) return null;
  const fx = drift(t, seed) * 4 * float;
  const fy = drift(t, seed + 9) * 4 * float;
  const fr = drift(t, seed + 17) * 0.18 * float;
  const b = blur + (1 - a) * 5;
  return (
    <div
      style={{
        position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: o,
        transform: `translate(${fx}px, ${fy}px) rotate(${rot + fr}deg) scale(${1 + (1 - a) * 0.035})`,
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

// name tags on the cards: white boxes that open from their centre (reel f14-f21, f24-f28)
const Tag: React.FC<{ text: string; t: number; t0: number; top: number; left?: number; right?: number; size?: number }> = ({ text, t, t0, top, left, right, size = 38 }) => {
  if (t < t0) return null;
  const p = EASE.outCubic((t - t0) / 0.2);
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

// the opening, measured on reel f2-f12 (the camera and the type hold still; only the cut-out moves):
//   f2-f8   the cut-out stands 1.15x its card size and a little low, growing to 1.19x; at f6 a grey band of the card's
//           backdrop opens behind his chest (34-74% of the card's height)
//   f9-f10  it snaps to 1.07x on the card's bottom edge (his hair over the card's top) as the backdrop fills down
//   f11     it settles into the photo and the card is whole
const FIG = CARD_H * 0.93; // hair top to the card's bottom edge (card1_cut.png)
function cutPose(t: number) {
  // [time, scale about the card's bottom centre, drop as a fraction of the figure]
  const keys: [number, number, number, string][] = [
    [0.0, 1.148, 0.152, "linear"], [0.267, 1.187, 0.117, "linear"], [0.3, 1.07, 0.008, "outCubic"], [0.333, 1.07, 0.008, "linear"], [0.367, 1.0, 0, "inOutSine"],
  ];
  if (t <= keys[0][0]) return { s: keys[0][1], d: keys[0][2] };
  for (let i = 1; i < keys.length; i++) {
    const [tb, sb, db, e] = keys[i];
    const [ta, sa, da] = keys[i - 1];
    if (t < tb) {
      const p = EASE[e]((t - ta) / (tb - ta));
      return { s: lerp(sa, sb, p), d: lerp(da, db, p) };
    }
  }
  return { s: 1, d: 0 };
}
function backdropInset(t: number) {
  // top and bottom insets (% of the card) of the grey backdrop: a band behind the chest, then down, then whole
  const open = EASE.outCubic((t - 0.17) / 0.03);
  let top = lerp(53.5, 33.6, open);
  let bottom = lerp(46.5, 26.5, open);
  const down = EASE.outCubic((t - 0.267) / 0.033);
  top = lerp(top, 13.3, down);
  bottom = lerp(bottom, 0, down);
  top = lerp(top, 0, EASE.outCubic((t - 0.333) / 0.034));
  return { top, bottom, shown: t >= 0.17 };
}
const Card1: React.FC<{ t: number }> = ({ t }) => {
  if (t > SWAP + 0.12) return null;
  const cutO = clamp((t - 0.03) / 0.035);
  const cutBlur = 2.2 * (1 - EASE.outCubic((t - 0.03) / 0.3));
  const pose = cutPose(t);
  const bd = backdropInset(t);
  const swapO = 1 - ramp(t, SWAP - 0.07, SWAP + 0.05);
  return (
    <div style={{ position: "absolute", left: -CARD_W / 2, top: -CARD_H / 2, width: CARD_W, height: CARD_H, opacity: swapO }}>
      {bd.shown ? (
        <Img
          src={staticFile("palmer_vr/img/card1.jpg")}
          style={{ position: "absolute", inset: 0, width: "100%", height: "100%", clipPath: `inset(${bd.top}% 0 ${bd.bottom}% 0)` }}
        />
      ) : null}
      {t < 0.4 ? (
        <Img
          src={staticFile("palmer_vr/img/card1_cut.png")}
          style={{
            position: "absolute", inset: 0, width: "100%", height: "100%", opacity: cutO, transformOrigin: "50% 100%",
            transform: `translateY(${pose.d * FIG}px) scale(${pose.s})`, filter: cutBlur > 0.05 ? `blur(${cutBlur}px)` : undefined,
          }}
        />
      ) : null}
      <Tag text="Palmer" t={t} t0={0.47} top={CARD_H - 49 - 2 * 56} left={19} size={40} />
      <Tag text="Luckey" t={t} t0={0.8} top={CARD_H - 49 - 56} left={19} size={40} />
    </div>
  );
};

const Card2: React.FC<{ t: number }> = ({ t }) => {
  if (t < SWAP - 0.08) return null;
  const o = ramp(t, SWAP - 0.05, SWAP + 0.07);
  return (
    <div style={{ position: "absolute", left: -CARD_W / 2, top: -CARD_H / 2, width: CARD_W, height: CARD_H, opacity: o }}>
      <Img src={staticFile("palmer_vr/img/card2.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />
      <Tag text="Long Beach," t={t} t0={6.32} top={CARD_H - 33 - 2 * 41.5 - 3} right={17} size={30} />
      <Tag text="California" t={t} t0={6.48} top={CARD_H - 33 - 41.5} right={17} size={30} />
    </div>
  );
};

// the old headsets around card 1 ("every VR headset on the market"), on the drifting background layer
// reel f100 tile positions mapped to the board (x 2.374 per reel px around the card, y + 45): the photos are as big
// as the card and run off every edge; the column right of the card stays clear for the type
const COLLAGE: [string, number, number, number, number, number, number][] = [
  // img, x, y, w, h, rot, appear
  ["famicom3d.jpg", 303, -823, 686, 468, 0, 2.33],
  ["vb_set.jpg", -689, -252, 532, 705, 0, 2.36],
  ["vb_ctrl.jpg", -52, 742, 641, 416, 0, 2.4],
  ["vr_helm_b.jpg", -1264, -453, 510, 534, 0, 2.43],
  ["nasa_view.jpg", -711, 490, 510, 634, 0, 2.44],
  ["vb_leds.jpg", 1080, -640, 520, 520, 0, 2.47],
  ["vr_helm.jpg", 1250, 430, 413, 755, 0, 2.48],
  ["vb_visor.jpg", -1300, 330, 480, 560, 0, 2.52],
  ["famicom_b.jpg", 643, 640, 541, 517, 0, 2.56],
];
const Collage: React.FC<{ t: number }> = ({ t }) => {
  if (t < 2.2 || t > 6.15) return null;
  const dy = bgDrift(t);
  return (
    <div style={{ position: "absolute", left: 0, top: 0, transform: `translate(0px, ${dy}px)` }}>
      {COLLAGE.map(([src, x, y, w, h, rot, t0], i) => (
        <Photo key={i} src={src} x={x} y={y} w={w} h={h} rot={rot} t={t} t0={t0} seed={40 + i} fadeOut={[5.92, 6.1]} blur={0.7} float={0.8} dur={0.34} tone="contrast(0.78) brightness(1.1)" />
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
const E3_BODY =
  "Game developer John Carmack brought a duct-taped prototype of the Rift to E3 in Los Angeles. Visitors who tried it said it was the first headset that made them feel they were somewhere else.";

const PanBoard: React.FC<{ t: number }> = ({ t }) => {
  if (t < 6.3) return null;
  const P = (p: Omit<React.ComponentProps<typeof Photo>, "t">) => <Photo {...p} t={t} />;
  const C = (props: React.ComponentProps<typeof Clipping>) => (
    <div style={{ position: "absolute", inset: 0 }}>
      <Clipping {...props} />
    </div>
  );
  return (
    <>
      {/* first column, card-relative like the reel's E=mc2 article / lab photo / lower photo (f196) */}
      <P src="" x={579} y={-268} w={372} h={344} rot={-0.8} t0={6.5} seed={71} shadow={0.16} radius={2}>
        <C w={560} h={518} fit={[372, 344]} masthead="THE COASTLINE CHRONICLE" date="LONG BEACH" head="Local teen builds his own VR headset" body={NEWS_BODY} photo="dk1_on.jpg" photoH={170} headSize={40} />
      </P>
      <P src="bench_wide.jpg" x={571} y={30} w={447} h={351} rot={0.6} t0={6.55} seed={72} />
      <P src="dk1_smile.jpg" x={626} y={452} w={420} h={235} rot={-0.5} t0={6.62} seed={73} />
      <P src="dk1_macro.jpg" x={915} y={-382} w={266} h={150} rot={0.9} t0={6.58} seed={74} />
      <P src="" x={1000} y={-96} w={300} h={380} rot={0.8} t0={6.66} seed={75} shadow={0.16} radius={2}>
        <C w={420} h={532} fit={[300, 380]} masthead="TECH WEEKLY" date="SEPT. 1, 2012" head="Backers pour $2.4 million into the Rift" body={KICK_BODY} headSize={36} />
      </P>
      <P src="solder.jpg" x={1075} y={330} w={300} h={318} rot={-0.7} t0={6.7} seed={76} />
      {/* second column: the big handwritten page and photos around it (reel f204-f214) */}
      <P src="" x={1505} y={30} w={520} h={680} rot={1.2} t0={6.8} seed={77} shadow={0.14} radius={2}>
        <div style={{ position: "absolute", inset: 0 }}>
          <Notebook />
        </div>
      </P>
      <P src="desk.jpg" x={1440} y={-478} w={420} h={243} rot={-1} t0={6.84} seed={78} />
      <P src="sketch.jpg" x={1460} y={540} w={420} h={236} rot={0.7} t0={6.88} seed={79} />
      {/* third column: a big photo with a small clipping under it (reel f216 telescope) */}
      <P src="wear_dk1_b.jpg" x={2070} y={-150} w={560} h={620} rot={-0.6} t0={6.9} seed={80} />
      <P src="" x={2010} y={432} w={380} h={300} rot={1} t0={6.95} seed={81} shadow={0.15} radius={2}>
        <C w={500} h={395} fit={[380, 300]} masthead="GAME NEWS" date="JUNE 2012" head="A duct-taped headset steals E3" body={E3_BODY} headSize={34} />
      </P>
      {/* the last two arrive as the camera passes and fade again (reel f223-f236) */}
      <P src="forehead.jpg" x={2700} y={-330} w={380} h={292} rot={1.2} t0={7.0} seed={82} />
      <P src="dk1_front.jpg" x={2740} y={250} w={460} h={317} rot={-1.1} t0={7.04} seed={83} />
    </>
  );
};

// ------------------------------------------------------------------------------------------------ the last wall (B4)
const B4X = 4250;
const B4Y = -40;
const B4Word: React.FC<{ text: string; t: number; t0: number; font: string; size: number; color: string; style?: string; last?: boolean }> = ({ text, t, t0, font, size, color, style, last }) => {
  const p = t < t0 ? 0 : EASE.outCubic((t - t0) / 0.13);
  return (
    <span
      style={{
        display: "inline-block", fontFamily: font, fontStyle: style, fontSize: size, color, whiteSpace: "pre",
        opacity: p, filter: p > 0 && p < 0.99 ? `blur(${(1 - p) * 5}px)` : undefined, transform: `translateY(${(1 - p) * 8}px)`,
        marginRight: last ? 0 : size * 0.27,
      }}
    >
      {text}
    </span>
  );
};
// the statement's block in board px (line 1's cap top to line 2's baseline), for the light's clear patch
const B4_TEXT_CY = B4Y - 62;
const LIGHT_BOX = { l: B4X - 1900, t: -1250, w: 3600, h: 2400 };
const Finale: React.FC<{ t: number }> = ({ t }) => {
  if (t < 6.9) return null;
  const P = (p: Omit<React.ComponentProps<typeof Photo>, "t">) => <Photo {...p} t={t} dur={0.55} float={2.2} shadow={0.12} />;
  const light = ramp(t, 8.2, 9.0, "inOutSine");
  const words = ["in", "his", "parents'", "garage"];
  const lightMove = `translate(${(t - 8.2) * 26}px, ${(t - 8.2) * 9}px) scaleX(-1)`;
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
    <>
      {/* soft photos framing the statement like the reel's f300 wall (in final screen px: two along the top edge,
          the slate right of the first line, a light clipping bottom-left, a photo bottom-right), none touching the type */}
      <P src="dk1_on.jpg" x={3646} y={-432} w={468} h={272} rot={-2.5} t0={8.08} seed={91} blur={4.5} tone={TONE} />
      <P src="dk1_macro.jpg" x={4178} y={-471} w={432} h={250} rot={1.5} t0={7.5} seed={92} blur={4.5} tone={TONE} />
      <P src="" x={4899} y={-342} w={396} h={221} rot={2.5} t0={7.95} seed={93} blur={2.2} radius={4}>
        <Chalkboard size={80} />
      </P>
      <P src="" x={3795} y={289} w={595} h={396} rot={-1} t0={7.42} seed={96} blur={2} radius={2}>
        <div style={{ position: "absolute", inset: 0 }}>
          <Clipping w={760} h={506} fit={[595, 396]} masthead="TECH WEEKLY" date="AUG. 1, 2012" head="Oculus Rift: step into the game" body={KICK_BODY} photo="dk1_front.jpg" photoH={236} photoPos="88% 80%" photoZoom={1.5} headSize={40} />
        </div>
      </P>
      <P src="wear_dk1.jpg" x={4696} y={266} w={540} h={414} rot={2} t0={7.62} seed={95} blur={3} tone={TONE} />
      {/* window light falling across the wall: faint, and kept off the statement */}
      {light > 0.001 ? (
        <>
          {lightLayer("window_mul.jpg", "multiply", 0.5 * light)}
          {lightLayer("window_light.png", "soft-light", 0.25 * light)}
        </>
      ) : null}
      {/* the statement, centred on the wall: a light line over a bold one, lines left-aligned (reel f300), drawn over
          the light so the type stays crisp */}
      <div style={{ position: "absolute", left: B4X, top: B4Y - 84 - TYPE4 * 0.8635, transform: "translateX(-50%)", lineHeight: 1, whiteSpace: "nowrap" }}>
        <div style={{ height: 117.5 }}>
          {words.map((w, i) => (
            <B4Word key={w} text={w} t={t} t0={7.56 + i * 0.06} font="PVDisp" size={TYPE4} color="#504b48" last={i === words.length - 1} />
          ))}
        </div>
        <div>
          <B4Word text="Oculus" t={t} t0={8.33} font="PVBold" size={TYPE4} color="#262321" />
          <B4Word text="Rift" t={t} t0={8.55} font="PVBold" size={TYPE4} color="#262321" last />
        </div>
      </div>
    </>
  );
};

// ------------------------------------------------------------------------------------------------ screen-space type
type Line = { text: string; t0: number; sec: number };
const LINES: Line[] = [
  { text: "His", t0: 0.24, sec: 1 },
  { text: "name is", t0: 0.38, sec: 1 },
  { text: "Palmer Luckey.", t0: 1.02, sec: 1 },
  { text: "At 17,", t0: 2.24, sec: 2 },
  { text: "he decides", t0: 2.98, sec: 2 },
  { text: "every VR headset", t0: 3.7, sec: 2 },
  { text: "on the market", t0: 4.47, sec: 2 },
  { text: "sucks.", t0: 5.17, sec: 2 },
  { text: "So he", t0: 6.0, sec: 3 },
  { text: "builds", t0: 6.17, sec: 3 },
  { text: "his own.", t0: 6.38, sec: 3 },
];
const SLIDE = 0.22; // re-centring the block when a line arrives

// line i's baseline offset from the section anchor, for a section showing k lines (blocks re-centre as they grow)
// section 2's block sits lower while it is short: its visual centre is level with the card's centre for one line and
// rises to ~64 px above it by four (reel f57 / f62 / f100: -4, -22, -30 reel-display px); screen px per line count
const LIFT2 = [57.5, 19.4, 9, 2.4, -2];
function sectionLayout(sec: number, k: number, j: number) {
  if (sec === 1) return j * LINE1; // pre-placed from the top anchor, like the reel's first card
  if (sec === 3) return (j - 1) * LINE3; // pre-placed too (reel f143-f150: "What / About / Him??" do not move)
  return (j - (k - 1) / 2) * LINE2 + LIFT2[Math.min(k, LIFT2.length) - 1]; // re-centres as it grows (reel f60, f71, f90)
}
function secOffset(s: number, j: number, t: number) {
  const lines = LINES.filter((l) => l.sec === s);
  let off = sectionLayout(s, j + 1, j); // where line j sits when it arrives
  for (let k = j + 2; k <= lines.length; k++) {
    off += (sectionLayout(s, k, j) - sectionLayout(s, k - 1, j)) * EASE.outCubic((t - lines[k - 1].t0) / SLIDE);
  }
  return off;
}
const TypeLayer: React.FC<{ t: number; c: Cam }> = ({ t, c }) => {
  const r = cardRect(c);
  const out: React.ReactNode[] = [];
  const sec2 = LINES.filter((l) => l.sec === 2);
  const fade2 = 1 - ramp(t, 5.98, 6.12); // section 2 blurs away into the push
  for (let s = 1; s <= 3; s++) {
    const lines = LINES.filter((l) => l.sec === s);
    if (t < lines[0].t0) continue;
    if (s === 1 && t > sec2[2].t0 + 0.2) continue;
    if (s === 2 && t > 6.1) continue;
    lines.forEach((ln, j) => {
      if (t < ln.t0) return;
      const off = secOffset(s, j, t);
      const newest = lines.filter((l) => l.t0 <= t).length - 1 === j;
      let bold = s === 1 ? j === lines.length - 1 : newest;
      const enter = EASE.outCubic((t - ln.t0) / 0.11);
      let opacity = enter;
      let x: number;
      let y: number;
      let align: "left" | "right" = "left";
      const anchor2 = r.cy - 66.5 + 25; // section 2 block centred 66.5 px above the card's centre (reel f100: 35.5 px)
      if (s === 1) {
        // anchored to the card's right edge, in screen px (the type does not scale with the camera);
        // after the pull-back these lines ride up above section 2 as a fading ghost (reel f56-f70)
        x = r.r + 35; // reel: 21 px right of the card
        const anchor1 = r.t + 0.153 * r.h + 45;
        // the old lines step up a line just before the new one lands (reel f55 -> f56 in one frame)
        const g = EASE.outCubic((t - (sec2[0].t0 - 0.05)) / 0.09);
        const ghostY = anchor2 + secOffset(2, 0, t) - (lines.length - j) * LINE2 - 36;
        y = lerp(anchor1 + off, ghostY, g);
        if (t >= sec2[0].t0 - 0.05) {
          bold = false;
          // two ghosts stay (reel f57: "You know" ~0.4, "This man?" ~0.45); the upper one goes with the second new
          // line, the lower one with the third (f62, f71)
          const keep =
            j === lines.length - 1
              ? 0.45 - 0.17 * ramp(t, sec2[1].t0, sec2[1].t0 + 0.15) - 0.28 * ramp(t, sec2[2].t0, sec2[2].t0 + 0.15)
              : j === lines.length - 2
                ? 0.4 * (1 - ramp(t, sec2[1].t0, sec2[1].t0 + 0.15))
                : 0;
          opacity *= lerp(1, keep, g);
        }
      } else if (s === 2) {
        x = r.r + 28; // reel f100: 15 px
        y = anchor2 + off;
        opacity *= fade2;
      } else {
        // right-aligned 13 px left of card 2, block centred 213 px below its centre (reel f170: 6 px / 101 px)
        x = r.l - 13;
        align = "right";
        y = r.cy + 213 + 41 + off;
      }
      if (opacity <= 0.002) return;
      const blurIn = (1 - enter) * 4;
      // section 2 rides the push into card 2 a little before it blurs away (reel f131-f142)
      const grow = s === 2 && t > 5.7 ? Math.pow(c.z / 0.815, 0.5) : 1;
      // the reel's type keeps its pixel size while its picture shrinks: ease 61.5 -> 69.5 px with the pull-back
      const size12 = lerp(TYPE1, TYPE2, ramp(t, PULL, PULL + 0.22, "inOutSine"));
      const size = (s === 3 ? TYPE3 : size12) * grow;
      out.push(
        <div
          key={`${s}-${j}`}
          style={{
            position: "absolute", left: align === "left" ? x : undefined, right: align === "right" ? W - x : undefined,
            top: y - 0.8635 * size, transformOrigin: "0 100%", fontFamily: bold ? "PVBold" : "PVDisp", fontSize: size, lineHeight: 1, letterSpacing: bold ? "-0.012em" : "-0.006em",
            color: bold ? INK_BOLD : INK, whiteSpace: "pre", opacity, filter: blurIn > 0.05 ? `blur(${blurIn}px)` : undefined,
            transform: `translateY(${(1 - enter) * 7}px)`,
          }}
        >
          {ln.text}
        </div>,
      );
    });
  }
  return <>{out}</>;
};

// viewfinder brackets around the card: framing corners, then crop marks after the pull-back (reel f56-f60)
const Brackets: React.FC<{ t: number; c: Cam }> = ({ t, c }) => {
  const r = cardRect(c);
  let o: number;
  let gap: number;
  let arm: number;
  let inward: boolean; // true: framing corners (arms along the card edges); false: crop marks (arms pointing away)
  if (t < SWAP - 0.2) {
    o = ramp(t, 0.28, 0.36) * (1 - ramp(t, 5.86, 6.0));
    const flip = ramp(t, PULL, PULL + 0.2, "inOutSine");
    gap = lerp(10, 27, flip); // reel: framing corners ~6 px out (f40) -> crop marks ~14 px out (f100)
    inward = flip < 0.5;
    arm = inward ? 42 * (1 - 2 * flip) : 30 * (2 * flip - 1);
  } else {
    o = ramp(t, 6.18, 6.34);
    gap = 40; // reel f170: ~19 px out, 22 px arms
    arm = 46;
    inward = true;
  }
  if (o <= 0.002) return null;
  const corners: [number, number, number, number][] = [
    [r.l - gap, r.t - gap, 1, 1],
    [r.r + gap, r.t - gap, -1, 1],
    [r.l - gap, r.b + gap, 1, -1],
    [r.r + gap, r.b + gap, -1, -1],
  ];
  const sw = 3.9;
  return (
    <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0, opacity: o }}>
      <g stroke="#3b3734" strokeWidth={sw} fill="none" strokeLinecap="square">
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
  const keys: [number, number[]][] = [
    [0.0, [255, 255, 250]], [0.1, [255, 252, 246]], [0.17, [253, 243, 228]], [0.23, [248, 230, 214]], [0.27, [228, 214, 198]],
    [0.33, [219, 208, 196]], [0.45, [214, 206, 199]], [0.7, [213, 206, 203]],
  ];
  if (t >= keys[keys.length - 1][0]) return PAPER;
  let i = 0;
  while (i < keys.length - 2 && t >= keys[i + 1][0]) i++;
  const [ta, ca] = keys[i];
  const [tb, cb] = keys[i + 1];
  const p = clamp((t - ta) / (tb - ta));
  const c = ca.map((v, k) => Math.round(lerp(v, cb[k], p)));
  return `rgb(${c[0]},${c[1]},${c[2]})`;
}

const Scene: React.FC<{ t: number; f: number }> = ({ t, f }) => {
  const c = camera(t);
  const blur = defocus(t);
  const texO = ramp(t, 0.12, 0.45);
  return (
    <AbsoluteFill style={{ backgroundColor: paperColour(t), filter: blur > 0.05 ? `blur(${blur}px)` : undefined }}>
      {/* the board: everything below moves with the camera */}
      <AbsoluteFill style={{ transformOrigin: "0 0", transform: `translate(${W / 2}px, ${H / 2}px) scale(${c.z}) translate(${-c.x}px, ${-c.y}px)` }}>
        {/* the paper inside the board's own group, so the texture and the window light multiply onto it */}
        <div style={{ position: "absolute", left: -2400, top: -1700, width: 10600, height: 3400, backgroundColor: paperColour(t) }} />
        <Collage t={t} />
        <PanBoard t={t} />
        <Finale t={t} />
        <Card1 t={t} />
        <Card2 t={t} />
        {/* the paper's own texture over the whole board, photos included (low opacity, moves with the board) */}
        <Img
          src={staticFile("palmer_vr/img/paper_mul.jpg")}
          style={{ position: "absolute", left: -2000, top: -1350, width: 9600, height: 2700, mixBlendMode: "multiply", opacity: 0.9 * texO }}
        />
      </AbsoluteFill>
      <TypeLayer t={t} c={c} />
      <Brackets t={t} c={c} />
    </AbsoluteFill>
  );
};

// subOffset (frames): draw one exact sub-frame (scripts/palmer_vr/render.py averages them for motion blur)
export const PalmerVR: React.FC<{ subOffset?: number; withAudio?: boolean }> = ({ subOffset = 0, withAudio = true }) => {
  const frame = useCurrentFrame();
  const t = (frame + subOffset) / PV_FPS;
  const vig = 0.2 * ramp(t, 8.2, 9.0, "inOutSine");
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <Scene t={t} f={frame} />
      {/* the reel's overall softness: a blurred copy of the frame at low opacity */}
      <AbsoluteFill style={{ backdropFilter: "blur(9px)", WebkitBackdropFilter: "blur(9px)", opacity: 0.2 }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 70% at 50% 50%, rgba(0,0,0,0) 50%, rgba(46,36,32,${vig}) 100%)` }} />
      <Grain f={Math.round((frame + subOffset) * 2)} />
      {withAudio ? <Audio src={staticFile("palmer_vr/vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
