import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame } from "remotion";
import { FACE_H, FACE_W, Frag, Layout, Rng, Src, baseTreat, clamp, genFull, hash, lerp, mixSet, mutate, setColorIds } from "./engine";
import { MosaicView } from "./Mosaic";
import { PAL_LATE, PAL_MODERN, PAL_YOUNG, TONY } from "./copy";

// Iron Man without the theatrical poster crops (h19 carries the poster credit and title under the chin)
const IRON = ["h16", "h16f", "r09"];

// 5.5 s single-shot version: one full-screen face, one smooth zoom-out, pieces glitching in three short bursts.
// "stark": Palmer (teal) -> Tony Stark -> Iron Man (original colour), ending half Palmer / half Iron Man.
// "palmer": the same move and pacing with Palmer's own photos only.
export const SHORT_FRAMES = 165;
export type ShortVersion = "palmer" | "stark";

// CSS-style cubic-bezier easing
const bezier = (x1: number, y1: number, x2: number, y2: number) => {
  const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx;
  const cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
  const sx = (t: number) => ((ax * t + bx) * t + cx) * t;
  const sy = (t: number) => ((ay * t + by) * t + cy) * t;
  return (u: number) => {
    if (u <= 0) return 0;
    if (u >= 1) return 1;
    let lo = 0, hi = 1, t = u;
    for (let i = 0; i < 40; i++) {
      if (sx(t) < u) lo = t;
      else hi = t;
      t = (lo + hi) / 2;
    }
    return sy(t);
  };
};

// The one camera move: from the eyes out to the whole face. Zoom runs in log space so its speed reads evenly;
// the speed ramps up over the first ~1 s, peaks at ~1.3 s and then settles slowly (a speed ramp, not one constant rate).
export const ZOOM_EASE = bezier(0.33, 0, 0.1, 1); // easy ease: 33% in, 90% out
const CAM0 = { cx: 500, cy: 588, z: 2.4 };
const CAM1 = { cx: 500, cy: 642, z: 0.96 };
export const MOVE_END = 150;
export const camShort = (t: number) => {
  const e = ZOOM_EASE(clamp(t / MOVE_END));
  return { cx: lerp(CAM0.cx, CAM1.cx, e), cy: lerp(CAM0.cy, CAM1.cy, e), z: Math.exp(lerp(Math.log(CAM0.z), Math.log(CAM1.z), e)) };
};
// the pieces start slightly spread apart and settle into place with the camera, which gives the zoom some depth
const SPREAD_EASE = bezier(0.3, 0, 0.15, 1);
const spreadAt = (t: number) => 0.075 * (1 - SPREAD_EASE(clamp(t / 105)));

type St = { f: number; L: Layout };
const PB = { ph: 0.8, sk: 0.06, ink: 0.04, ht: 0.1 };

const withBase = (L: Layout, id: string): Layout => ({ ...L, base: { ...(L.base ?? { b: 1, c: 1.05 }), id, t: baseTreat(id) } });

// a big window over one half of the face, under the smaller pieces
const half = (side: "l" | "r", src: Src): Frag => ({ x: side === "l" ? -60 : 500, y: -40, w: 560, h: 1330, src, dx: 0, dy: 0, s: 1, b: 1, c: 1.05, op: 1 });

// final face: left half one source, right half another, a few pieces from a third along the seam
// (returns the pieces only, one per piece of L in the same order; the two half windows are added on the last state)
function finalFace(rng: Rng, L: Layout, left: Src, right: Src, seam: readonly Src[], leftAlt: readonly Src[], rightAlt: readonly Src[]): Frag[] {
  const frags: Frag[] = [];
  for (const f of L.frags) {
    const glitch = f.src.k === "blank" || (f.src.k === "solid" && f.src.color === "#101616");
    if (f.src.k !== "face" && !glitch) {
      frags.push(f);
      continue;
    }
    const mx = f.x + f.w / 2;
    let src: Src;
    if (mx > 470 && mx < 530 && seam.length) src = rng.pick(seam);
    else if (mx <= 500) src = rng.chance(0.75) ? left : rng.pick(leftAlt);
    else src = rng.chance(0.75) ? right : rng.pick(rightAlt);
    frags.push({ ...f, src, dx: rng.f(-6, 6), dy: rng.f(-5, 5), s: rng.f(0.98, 1.04) });
  }
  return frags;
}

// the last burst: each piece switches to its final source at its own moment (once switched it stays),
// then the two half windows and the final base land together
function resolve(rng: Rng, L: Layout, target: Frag[], halves: Frag[], baseId: string, steps: [number, number][]): St[] {
  const thr = L.frags.map(() => rng.f(0.02, 0.98));
  const out: St[] = steps.map(([f, share]) => ({ f, L: { base: L.base, frags: L.frags.map((p, i) => (thr[i] < share ? target[i] : p)) } }));
  out.push({ f: steps[steps.length - 1][0] + 3, L: { base: withBase(L, baseId).base, frags: [...halves, ...target] } });
  return out;
}

function buildStark(): St[] {
  setColorIds([...TONY, ...IRON]);
  const rng = new Rng(3101);
  const P = PAL_MODERN;
  const st: St[] = [];
  let L = genFull(rng, P, { keepBase: true, bias: PB });
  L = withBase(L, "q03");
  st.push({ f: 0, L });
  const g = (f: number, set: readonly string[], n: number, o: { blankP?: number } = {}) => {
    L = mutate(rng, L, set, n, { bias: PB, ...o });
    st.push({ f, L });
  };
  // a flicker inside Palmer's own photos
  g(19, P, 2, { blankP: 0.5 });
  g(21, P, 2);
  // burst 1: Tony Stark breaks in
  g(31, mixSet(rng, P, TONY, 0.55), 3, { blankP: 0.3 });
  g(33, mixSet(rng, P, TONY, 0.6), 3, { blankP: 0.2 });
  g(35, mixSet(rng, P, TONY, 0.65), 4);
  g(38, mixSet(rng, P, TONY, 0.7), 3, { blankP: 0.15 });
  g(41, mixSet(rng, P, TONY, 0.7), 3);
  L = withBase(L, "r03");
  st.push({ f: 43, L });
  // burst 2: Iron Man
  g(66, mixSet(rng, [...P, ...TONY], IRON, 0.55), 3, { blankP: 0.3 });
  g(68, mixSet(rng, [...P, ...TONY], IRON, 0.6), 3);
  g(70, mixSet(rng, TONY, IRON, 0.65), 4, { blankP: 0.15 });
  g(73, mixSet(rng, [...P, ...TONY], IRON, 0.7), 3);
  g(76, mixSet(rng, TONY, IRON, 0.7), 3);
  L = withBase(L, "h16");
  st.push({ f: 78, L });
  // burst 3: resolve into half Palmer, half Iron Man, with Tony Stark along the seam
  const pal: Src = { k: "face", id: "q03", t: "ph" };
  const iron: Src = { k: "face", id: "h16", t: "col" };
  const tony: Src[] = [{ k: "face", id: "r03", t: "col" }, { k: "face", id: "r01", t: "col" }];
  const target = finalFace(rng, L, pal, iron, tony, [{ k: "face", id: "q01", t: "ph" }, { k: "face", id: "p09", t: "ph" }], [{ k: "face", id: "h16f", t: "col" }, { k: "face", id: "r09", t: "col" }]);
  st.push(...resolve(rng, L, target, [half("l", pal), half("r", iron)], "q03", [[98, 0.3], [100, 0.5], [102, 0.65], [105, 0.85]]));
  return st;
}

function buildPalmer(): St[] {
  setColorIds([]);
  const rng = new Rng(2207);
  const P = PAL_MODERN;
  const st: St[] = [];
  let L = genFull(rng, P, { keepBase: true, bias: PB });
  L = withBase(L, "q03");
  st.push({ f: 0, L });
  const g = (f: number, set: readonly string[], n: number, o: { blankP?: number } = {}) => {
    L = mutate(rng, L, set, n, { bias: PB, ...o });
    st.push({ f, L });
  };
  g(19, P, 2, { blankP: 0.5 });
  g(21, P, 2);
  // burst 1: the young Palmer (Oculus years)
  g(31, mixSet(rng, P, PAL_YOUNG, 0.55), 3, { blankP: 0.3 });
  g(33, mixSet(rng, P, PAL_YOUNG, 0.6), 3, { blankP: 0.2 });
  g(35, mixSet(rng, P, PAL_YOUNG, 0.65), 4);
  g(38, mixSet(rng, P, PAL_YOUNG, 0.7), 3, { blankP: 0.15 });
  g(41, mixSet(rng, P, PAL_YOUNG, 0.7), 3);
  L = withBase(L, "q02");
  st.push({ f: 43, L });
  // burst 2: Palmer today
  g(66, mixSet(rng, PAL_YOUNG, PAL_LATE, 0.55), 3, { blankP: 0.3 });
  g(68, mixSet(rng, PAL_YOUNG, PAL_LATE, 0.6), 3);
  g(70, mixSet(rng, P, PAL_LATE, 0.65), 4, { blankP: 0.15 });
  g(73, mixSet(rng, P, PAL_LATE, 0.7), 3);
  g(76, mixSet(rng, P, PAL_LATE, 0.7), 3);
  L = withBase(L, "q08");
  st.push({ f: 78, L });
  // burst 3: resolve into young Palmer (Oculus years, left) and Palmer now (right), other photos along the seam
  const left: Src = { k: "face", id: "q02", t: "ph" };
  const right: Src = { k: "face", id: "q03", t: "ph" };
  const seam: Src[] = [{ k: "face", id: "q08", t: "ph" }, { k: "face", id: "q05", t: "ph" }];
  const target = finalFace(rng, L, left, right, seam, [{ k: "face", id: "q05", t: "ph" }, { k: "face", id: "q02", t: "sk" }], [{ k: "face", id: "q01", t: "ph" }, { k: "face", id: "q10", t: "ph" }]);
  st.push(...resolve(rng, L, target, [half("l", left), half("r", right)], "q03", [[98, 0.3], [100, 0.5], [102, 0.65], [105, 0.85]]));
  return st;
}

const cache: Partial<Record<ShortVersion, St[]>> = {};
export const getShortStates = (v: ShortVersion) => (cache[v] ??= v === "stark" ? buildStark() : buildPalmer());

const spreadLayout = (L: Layout, k: number): Layout =>
  k <= 0
    ? L
    : {
        base: L.base,
        frags: L.frags.map((f, i) => {
          const m = k * (0.55 + 0.9 * hash(i * 3.7 + 1.3));
          const ox = (f.x + f.w / 2 - 500) * m, oy = (f.y + f.h / 2 - 640) * m;
          return { ...f, x: f.x + ox, y: f.y + oy, dx: f.dx + ox, dy: f.dy + oy };
        }),
      };

const VIGNETTE = "radial-gradient(ellipse 66% 72% at 50% 47%, rgba(0,0,0,0) 22%, rgba(0,0,0,0.2) 44%, rgba(0,0,0,0.56) 70%, rgba(0,0,0,0.9) 100%)";

const ShortFrame: React.FC<{ v: ShortVersion; t: number }> = ({ v, t }) => {
  const st = getShortStates(v);
  let L = st[0].L;
  for (const s of st) {
    if (s.f - 0.5 <= t) L = s.L;
    else break;
  }
  const cam = camShort(t);
  const fi = Math.floor(t + 0.5);
  const px = -((cam.cx - 500) * 0.06 * cam.z) % 300, py = -((cam.cy - 625) * 0.06 * cam.z) % 200;
  return (
    <AbsoluteFill style={{ backgroundColor: "#a9abab", overflow: "hidden" }}>
      <Img src={staticFile("palmer/tex/paper.jpg")} style={{ position: "absolute", left: -340 + px, top: -210 + py, width: 2600, height: 1500, maxWidth: "none" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: FACE_W, height: FACE_H, transformOrigin: "0 0", transform: `translate(960px, 540px) scale(${cam.z.toFixed(5)}) translate(${(-cam.cx).toFixed(3)}px, ${(-cam.cy).toFixed(3)}px)` }}>
        <MosaicView L={spreadLayout(L, spreadAt(t))} />
      </div>
      <AbsoluteFill style={{ background: VIGNETTE }} />
      <AbsoluteFill style={{ opacity: 0.4, transform: `translate(${(hash(Math.floor(fi / 2)) * 300 - 150).toFixed(1)}px, ${(hash(Math.floor(fi / 2) + 9) * 200 - 100).toFixed(1)}px)` }}>
        <Img src={staticFile(`palmer/tex/scratch${Math.floor(fi / 2) % 3}.png`)} style={{ position: "absolute", left: -340, top: -210, width: 2600, height: 1500, maxWidth: "none" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundImage: `url(${staticFile(`palmer/tex/grain${fi % 4}.png`)})`, backgroundSize: "960px 540px", backgroundPosition: `${Math.round(hash(fi) * 960)}px ${Math.round(hash(fi + 0.5) * 540)}px`, mixBlendMode: "overlay", opacity: 0.22 }} />
    </AbsoluteFill>
  );
};

export const PalmerShort: React.FC<{ version?: ShortVersion; subOffset?: number }> = ({ version = "stark", subOffset }) => {
  const frame = useCurrentFrame();
  return <ShortFrame v={version} t={frame + (subOffset ?? 0)} />;
};
