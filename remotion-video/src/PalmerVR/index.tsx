import React from "react";
import { AbsoluteFill, Audio, Img, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import cam from "./camera.json";

// "His name is Palmer Luckey. At 17, he decides every VR headset on the market sucks, so he builds his own in his
// parents' garage, Oculus Rift."  (VO 22.92-32.25 s of palmer_luckey_vo.mp3)
// v6: "His name is Palmer Luckey" is the user's own edit v12 (its frames 550-592: the silhouette flash, Palmer cut out
// in yellow over the showroom, "His name is", the huge "Palmer Luckey", its inverted and grey flashes), 1.8 s; then a
// white flash (scripts/palmer_vr/render.py adds the glitch on the frames either side) cuts to the board at "At 17".
// Every photo on the board is a faded colour print (scripts/palmer_vr/prep_assets.py, prep_portraits.py).
// The board is rebuilt on the opening of reel Dg0Usm4uyAT (mosycreate, "Do you know this man?"), measured frame by frame
// at 1440 px; its own timeline (camera.json) starts at the reel's f53, the piece's at v12's first frame:
//   f53-f68   the bars grow to 108 px in 12 fps steps; "At 17" comes in, the card steps back (15 fps) while its
//             portrait clicks through six front-facing photos of Palmer, each a different look (2014-2026 and a studio
//             portrait), 0.2 s each with a shutter click (audio/mix.wav), then the official headshot again; the
//             collage comes in three steps
//   option    with camera.json "gather".on: "every VR headset on the market" flies six of the collage's headsets one by
//             one onto a pile on the card (15 fps steps, a paper drop as each lands); "sucks" draws a red marker X
//   collage   lines come in 12 fps steps (fading up from a blur, the block rising with them); the picture keeps
//             zooming while each photo drifts up at its own speed in 12 fps steps (a faint shake)
//   f134-f157 a push into card 2 under a heavy defocus, the bars growing to 160 px; Tesla dissolves into Einstein
//   f158-f282 the pan: a slow creep while the clippings fade in next to the card, then the fast move (15 fps, double
//             exposures) as the bars open to nothing, and a long soft landing on the garage wall
//   f282-f306 the wall pushes in +11% as the bars close to 147 px
//   f360-f378 the wall blurs out; a cut to the next frame, blurred, sharpening as its photo column rises: here "Oculus
//             Rift" gets that frame of its own, laid out like the reel's "It's not about" (f398)
// Throughout: a faint brightness flicker in 12 fps steps, the reel's grain and softness.
// Type: Inter Display Regular + Inter Bold (newest line bold), paper #d4cdca, ink #38322f.
export const PV_FPS = 30;
const V12 = cam.v12; // the opening from the user's edit v12 (scripts/palmer_vr/prep_v12.py)
export const PV_DUR = V12.dur; // v12's 1.8 s, then the board from "At 17" (the voice's long pause after "Luckey" cut)
export const PV_FRAMES = Math.round(PV_DUR * PV_FPS);
const W = 1920;
const H = 1080;
const PAPER = "#d5cecb";
const INK = "#3a3431";
const INK_BOLD = "#2c2826";
// type sizes are the reel's, mapped by each beat's visible picture height (its letterbox moves)
const TYPE2 = 69.5; // collage: cap 50.5 px, 91
const LINE2 = 91;
const LINE3 = 100; // card 2 (reel 67 px at 960)
const TYPE3 = 80; // cap 58 px (reel 39 px at 960)
const TYPE4 = 98; // the garage wall, inside its group (108 px on screen after the push-in), one line
const TYPE5 = 190; // the Oculus frame: big, on the right
const CARD_W = 550;
const CARD_H = 688;

// ------------------------------------------------------------------------------------------------ timing (seconds)
// (camera.json holds the same moments for the camera; scripts/palmer_vr/render.py the 15 fps windows)
// the moments live in camera.json ("times", "clicks", "words", "v12"), shared with scripts/palmer_vr/render.py and
// mix_audio.py; below, t is the board's own time (camera.json), the piece's is V12.len + (t - CUT)
const TM = cam.times;
const WT = cam.words; // when each line or word comes in, on the (cut) voiceover
const CUT = TM.CUT; // the board's time at the cut from v12 (a white flash until PULL)
const SHIFT = CUT - V12.len;
// six front-facing portraits from "At 17", each a different look (the first ones on the pull-back's 15 fps steps), then
// the official headshot
const PICK = cam.clicks.pick;
const CLICKS = PICK.map((_, i) => cam.clicks.t0 + i * cam.clicks.every);
const CLICK_END = cam.clicks.t0 + PICK.length * cam.clicks.every;
const PULL = TM.PULL; // "At 17" comes in (reel f56) and the pull-back starts (eased over 0.45 s, rendered at 15 fps)
const STEP1 = PULL + 1 / 30; // the brackets turn into crop marks
const PULL_END = TM.PULL_END; // the collage framing
const COLLAGE_IN = PULL + 4 / 30; // reel f60: the collage's first step
const PUSH = TM.PUSH; // the push into card 2 (reel f134), as "sucks" ends
const PUSH_END = TM.PUSH_END; // card 2 settled
const PAN0 = PUSH_END; // the pan (camera.json)
const PAN1 = TM.PAN1; // it lands on the garage wall as he says "garage"
const B4X = 2250; // the garage wall (the pan's end point in camera.json)
const B4Y = -103;
const K4 = 1.104; // the garage wall's group scale (designed at zoom 1.0, after the push-in)
const LIGHT0 = PAN1 - 0.15; // window light on the garage wall, faint
const LIGHT1 = PAN1 + 0.45;
const OUT0 = TM.OUT0; // the garage wall blurs out (reel f360)
const OC = TM.OC; // cut to the Oculus frame (reel f367)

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
// the reel's low frame rate: a progress that moves in n equal steps of 1/fps from t0 (the first step lands on t0)
const stepped = (t: number, t0: number, n: number, fps = 12) => (t < t0 ? 0 : Math.min(1, (Math.floor((t - t0) * fps + 1e-6) + 1) / n));
// t held on a 12 fps grid that starts at t0 (the reel's bars and drifts move on twos and threes)
const q12 = (t: number, t0: number) => t0 + Math.floor((t - t0) * 12 + 1e-6) / 12;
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

// ------------------------------------------------------------------------------------------------ the reel's finish
// whole-frame blur (screen px; scripts/palmer_vr/render.py mirrors these keys):
//   the push's defocus (reel f136-f157 on the card's edge: sigma ~7 px at 1440 at f140, 3-4 px through the dissolve)
const DEFOCUS = [[0, 0], [0.067, 3], [0.133, 6.5], [0.2, 9.3], [0.267, 8.5], [0.333, 6.8], [0.4, 5.5], [0.5, 4.8], [0.567, 3.8], [0.633, 2.2], [0.7, 0]];
//   the garage wall blurring out (reel f360-f366) and the Oculus frame sharpening (f367-f378)
const OUT_BLUR = [[0, 0], [0.05, 3.5], [0.1, 8.5], [0.2, 11]];
const IN_BLUR = [[0, 11], [0.2, 10.5], [0.267, 6], [0.3, 3], [0.333, 1.2], [0.367, 0]];
function sceneBlur(t: number) {
  if (t >= PUSH && t < PUSH + 0.7) return keys(DEFOCUS, t - PUSH);
  if (t >= OUT0 && t < OC) return keys(OUT_BLUR, t - OUT0);
  if (t >= OC && t < OC + 0.367) return keys(IN_BLUR, t - OC);
  return 0;
}
// Einstein's share of the dissolve, reel f142-f153 (0.13, 0.45, 0.49, 0.81, 0.9, 1)
const DISSOLVE = [[0.24, 0], [0.267, 0.13], [0.333, 0.45], [0.4, 0.49], [0.433, 0.8], [0.533, 0.9], [0.6, 0.93], [0.633, 1]];
const dissolve = (t: number) => clamp(pchip(DISSOLVE, t - PUSH));
// the paper's brightness wanders ~1% and holds for two or three frames (reel: 12 fps steps), and the whole picture
// wiggles by under half a pixel on the same steps
function flicker(t: number) {
  const k = Math.floor(t * 12 + 1e-6);
  const q = k / 12;
  return 0.015 * (0.7 * Math.sin(2 * Math.PI * 2.3 * q + 1.1) + 0.5 * Math.sin(2 * Math.PI * 3.7 * q + 0.4) + 0.6 * (hash(k * 7.31 + 3) - 0.5));
}
// the black bars (px each, top and bottom, of 1080), measured per frame on the reel; they move in 12 fps steps
const PULL_BARS = [[-0.1, 62], [-0.033, 65], [0.067, 74], [0.133, 98], [0.233, 105], [0.3, 107], [0.4, 108]]; // reel f53-f68
const PUSH_BARS = [[-0.133, 109], [0, 110], [0.083, 118], [0.167, 135], [0.25, 150], [0.333, 157], [0.36, 158]]; // f130-f158
const PAN_BARS = [[0, 158], [0.1, 157], [0.18, 153], [0.26, 145], [0.3, 138], [0.34, 128], [0.38, 113], [0.42, 90], [0.46, 57], [0.5, 29], [0.54, 11], [0.565, 4], [0.58, 0]]; // f158-f230 by pan progress
const WALL_BARS = [[-0.3, 0], [-0.267, 20], [-0.2, 62], [-0.117, 103], [-0.05, 124], [0.033, 135], [0.117, 142], [0.2, 147]]; // f282-f306, closing in as the camera lands
const OUT_BARS = [[0, 147], [0.083, 139], [0.167, 128]]; // f323-f328
const OC_BARS = [[0, 87], [0.167, 94], [0.35, 98]]; // f368-f398
function bars(t: number) {
  if (t < PULL - 0.1) return 60;
  if (t < PUSH - 0.133) return keys(PULL_BARS, q12(t, PULL - 0.1) - PULL);
  if (t < PAN0) return keys(PUSH_BARS, q12(t, PUSH - 0.133) - PUSH);
  if (t < PAN1 - 0.3) return keys(PAN_BARS, (q12(t, PAN0) - PAN0) / (PAN1 - PAN0));
  if (t < OUT0) return keys(WALL_BARS, q12(t, PAN1 - 0.3) - PAN1);
  if (t < OC) return keys(OUT_BARS, q12(t, OUT0) - OUT0);
  return keys(OC_BARS, q12(t, OC) - OC);
}

// ------------------------------------------------------------------------------------------------ board pieces
// A print on the wall: it fades in (eased, or in steps like the reel's), and may drift at its own constant speed (px/s,
// deg/s, scale/s), its position held in steps of 1/posterize s with a faint jitter (the reel's collage moves at 12 fps).
const Photo: React.FC<{
  src: string; x: number; y: number; w: number; h: number; rot?: number; t: number; t0: number; seed: number;
  drift?: [number, number, number, number]; fadeOut?: [number, number]; blur?: number; radius?: number; shadow?: number; dur?: number;
  steps?: number; stepFps?: number; posterize?: number; tone?: string; children?: React.ReactNode;
}> = ({ src, x, y, w, h, rot = 0, t, t0, seed, drift, fadeOut, blur = 0, radius = 7, shadow = 0.22, dur = 0.28, steps, stepFps = 15, posterize, tone, children }) => {
  if (t < t0) return null;
  const a = steps ? stepped(t, t0, steps, stepFps) : EASE.outQuad((t - t0) / dur);
  const out = fadeOut ? 1 - ramp(t, fadeOut[0], fadeOut[1], "inQuad") : 1;
  const o = a * out;
  if (o <= 0.001) return null;
  const [vx, vy, vr, vs] = drift ?? [0, 0, 0, 0];
  const k = posterize ? Math.floor((t - t0) * posterize + 1e-6) : 0;
  const dt = posterize ? k / posterize : t - t0;
  const jx = posterize ? (hash(seed * 13.7 + k * 1.31) - 0.5) * 1.2 : 0;
  const jy = posterize ? (hash(seed * 5.3 + k * 2.17) - 0.5) * 1.2 : 0;
  const b = blur + (1 - a) * (steps ? 4 : 5);
  return (
    <div
      style={{
        position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: o,
        transform: `translate(${vx * dt + jx}px, ${vy * dt + jy}px) rotate(${rot + vr * dt}deg) scale(${(1 + vs * dt) * (1 + (1 - a) * 0.035)})`,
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
  return `portrait_${PICK[i]}.jpg`;
}
const Card1: React.FC<{ t: number }> = ({ t }) => {
  if (t > PUSH + 0.65) return null;
  return (
    <div style={{ position: "absolute", left: -CARD_W / 2, top: -CARD_H / 2, width: CARD_W, height: CARD_H }}>
      <Img src={staticFile(`palmer_vr/img/${cardPhoto(t)}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }} />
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
// the collage comes in three steps (reel f60: 0.41 and soft, f63: 0.81, f66: 1 and sharp)
const COLLAGE_STEPS: [number, number, number][] = [[0, 0.41, 5], [0.1, 0.81, 2], [0.2, 1, 0]];
const COLLAGE_TONE = "contrast(0.78) brightness(1.1)";
const collageDrift = (i: number) => driftFor(40 + i, [9, 17], [0, 0.003], 0.15, 3);
// "every VR headset on the market": these collage photos (in the order they fly) land on a pile over the card's lower
// half, his face clear above it: [collage index, x, y, scale, rotation] on the board, the card at 0,0
const PILE: [number, number, number, number, number][] = [
  [3, -110, 190, 0.56, -7],
  [1, 60, 110, 0.6, 5],
  [5, 120, 255, 0.52, 9],
  [0, -130, 260, 0.58, -4],
  [6, -10, 180, 0.6, -6],
  [4, 30, 290, 0.6, 3],
];
const G = cam.gather;
const gatherT = (i: number) => {
  const k = PILE.findIndex((p) => p[0] === i);
  return !G.on || k < 0 ? Infinity : G.t[k];
};
// where a collage photo sits at t: its slow rise held in 12 fps steps with a faint jitter (as Photo draws it)
function collagePose(i: number, t: number) {
  const [vx, vy, vr, vs] = collageDrift(i);
  const k = Math.floor((t - COLLAGE_IN) * 12 + 1e-6);
  const dt = k / 12;
  const seed = 40 + i;
  return {
    dx: vx * dt + (hash(seed * 13.7 + k * 1.31) - 0.5) * 1.2,
    dy: vy * dt + (hash(seed * 5.3 + k * 2.17) - 0.5) * 1.2,
    rot: vr * dt,
    scale: 1 + vs * dt,
  };
}
const Collage: React.FC<{ t: number }> = ({ t }) => {
  if (t < COLLAGE_IN || t > PUSH + 0.4) return null;
  let o = 0;
  let b = 0;
  for (const [dt, oo, bb] of COLLAGE_STEPS) {
    if (t >= COLLAGE_IN + dt - 1e-6) {
      o = oo;
      b = bb;
    }
  }
  o *= 1 - ramp(t, PUSH + 0.07, PUSH + 0.3); // out under the push's blur
  if (o <= 0.002) return null;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, opacity: o, filter: b > 0.05 ? `blur(${b}px)` : undefined }}>
      {COLLAGE.map(([src, x, y, w, h], i) =>
        // each photo rises slowly at its own speed (9-17 board px/s), held in 12 fps steps: parallax and a faint shake;
        // a photo that flies to the pile leaves the collage (Pile draws it from then on)
        t >= gatherT(i) ? null : (
          <Photo key={i} src={src} x={x} y={y} w={w} h={h} t={t} t0={COLLAGE_IN} dur={0.001} seed={40 + i} drift={collageDrift(i)} posterize={12} blur={0.7} tone={COLLAGE_TONE} />
        ),
      )}
    </div>
  );
};

// "every VR headset on the market sucks": the collage's headsets fly onto the card one by one, then a red X
const Pile: React.FC<{ t: number }> = ({ t }) => {
  if (!G.on || t < G.t[0] || t > PUSH + 0.4) return null;
  const fade = 1 - ramp(t, PUSH + 0.07, PUSH + 0.3); // out under the push's blur, with the collage
  if (fade <= 0.002) return null;
  return (
    <div style={{ position: "absolute", left: 0, top: 0, opacity: fade }}>
      {PILE.map(([i, px, py, ps, pr], k) => {
        const t0 = G.t[k];
        if (t < t0) return null;
        const [src, x, y, w, h] = COLLAGE[i];
        const from = collagePose(i, t0);
        // 15 fps steps along an eased path; the last step settles from 3.5% large
        const step = Math.min(G.steps.length - 1, Math.floor((t - t0) * 15 + 1e-6));
        const p = G.steps[step];
        const flying = p < 1;
        const landing = step === G.steps.length - 2;
        const cx = lerp(x + from.dx, px, p);
        const cy = lerp(y + from.dy, py, p);
        const sc = lerp(from.scale, ps, p) * (1 + 0.08 * Math.sin(Math.PI * p)) * (landing ? 1.035 : 1);
        const rot = lerp(from.rot, pr, p);
        const sh = flying ? 0.38 : 0.3;
        return (
          <div
            key={k}
            style={{
              position: "absolute", left: cx - w / 2, top: cy - h / 2, width: w, height: h, transform: `rotate(${rot}deg) scale(${sc})`,
              filter: `blur(${flying ? 2.6 : 0.7}px)`, borderRadius: 7, overflow: "hidden",
              boxShadow: `0 ${8 + sh * 14}px ${22 + sh * 26}px rgba(48,36,30,${sh})`,
            }}
          >
            <Img src={staticFile(`palmer_vr/img/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", display: "block", filter: COLLAGE_TONE }} />
            <div style={{ position: "absolute", inset: 0, borderRadius: 7, boxShadow: "inset 0 0 0 3px rgba(236,229,222,0.55), inset 0 0 26px rgba(40,30,24,0.20)" }} />
          </div>
        );
      })}
      <MarkerX t={t} />
    </div>
  );
};

// a red marker X across the pile on "sucks", each stroke drawn on in two 15 fps steps; ink multiplies into the prints
const X_STROKES = [
  "M -265 30 C -120 140, 60 300, 268 452",
  "M 250 22 C 120 160, -40 300, -248 470",
];
const MarkerX: React.FC<{ t: number }> = ({ t }) => {
  if (t < G.x[0]) return null;
  return (
    <svg width={800} height={700} viewBox="-400 -150 800 700" style={{ position: "absolute", left: -400, top: -150, overflow: "visible", mixBlendMode: "multiply" }}>
      {X_STROKES.map((d, k) => {
        if (t < G.x[k]) return null;
        const p = Math.min(1, (Math.floor((t - G.x[k]) * 15 + 1e-6) + 1) * 0.55);
        return (
          <g key={k} fill="none" strokeLinecap="round" strokeLinejoin="round">
            {/* the marker's body and a drier edge beside it */}
            <path d={d} pathLength={1} stroke="#c3261f" strokeWidth={30} strokeDasharray="1 1" strokeDashoffset={1 - p} opacity={0.88} />
            <path d={d} pathLength={1} stroke="#a81c17" strokeWidth={9} strokeDasharray="1 1" strokeDashoffset={1 - p} opacity={0.55} transform="translate(6 -4)" />
          </g>
        );
      })}
    </svg>
  );
};

// ------------------------------------------------------------------------------------------------ clippings (pan)
const NEWS_TONE: React.CSSProperties = { filter: "sepia(0.15) contrast(0.93) brightness(0.98)" }; // newsprint, its photo in colour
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
      filter: "contrast(0.95)",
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

// the clippings right of card 2 (reel f182-f198): they fade in where they hang, in 15 fps steps, one after another while
// the camera creeps, then the camera crosses them
const PanBoard: React.FC<{ t: number }> = ({ t }) => {
  if (t < PAN0 - 0.15 || t >= OC) return null;
  const P = (p: Omit<React.ComponentProps<typeof Photo>, "t">) => <Photo {...p} t={t} steps={3} stepFps={15} />;
  const C = (props: React.ComponentProps<typeof Clipping>) => (
    <div style={{ position: "absolute", inset: 0 }}>
      <Clipping {...props} />
    </div>
  );
  return (
    <>
      {/* column 1, ~110 board px right of the card */}
      <P src="" x={590} y={-250} w={372} h={344} rot={-0.8} t0={PAN0 - 0.12} seed={71} shadow={0.16} radius={2}>
        <C w={560} h={518} fit={[372, 344]} masthead="THE COASTLINE CHRONICLE" date="LONG BEACH" head="Local teen builds his own VR headset" body={NEWS_BODY} photo="solder.jpg" photoH={170} headSize={40} />
      </P>
      <P src="bench_wide.jpg" x={585} y={98} w={410} h={243} rot={0.6} t0={PAN0 - 0.05} seed={72} />
      <P src="dk1_smile.jpg" x={605} y={378} w={400} h={232} rot={-0.5} t0={PAN0 + 0.02} seed={73} />
      {/* column 2, coming in at the frame's edge */}
      <P src="" x={1030} y={-290} w={300} h={380} rot={0.8} t0={PAN0 + 0.08} seed={75} shadow={0.16} radius={2}>
        <C w={420} h={532} fit={[300, 380]} masthead="TECH WEEKLY" date="SEPT. 1, 2012" head="Backers pour $2.4 million into the Rift" body={KICK_BODY} headSize={36} />
      </P>
      <P src="" x={1075} y={128} w={360} h={471} rot={1.2} t0={PAN0 + 0.15} seed={77} shadow={0.14} radius={2}>
        <div style={{ position: "absolute", inset: 0, transformOrigin: "0 0", transform: `scale(${360 / 520})` }}>
          <Notebook />
        </div>
      </P>
      <P src="sketch.jpg" x={1040} y={490} w={420} h={236} rot={0.7} t0={PAN0 + 0.21} seed={79} />
      {/* low between the columns and the garage wall, so the pan crosses no bare paper; the garage wall's bars hide it */}
      <P src="wear_dk1.jpg" x={1330} y={430} w={330} h={253} rot={-1} t0={PAN0 + 0.2} seed={81} tone="contrast(0.9) brightness(1.05)" />
    </>
  );
};

// ------------------------------------------------------------------------------------------------ the garage wall
const B4Word: React.FC<{ text: string; t: number; t0: number; font: string; size: number; color: string; last?: boolean }> = ({ text, t, t0, font, size, color, last }) => {
  // each word fades up from a blur in three 15 fps steps, rising a little
  const p = stepped(t, t0, 3, 15);
  return (
    <span
      style={{
        display: "inline-block", fontFamily: font, fontSize: size, color, whiteSpace: "pre", opacity: p,
        filter: p > 0 && p < 0.99 ? `blur(${(1 - p) * 5}px)` : undefined, transform: p < 1 ? `translateY(${(1 - p) * 10}px)` : undefined,
        marginRight: last ? 0 : size * 0.25,
      }}
    >
      {text}
    </span>
  );
};
const LIGHT_BOX = { l: B4X - 1900, t: B4Y - 1210, w: 3600, h: 2400 };
const GARAGE_INK = "#4a4542";
const Finale: React.FC<{ t: number }> = ({ t }) => {
  if (t < PAN0 + 0.2 || t >= OC) return null;
  // three soft prints around the statement, floating a little on their own (the reel's last wall), in 12 fps steps
  const P = (p: Omit<React.ComponentProps<typeof Photo>, "t" | "drift" | "t0">) => (
    <Photo {...p} t={t} t0={PAN0 + 0.2} dur={0.001} shadow={0.12} posterize={12} drift={driftFor(p.seed, [4, 10], [0.008, 0.016], 0.2)} />
  );
  const light = ramp(t, LIGHT0, LIGHT1, "inOutSine");
  const lightMove = `translate(${(t - LIGHT0) * 26}px, ${(t - LIGHT0) * 9}px) scaleX(-1)`;
  // the window's shadows fall around the statement, faint, and barely touch the type
  const clearPatch = `radial-gradient(ellipse 900px 230px at ${B4X - LIGHT_BOX.l}px ${B4Y - LIGHT_BOX.t}px, rgba(0,0,0,0.2) 0%, rgba(0,0,0,0.26) 50%, #000 100%)`;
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
      <P src="desk.jpg" x={B4X - 610} y={B4Y - 372} w={430} h={250} rot={-2.2} seed={91} blur={4} tone={TONE} />
      <P src="" x={B4X + 640} y={B4Y - 300} w={396} h={221} rot={2.5} seed={93} blur={2.2} radius={4}>
        <Chalkboard size={80} />
      </P>
      <P src="dk1_macro.jpg" x={B4X + 470} y={B4Y + 320} w={520} h={302} rot={1.8} seed={95} blur={3} tone={TONE} />
      {light > 0.001 ? (
        <>
          {lightLayer("window_mul.jpg", "multiply", 0.45 * light)}
          {lightLayer("window_light.png", "soft-light", 0.22 * light)}
        </>
      ) : null}
      {/* the statement on one line, centred, in one bold a little lighter than the ink */}
      <div style={{ position: "absolute", left: B4X, top: B4Y + 36 - TYPE4 * 0.8635, transform: "translateX(-50%)", lineHeight: 1, whiteSpace: "nowrap", letterSpacing: "-0.012em" }}>
        <B4Word text="in" t={t} t0={WT.in} font="PVBold" size={TYPE4} color={GARAGE_INK} />
        <B4Word text="his" t={t} t0={WT.his} font="PVBold" size={TYPE4} color={GARAGE_INK} />
        <B4Word text="parents'" t={t} t0={WT.parents} font="PVBold" size={TYPE4} color={GARAGE_INK} />
        <B4Word text="garage" t={t} t0={WT.garage} font="PVBold" size={TYPE4} color={GARAGE_INK} last />
      </div>
    </div>
  );
};

// ------------------------------------------------------------------------------------------------ the Oculus frame
// Laid out like the reel's "It's not about" frame (f398): a column of photos on the left cut by the bars, a small arrow
// and a few square marks beside it, the words centre right, big pale shapes low on the right. It arrives blurred and
// sharpens while the column rises into place (f367-f378), then keeps drifting up.
const ScreenPhoto: React.FC<{ src: string; x: number; y: number; w: number; h: number; pos?: string; tone?: string }> = ({ src, x, y, w, h, pos, tone }) => (
  <div style={{ position: "absolute", left: x, top: y, width: w, height: h, overflow: "hidden", boxShadow: "0 10px 26px rgba(48,36,30,0.18)" }}>
    <Img src={staticFile(`palmer_vr/img/${src}`)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: pos, display: "block", filter: tone }} />
    <div style={{ position: "absolute", inset: 0, boxShadow: "inset 0 0 0 2px rgba(236,229,222,0.35), inset 0 0 22px rgba(40,30,24,0.16)" }} />
  </div>
);
const XSquares: React.FC<{ x: number; y: number; s: number; color: string }> = ({ x, y, s, color }) => (
  <div style={{ position: "absolute", left: x, top: y, width: 3 * s, height: 3 * s, filter: "blur(0.6px)" }}>
    {[[0, 0], [2, 0], [1, 1], [0, 2], [2, 2]].map(([i, j], k) => (
      <div key={k} style={{ position: "absolute", left: i * s, top: j * s, width: s, height: s, background: color }} />
    ))}
  </div>
);
const OcWord: React.FC<{ text: string; t: number; t0: number; bold?: boolean }> = ({ text, t, t0, bold }) => {
  const p = stepped(t, t0, 3, 15);
  return (
    <span
      style={{
        display: "inline-block", opacity: p, filter: p > 0 && p < 0.99 ? `blur(${(1 - p) * 6}px)` : undefined,
        transform: p < 1 ? `translateY(${(1 - p) * 10}px)` : undefined, fontFamily: bold ? "PVBold" : "PVDisp", color: bold ? "#1f1c1b" : "#5a5552",
        letterSpacing: bold ? "-0.012em" : "-0.006em",
      }}
    >
      {text}
    </span>
  );
};
const OC_X = 1060; // "Oculus" starts here (its baseline at OC_Y)
const OC_Y = 505;
const OC_INDENT = 190; // "Rift" sits a little further right
const OC_GAP = 190; // baseline to baseline
const OculusFrame: React.FC<{ t: number }> = ({ t }) => {
  const u = t - OC;
  const rise = 95 * (1 - EASE.outQuad(u / 0.85)) - 22 * u; // the column rises into place, then keeps drifting up
  const PHOTO_TONE = "contrast(1.06)";
  const FADED = "contrast(0.82) brightness(1.12)";
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      {/* big pale shapes in the corners on the right, clear of the words */}
      <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", left: 0, top: 0, transform: `translateY(${rise * 0.25}px)`, filter: "blur(1.2px)" }}>
        <g fill="rgba(84,78,74,0.15)">
          <g transform="translate(1720 1050) rotate(-32) scale(0.8)">
            <path d="M0 -330 L250 10 L95 10 L95 360 L-95 360 L-95 10 L-250 10 Z" />
          </g>
          <rect x={1770} y={150} width={230} height={230} transform="rotate(18 1885 265)" />
          <path d="M1360 1110 L1480 880 L1600 1110 Z" />
        </g>
      </svg>
      {/* the column of photos, cut by the bars */}
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${rise}px)` }}>
        <ScreenPhoto src="forehead.jpg" x={-30} y={-145} w={470} h={361} pos="50% 62%" tone={FADED} />
        <ScreenPhoto src="dk1_front.jpg" x={-40} y={290} w={600} h={414} tone={PHOTO_TONE} />
        <ScreenPhoto src="wear_dk1_b.jpg" x={-20} y={760} w={460} h={368} pos="50% 30%" tone={FADED} />
      </div>
      {/* a small arrow and square marks beside it */}
      <div style={{ position: "absolute", inset: 0, transform: `translateY(${rise * 0.55}px)` }}>
        <svg width={80} height={86} viewBox="0 0 80 86" style={{ position: "absolute", left: 628, top: 452, transform: "rotate(-8deg)", filter: "blur(0.7px)", opacity: 0.8 }}>
          <path d="M40 2 L76 40 L53 40 L53 84 L27 84 L27 40 L4 40 Z" fill="#8d8885" />
        </svg>
        <XSquares x={478} y={872} s={16} color="#bab4b0" />
        <XSquares x={566} y={168} s={11} color="#c3beba" />
      </div>
      {/* the words, big on the right: "Oculus", then "Rift" below it and a little further right */}
      <div style={{ position: "absolute", inset: 0, fontSize: TYPE5, lineHeight: 1, whiteSpace: "pre", transform: `translateY(${rise * 0.08}px)` }}>
        <div style={{ position: "absolute", left: OC_X, top: OC_Y - 0.8635 * TYPE5 }}>
          <OcWord text="Oculus" t={t} t0={WT.Oculus} />
        </div>
        <div style={{ position: "absolute", left: OC_X + OC_INDENT, top: OC_Y + OC_GAP - 0.8635 * TYPE5 }}>
          <OcWord text="Rift" t={t} t0={WT.Rift} bold />
        </div>
      </div>
      {/* the same paper texture as the wall */}
      <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: 0.9 }}>
        <Img src={staticFile("palmer_vr/img/paper_mul.jpg")} style={{ position: "absolute", left: -300, top: -60, width: 4267, height: 1200 }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------------------------------------ screen-space type
type Line = { sec: number; words: [string, number][] };
const LINES: Line[] = [
  { sec: 2, words: [["At 17", WT.At17]] },
  { sec: 2, words: [["he decides", WT.heDecides]] },
  { sec: 2, words: [["every VR headset", WT.everyVR]] },
  { sec: 2, words: [["on the market", WT.onTheMarket]] },
  { sec: 2, words: [["sucks", WT.sucks]] },
  { sec: 3, words: [["So he", WT.soHe]] },
  { sec: 3, words: [["builds", WT.builds]] },
  { sec: 3, words: [["his own", WT.hisOwn]] },
];
const t0Of = (l: Line) => l.words[0][1];
const SEC2 = LINES.filter((l) => l.sec === 2);
const SEC3 = LINES.filter((l) => l.sec === 3);
// the collage block sits lower while it is short: its centre level with the card's for one line, ~64 px above it by four
// (reel f57 / f62 / f100); screen px per line count
const LIFT2 = [57.5, 19.4, 9, 2.4, -2];
const shown2 = (t: number) => SEC2.filter((l) => t0Of(l) <= t).length;
const sec2Off = (k: number, j: number) => (j - (k - 1) / 2) * LINE2 + LIFT2[Math.min(k, LIFT2.length) - 1];

type Style = { opacity: number; blur: number; dx: number; dy: number };
// how a word comes in, at the reel's low frame rate: the collage's fade up from a blur while the block rises (three
// 12 fps steps); card 2's fade up from a blur, rising (three 15 fps steps)
function arrive(sec: number, t: number, t0: number): Style {
  if (sec === 2) {
    const p = stepped(t, t0, 3, 12);
    return { opacity: p, blur: (1 - p) * 6, dx: 0, dy: 0 };
  }
  const p = stepped(t, t0, 3, 15);
  return { opacity: p, blur: (1 - p) * 6, dx: 0, dy: (1 - p) * 12 };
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
  const k2 = Math.max(1, shown2(t));
  // the block rises with each new line in the same steps as the line comes in; the new line rises 18 px into its place
  const p2 = stepped(t, t0Of(SEC2[k2 - 1]), 3, 12);
  const off2 = (j: number) => {
    const target = sec2Off(k2, j);
    if (j === k2 - 1) return target + (1 - p2) * 18;
    return k2 >= 2 ? lerp(sec2Off(k2 - 1, j), target, p2) : target;
  };
  const anchor2 = (j: number) => r2.cy - 41.5 + off2(j);
  if (secs.includes(2) && t >= PULL && t < PUSH + 0.42) {
    const fade = 1 - ramp(t, PUSH + 0.07, PUSH + 0.4);
    SEC2.forEach((ln, j) => {
      if (t < t0Of(ln)) return;
      out.push(<TextLine key={`2-${j}`} words={ln.words} t={t} sec={2} x={r2.r + 28} y={anchor2(j)} size={TYPE2} bold={j === k2 - 1} align="left" opacity={fade} />);
    });
  }
  if (secs.includes(3) && t >= t0Of(SEC3[0])) {
    // card 2: right-aligned 9 px left of the card, the block centred 151 px below its centre (reel f170), placed where
    // the card settles (reel f143: the words arrive while the card is still growing), then riding with it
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
    o = 1;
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

const Board: React.FC<{ c: Cam; children: React.ReactNode }> = ({ c, children }) => (
  <AbsoluteFill style={{ transformOrigin: "0 0", transform: `translate(${W / 2}px, ${H / 2}px) scale(${c.z}) translate(${-c.x}px, ${-c.y}px)` }}>{children}</AbsoluteFill>
);

const wiggle = (t: number) => {
  const k = Math.floor(t * 12 + 1e-6);
  return `translate(${((hash(k * 3.7 + 11) - 0.5) * 0.8).toFixed(3)}px, ${((hash(k * 5.1 + 17) - 0.5) * 0.8).toFixed(3)}px)`;
};

const Scene: React.FC<{ t: number }> = ({ t }) => {
  const blur = sceneBlur(t);
  const fl = flicker(t);
  const filter = [blur > 0.05 ? `blur(${blur}px)` : "", `brightness(${(1 + fl).toFixed(4)})`].join(" ").trim();
  const transform = wiggle(t);
  if (t >= OC) {
    return (
      <AbsoluteFill style={{ backgroundColor: PAPER, filter, transform }}>
        <OculusFrame t={t} />
      </AbsoluteFill>
    );
  }
  const c = camera(t);
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER, filter, transform }}>
      {/* the wall: paper, collage, clippings, the garage wall */}
      <Board c={c}>
        <div style={{ position: "absolute", left: -2400, top: -1700, width: 10600, height: 3400, backgroundColor: PAPER }} />
        <Collage t={t} />
        <PanBoard t={t} />
        <Finale t={t} />
      </Board>
      {/* the collage's type sits under the cards: the growing card covers it in the push (reel f138-f146) */}
      <TypeLayer t={t} c={c} secs={[2]} />
      <Board c={c}>
        <Card1 t={t} />
        <Pile t={t} />
        <Card2 t={t} />
      </Board>
      {/* the paper's own texture over the whole wall, photos and cards included (moves with the wall) */}
      <AbsoluteFill style={{ mixBlendMode: "multiply", opacity: 0.9 }}>
        <Board c={c}>
          <Img src={staticFile("palmer_vr/img/paper_mul.jpg")} style={{ position: "absolute", left: -2000, top: -1350, width: 9600, height: 2700 }} />
        </Board>
      </AbsoluteFill>
      <TypeLayer t={t} c={c} secs={[3]} />
      <Brackets t={t} c={c} />
    </AbsoluteFill>
  );
};

// v12's frame for the piece's time p: its frames at 24 fps from the first, the last held
const V12Frame: React.FC<{ p: number }> = ({ p }) => {
  const n = Math.min(V12.last, V12.first + Math.floor(p * V12.fps + 1e-6));
  return <Img src={staticFile(`palmer_vr/v12/f${n}.jpg`)} style={{ position: "absolute", inset: 0, width: W, height: H }} />;
};

// subOffset (frames): draw one exact sub-frame (scripts/palmer_vr/render.py averages them for motion blur)
export const PalmerVR: React.FC<{ subOffset?: number; withAudio?: boolean }> = ({ subOffset = 0, withAudio = true }) => {
  const frame = useCurrentFrame();
  const p = (frame + subOffset) / PV_FPS; // the piece's time
  const t = p + SHIFT; // the board's time
  const audio = withAudio ? <Audio src={staticFile("palmer_vr/audio/mix.wav")} /> : null;
  if (p < V12.len || t < PULL) {
    // v12's "His name is Palmer Luckey", then the cut: one white frame (render.py glitches v12's last frame before it
    // and the board's first two after it)
    return (
      <AbsoluteFill style={{ backgroundColor: p < V12.len ? "#000" : "#fff" }}>
        {p < V12.len ? <V12Frame p={p} /> : null}
        {audio}
      </AbsoluteFill>
    );
  }
  const vig = t < OC ? 0.2 * ramp(t, LIGHT0, LIGHT1, "inOutSine") : 0;
  const bar = bars(t);
  return (
    <AbsoluteFill style={{ backgroundColor: PAPER }}>
      <Scene t={t} />
      {/* the reel's overall softness: a blurred copy of the frame at low opacity */}
      <AbsoluteFill style={{ backdropFilter: "blur(9px)", WebkitBackdropFilter: "blur(9px)", opacity: 0.2 }} />
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 70% at 50% 50%, rgba(0,0,0,0) 50%, rgba(46,36,32,${vig}) 100%)` }} />
      <Grain f={Math.round((frame + subOffset) * 2)} />
      {/* the reel's letterbox: black bars that grow and shrink with each beat */}
      {bar > 0 ? (
        <>
          <div style={{ position: "absolute", left: 0, top: 0, width: W, height: bar, backgroundColor: "#000" }} />
          <div style={{ position: "absolute", left: 0, top: H - bar, width: W, height: bar, backgroundColor: "#000" }} />
        </>
      ) : null}
      {audio}
    </AbsoluteFill>
  );
};
