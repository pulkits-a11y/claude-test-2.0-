// BuffettFlow: the board, its contents and the camera that travels over it.
// One continuous move, no cuts: the camera opens on Buffett's eye, pulls back to his face and name, pans down the
// board from card to card along the lines that join them, and ends pulled right back on the whole board with
// "$150 billion" at its centre, every card wired to it. Board units are px at zoom 1; the board's centre is (0, 0).
import cam from "./camera.json";

export const FLOW_FRAMES = 256;
export const W = 1080;
export type Pt = [number, number];

// ---------------- the camera ----------------
// PCHIP (Fritsch-Carlson monotone cubic) through the keys of each channel: smooth, and it never overshoots a key, so
// the camera eases into each stop without ever coming to rest on more than one axis at a time
const pchip = (ts: number[], ys: number[]) => {
  const n = ts.length;
  const h = ts.slice(0, -1).map((t, i) => ts[i + 1] - t);
  const del = h.map((hi, i) => (ys[i + 1] - ys[i]) / hi);
  const d = new Array<number>(n).fill(0);
  for (let i = 1; i < n - 1; i++) {
    if (del[i - 1] * del[i] > 0) {
      const w1 = 2 * h[i] + h[i - 1];
      const w2 = h[i] + 2 * h[i - 1];
      d[i] = (w1 + w2) / (w1 / del[i - 1] + w2 / del[i]);
    }
  }
  const end = (h0: number, h1: number, d0: number, d1: number) => {
    const v = ((2 * h0 + h1) * d0 - h0 * d1) / (h0 + h1);
    if (Math.sign(v) !== Math.sign(d0)) return 0;
    if (Math.sign(d0) !== Math.sign(d1) && Math.abs(v) > Math.abs(3 * d0)) return 3 * d0;
    return v;
  };
  d[0] = end(h[0], h[1], del[0], del[1]);
  d[n - 1] = end(h[n - 2], h[n - 3], del[n - 2], del[n - 3]);
  return (t: number) => {
    if (t <= ts[0]) return ys[0] + d[0] * (t - ts[0]);
    if (t >= ts[n - 1]) return ys[n - 1] + d[n - 1] * (t - ts[n - 1]);
    let i = 0;
    while (t > ts[i + 1]) i++;
    const s = (t - ts[i]) / h[i];
    const s2 = s * s;
    const s3 = s2 * s;
    return (2 * s3 - 3 * s2 + 1) * ys[i] + (s3 - 2 * s2 + s) * h[i] * d[i] + (-2 * s3 + 3 * s2) * ys[i + 1] + (s3 - s2) * h[i] * d[i + 1];
  };
};

const KEYS = cam.keys as number[][];
const KT = KEYS.map((k) => k[0]);
const CX = pchip(KT, KEYS.map((k) => k[1]));
const CY = pchip(KT, KEYS.map((k) => k[2]));
const LZ = pchip(KT, KEYS.map((k) => Math.log(k[3])));
const ROT = pchip(KT, KEYS.map((k) => k[4]));

export type Cam = { x: number; y: number; z: number; rot: number };
// a hand on the camera: a couple of px of slow drift and a tenth of a degree of roll on top of the move
const wob = (t: number, a: number, f1: number, p1: number, f2: number, p2: number) => a * (0.62 * Math.sin(2 * Math.PI * f1 * t + p1) + 0.38 * Math.sin(2 * Math.PI * f2 * t + p2));
export const camera = (t: number): Cam => {
  const z = Math.exp(LZ(t));
  return {
    x: CX(t) + wob(t, 2.2, 0.043, 1.3, 0.097, 0.4) / z,
    y: CY(t) + wob(t, 2.0, 0.051, 2.2, 0.083, 4.1) / z,
    z,
    rot: ROT(t) + wob(t, 0.12, 0.031, 0.7, 0.067, 2.9),
  };
};
// board point -> frame px (the same transform as camCss)
export const project = (c: Cam, px: number, py: number): Pt => {
  const a = (c.rot * Math.PI) / 180;
  const dx = (px - c.x) * c.z;
  const dy = (py - c.y) * c.z;
  return [W / 2 + dx * Math.cos(a) - dy * Math.sin(a), W / 2 + dx * Math.sin(a) + dy * Math.cos(a)];
};
export const camCss = (c: Cam) => `translate(${W / 2}px, ${W / 2}px) rotate(${c.rot.toFixed(4)}deg) scale(${c.z.toFixed(5)}) translate(${(-c.x).toFixed(3)}px, ${(-c.y).toFixed(3)}px)`;
// is a board box (centre, half sizes) anywhere near the frame?
export const inView = (c: Cam, x: number, y: number, hw: number, hh: number, pad = 60) => {
  const r = (W / 2) * Math.SQRT2 / c.z + pad / c.z;
  return Math.abs(x - c.x) < r + hw && Math.abs(y - c.y) < r + hh;
};

// ---------------- the cards ----------------
// n: sequence frames (scripts/buffett2/prep_flow.py), played from t0 and back and forth after that; `on`: the frame the
// card lights up (it waits on the board at 40% until the line reaches it)
export type CardDef = { id: string; n: number; x: number; y: number; w: number; h: number; rot: number; t0: number; on: number; kind: "disc" | "card" | "marks" | "archive"; label?: string };
export const CARDS: CardDef[] = [
  { id: "face", n: 60, x: -1150, y: -1000, w: 720, h: 720, rot: 0, t0: 0, on: -20, kind: "disc", label: "01" },
  { id: "corridor", n: 48, x: -700, y: -470, w: 440, h: 330, rot: 3, t0: 30, on: 37, kind: "card", label: "02" },
  { id: "stage", n: 58, x: -1120, y: -90, w: 840, h: 630, rot: -1.5, t0: 40, on: 44, kind: "card", label: "03" },
  { id: "hands", n: 66, x: -760, y: 760, w: 720, h: 540, rot: 2, t0: 84, on: 94, kind: "card", label: "04" },
  { id: "desk", n: 56, x: 330, y: 820, w: 600, h: 450, rot: -1.5, t0: 108, on: 118, kind: "card", label: "05" },
  { id: "behind", n: 42, x: 1120, y: 640, w: 640, h: 640, rot: 0, t0: 136, on: 148, kind: "marks", label: "06  OMAHA, NEBRASKA" },
  { id: "a_cert", n: 40, x: 1280, y: 20, w: 600, h: 450, rot: -3.5, t0: 160, on: 168, kind: "archive", label: "07" },
  { id: "a_floor", n: 40, x: 860, y: -330, w: 560, h: 420, rot: 3, t0: 164, on: 172, kind: "archive", label: "08" },
  { id: "a_sign", n: 40, x: 1300, y: -700, w: 620, h: 465, rot: -2, t0: 168, on: 176, kind: "archive", label: "09" },
  { id: "a_vhs", n: 36, x: 880, y: -1080, w: 580, h: 435, rot: 4, t0: 174, on: 184, kind: "archive", label: "10" },
  { id: "jet", n: 40, x: 250, y: -1180, w: 560, h: 420, rot: -2.5, t0: 180, on: 192, kind: "card", label: "11" },
];
const pingpong = (k: number, n: number) => {
  const p = 2 * (n - 1);
  const m = ((k % p) + p) % p;
  return m < n ? m : p - m;
};
export const cardSrc = (c: CardDef, t: number) => `buffett_flow/seq/${c.id}/f${String(pingpong(Math.round(t) - c.t0, c.n)).padStart(3, "0")}.jpg`;
export const allImages = () => ["buffett_flow/board.jpg", ...CARDS.flatMap((c) => Array.from({ length: c.n }, (_, i) => `buffett_flow/seq/${c.id}/f${String(i).padStart(3, "0")}.jpg`))];
export const card = (id: string) => CARDS.find((c) => c.id === id) as CardDef;

// where the opening's eye is on the board: his left eye at (905, 385) in the source frame at 653.0 s, inside the face
// card's 880 px crop from (320, 0) (the tracking holds it there)
export const EYE: Pt = [-1150 + ((905 - 320) / 880 - 0.5) * 720, -1000 + (385 / 880 - 0.5) * 720];

// ---------------- the lines ----------------
// Catmull-Rom through the points, sampled into a polyline with its running length, so a line can be drawn on to any
// fraction of its length
export type Poly = { pts: Pt[]; len: number[] };
export const polyline = (pts: Pt[], steps = 16): Poly => {
  const P: Pt[] = [[2 * pts[0][0] - pts[1][0], 2 * pts[0][1] - pts[1][1]], ...pts, [2 * pts[pts.length - 1][0] - pts[pts.length - 2][0], 2 * pts[pts.length - 1][1] - pts[pts.length - 2][1]]];
  const out: Pt[] = [pts[0]];
  for (let i = 1; i < P.length - 2; i++) {
    for (let j = 1; j <= steps; j++) {
      const s = j / steps;
      out.push([0, 1].map((k) => 0.5 * (2 * P[i][k] + (-P[i - 1][k] + P[i + 1][k]) * s + (2 * P[i - 1][k] - 5 * P[i][k] + 4 * P[i + 1][k] - P[i + 2][k]) * s * s + (-P[i - 1][k] + 3 * P[i][k] - 3 * P[i + 1][k] + P[i + 2][k]) * s * s * s)) as Pt);
    }
  }
  const len = [0];
  for (let i = 1; i < out.length; i++) len.push(len[i - 1] + Math.hypot(out[i][0] - out[i - 1][0], out[i][1] - out[i - 1][1]));
  return { pts: out, len };
};
// the part of a polyline up to fraction p of its length, and the point it ends on
export const cut = (pl: Poly, p: number): { pts: Pt[]; tip: Pt } => {
  const L = pl.len[pl.len.length - 1] * Math.max(0, Math.min(1, p));
  let i = 1;
  while (i < pl.len.length - 1 && pl.len[i] < L) i++;
  const a = pl.pts[i - 1];
  const b = pl.pts[i];
  const s = (L - pl.len[i - 1]) / Math.max(1e-6, pl.len[i] - pl.len[i - 1]);
  const tip: Pt = [a[0] + (b[0] - a[0]) * Math.min(1, s), a[1] + (b[1] - a[1]) * Math.min(1, s)];
  return { pts: [...pl.pts.slice(0, i), tip], tip };
};

// the path the camera follows, as lines drawn on just ahead of it (t0 -> t1)
export type Wire = { poly: Poly; t0: number; t1: number; kind: "line" | "loop" | "spoke"; endDot?: boolean };
const wire = (pts: Pt[], t0: number, t1: number, kind: Wire["kind"] = "line", endDot = true): Wire => ({ poly: polyline(pts), t0, t1, kind, endDot });
export const WIRES: Wire[] = [
  // the name down to the corridor
  wire([[-690, -852], [-660, -780], [-690, -700], [-704, -642]], 27, 39),
  // the stage card down to his hands
  wire([[-698, 160], [-640, 300], [-600, 420], [-560, 488]], 82, 96),
  // a long cursive loop from his hands to "the Oracle" (the reel's loops, as one pen stroke)
  wire([[-398, 820], [-250, 860], [-120, 960], [-60, 1100], [-110, 1250], [-230, 1290], [-300, 1200], [-230, 1090], [-110, 1080], [-40, 1140]], 102, 121, "loop"),
  // "Oracle" across to the Omaha card
  wire([[700, 1150], [780, 1090], [830, 1010], [858, 962]], 134, 147),
  // up through the archive
  wire([[805, 318], [770, 200], [790, 60], [840, -60], [858, -118]], 163, 173),
  wire([[1285, -207], [1320, -300], [1310, -400], [1300, -465]], 169, 177),
  wire([[862, -542], [840, -640], [850, -760], [878, -860]], 175, 184),
  wire([[592, -1075], [560, -1120], [526, -1168]], 185, 192),
];

// ---------------- the type ----------------
export const TITLE = { lines: ["Warren", "Buffett"], x: -720, base: [-1010, -892], size: 112, at: 16, rate: 0.9 };
export const HUB = { x: 0, y: 0, size: 260 };
// the spokes at the end: from the big number out to every card, nearest first
export const SPOKES: Wire[] = (() => {
  const rx = 740;
  const ry = 190;
  const list = CARDS.map((c) => {
    const vx = c.x - HUB.x;
    const vy = c.y - HUB.y;
    const L = Math.hypot(vx, vy);
    const ux = vx / L;
    const uy = vy / L;
    const re = 1 / Math.sqrt((ux / rx) ** 2 + (uy / ry) ** 2);
    const exit = c.kind === "disc" ? c.w / 2 + 26 : Math.min(c.w / 2 / Math.max(1e-6, Math.abs(ux)), c.h / 2 / Math.max(1e-6, Math.abs(uy))) + 14;
    const a: Pt = [HUB.x + ux * re, HUB.y + uy * re];
    const b: Pt = [c.x - ux * exit, c.y - uy * exit];
    const m: Pt = [(a[0] + b[0]) / 2 - uy * 0.06 * L, (a[1] + b[1]) / 2 + ux * 0.06 * L];
    return { pts: [a, m, b] as Pt[], d: L - exit - re };
  });
  return list
    .sort((p, q) => p.d - q.d)
    .map((s, i) => wire(s.pts, 199 + 1.1 * i, 209 + 1.1 * i, "spoke"));
})();
