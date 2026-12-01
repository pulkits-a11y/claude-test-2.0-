// Fragmented-face mosaic engine (recreates the "Parasyte: The Grey" title-sequence collage).
// Every face image is aligned to one canonical "face space": 1000 x 1250 units, eyes at (370,520)/(630,520),
// nose tip (501,669), mouth corners (394,821)/(609,821). A mosaic is a list of rectangular windows, each showing
// the same face-space region of a different source/treatment, so the features line up but the pieces don't.
import assets from "./assets.json";

export type Treat = "ph" | "sk" | "ink" | "ht" | "col";
export type Reg = "eyes" | "mouth";
export const REG: Record<Reg, [number, number, number, number]> = { eyes: [120, 380, 760, 300], mouth: [230, 620, 540, 460] };
export const FACE_W = 1000;
export const FACE_H = 1250;
export const FPS = 30;
export const F = (t: number) => Math.round(t * FPS);

type FaceInfo = { t: Treat[]; eyes: Treat[]; mouth: Treat[] };
export const FACES = (assets as unknown as { faces: Record<string, FaceInfo> }).faces;
export const HW = (assets as unknown as { hw: Record<string, Treat[]> }).hw;
// faces shown in their original colour (Stark version: Tony Stark and Iron Man); everything else is teal
export let COLOR_IDS: Set<string> = new Set();
export const setColorIds = (ids: readonly string[]) => {
  COLOR_IDS = new Set(ids);
};
export const baseTreat = (id: string): Treat => (COLOR_IDS.has(id) && FACES[id]?.t.includes("col") ? "col" : "ph");
// cutouts that work as strips but not as the whole-head base (boxy crops, other people's hair, crop edges)
const NOBASE = new Set(["y_wired", "y_wired2", "h06", "q07", "s64", "s65", "s69", "s76", "s79", "r02", "h19", "h19f"]);
export const pickBase = (rng: Rng, set: readonly string[]) => {
  const ok = set.filter((id) => FACES[id] && !NOBASE.has(id));
  return rng.pick(ok.length ? ok : set.filter((id) => FACES[id]));
};

export type Src =
  | { k: "face"; id: string; t: Treat; reg?: Reg }
  | { k: "hw"; id: string; t: Treat; fx: number; fy: number; fw: number }
  | { k: "hero"; id: string; t: Treat; x: number; y: number; w: number; h: number }
  | { k: "tex"; tex: "crumple" | "ribbed" | "dots" }
  | { k: "solid"; color: string }
  | { k: "blank" };

export type Frag = {
  x: number; y: number; w: number; h: number;
  src: Src;
  poly?: string; // CSS clip-path polygon, relative to the fragment box
  dx: number; dy: number; s: number; // misalignment of the image inside the window (face units, scale)
  b: number; c: number; op: number; // brightness, contrast, opacity
  warp?: string; // extra CSS transform for the creature/armour stretch
};
export type Layout = { base?: { id: string; t: Treat; b: number; c: number; op?: number }; frags: Frag[] };

// ---------------- seeded random ----------------
export class Rng {
  private s: number;
  constructor(seed: number) {
    this.s = (seed * 2654435761) >>> 0 || 1;
  }
  r() {
    // mulberry32
    this.s = (this.s + 0x6d2b79f5) >>> 0;
    let t = this.s;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  }
  f(a = 0, b = 1) {
    return a + (b - a) * this.r();
  }
  i(a: number, b: number) {
    return Math.floor(this.f(a, b + 1));
  }
  pick<T>(arr: readonly T[]): T {
    return arr[Math.floor(this.r() * arr.length) % arr.length];
  }
  chance(p: number) {
    return this.r() < p;
  }
  shuffle<T>(arr: T[]): T[] {
    const a = [...arr];
    for (let i = a.length - 1; i > 0; i--) {
      const j = Math.floor(this.r() * (i + 1));
      [a[i], a[j]] = [a[j], a[i]];
    }
    return a;
  }
}

// ---------------- source picking ----------------
const TREAT_W: [Treat, number][] = [["ph", 0.66], ["sk", 0.12], ["ink", 0.09], ["ht", 0.13]];
function pickTreat(rng: Rng, avail: Treat[], bias?: Partial<Record<Treat, number>>): Treat {
  const w = TREAT_W.map(([t, p]) => [t, avail.includes(t) ? (bias?.[t] ?? p) : 0] as [Treat, number]);
  const tot = w.reduce((a, [, p]) => a + p, 0);
  let x = rng.f(0, tot);
  for (const [t, p] of w) {
    if ((x -= p) <= 0) return t;
  }
  return avail[0];
}

export type PickOpts = { cu?: boolean; bias?: Partial<Record<Treat, number>>; avoid?: string };
const inside = (x: number, y: number, w: number, h: number, r: [number, number, number, number]) =>
  x >= r[0] - 1 && y >= r[1] - 1 && x + w <= r[0] + r[2] + 1 && y + h <= r[1] + r[3] + 1;

export function pickFace(rng: Rng, set: readonly string[], box: [number, number, number, number], o: PickOpts = {}): Src {
  const pool = set.filter((id) => FACES[id] && id !== o.avoid);
  const id = rng.pick(pool.length ? pool : set.filter((x) => FACES[x]));
  const info = FACES[id];
  if (COLOR_IDS.has(id) && info.t.includes("col")) {
    for (const reg of ["eyes", "mouth"] as Reg[]) {
      if (o.cu && info[reg].includes("col") && inside(...box, REG[reg]) && rng.chance(0.85)) return { k: "face", id, t: "col", reg };
    }
    return { k: "face", id, t: "col" };
  }
  if (o.cu) {
    for (const reg of ["eyes", "mouth"] as Reg[]) {
      if (info[reg].length && inside(...box, REG[reg]) && rng.chance(0.85)) {
        return { k: "face", id, t: pickTreat(rng, info[reg], o.bias), reg };
      }
    }
  }
  return { k: "face", id, t: pickTreat(rng, info.t, o.bias) };
}

// tone of a photo piece: mostly near neutral, some washed-out (the reference has pale, low-contrast pieces)
export function tone(rng: Rng, photo: boolean): { b: number; c: number } {
  if (!photo) return { b: rng.f(0.97, 1.08), c: rng.f(0.92, 1.05) };
  if (rng.chance(0.14)) return { b: rng.f(1.12, 1.28), c: rng.f(0.72, 0.88) };
  if (rng.chance(0.12)) return { b: rng.f(0.78, 0.88), c: rng.f(1.05, 1.18) };
  return { b: rng.f(0.92, 1.12), c: rng.f(0.9, 1.1) };
}

function frag(rng: Rng, x: number, y: number, w: number, h: number, src: Src, extra: Partial<Frag> = {}): Frag {
  const isPhoto = (src.k === "face" || src.k === "hero") && (src.t === "ph" || src.t === "col");
  return {
    x, y, w, h, src,
    dx: rng.f(-7, 7), dy: rng.f(-6, 6), s: rng.f(0.975, 1.045),
    ...tone(rng, isPhoto),
    op: 1,
    ...extra,
  };
}

const J = (rng: Rng, v: number, a = 12) => v + rng.f(-a, a);
type Slot = [number, number, number, number, number?]; // x,y,w,h,probability

function fill(rng: Rng, slots: Slot[], set: readonly string[], o: PickOpts & { polyP?: number }): Frag[] {
  const out: Frag[] = [];
  for (const [x0, y0, w0, h0, p = 1] of slots) {
    if (!rng.chance(p)) continue;
    const x = J(rng, x0), y = J(rng, y0), w = Math.max(40, J(rng, w0, 18)), h = Math.max(30, J(rng, h0, 14));
    const src = pickFace(rng, set, [x, y, w, h], o);
    const ex: Partial<Frag> = {};
    if (rng.chance(o.polyP ?? 0.12)) ex.poly = rng.pick(POLYS);
    out.push(frag(rng, x, y, w, h, src, ex));
  }
  return out;
}

export const POLYS = [
  "polygon(14% 0, 100% 0, 100% 100%, 0 100%)",
  "polygon(0 0, 86% 0, 100% 100%, 0 100%)",
  "polygon(0 0, 100% 0, 100% 100%, 12% 100%)",
  "polygon(0 0, 100% 0, 88% 100%, 0 100%)",
  "polygon(0 18%, 100% 0, 100% 100%, 0 100%)",
];

function decor(rng: Rng, n: number, area: [number, number, number, number]): Frag[] {
  const out: Frag[] = [];
  for (let i = 0; i < n; i++) {
    const w = rng.f(0.18, 0.5) * area[2], h = rng.f(0.12, 0.35) * area[3];
    const x = area[0] + rng.f(0, area[2] - w), y = area[1] + rng.f(0, area[3] - h);
    const kind = rng.f();
    let src: Src;
    if (kind < 0.3) src = { k: "tex", tex: "crumple" };
    else if (kind < 0.48) src = { k: "tex", tex: "ribbed" };
    else if (kind < 0.62) src = { k: "tex", tex: "dots" };
    else if (kind < 0.85) src = { k: "solid", color: rng.pick(["rgba(58,86,86,0.55)", "rgba(92,122,120,0.45)", "rgba(28,40,40,0.62)"]) };
    else src = { k: "blank" };
    out.push(frag(rng, x, y, w, h, src, { b: 1, c: 1, op: src.k === "tex" ? rng.f(0.75, 0.95) : 1 }));
  }
  return out;
}

function darkTri(rng: Rng, x: number, y: number, w: number, h: number): Frag {
  return frag(rng, x, y, w, h, { k: "solid", color: "#0c1111" }, { b: 1, c: 1, poly: rng.pick(["polygon(100% 0, 100% 100%, 0 100%)", "polygon(0 0, 100% 100%, 0 100%)", "polygon(0 0, 100% 0, 100% 100%)"]) });
}

// ---------------- layout generators ----------------
export function genFull(rng: Rng, set: readonly string[], o: PickOpts & { sparse?: boolean; keepBase?: boolean } = {}): Layout {
  const baseId = pickBase(rng, set);
  const slots: Slot[] = [
    [520, 30, 330, 290, 0.75], [170, 110, 320, 230, 0.45],
    [205, 405, 300, 200], [500, 400, 300, 205], [290, 468, 430, 78, 0.4],
    [320, 600, 200, 165], [520, 595, 240, 170, 0.85], [410, 560, 180, 210, 0.3],
    [350, 765, 300, 125], [300, 885, 230, 170, 0.8], [500, 900, 260, 185, 0.8], [330, 1030, 360, 220, 0.6],
    [110, 560, 170, 420, 0.45], [760, 430, 170, 450, 0.45],
  ];
  const s = o.sparse ? slots.filter(() => rng.chance(0.62)) : slots;
  const frags = fill(rng, s, set, { ...o, avoid: !o.keepBase && rng.chance(0.7) ? baseId : undefined });
  frags.push(...decor(rng, rng.i(1, 3), [120, 950, 760, 300]));
  if (rng.chance(0.5)) frags.push(...decor(rng, 1, [60, 300, 260, 700]));
  if (rng.chance(0.55)) frags.push(darkTri(rng, J(rng, 300), J(rng, 772), 60, 110));
  return { base: { id: baseId, t: baseTreat(baseId), b: rng.f(0.9, 1.08), c: rng.f(1.0, 1.15) }, frags };
}

export function genEyes(rng: Rng, set: readonly string[], o: PickOpts = {}): Layout {
  const baseId = pickBase(rng, set);
  const slots: Slot[] = [
    [150, 320, 360, 110, 0.9], [500, 325, 380, 110, 0.9],
    [150, 425, 350, 190], [490, 420, 360, 195], [230, 492, 560, 56, 0.5],
    [380, 600, 240, 120, 0.9], [130, 600, 260, 120, 0.8], [610, 592, 270, 128, 0.8],
    [720, 290, 260, 150, 0.4],
  ];
  const frags = fill(rng, slots, set, { ...o, cu: true, polyP: 0.1 });
  frags.push(...decor(rng, 1, [640, 300, 320, 120]));
  return { base: { id: baseId, t: baseTreat(baseId), b: 1, c: 1.05 }, frags };
}

export function genMouth(rng: Rng, set: readonly string[], o: PickOpts = {}): Layout {
  const baseId = pickBase(rng, set);
  const slots: Slot[] = [
    [370, 600, 260, 160], [290, 768, 420, 132], [340, 897, 320, 168, 0.9],
    [230, 650, 150, 380, 0.85], [620, 640, 160, 400, 0.85], [250, 1040, 500, 200, 0.7],
    [430, 700, 140, 90, 0.35],
  ];
  const frags = fill(rng, slots, set, { ...o, cu: true, polyP: 0.15 });
  frags.push(darkTri(rng, J(rng, 250), J(rng, 772), 55, 120));
  frags.push(...decor(rng, 1, [200, 980, 600, 240]));
  return { base: { id: baseId, t: baseTreat(baseId), b: 1, c: 1.05 }, frags };
}

export function genHalf(rng: Rng, set: readonly string[], o: PickOpts = {}): Layout {
  const baseId = pickBase(rng, set);
  const slots: Slot[] = [
    [110, 290, 300, 200, 0.8], [190, 330, 300, 100, 0.8], [200, 420, 290, 190], [480, 410, 230, 200, 0.85],
    [410, 560, 200, 200, 0.85], [150, 600, 260, 200], [330, 760, 340, 130], [330, 890, 300, 170, 0.85],
    [150, 1000, 520, 250, 0.7], [90, 480, 130, 270, 0.6], [560, 620, 200, 180, 0.6],
  ];
  const frags = fill(rng, slots, set, { ...o, cu: true, polyP: 0.15 });
  frags.push(...decor(rng, 2, [60, 900, 700, 330]));
  return { base: { id: baseId, t: baseTreat(baseId), b: 1, c: 1.05 }, frags };
}

// ---------------- glitch / morph ----------------
export type MutOpts = PickOpts & { blankP?: number; baseP?: number; cu?: boolean };
export function mutate(rng: Rng, L: Layout, set: readonly string[], n: number, o: MutOpts = {}): Layout {
  const frags = L.frags.map((f) => ({ ...f }));
  const faceIdx = frags.map((f, i) => (f.src.k === "face" ? i : -1)).filter((i) => i >= 0);
  const idx = rng.shuffle(faceIdx).slice(0, n);
  for (const i of idx) {
    const f = frags[i];
    if (rng.chance(o.blankP ?? 0)) {
      frags[i] = { ...f, src: rng.chance(0.7) ? { k: "blank" } : { k: "solid", color: "#101616" }, b: 1, c: 1 };
      continue;
    }
    const src = pickFace(rng, set, [f.x, f.y, f.w, f.h], o);
    frags[i] = { ...f, src, dx: rng.f(-7, 7), dy: rng.f(-6, 6), s: rng.f(0.975, 1.045), ...tone(rng, src.k === "face" && (src.t === "ph" || src.t === "col")) };
  }
  let base = L.base;
  if (base && rng.chance(o.baseP ?? 0)) {
    const id = pickBase(rng, set);
    base = { ...base, id, t: baseTreat(id) };
  }
  // blanks from an earlier glitch revert after one state
  for (let i = 0; i < frags.length; i++) {
    if (!idx.includes(i) && (frags[i].src.k === "blank" || (frags[i].src.k === "solid" && (frags[i].src as { color: string }).color === "#101616")) && rng.chance(0.8)) {
      frags[i] = { ...frags[i], src: pickFace(rng, set, [frags[i].x, frags[i].y, frags[i].w, frags[i].h], o) };
    }
  }
  return { base, frags };
}

// mix of two sets for morphs: probability p of drawing from B
export function mixSet(rng: Rng, a: readonly string[], b: readonly string[], p: number): string[] {
  const out: string[] = [];
  for (let i = 0; i < 8; i++) out.push(rng.chance(p) ? rng.pick(b) : rng.pick(a));
  return out;
}

// ---------------- easing ----------------
export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeInOutCubic = (t: number) => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const easeOutCubic = (t: number) => 1 - Math.pow(1 - t, 3);
export const easeInCubic = (t: number) => t * t * t;
export const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};
