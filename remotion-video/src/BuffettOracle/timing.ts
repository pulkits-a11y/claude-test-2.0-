// BuffettOracle timing: 1920x1080, 30 fps, 256 frames (8.53 s), cut to the voiceover
// "Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion"
export const BO_FPS = 30;
export const BO_FRAMES = 256;

// word onsets in frames (whisper word timings and the voice's energy envelope, rounded to the frame)
export const VO = {
  warren: 3,
  buffett: 14,
  was: 33,
  the: 38,
  greatest: 45,
  investor: 64,
  of1: 84,
  all: 88,
  time: 95,
  the2: 111,
  oracle: 118,
  of2: 139,
  omaha: 146,
  aMan: 169,
  worth: 177,
  around: 186,
  hundred: 195,
  fifty: 217,
  billion: 231,
  end: 251,
} as const;

// shots
export const SHOT_A_END = 33; // canvas card -> zoom -> "Buffett" (cut on "was")
export const SHOT_B_END = 111; // three interviews under "The Greatest / Investor / of All Time" (hard cut on "The")
export const BULGE_START = 158; // the collage curves away
export const D_START = 164; // the meeting plate looms up out of the dark
export const STATIC_FROM = 251; // TV static out

export const clamp01 = (x: number) => Math.min(1, Math.max(0, x));
export const easeOut = (x: number) => 1 - Math.pow(1 - x, 3);
export const easeInOut = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
export const lerp = (a: number, b: number, x: number) => a + (b - a) * x;
export const hash = (n: number) => {
  const x = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return x - Math.floor(x);
};

// piecewise-linear keys [frame, value][] (dense keys = smooth enough, and exact at every key)
export const keys = (k: readonly (readonly [number, number])[], t: number) => {
  if (t <= k[0][0]) return k[0][1];
  for (let i = 1; i < k.length; i++) {
    if (t <= k[i][0]) {
      const [a, va] = k[i - 1];
      const [b, vb] = k[i];
      return va + (vb - va) * ((t - a) / (b - a));
    }
  }
  return k[k.length - 1][1];
};

// CSS-style cubic-bezier easing
export const bezier = (x1: number, y1: number, x2: number, y2: number) => {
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

// a frame of a JPEG/PNG sequence in public/buffett/seq/<name>/ (the nearest one, so every motion-blur sub-frame of a
// frame shows the same footage frame: the blur comes from the moves, never from two footage frames ghosting)
export const seqFrame = (name: string, idx: number, count: number, ext = "jpg") =>
  `buffett/seq/${name}/f${String(Math.max(0, Math.min(count - 1, Math.floor(idx + 0.5)))).padStart(3, "0")}.${ext}`;
// ping-pong a short clip so a tile never freezes or jumps
export const pingPong = (i: number, count: number) => {
  const p = 2 * (count - 1);
  const k = ((Math.floor(i + 0.5) % p) + p) % p;
  return k < count ? k : p - k;
};
