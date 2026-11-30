// 3D camera + per-layer homography for the "insider trading" polaroid scene.
// Same math as the HyperFrames build (ashton-dots/compositions/insider.html): a pinhole camera
// (F = 2626.88 px, principal point 540,960) flies through flat layers; every layer gets a matrix3d.
import data from "./sceneData.json";

export type Mat3 = number[]; // row-major 3x3
export type Vec3 = number[];
export interface GroupData { P: Vec3; Q: Mat3; rect: number[] }
export interface Word { text: string; start: number; end: number }
export interface LayerData {
  id: string; kind: string; g: string; sub: number; x: number; y: number;
  w?: number; h?: number; src?: string; radius?: number;
  size?: number; track?: number; color?: string; caption?: boolean; words?: Word[];
}
export interface GroupState { a: Vec3; b: Vec3; o: Vec3; ok: boolean; depth: number }

export const D = data.D;
export const GROUPS = data.groups as Record<string, GroupData>;
export const LAYERS = data.layers as LayerData[];

const I3: Mat3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];
export const clamp01 = (x: number) => (x < 0 ? 0 : x > 1 ? 1 : x);
const sineIO = (t: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp01(t));

// cubic-bezier(x1, y1, x2, y2) evaluated at t (Newton solve on x)
export function bez(tIn: number, c: number[]): number {
  const [x1, y1, x2, y2] = c;
  const t = clamp01(tIn);
  let s = t;
  for (let i = 0; i < 40; i++) {
    const x = 3 * (1 - s) * (1 - s) * s * x1 + 3 * (1 - s) * s * s * x2 + s * s * s;
    const dx = 3 * (1 - s) * (1 - s) * x1 + 6 * (1 - s) * s * (x2 - x1) + 3 * s * s * (1 - x2);
    s = clamp01(s - (x - t) / (Math.abs(dx) > 1e-9 ? dx : 1e-9));
  }
  return 3 * (1 - s) * (1 - s) * s * y1 + 3 * (1 - s) * s * s * y2 + s * s * s;
}

const mm = (A: Mat3, B: Mat3): Mat3 => {
  const o = new Array<number>(9);
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) o[r * 3 + c] = A[r * 3] * B[c] + A[r * 3 + 1] * B[3 + c] + A[r * 3 + 2] * B[6 + c];
  return o;
};
const tr = (A: Mat3): Mat3 => [A[0], A[3], A[6], A[1], A[4], A[7], A[2], A[5], A[8]];
function logR(R: Mat3): Vec3 {
  const a = Math.acos(Math.min(1, Math.max(-1, (R[0] + R[4] + R[8] - 1) / 2)));
  if (a < 1e-9) return [0, 0, 0];
  const k = a / (2 * Math.sin(a));
  return [(R[7] - R[5]) * k, (R[2] - R[6]) * k, (R[3] - R[1]) * k];
}
function expR(v: Vec3): Mat3 {
  const a = Math.hypot(v[0], v[1], v[2]);
  if (a < 1e-12) return I3.slice();
  const x = v[0] / a, y = v[1] / a, z = v[2] / a, c = Math.cos(a), s = Math.sin(a), C1 = 1 - c;
  return [c + x * x * C1, x * y * C1 - z * s, x * z * C1 + y * s, y * x * C1 + z * s, c + y * y * C1, y * z * C1 - x * s, z * x * C1 - y * s, z * y * C1 + x * s, c + z * z * C1];
}
const rinterp = (Ra: Mat3, Rb: Mat3, u: number): Mat3 => {
  const v = logR(mm(tr(Ra), Rb));
  return mm(Ra, expR([v[0] * u, v[1] * u, v[2] * u]));
};

export interface Camera { C: Vec3; R: Mat3 }
// Camera at frame f (fractional): card push-in -> whip (orbit dolly-out) -> collage push -> four chained swoops -> end push.
export function camAt(f: number): Camera {
  if (f <= D.D0) {
    const d = D.F / (1 + D.PUSH0 * sineIO(f / D.D0));
    return { C: [0, 0, -d], R: I3 };
  }
  const u = bez((f - D.D0) / (D.D1 - D.D0), D.DB);
  const R = rinterp(I3, D.R34, u);
  let d = Math.exp((1 - u) * Math.log(D.d0) + u * Math.log(D.d34));
  d *= 1 - D.HOLD_PUSH * sineIO((f - D.D1) / (D.PAN_STARTS[0] - D.D1));
  const CA: Vec3 = [D.T34[0] * u - d * R[2], D.T34[1] * u - d * R[5], D.T34[2] * u - d * R[8]];
  const seq: [Vec3, Mat3][] = [[CA, R]];
  for (const p of D.POSES) seq.push([p[0].slice(), p[1]]);
  const e = D.END_PUSH * D.LAND_DIST * sineIO((f - (D.PAN_STARTS[3] + 16)) / (D.NF - (D.PAN_STARTS[3] + 16)));
  const last = seq[4];
  last[0] = [last[0][0] + last[1][2] * e, last[0][1] + last[1][5] * e, last[0][2] + last[1][8] * e];
  let s = 0;
  for (let k = 0; k < 4; k++) s += bez((f - D.PAN_STARTS[k]) / D.REF_PAN[k], D.PB);
  const j = Math.min(Math.floor(s), 3), w = s - j;
  const [Ca, Ra] = seq[j];
  const [Cb, Rb] = seq[j + 1];
  return { C: [Ca[0] + (Cb[0] - Ca[0]) * w, Ca[1] + (Cb[1] - Ca[1]) * w, Ca[2] + (Cb[2] - Ca[2]) * w], R: rinterp(Ra, Rb, w) };
}

// camera-space vector: R^T v
const rt = (R: Mat3, v: Vec3): Vec3 => [R[0] * v[0] + R[3] * v[1] + R[6] * v[2], R[1] * v[0] + R[4] * v[1] + R[7] * v[2], R[2] * v[0] + R[5] * v[1] + R[8] * v[2]];

export function groupStates(cam: Camera): Record<string, GroupState> {
  const out: Record<string, GroupState> = {};
  for (const id in GROUPS) {
    const g = GROUPS[id], Q = g.Q;
    const a = rt(cam.R, [Q[0], Q[3], Q[6]]), b = rt(cam.R, [Q[1], Q[4], Q[7]]);
    const o = rt(cam.R, [g.P[0] - cam.C[0], g.P[1] - cam.C[1], g.P[2] - cam.C[2]]);
    const [rx, ry, rw, rh] = g.rect;
    let zmin = Infinity;
    for (const [u, v] of [[rx, ry], [rx + rw, ry], [rx + rw, ry + rh], [rx, ry + rh]]) zmin = Math.min(zmin, o[2] + a[2] * u + b[2] * v);
    out[id] = { a, b, o, ok: zmin > 50, depth: o[2] };
  }
  return out;
}

// matrix3d mapping the layer's CSS box (RES px per local unit) onto the screen
export function layerMatrix(L: LayerData, g: GroupState): string {
  const { a, b } = g, F = D.F, CX = D.CX, CY = D.CY, s = 1 / D.RES;
  const c = [g.o[0] + a[0] * L.x + b[0] * L.y, g.o[1] + a[1] * L.x + b[1] * L.y, g.o[2] + a[2] * L.x + b[2] * L.y];
  const n = 1 / c[2];
  const m = [
    (F * a[0] + CX * a[2]) * s * n, (F * a[1] + CY * a[2]) * s * n, 0, a[2] * s * n,
    (F * b[0] + CX * b[2]) * s * n, (F * b[1] + CY * b[2]) * s * n, 0, b[2] * s * n,
    0, 0, 1, 0,
    (F * c[0] + CX * c[2]) * n, (F * c[1] + CY * c[2]) * n, 0, 1,
  ];
  return `matrix3d(${m.join(",")})`;
}

export const zIndexOf = (g: GroupState, sub: number) => Math.round(2e6 - g.depth * 20) * 10 + sub;
