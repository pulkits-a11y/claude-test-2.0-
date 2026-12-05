import React from "react";
import { AbsoluteFill } from "remotion";
import type { TitleLayer } from "./Title";
import { GlowLine, GlowWord } from "./GlowType";
import { Collage } from "../BuffettOracle2/Collage";
import { B_DARK } from "../BuffettOracle2/timing";
import { B_START, frameOf } from "./timing";

// 111-164 "The Oracle of Omaha": BuffettOracle2's tile collage (its curved screen is scripts/buffett/post_collage.py's,
// applied to each frame) with its words in "greatest"'s type and animation instead of its own (GlowType.tsx), on the
// voice (The 112, Oracle 118, of 139, Omaha 146): two lines centred on the board's dark bed. The final render draws them
// in post from layer "mask", bent with the screen (post_collage.bend), gone with the board on its two dark frames (162)
const LINE1: GlowWord[] = [
  { text: "The", at: B_START + 1 },
  { text: "Oracle", at: 118 },
];
const LINE2: GlowWord[] = [
  { text: "of", at: 139 },
  { text: "Omaha", at: 146 },
];
const SIZE = 230;

export const Oracle: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer = "full" }) => {
  const f = frameOf(t);
  const words =
    f < B_DARK ? (
      <>
        <GlowLine words={LINE1} f={f} layer={layer} size={SIZE} base={500} />
        <GlowLine words={LINE2} f={f} layer={layer} size={SIZE} base={720} />
      </>
    ) : null;
  if (layer === "mask") return <AbsoluteFill style={{ backgroundColor: "#000" }}>{words}</AbsoluteFill>;
  // BuffettOracle2's collage switches its frames at t + 0.5; a quarter frame back keeps a 60 fps half-frame on its frame
  return (
    <AbsoluteFill>
      <Collage t={t - 0.25} words={false} />
      {words}
    </AbsoluteFill>
  );
};
