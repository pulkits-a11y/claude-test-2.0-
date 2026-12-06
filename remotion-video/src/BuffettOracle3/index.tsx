import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Title, TitleLayer } from "./Title";
import { Greatest } from "./Greatest";
import { Oracle } from "./Oracle";
import { Meeting } from "./Meeting";
import { B_CUT, G_START, M_START, O3_FRAMES, PAUSE, frameOf } from "./timing";

// BuffettOracle3 - the Buffett piece with a new opening and ending, on BuffettOracle's voiceover (its pause after
// "all time" cut, so "The Oracle of Omaha" follows straight on):
//    0-32   "Warren Buffett": reel DgfQe49vPsF's glowing serif title card over a sliding photo (Title.tsx)
//   33-99   "was the greatest investor of all time": the same reel's opening as the first version cut it, its red type
//           in white: a big "greatest" over black-and-white Buffett cuts, its letters going white-hot two at a time and
//           glowing over the whole frame in the reel's big white flash, then "investor of all time" typed with a cursor, pulling back,
//           a cut to 2.1x on "of", "all time" typed on the voice and held to "The" (Greatest.tsx)
//  100-244  the third version's 111-255, PAUSE frames earlier (drawn at t + PAUSE, their own frame numbers):
//    111-164  "The Oracle of Omaha": BuffettOracle2's tile collage and curved screen, its words in "greatest"'s type
//             and animation (Oracle.tsx)
//    165-194  "a man worth around": reel DgieV0Zvmvn's "If I died tonight" grammar on Rubenstein's interview
//    195-255  "$150 billion": the user's countdown reference, a white flash to a dark close-up and the number rolling
//             up to "$150 billion" in a white-glowing serif (Meeting.tsx, countdown.json)
// Every frame is a pure function of t = frame + subOffset, so scripts/oracle3/render_oracle3.py can average sub-frames
// for motion blur; cuts, flickers and inverts switch on the frame a sub-frame belongs to.
export { O3_FRAMES };

const Frame: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer }) => {
  const f = frameOf(t);
  if (f < G_START) return <Title t={t} layer={layer} />;
  if (f < B_CUT) return <Greatest t={t} layer={layer} />;
  const s = t + PAUSE; // the third version's time (PAUSE is whole frames, so its frames switch where ours do)
  if (frameOf(s) < M_START) return <Oracle t={s} layer={layer} />;
  return <Meeting t={s} layer={layer} />;
};

// layer: the render passes of the title card (Title.tsx), the glowing words (Greatest.tsx, Oracle.tsx) and the
// countdown (Meeting.tsx); the meeting ignores it
export const BuffettOracle3: React.FC<{ subOffset?: number; withAudio?: boolean; layer?: TitleLayer }> = ({ subOffset, withAudio = true, layer }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Frame t={frame + (subOffset ?? 0)} layer={layer} />
      {withAudio ? <Audio src={staticFile("buffett_oracle3/audio/vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
