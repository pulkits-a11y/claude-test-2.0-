import { Composition, Folder } from "remotion";
import { HelloWorld } from "./HelloWorld";
import { AshtonDots } from "./AshtonDots/AshtonDots";
import { AshtonDistribution } from "./AshtonDistribution";
import { PalmerTitles, DURATION as PALMER_DURATION } from "./PalmerTitles";
import { PalmerShort, SHORT_FRAMES } from "./PalmerTitles/Short";
import { BuffettOracle, BO_FRAMES } from "./BuffettOracle";
import { BuffettV2, V2_FRAMES } from "./BuffettV2";
import { BuffettFlow, FLOW_FRAMES } from "./BuffettFlow";
import { BuffettOracle2, OR_FRAMES } from "./BuffettOracle2";
import { BuffettOracle3, O3_FRAMES } from "./BuffettOracle3";
import { PalmerVR, PV_FRAMES } from "./PalmerVR";
import { PalmerOpen, PO_FRAMES } from "./PalmerOpen";
import { Logo } from "./HelloWorld/Logo";
import { Title } from "./HelloWorld/Title";

// Each <Composition> is an entry in the sidebar!

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Folder name="Elements">
        <Composition
          id="Logo"
          component={Logo}
          durationInFrames={150}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={{
            logoColor1: "#91EAE4",
            logoColor2: "#86A8E7",
          }}
        />
        <Composition
          id="Title"
          component={Title}
          durationInFrames={115}
          fps={30}
          width={1920}
          height={1080}
          defaultProps={{
            titleText: "Welcome to Remotion",
            titleColor: "#000000",
          }}
        />
      </Folder>
      <Composition
        // You can take the "id" to render a video:
        // bunx remotion render HelloWorld
        id="HelloWorld"
        component={HelloWorld}
        durationInFrames={150}
        fps={30}
        width={1920}
        height={1080}
        // You can override these props for each render:
        // https://www.remotion.dev/docs/parametrized-rendering
        defaultProps={{
          titleText: "Welcome to Remotion",
          titleColor: "#000000",
        }}
      />

      {/* "Insider trading" polaroid camera move: 1080x1920, 30 fps, 8 s */}
      <Composition id="AshtonDots" component={AshtonDots} durationInFrames={240} fps={30} width={1080} height={1920} />
      {/* "Distribution": kinetic text -> network -> newspaper -> traffic graph. 1920x1080, 30 fps, 11.77 s */}
      <Composition id="AshtonDistribution" component={AshtonDistribution} durationInFrames={353} fps={30} width={1920} height={1080} />
      {/* Palmer Luckey fragmented-face title sequence ("Parasyte: The Grey" style). 1920x1080, 30 fps, 34.17 s */}
      <Composition id="PalmerTitles" component={PalmerTitles} durationInFrames={PALMER_DURATION} fps={30} width={1920} height={1080} defaultProps={{ version: "palmer" as const }} />
      {/* the same sequence where Palmer turns into Tony Stark and Iron Man */}
      <Composition id="PalmerStark" component={PalmerTitles} durationInFrames={PALMER_DURATION} fps={30} width={1920} height={1080} defaultProps={{ version: "stark" as const }} />
      {/* 5.5 s single-shot versions: one eased zoom-out on a full-screen face, pieces glitching in three bursts */}
      <Composition id="PalmerStarkShort" component={PalmerShort} durationInFrames={SHORT_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ version: "stark" as const }} />
      <Composition id="PalmerShort" component={PalmerShort} durationInFrames={SHORT_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ version: "palmer" as const }} />
      {/* Warren Buffett, "the greatest investor of all time, the Oracle of Omaha": glow write-on, tile -> plus -> collage. 1920x1080, 30 fps, 5.6 s */}
      <Composition id="BuffettOracle" component={BuffettOracle} durationInFrames={BO_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ withAudio: true }} />
      {/* BuffettV2: the same voiceover cut on the WIIVE reel's opening (loops, glow type, flashes, circle, corner marks, big type). 1080x1080, 30 fps, 8.53 s */}
      <Composition id="BuffettV2" component={BuffettV2} durationInFrames={V2_FRAMES} fps={30} width={1080} height={1080} defaultProps={{ withAudio: true }} />
      {/* the same piece as one continuous camera move over a board (no cuts) */}
      <Composition id="BuffettFlow" component={BuffettFlow} durationInFrames={FLOW_FRAMES} fps={30} width={1080} height={1080} defaultProps={{ withAudio: true }} />
      {/* BuffettOracle rebuilt on the reference reel's frames: design canvas and card dive, video tile collage, "now worth" money run. 1920x1080, 30 fps, 8.53 s */}
      <Composition id="BuffettOracle2" component={BuffettOracle2} durationInFrames={OR_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ withAudio: true }} />
      {/* BuffettOracle's voiceover with two reels' openings: glowing title card, red "greatest" and typed words, BBC cutout, BuffettOracle2's collage, the "If I died tonight" meeting. 1920x1080, 30 fps, 8.53 s */}
      <Composition id="BuffettOracle3" component={BuffettOracle3} durationInFrames={O3_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ withAudio: true }} />
      <Composition id="PalmerVR" component={PalmerVR} durationInFrames={PV_FRAMES} fps={30} width={1920} height={1080} defaultProps={{ withAudio: true, subOffset: 0 }} />
      <Composition id="PalmerOpen" component={PalmerOpen} durationInFrames={PO_FRAMES} fps={60} width={1920} height={1080} defaultProps={{ withAudio: true }} />
    </>
  );
};
