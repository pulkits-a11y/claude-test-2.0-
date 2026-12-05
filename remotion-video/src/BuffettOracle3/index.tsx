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
//   33-83   "was the greatest investor": the same reel's big red word, white-hot sweep, flash and typed words over
//           black-and-white Buffett footage (Greatest.tsx)
//   84-110  "of all time": a BBC article cutout with a blue highlight (News.tsx)
//  111-164  "The Oracle of Omaha": BuffettOracle2's tile collage, unchanged (its post, the curved screen, too)
//  165-255  "a man worth around $150 billion": reel DgieV0Zvmvn's "If I died tonight" grammar on the 2023 meeting
//           (Meeting.tsx)
// Every frame is a pure function of t = frame + subOffset, so scripts/oracle3/render_oracle3.py can average sub-frames
// for motion blur; cuts, flickers and inverts switch on the frame a sub-frame belongs to.
export { O3_FRAMES };

const Frame: React.FC<{ t: number; layer?: TitleLayer }> = ({ t, layer }) => {
  const f = frameOf(t);
  if (f < G_START) return <Title t={t} layer={layer} />;
  if (f < NEWS_START) return <Greatest t={t} />;
  if (f < B_START) return <News t={t} />;
  if (f < M_START) return <Collage t={t} />;
  return <Meeting t={t} />;
};

// layer: the title card's render passes (Title.tsx); the other sections ignore it
export const BuffettOracle3: React.FC<{ subOffset?: number; withAudio?: boolean; layer?: TitleLayer }> = ({ subOffset, withAudio = true, layer }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Frame t={frame + (subOffset ?? 0)} layer={layer} />
      {withAudio ? <Audio src={staticFile("buffett_oracle2/audio/vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
