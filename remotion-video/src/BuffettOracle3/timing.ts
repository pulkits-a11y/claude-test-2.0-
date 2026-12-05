// BuffettOracle3 timing: 1920x1080, 30 fps, 256 frames (8.53 s), BuffettOracle's voiceover
// "Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion."
//   0-32    "Warren Buffett": reel DgfQe49vPsF's "Ari Rastegar / American investor" title card (its 551-577, real time)
//  33-98    "was the greatest investor of all time": the same reel's opening (its 0-42) shot for shot on black-and-white
//           Buffett footage, its red type in white and every word on the voice: "was the" in its small subtitle, then
//           "greatest" big, going white-hot with the white flash, then "investor of all time" typed with a cursor, the
//           pull-back and the jump onto the cursor
//  99-110   the reel's article (its 43-): the BBC's obituary, "investors of all time" highlighted in blue
// 111-164   "The Oracle of Omaha": BuffettOracle2's tile collage, unchanged
// 165-194   "a man worth around": reel DgieV0Zvmvn's opening grammar ("If I died tonight") on Rubenstein's interview
// 195-255   "$150 billion": the user's countdown reference (src/BuffettOracle3/countdown.json)
export { clamp01, easeOut, easeInOut, lerp, hash, keys, VO } from "../BuffettOracle/timing";

export const O3_FRAMES = 256;
export const TITLE_END = 33; // cut on "was"
export const G_START = 33;
export const TYPE_START = 64; // the reel's 19: "investor of all time" typed, from the voice's "in"
export const NEWS_START = 99; // the reel's 43: the article, once "time" is typed
export const B_START = 111; // BuffettOracle2's collage, on "The"
export const M_START = 165; // the meeting, on "a man"

// times are in 30 fps frames; the 60 fps render draws t = 0, 0.5, 1, ... and its motion-blur sub-frames stay inside
// +-0.125 of those, the 30 fps render's inside +-0.25 of whole frames. Both kinds stay on their frame here:
// a frame of a JPEG sequence in public/buffett_oracle3/seq/<name>/ (30 fps): the one of the frame t belongs to
export const seq3 = (name: string, idx: number, count: number) =>
  `buffett_oracle3/seq/${name}/f${String(Math.max(0, Math.min(count - 1, Math.floor(idx + 0.25)))).padStart(3, "0")}.jpg`;
// a sequence with two frames per frame (a whip pan baked at 60 fps): idx in frames, count the frames it covers
export const seq3x2 = (name: string, idx: number, count: number) =>
  `buffett_oracle3/seq/${name}/f${String(Math.max(0, Math.min(2 * count - 1, Math.floor(2 * idx + 0.5)))).padStart(3, "0")}.jpg`;

// the frame t belongs to: cuts, typing, flickers and inverts switch on this
export const frameOf = (t: number) => Math.floor(t + 0.25);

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
