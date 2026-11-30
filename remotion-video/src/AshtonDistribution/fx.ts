// Shared timing, easing, noise and camera helpers for the "distribution" scene.
export const FPS = 30;
export const DURATION = 353; // 11.767 s = VO 41.45 -> 53.217 s
export const W = 1920;
export const H = 1080;
export const INK = "#46434a"; // reference text grey
export const RED = "#d64f53"; // reference BLINK red
export const GREEN = "#7db650"; // reference graph green
export const sec = (s: number) => s * FPS;

export const clamp = (x: number, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
export const easeOutCubic = (t: number) => 1 - Math.pow(1 - clamp(t), 3);
export const easeInCubic = (t: number) => Math.pow(clamp(t), 3);
export const easeInQuad = (t: number) => Math.pow(clamp(t), 2);
export const easeOutQuart = (t: number) => 1 - Math.pow(1 - clamp(t), 4);
export const easeInOutCubic = (t: number) => {
  const x = clamp(t);
  return x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
};
export const easeInOutSine = (t: number) => 0.5 - 0.5 * Math.cos(Math.PI * clamp(t));

// deterministic pseudo-random in [0,1)
export const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// smooth noise in [-1, 1] (sum of three incommensurate sines); t in seconds
export function noise(t: number, seed: number) {
  let v = 0;
  let norm = 0;
  for (let i = 0; i < 3; i++) {
    const fq = (0.45 + hash(seed * 7.3 + i * 13.1) * 1.1) * (i + 1);
    const ph = hash(seed * 3.1 + i * 5.7) * Math.PI * 2;
    const a = 1 / (i + 1);
    v += a * Math.sin(2 * Math.PI * fq * t + ph);
    norm += a;
  }
  return v / norm;
}

// "very, very little wiggle": px / degrees
export function wiggle(frame: number, seed: number, amp: number, rotAmp: number) {
  const t = frame / FPS;
  return { x: noise(t, seed) * amp, y: noise(t, seed + 17) * amp, r: noise(t, seed + 33) * rotAmp };
}

// reference-style word/element entrance: a 4-frame focus-in (blur -> sharp) with a hint of scale
export function popIn(frame: number, start: number, dur = 4) {
  const p = clamp((frame - start) / dur);
  const e = easeOutCubic(p);
  return {
    opacity: frame < start ? 0 : clamp((frame - start + 1) / 3),
    blur: (1 - e) * 9,
    scale: 1 + (1 - e) * 0.06,
    dy: (1 - e) * 8,
  };
}

// Arimo Bold metrics (Arial-compatible): baseline sits 0.8464 em below the top of a line-height:1 box
export const ARIMO_BASE = 0.8464;
// advance widths at 100 px with -0.075 em tracking (measured with the font)
export const WW: Record<string, number> = {
  but: 132.97, he: 101.7, "wasn't": 262.18, just: 147.78, bringing: 339.9, money: 284.82, Distribution: 471.04,
  He: 112.83, sent: 175.62, so: 101.7, much: 236.7, traffic: 225.33, to: 79.39, these: 223.73, companies: 454.91,
  that: 153.3, their: 179.2, websites: 362.41, would: 251.32, literally: 282.7, CRASH: 318.07, " ": 20.28,
};
export const wordWidth = (w: string, size: number) => ((WW[w] ?? w.length * 55) * size) / 100;

export const camTransform = (cx: number, cy: number, zoom: number, rot = 0) =>
  `translate(${W / 2}px, ${H / 2}px) rotate(${rot}deg) scale(${zoom}) translate(${-cx}px, ${-cy}px)`;
