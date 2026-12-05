import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import type { TitleLayer } from "./Title";
import { GlowLine, GlowWord } from "./GlowType";
import { INVESTOR_AT, frameOf, seq3, seq3x2 } from "./timing";

// 33-110 "was the greatest investor of all time": reel DgfQe49vPsF's opening cuts (its 0-18) with Buffett in its
// pictures (Drive clips in the reel's airy black and white, scripts/oracle3/prep_footage.py, which bakes its whip pans),
// and every word in "greatest"'s type and animation (GlowType.tsx), on the voice:
//   33-44  "was the", a word at a time (was 33, the 37), over the reel's first cuts: a shot held three frames then
//          whip-panned away, twice (its 0-3)
//   45-63  "greatest", the reel's "2020", bigger: its letters white-hot two at a time (45-48), the white flash (49-51,
//          post_oracle3.py), plain white again two at a time (52-56); under it the reel's cuts, a frame each of two
//          whips, two-frame shots, the flash's busy shot, and its second whip pan (57-63)
//   64-110 "investor / of all time" on two lines (investor 64, of 84, all 87, time 94), held to "The" (111), over one
//          moving shot: Buffett walking into a diner, the camera backing away in front of him
// The words are drawn in post from layer "mask" (the white-hot letters' coverage in red, the plain ones' in green) over
// layer "photo" (the footage), so the footage's halation never touches the plain letters: they stay flat, like the
// reel's red ones, and the hot ones burn; layer "full", the default, is the Studio preview with a CSS glow.

// x2: the sequence has two frames per frame (a whip pan, smooth at 60 fps)
const SHOTS: { from: number; seq: string; n: number; x2?: boolean }[] = [
  { from: 33, seq: "g_a", n: 6, x2: true }, // in his office among the framed pictures: held, then whipped (36-38)
  { from: 39, seq: "g_b", n: 7, x2: true }, // in his file room: held, then whipped (42-45)
  { from: 46, seq: "g_c", n: 1, x2: true }, // a frame of another whip, past the Berkshire Hathaway sign
  { from: 47, seq: "g_d", n: 2 }, // with fans by the window
  { from: 49, seq: "g_e", n: 3 }, // the Medal of Freedom: the white flash
  { from: 52, seq: "g_f", n: 2 }, // driving past Kiewit Plaza
  { from: 54, seq: "g_g", n: 3 }, // under his own poster at the furniture mart
  { from: 57, seq: "g_h", n: 7, x2: true }, // walking away down the corridor, whipped
  { from: INVESTOR_AT, seq: "g_i", n: 48 }, // walking into the diner, the camera backing away
];

// the words, on the voice; sizes and baselines: "greatest" as the reel's "2020" a fifth bigger (0.72 W wide, its
// x-height on the frame's centre line), "was the" a little smaller on the same centre line, "investor / of all time"
// two lines (0.55 W and 0.66 W) centred as a block
const WAS_THE: GlowWord[] = [
  { text: "was", at: 33 },
  { text: "the", at: 37 },
];
const GREATEST: GlowWord[] = [{ text: "greatest", at: 45 }];
const INVESTOR: GlowWord[] = [{ text: "investor", at: INVESTOR_AT }];
const OF_ALL_TIME: GlowWord[] = [
  { text: "of", at: 84 },
  { text: "all", at: 87 },
  { text: "time", at: 94 },
];
export const WORDS_SIZE = 310;

const Words: React.FC<{ f: number; layer: TitleLayer }> = ({ f, layer }) => {
  if (f < 45) return <GlowLine words={WAS_THE} f={f} layer={layer} size={330} base={625} />;
  if (f < INVESTOR_AT) return <GlowLine words={GREATEST} f={f} layer={layer} size={410} base={650} />;
  return (
    <>
      <GlowLine words={INVESTOR} f={f} layer={layer} size={WORDS_SIZE} base={498} />
      <GlowLine words={OF_ALL_TIME} f={f} layer={layer} size={WORDS_SIZE} base={783} />
    </>
  );
};

export const Greatest: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer = "full" }) => {
  const f = frameOf(t);
  let shot = SHOTS[0];
  for (const s of SHOTS) if (f >= s.from) shot = s;
  const src = shot.x2 ? seq3x2(shot.seq, t - shot.from, shot.n) : seq3(shot.seq, t - shot.from, shot.n);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000", overflow: "hidden" }}>
      {layer === "mask" ? null : (
        <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top: 0, width: "100%", height: "100%", objectFit: "cover" }} />
      )}
      <Words f={f} layer={layer} />
    </AbsoluteFill>
  );
};
