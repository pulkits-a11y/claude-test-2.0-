// The shot list, frame by frame, measured from the reference (23.976 fps) and placed at 30 fps.
// Camera lives in face space (units of the 1000x1250 canonical face): screen = (p - c) * z + (960, 540).
import { COPY, Version } from "./copy";
import { FACES, Layout, Rng, Src, Frag, setColorIds, baseTreat, genEyes, genFull, genHalf, genMouth, mixSet, mutate, easeInOutCubic, easeOutCubic, clamp, lerp } from "./engine";

export const DURATION = 1025; // 34.16 s at 30 fps
export type Cam = { cx: number; cy: number; z: number; r: number };
export type CamKey = { f: number; cx: number; cy: number; z: number; r?: number; ease?: "lin" | "whip" | "out" | "in"; kick?: number };
export type Card = { f0: number; f1: number; fa: number; sx: number; sy: number; align: "left" | "right"; lines: { text: string; style: "big" | "small" | "tiny" }[] };
export type Hand = { f0: number; f1: number; fa: number; sx: number; sy: number; size: number; rot: number; words: string[]; per: number; op: number };
export type Sketch = { f0: number; f1: number; fa: number; sx: number; sy: number; w: number; id: string; op: number; rot: number };
export type TL = {
  cams: CamKey[];
  states: { f: number; L: Layout }[];
  cards: Card[];
  hands: Hand[];
  sketches: Sketch[];
  hot: [number, number][]; // frame ranges with the white-hot vignette
  header: { f0: number; f1: number; fa: number; lines: string[] }[];
  collapse: number; // frame the transformation collapses to a square
  titleF: number;
  title: { big: string; small: string };
};

export function camAt(tl: TL, t: number): Cam {
  const k = tl.cams;
  if (t <= k[0].f) return { cx: k[0].cx, cy: k[0].cy, z: k[0].z, r: k[0].r ?? 0 };
  for (let i = 0; i < k.length - 1; i++) {
    const a = k[i], b = k[i + 1];
    if (t < b.f) {
      const u = (t - a.f) / (b.f - a.f);
      const e = b.ease === "whip" ? easeInOutCubic(u) : b.ease === "out" ? easeOutCubic(u) : b.ease === "in" ? u * u * u : u;
      // whips overshoot in zoom (the reference smears hard in the middle of each move)
      const kick = b.ease === "whip" ? 1 + (b.kick ?? 0.28) * Math.sin(Math.PI * u) : 1;
      const z = Math.exp(lerp(Math.log(a.z), Math.log(b.z), e)) * kick;
      return { cx: lerp(a.cx, b.cx, e), cy: lerp(a.cy, b.cy, e), z, r: lerp(a.r ?? 0, b.r ?? 0, e) };
    }
  }
  const l = k[k.length - 1];
  return { cx: l.cx, cy: l.cy, z: l.z, r: l.r ?? 0 };
}

export function layoutAt(tl: TL, t: number): Layout {
  // events land on frame boundaries: a state that starts at frame f is fully on from f - 0.5
  let L = tl.states[0].L;
  for (const s of tl.states) {
    if (s.f - 0.5 <= t) L = s.L;
    else break;
  }
  return L;
}

const cache: Partial<Record<Version, TL>> = {};
export function getTimeline(v: Version): TL {
  if (!cache[v]) cache[v] = build(v);
  return cache[v]!;
}

function build(v: Version): TL {
  const C = COPY[v];
  const S = C.sets;
  const rng = new Rng(v === "palmer" ? 1992 : 2008);
  setColorIds(C.color);
  const states: { f: number; L: Layout }[] = [];
  const push = (f: number, L: Layout) => states.push({ f, L });
  const hasCU = (ids: string[], reg: "eyes" | "mouth") => ids.filter((id) => FACES[id]?.[reg]?.length);
  // glitch run: n swaps at the given frames
  const glitch = (L: Layout, frames: number[], set: readonly string[], n: [number, number], o: { cu?: boolean; blankP?: number; baseP?: number } = {}) => {
    let cur = L;
    for (const f of frames) {
      cur = mutate(rng, cur, set, rng.i(n[0], n[1]), o);
      push(f, cur);
    }
    return cur;
  };
  // morph: progressively draw from B
  const morph = (L: Layout, frames: number[], A: readonly string[], B: readonly string[], n: [number, number], o: { cu?: boolean; blankP?: number } = {}) => {
    let cur = L;
    frames.forEach((f, i) => {
      const p = 0.25 + 0.75 * (i / Math.max(1, frames.length - 1));
      cur = mutate(rng, cur, mixSet(rng, A, B, p), rng.i(n[0], n[1]), { ...o, baseP: p > 0.6 ? 0.35 : 0.05 });
      push(f, cur);
    });
    return cur;
  };
  const range = (a: number, b: number, step: number[]) => {
    const out: number[] = [];
    let f = a, i = 0;
    while (f < b) {
      out.push(f);
      f += step[i % step.length];
      i++;
    }
    return out;
  };

  // ---------------- S0: white-hot open, the face assembles strip by strip ----------------
  const P1 = S.P1;
  const P1eyes = hasCU(P1, "eyes"), P1mouth = hasCU(P1, "mouth");
  const full1 = genFull(rng, P1);
  const openBaseId = full1.base!.id;
  const fr = (x: number, y: number, w: number, h: number, src: Src, ex: Partial<Frag> = {}): Frag => ({ x, y, w, h, src, dx: rng.f(-5, 5), dy: rng.f(-4, 4), s: rng.f(0.98, 1.03), b: rng.f(0.9, 1.15), c: rng.f(1.0, 1.2), op: 1, ...ex });
  const face = (id: string, t: "ph" | "sk" | "ink" | "ht" = "ph"): Src => ({ k: "face", id, t });
  const pk = (set: string[]) => rng.pick(set);
  const eyeStrip = fr(250, 445, 290, 130, face(pk(P1)), { poly: "polygon(12% 0, 100% 0, 100% 100%, 0 100%)" });
  const lips = fr(395, 772, 250, 98, face(pk(P1)));
  const tri = fr(352, 772, 46, 98, { k: "solid", color: "#0c1111" }, { poly: "polygon(100% 0, 100% 100%, 0 100%)", b: 1, c: 1 });
  push(0, { frags: [] });
  push(6, { frags: [eyeStrip] });
  push(10, { frags: [eyeStrip, lips, tri] });
  const eyesWide = fr(215, 415, 590, 180, face(pk(P1)), { poly: "polygon(5% 0, 100% 0, 97% 100%, 0 100%)" });
  const neck = fr(300, 905, 430, 345, face(pk(P1)));
  push(20, { frags: [eyesWide, lips, tri, neck] });
  const noseL = fr(330, 595, 225, 175, face(pk(P1)));
  const noseR = fr(555, 590, 210, 180, face(pk(P1)));
  const darkR = fr(700, 600, 70, 150, { k: "solid", color: "#121a1a" }, { b: 1, c: 1 });
  push(28, { frags: [eyesWide, noseL, noseR, darkR, lips, tri, neck] });
  const hairTop = fr(470, 70, 320, 290, face(pk(P1)), { poly: "polygon(30% 0, 100% 0, 100% 100%, 0 100%)" });
  const sideL = fr(210, 300, 130, 330, face(pk(P1)));
  push(36, { frags: [hairTop, sideL, eyesWide, noseL, noseR, darkR, lips, tri, neck] });
  push(41, { frags: [hairTop, sideL, eyesWide, { ...noseL, src: face(pk(P1)) }, noseR, darkR, lips, tri, neck] });
  push(44, { frags: [hairTop, sideL, { ...eyesWide, src: face(pk(P1)) }, { ...noseL, src: face(pk(P1)) }, noseR, darkR, { ...lips, src: face(pk(P1)) }, tri, neck] });

  // ---------------- S1 eyes CU, S2 mouth CU, S3 name 1 ----------------
  const eyes1 = genEyes(rng, P1eyes.length ? [...P1eyes, ...P1eyes, ...P1.slice(0, 4)] : P1);
  push(49, eyes1);
  glitch(eyes1, [62, 69, 74], P1eyes.length ? P1eyes : P1, [1, 2], { cu: true });
  const mouth1 = genMouth(rng, P1mouth.length ? [...P1mouth, ...P1mouth, ...P1.slice(0, 3)] : P1);
  push(81, mouth1);
  glitch(mouth1, [93, 100, 108, 114], P1mouth.length ? P1mouth : P1, [1, 2], { cu: true });
  const name1 = { ...full1, base: { ...full1.base!, id: openBaseId } };
  push(122, name1);
  glitch(name1, [135, 152, 168, 178], P1, [1, 2]);

  // ---------------- S4 half CU: P1 -> P2 with handwriting, glitching harder and harder ----------------
  const P2 = S.P2;
  const half = genHalf(rng, mixSet(rng, P1, P2, 0.55));
  push(190, half);
  let cur = glitch(half, [205, 212, 222, 228], mixSet(rng, P1, P2, 0.75), [1, 2], { cu: true });
  cur = morph(cur, range(234, 258, [3, 2, 3, 2, 2]), P1, P2, [1, 3], { cu: true, blankP: 0.08 });

  // ---------------- S5 name 2 ----------------
  const name2 = genFull(rng, P2);
  push(263, name2);
  glitch(name2, [298, 309], P2, [1, 2]);

  // ---------------- S6 CU morph P2 -> P3, S7 eyes CU sketch, S8 name 3 ----------------
  const P3 = S.P3;
  const cu6 = genHalf(rng, P2);
  push(325, cu6);
  cur = glitch(cu6, [333], P2, [1, 2], { cu: true });
  morph(cur, range(337, 358, [2, 2, 3, 2]), P2, P3, [1, 3], { cu: true, blankP: 0.1 });
  const P3eyes = hasCU(P3, "eyes");
  const eyes7 = genEyes(rng, P3eyes.length ? [...P3eyes, ...P3] : P3, { bias: { sk: 0.5, ink: 0.2, ph: 0.3 } });
  push(362, eyes7);
  glitch(eyes7, [374], P3, [1, 2], { cu: true });
  const name3 = genFull(rng, P3);
  push(385, name3);
  glitch(name3, [405, 420, 432], P3, [1, 2]);

  // ---------------- S9 CU morph P3 -> P4 (accelerating), S10 name 4 ----------------
  const P4 = S.P4;
  const cu9 = genHalf(rng, P3);
  push(446, cu9);
  cur = glitch(cu9, [460, 468], P3, [1, 2], { cu: true });
  morph(cur, range(474, 505, [3, 2, 2, 1, 2, 1, 1, 2, 1]), P3, P4, [1, 3], { cu: true, blankP: 0.12 });
  const name4 = genFull(rng, P4);
  push(508, name4);
  glitch(name4, [525, 536], P4, [1, 2]);

  // ---------------- S11 closer, S12 sketch CU, S13 morph P4 -> P5, S14 CU, S15 name 5 ----------------
  const P5 = S.P5;
  const cu11 = genFull(rng, P4);
  push(544, cu11);
  glitch(cu11, [553], P4, [1, 2]);
  const sk12 = genHalf(rng, P4, { bias: { sk: 0.45, ink: 0.25, ph: 0.3 } });
  push(566, sk12);
  cur = glitch(sk12, [580, 588], P4, [1, 2], { cu: true });
  morph(cur, range(593, 607, [2, 2, 1, 2, 2, 1]), P4, P5, [1, 3], { cu: true, blankP: 0.1 });
  const cu14 = genHalf(rng, P5);
  push(608, cu14);
  glitch(cu14, [620], P5, [1, 2], { cu: true });
  const name5 = genFull(rng, P5);
  push(630, name5);
  glitch(name5, [648, 660], P5, [1, 2]);

  // ---------------- S16 CU then the montage: a new face every 2 frames ----------------
  const cu16 = genFull(rng, P5);
  push(672, cu16);
  glitch(cu16, [680, 688], P5, [1, 2]);
  const mont = rng.shuffle(S.MONT.filter((id) => FACES[id]));
  let mi = 0;
  for (let f = 694; f <= 741; f += 2) {
    const id = mont[mi++ % mont.length];
    const same = [id, id, id, mont[(mi + 3) % mont.length]];
    const L = genFull(rng, same, { keepBase: true });
    L.base = { id, t: baseTreat(id), b: rng.f(0.92, 1.08), c: rng.f(1, 1.15) };
    push(f, L);
    // one frame of mixing: the previous face's pieces linger for a frame
    if (rng.chance(0.5) && f + 1 <= 741) push(f + 1, mutate(rng, L, same, 2, {}));
  }
  push(744, genFull(rng, S.CRED1));

  // ---------------- S17 / S18 credits ----------------
  const cred1 = genFull(rng, S.CRED1);
  push(750, cred1);
  glitch(cred1, [770, 790, 800], S.CRED1, [1, 2]);
  const cred2 = genFull(rng, S.CRED2);
  push(809, cred2);
  glitch(cred2, [835, 855, 866], S.CRED2, [1, 2]);

  // ---------------- S19 transformation: the face warps, then breaks into one big image (Fury jet / Iron Man suit) ----------------
  const HERO = C.hero;
  const heroSrc = (t: "ph" | "ink" | "sk" | "col"): Src => ({ k: "hero", id: HERO.id, t, x: HERO.x, y: HERO.y, w: HERO.w, h: HERO.h });
  const last = genFull(rng, S.LAST);
  push(872, last);
  // windows over the hero image, biased to its main shapes, ordered from the face centre outwards
  const wins: [number, number, number, number][] = [];
  const zsum = HERO.zones.reduce((acc, z) => acc + z[4], 0);
  while (wins.length < 46) {
    let r = rng.f(0, zsum), zi = 0;
    while (zi < HERO.zones.length - 1 && (r -= HERO.zones[zi][4]) > 0) zi++;
    const [zx, zy, rx, ry] = HERO.zones[zi];
    const w = rng.f(220, 620), h = rng.f(150, 420);
    const x = clamp(zx + rng.f(-rx, rx) - w / 2, HERO.x, HERO.x + HERO.w - w), y = clamp(zy + rng.f(-ry, ry) - h / 2, HERO.y, HERO.y + HERO.h - h);
    wins.push([x, y, w, h]);
  }
  wins.sort((p1, p2) => Math.hypot(p1[0] + p1[2] / 2 - 500, (p1[1] + p1[3] / 2 - 650) * 1.6) - Math.hypot(p2[0] + p2[2] / 2 - 500, (p2[1] + p2[3] / 2 - 650) * 1.6));
  const heroFrag = (x: number, y: number, w: number, h: number): Frag => {
    const t = HERO.color ? (rng.chance(0.86) ? "col" : "ink") : rng.chance(0.62) ? "ph" : rng.chance(0.55) ? "ink" : "sk";
    return { x, y, w, h, src: heroSrc(t), dx: rng.f(-14, 14), dy: rng.f(-10, 10), s: rng.f(0.96, 1.05), ...(t === "ph" || t === "col" ? { b: rng.f(0.92, 1.12), c: rng.f(0.95, 1.12) } : { b: 1, c: 1 }), op: 1, poly: rng.chance(0.1) ? rng.pick(["polygon(12% 0, 100% 0, 100% 100%, 0 100%)", "polygon(0 0, 100% 0, 88% 100%, 0 100%)"]) : undefined };
  };
  const trans = C.trans;
  const side: Frag[] = [];
  {
    const zz = C.hero.z * 1.0;
    const halfW = 960 / zz, halfH = 540 / zz;
    for (let i = 0; i < 16; i++) {
      const tsrc = trans[i % trans.length];
      const w = rng.f(260, 560), h = rng.f(180, 380);
      const left = i % 2 === 0;
      const x = C.hero.cx + (left ? -1 : 1) * rng.f(halfW * 0.35, halfW * 0.95) - w / 2;
      const y = C.hero.cy + rng.f(-halfH * 0.85, halfH * 0.85) - h / 2;
      const colour = HERO.color && tsrc.id.startsWith("ar");
      side.push({ x, y, w, h, src: { k: "hw", id: tsrc.id, t: colour ? (rng.chance(0.85) ? "col" : "ink") : rng.chance(0.5) ? "ph" : rng.chance(0.5) ? "ink" : "sk", fx: tsrc.fx, fy: tsrc.fy, fw: rng.f(900, 1600) }, dx: 0, dy: 0, s: 1, b: rng.f(0.9, 1.12), c: rng.f(0.95, 1.12), op: 1 });
    }
    side.sort((p1, p2) => Math.abs(p1.x + p1.w / 2 - 500) - Math.abs(p2.x + p2.w / 2 - 500));
  }
  let faceFr = last.frags.map((x) => ({ ...x }));
  let base = last.base;
  const heroFr: Frag[] = [];
  let wi = 0;
  for (let f = 873; f <= 898; f++) {
    const k = f - 873;
    // stretch two face pieces a frame (liquify-like), then start swapping them for pieces of the hero image
    for (let j = 0; j < 2 && faceFr.length; j++) {
      const i = rng.i(0, faceFr.length - 1);
      if (faceFr[i] && faceFr[i].src.k === "face") faceFr[i] = { ...faceFr[i], warp: `scale(${rng.f(1.3, 2.3).toFixed(2)}, ${rng.f(0.6, 1.0).toFixed(2)}) skewX(${rng.f(-26, 26).toFixed(1)}deg) rotate(${rng.f(-10, 10).toFixed(1)}deg)` };
    }
    if (k >= 5) {
      for (let j = 0; j < 2 && faceFr.length; j++) {
        const i = rng.i(0, faceFr.length - 1);
        const g = faceFr[i];
        faceFr.splice(i, 1);
        if (g && g.src.k === "face" && rng.chance(0.6)) heroFr.push({ ...heroFrag(g.x, g.y, g.w, g.h), warp: g.warp && rng.chance(0.5) ? g.warp : undefined });
      }
      for (let j = 0; j < 2 && wi < wins.length; j++, wi++) heroFr.push(heroFrag(...wins[wi]));
      if (k >= 10 && k % 2 === 0 && side.length) heroFr.push(side.shift()!);
    }
    if (k === 11) base = undefined;
    push(f, { base, frags: [...faceFr, ...heroFr.map((x) => ({ ...x }))] });
  }
  while (wi < wins.length) heroFr.push(heroFrag(...wins[wi++]));
  heroFr.push(...side.splice(0));
  push(899, { frags: heroFr.map((x) => ({ ...x, warp: undefined })) });
  push(905, { frags: heroFr.map((x, i) => (i % 5 === 2 ? { ...x, src: heroSrc("ink") } : { ...x, warp: undefined })) });
  // collapse: the outer windows go, then one small square is left in the middle of the white-hot frame
  const collapse = 911;
  push(collapse, { frags: heroFr.filter((_, i) => i < 14) });
  push(collapse + 1, { frags: heroFr.filter((_, i) => i < 3) });
  push(collapse + 2, { frags: [{ x: 500 - 70, y: 650 - 54, w: 140, h: 108, src: heroSrc(HERO.color ? "col" : "ink"), dx: 0, dy: 0, s: 1, b: HERO.color ? 0.85 : 0.62, c: 1.25, op: 1 }] });
  push(collapse + 4, { frags: [] });

  // ---------------- camera ----------------
  const cams: CamKey[] = [
    { f: 0, cx: 460, cy: 611, z: 1.15 },
    { f: 46, cx: 424, cy: 612, z: 1.155 },
    { f: 52, cx: 500, cy: 535, z: 2.35, ease: "whip", kick: 0.3 },
    { f: 78, cx: 506, cy: 531, z: 2.43 },
    { f: 84, cx: 500, cy: 842, z: 2.3, ease: "whip", kick: 0.25 },
    { f: 119, cx: 514, cy: 849, z: 2.28 },
    { f: 125, cx: 340, cy: 626, z: 0.97, ease: "whip", kick: 0.2 },
    { f: 186, cx: 340, cy: 626, z: 0.91 },
    { f: 195, cx: 230, cy: 620, z: 1.9, ease: "whip", kick: 0.35 },
    { f: 259, cx: 232, cy: 561, z: 1.93 },
    { f: 268, cx: 700, cy: 631, z: 1.16, ease: "whip", kick: 0.25 },
    { f: 322, cx: 782, cy: 631, z: 1.16 },
    { f: 328, cx: 540, cy: 600, z: 1.65, ease: "whip", kick: 0.3 },
    { f: 360, cx: 540, cy: 576, z: 1.68 },
    { f: 364, cx: 500, cy: 530, z: 2.6, ease: "whip", kick: 0.25 },
    { f: 382, cx: 500, cy: 530, z: 2.65 },
    { f: 388, cx: 650, cy: 624, z: 1.19, ease: "whip", kick: 0.2 },
    { f: 444, cx: 650, cy: 624, z: 0.93 },
    { f: 448, cx: 520, cy: 590, z: 1.55, ease: "whip", kick: 0.3 },
    { f: 506, cx: 520, cy: 600, z: 1.6 },
    { f: 509, cx: 210, cy: 665, z: 1.02, ease: "whip", kick: 0.25 },
    { f: 543, cx: 183, cy: 665, z: 1.03 },
    { f: 545, cx: 300, cy: 630, z: 1.3, ease: "whip", kick: 0.2 },
    { f: 562, cx: 300, cy: 630, z: 1.33 },
    { f: 570, cx: 450, cy: 560, z: 2.0, ease: "whip", kick: 0.3 },
    { f: 607, cx: 458, cy: 566, z: 2.08 },
    { f: 610, cx: 520, cy: 580, z: 1.8, ease: "whip", kick: 0.2 },
    { f: 628, cx: 520, cy: 580, z: 1.83 },
    { f: 632, cx: 797, cy: 599, z: 1.17, ease: "whip", kick: 0.25 },
    { f: 671, cx: 797, cy: 599, z: 1.08 },
    { f: 673, cx: 500, cy: 610, z: 1.35, ease: "whip", kick: 0.15 },
    { f: 694, cx: 500, cy: 612, z: 1.33 },
    { f: 741, cx: 500, cy: 640, z: 0.9, ease: "out" },
    { f: 747, cx: 500, cy: 642, z: 0.88 },
    { f: 752, cx: -210, cy: 620, z: 1.05, ease: "whip", kick: 0.3 },
    { f: 806, cx: -210, cy: 687, z: 1.05 },
    { f: 812, cx: 1227, cy: 631, z: 1.03, ease: "whip", kick: 0.3 },
    { f: 870, cx: 1227, cy: 749, z: 1.03 },
    { f: 875, cx: 500, cy: 640, z: 1.05, ease: "whip", kick: 0.35 },
    { f: 878, cx: 500, cy: 642, z: 1.03 },
    { f: 898, cx: C.hero.cx, cy: C.hero.cy, z: C.hero.z, ease: "out" },
    { f: 911.4, cx: C.hero.cx, cy: C.hero.cy, z: C.hero.z * 0.985 },
    { f: 911.5, cx: 500, cy: 650, z: 1.0 },
    { f: DURATION, cx: 500, cy: 647, z: 1.0 },
  ];

  // ---------------- cards, handwriting, sketches ----------------
  const card = (i: number, f0: number, f1: number, fa: number, sx: number, sy: number, align: "left" | "right"): Card => ({ f0, f1, fa, sx, sy, align, lines: C.cards[i] });
  const cards: Card[] = [
    card(0, 122, 190, 128, 130, 640, "left"),
    card(1, 263, 325, 271, 1340, 642, "left"),
    card(2, 385, 446, 391, 1330, 715, "left"),
    card(3, 508, 544, 512, 610, 668, "right"),
    card(4, 630, 672, 635, 1250, 626, "left"),
    { f0: 750, f1: 809, fa: 755, sx: 640, sy: 470, align: "left", lines: C.credits[0] },
    { f0: 809, f1: 872, fa: 815, sx: 1180, sy: 470, align: "left", lines: C.credits[1] },
  ];
  const H = C.hands;
  const hands: Hand[] = [
    { f0: 132, f1: 190, fa: 128, sx: 1300, sy: 350, size: 54, rot: -9, words: H[0], per: 9, op: 0.6 },
    { f0: 204, f1: 263, fa: 199, sx: 90, sy: 640, size: 92, rot: -3, words: H[1], per: 8, op: 0.56 },
    { f0: 278, f1: 325, fa: 271, sx: 130, sy: 300, size: 58, rot: -6, words: H[2], per: 9, op: 0.56 },
    { f0: 395, f1: 446, fa: 391, sx: 70, sy: 360, size: 60, rot: -4, words: H[3], per: 9, op: 0.56 },
    { f0: 515, f1: 544, fa: 512, sx: 1430, sy: 330, size: 58, rot: 5, words: H[4], per: 8, op: 0.56 },
    { f0: 640, f1: 672, fa: 635, sx: 160, sy: 300, size: 56, rot: -7, words: H[5], per: 7, op: 0.56 },
  ];
  const hw = Object.keys({ hw00: 1, hw05: 1, hw13: 1, hw14: 1, hw17: 1, hw15: 1 });
  const sketches: Sketch[] = [
    { f0: 122, f1: 190, fa: 128, sx: 1500, sy: 540, w: 700, id: v === "stark" ? "ar16" : hw[0], op: 0.16, rot: 8 },
    { f0: 263, f1: 325, fa: 271, sx: 210, sy: 760, w: 640, id: hw[1], op: 0.14, rot: -6 },
    { f0: 385, f1: 446, fa: 391, sx: 1600, sy: 420, w: 620, id: v === "stark" ? "ar19" : hw[2], op: 0.15, rot: 4 },
    { f0: 508, f1: 544, fa: 512, sx: 330, sy: 300, w: 600, id: hw[3], op: 0.14, rot: -10 },
    { f0: 630, f1: 672, fa: 635, sx: 1550, sy: 760, w: 600, id: v === "stark" ? "ar23" : hw[4], op: 0.15, rot: 6 },
  ];
  const header = [
    { f0: 122, f1: 190, fa: 128, lines: C.header },
    { f0: 385, f1: 446, fa: 391, lines: C.header },
  ];
  states.sort((a, b) => a.f - b.f);
  return { cams, states, cards, hands, sketches, hot: [[0, 19], [collapse, DURATION]], header, collapse, titleF: collapse + 5, title: C.title };
}
