// BuffettOracle2 timing: 1920x1080, 30 fps, 256 frames (8.53 s), the same voiceover as BuffettOracle
// "Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion."
// Every beat is placed on the reference reel's own frames (its 0-140 canvas, 141-197 zoom and write-on, 198-244 tile
// collage, 951-1009 "now worth / 75 billion dollars"), squeezed or stretched to the voice.
export { clamp01, hash, keys, bezier, lerp } from "../BuffettOracle/timing";
export { VO } from "../BuffettOracle/timing";

export const OR_FPS = 30;
export const OR_FRAMES = 256;

// A: the design canvas
export const A_CUT = 33; // the card's second beat: cut on "was" (the reel's 70)
export const ZOOM_AT = 62; // the camera dives into the card (the reel's 141), two frames before "investor"
export const B_START = 111; // hard cut to black and one tile, on "The" (the reel's 198)
export const B_DARK = 162; // two dark frames after the collage curves away (the reel's 243-244)
export const C_START = 165; // the arena, "a man worth around" (the reel's 952-965)
export const D_START = 195; // the cash, "$150 billion" (the reel's 967-1008)

// whole-frame inverts, the reel's flash grammar: the opening strobe (its 0, 2, 4), the collage's two (its 207, 213),
// and one inverted frame on each side of a cut in the money run (its 951/952, 966/967, 988/989, 1008)
export const INVERT_FRAMES = [0, 2, 4, 120, 126, C_START, D_START - 1, D_START, 222, 223, 251];

// a frame of a JPEG sequence in public/buffett_oracle2/seq/<name>/: the nearest one, so every motion-blur sub-frame of
// a frame shows the same footage frame (the blur comes from the moves, never from two footage frames ghosting)
export const seq = (name: string, idx: number, count: number) =>
  `buffett_oracle2/seq/${name}/f${String(Math.max(0, Math.min(count - 1, Math.floor(idx + 0.5)))).padStart(3, "0")}.jpg`;

// the frame a sub-frame belongs to (sub-frame offsets stay inside +-0.5): cuts, flickers and inverts switch on this
export const frameOf = (t: number) => Math.floor(t + 0.5);
