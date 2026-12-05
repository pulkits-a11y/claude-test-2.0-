import React from "react";
import { AbsoluteFill, staticFile, useCurrentFrame } from "remotion";
import { Audio } from "@remotion/media";
import "./fonts";
import { Canvas } from "./Canvas";
import { Collage } from "./Collage";
import { Arena, Cash } from "./Money";
import { B_START, C_START, D_START, OR_FRAMES, frameOf } from "./timing";

// BuffettOracle2 - the Buffett piece rebuilt on the reference reel's own frames, with the voiceover only:
//   A   0-110  the design canvas: a card of footage grows on a grey canvas with guides and handles, small black caption
//              over a big stamped word ("Warren / BUFFETT", "was the / GREATEST"), then the camera dives into the card
//              and glowing words flicker on over the footage ("Investor", "of All / Time")
//   B 111-164  the tile collage over a moving close-up: one tile, a T, a plus, then video tiles landing one at a time,
//              inside a curved screen ("The Oracle / of Omaha"); two dark frames
//   C 165-194  a crowd from high up, "a man worth around"
//   D 195-255  the cash run, "$150 billion": teal stacks, then the notes' portraits three frames each
// Every frame is a pure function of t = frame + subOffset, so scripts/oracle2/render_oracle2.py can average sub-frames
// for motion blur; cuts, flickers and inverts switch on the frame a sub-frame belongs to, never between sub-frames.
export { OR_FRAMES };

const Frame: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  if (f < B_START) return <Canvas t={t} />;
  if (f < C_START) return <Collage t={t} />;
  if (f < D_START) return <Arena t={t} />;
  return <Cash t={t} />;
};

export const BuffettOracle2: React.FC<{ subOffset?: number; withAudio?: boolean }> = ({ subOffset, withAudio = true }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Frame t={frame + (subOffset ?? 0)} />
      {withAudio ? <Audio src={staticFile("buffett_oracle2/audio/vo.wav")} /> : null}
    </AbsoluteFill>
  );
};
