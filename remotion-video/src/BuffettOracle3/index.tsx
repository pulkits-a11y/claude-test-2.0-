import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Title, TitleLayer } from "./Title";
import { Greatest } from "./Greatest";
import { News } from "./News";
import { Meeting } from "./Meeting";
import { Collage } from "../BuffettOracle2/Collage";
import { B_START, G_START, M_START, NEWS_START, O3_FRAMES, frameOf } from "./timing";

// BuffettOracle3 - the Buffett piece with a new opening and ending, on BuffettOracle's voiceover:
//    0-32   "Warren Buffett": reel DgfQe49vPsF's glowing serif title card over a sliding photo (Title.tsx)
//   33-98   "was the greatest investor of all time": the same reel's opening shot for shot on black-and-white Buffett
//           footage, in white, every word on the voice: the subtitle "was the", "greatest" big going white-hot with
//           the white flash, "investor of all time" typed with the pull-back and the jump onto the cursor
//           (Greatest.tsx)
//   99-110  the reel's article: the BBC's obituary, "investors of all time" highlighted in blue (News.tsx)
//  111-164  "The Oracle of Omaha": BuffettOracle2's tile collage, unchanged (its post, the curved screen, too)
//  165-194  "a man worth around": reel DgieV0Zvmvn's "If I died tonight" grammar on Rubenstein's interview
//  195-255  "$150 billion": the user's countdown reference, a white flash to a dark close-up and the number rolling up
//           to "$150 billion" in a white-glowing serif (Meeting.tsx, countdown.json)
// Every frame is a pure function of t = frame + subOffset, so scripts/oracle3/render_oracle3.py can average sub-frames
// for motion blur; cuts, flickers and inverts switch on the frame a sub-frame belongs to.
export { O3_FRAMES };

const Frame: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer }) => {
  const f = frameOf(t);
  if (f < G_START) return <Title t={t} layer={layer} />;
  if (f < NEWS_START) return <Greatest t={t} layer={layer} />;
  if (f < B_START) return <News t={t} />;
  // BuffettOracle2's collage switches its frames at t + 0.5; a quarter frame back keeps a 60 fps half-frame on its frame
  if (f < M_START) return <Collage t={t - 0.25} />;
  return <Meeting t={t} layer={layer} />;
};

// layer: the render passes of the title card (Title.tsx), the white-hot "greatest" (Greatest.tsx) and the countdown
// (Meeting.tsx); the other sections ignore it
export const BuffettOracle3: React.FC<{ subOffset?: number; withAudio?: boolean; layer?: TitleLayer }> = ({ subOffset, withAudio = true, layer }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Frame t={frame + (subOffset ?? 0)} layer={layer} />
      {withAudio ? <Audio src={staticFile("buffett_oracle2/audio/vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
