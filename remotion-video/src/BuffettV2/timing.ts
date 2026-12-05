// BuffettV2: 1080x1080, 30 fps, 256 frames (8.53 s) on the same voiceover as BuffettOracle
// ("Warren Buffett was the greatest investor of all time. The Oracle of Omaha. A man worth around $150 billion").
// Cut frame for frame on the reference reel's first 6.5 s (its frames 0-193), then its big-type section
// (its frames 344-371) stretched over "a hundred and fifty billion".
export { bezier, clamp01, easeInOut, easeOut, hash, keys, lerp } from "../BuffettOracle/timing";

export const V2_FRAMES = 256;
export const W = 1080;

export const C = {
  type: 4, // the name types on over the faint loops
  flare: 20, // loops and haze light up, the name blooms
  neg1: 24, // a negative of that frame
  jet: 25,
  blowout: 30,
  corridor: 32,
  stage: 39,
  circle: 45,
  punch: 55, // the circle punches in on "Investor"
  big: 84, // and again, much bigger
  neg2: 89,
  black1: 90,
  burnt: 95, // two burnt-out frames of the whip
  whip: 97,
  black2: 99,
  behind: 100,
  hands: 105,
  card: 115, // the loops again, "the" small
  cardBig: 122, // "the Oracle" big
  deskwide: 130,
  flash2: 137,
  desk: 139,
  inset: 149, // the desk small inside four corner marks
  archive: 174,
  flash3: 194,
  huge: 195,
  huge2: 217,
  huge3: 231,
  flash4: 251,
  end: 253,
} as const;

// sequence frames prepared by scripts/buffett2/prep_v2.py (one per composition frame, nearest = no ghosting)
export const SEQ: Record<string, number> = {
  jet: 5, blowout: 2, corridor: 7, stage: 6, circle: 44, whip: 4, behind: 5, hands: 10, deskwide: 7, desk: 35,
  a_cert: 4, a_floor: 4, a_sign: 4, a_vhs: 8,
};
export const seq2 = (name: string, idx: number) =>
  `buffett2/seq/${name}/f${String(Math.max(0, Math.min(SEQ[name] - 1, Math.round(idx)))).padStart(3, "0")}.jpg`;
