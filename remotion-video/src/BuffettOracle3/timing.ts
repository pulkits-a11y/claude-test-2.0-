// BuffettOracle3 timing: 1920x1080, 30 fps, 256 frames (8.53 s), BuffettOracle's voiceover
// "Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion."
//   0-32    "Warren Buffett": reel DgfQe49vPsF's "Ari Rastegar / American investor" title card (its 551-577, real time)
//  33-110   "was the greatest investor of all time": the same reel's opening (its 0-66): black-and-white Buffett cuts under a
//           big red word with a white-hot sweep and a white flash, red type with a cursor and a jump zoom, then a BBC
//           article cutout with a blue highlight
// 111-164   "The Oracle of Omaha": BuffettOracle2's tile collage, unchanged
// 165-255   "a man worth around $150 billion": reel DgieV0Zvmvn's opening ("If I died tonight ... Tomorrow") on the 2023
//           Berkshire meeting
export { clamp01, easeOut, easeInOut, lerp, hash, keys, VO } from "../BuffettOracle/timing";

export const O3_FRAMES = 256;
export const TITLE_END = 33; // cut on "was"
export const G_START = 33;
export const TYPE_START = 55; // the reel's 19: the typed words over the interview
export const NEWS_START = 84; // the reel's 43: the article, on "of"
export const B_START = 111; // BuffettOracle2's collage, on "The"
export const M_START = 165; // the meeting, on "a man"

// the reel DgfQe49vPsF frame for our time in 33-110: its 44 opening frames squeezed into our 52
export const reelR = (t: number) => (t - G_START) / 1.1818;

// a frame of a JPEG sequence in public/buffett_oracle3/seq/<name>/: the nearest one, so every motion-blur sub-frame of
// a frame shows the same footage frame
export const seq3 = (name: string, idx: number, count: number) =>
  `buffett_oracle3/seq/${name}/f${String(Math.max(0, Math.min(count - 1, Math.floor(idx + 0.5)))).padStart(3, "0")}.jpg`;

// the frame a sub-frame belongs to (sub-frame offsets stay inside +-0.5): cuts, flickers and inverts switch on this
export const frameOf = (t: number) => Math.floor(t + 0.5);

// piecewise-linear lookup in a table sampled at x0, x0 + 1, ...
export const table = (vals: readonly number[], x0: number, x: number) => {
  const u = x - x0;
  if (u <= 0) return vals[0];
  if (u >= vals.length - 1) return vals[vals.length - 1];
  const i = Math.floor(u);
  return vals[i] + (vals[i + 1] - vals[i]) * (u - i);
};

export const W = 1920;
export const H = 1080;
