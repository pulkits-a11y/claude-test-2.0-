// BuffettOracle3 timing: 1920x1080, 30 fps, 245 frames (8.17 s), BuffettOracle's voiceover with its pause after
// "all time" cut (public/buffett_oracle3/audio/vo.wav, scripts/oracle3/vo.py)
// "Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion."
//   0-32    "Warren Buffett": reel DgfQe49vPsF's "Ari Rastegar / American investor" title card (its 551-577, real time)
//  33-99    "was the greatest investor of all time": the same reel's opening (its 0-42) as the first version cut it, its
//           red type in white: black-and-white Buffett cuts under a big "greatest" with a white-hot sweep and the reel's
//           big white flash, then "investor of all time" typed with a cursor, pulling back, a cut to 2.1x on "of",
//           "all time" typed on the voice and held to "The"
// 100-244   the third version's 111-255, PAUSE frames earlier (the voiceover's pause after "all time" is cut): those
//           scenes keep its frame numbers (index.tsx draws them at t + PAUSE, as render_oracle3.py finishes them)
//   111-164 "The Oracle of Omaha": BuffettOracle2's tile collage, its words in "greatest"'s type and animation
//   165-194 "a man worth around": reel DgieV0Zvmvn's opening grammar ("If I died tonight") on Rubenstein's interview
//   195-255 "$150 billion": the user's countdown reference (src/BuffettOracle3/countdown.json)
export { clamp01, easeOut, easeInOut, lerp, hash, keys, VO } from "../BuffettOracle/timing";

export const PAUSE = 11; // frames of silence cut from the voiceover between "all time" and "The"
export const O3_FRAMES = 256 - PAUSE;
export const TITLE_END = 33; // cut on "was"
export const G_START = 33;
export const TYPE_START = 55; // the reel's 19: "investor of all time" typed
export const B_START = 111; // BuffettOracle2's collage, on "The" (the third version's frame)
export const B_CUT = B_START - PAUSE; // the film's frame the collage starts on (100)
export const M_START = 165; // the meeting, on "a man" (the third version's frame)

// times are in 30 fps frames; the 60 fps render draws t = 0, 0.5, 1, ... and its motion-blur sub-frames stay inside
// +-0.125 of those, the 30 fps render's inside +-0.25 of whole frames. Both kinds stay on their frame here:
// a frame of a JPEG sequence in public/buffett_oracle3/seq/<name>/ (30 fps): the one of the frame t belongs to
export const seq3 = (name: string, idx: number, count: number) =>
  `buffett_oracle3/seq/${name}/f${String(Math.max(0, Math.min(count - 1, Math.floor(idx + 0.25)))).padStart(3, "0")}.jpg`;

// the frame t belongs to: cuts, words, flickers and inverts switch on this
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
