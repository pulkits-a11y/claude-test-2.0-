import React from "react";
import { AbsoluteFill, Audio, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { Kinetic } from "./Kinetic";
import { Network } from "./Network";
import { Newspaper } from "./Newspaper";
import { Graph } from "./Graph";
import { hash } from "./fx";

// "But he wasn't just bringing money, he was bringing distribution. He was the first person on Twitter to hit a
// million followers. He sent so much traffic to these companies that their websites would literally crash."
// 1080x1920, 30 fps, 353 frames (VO 41.45-53.22 s). Look/feel copied from the reference reel: paper + newsprint +
// wood textures, a low-opacity soft-focus layer over everything, a barely-there handheld wiggle, smooth eases, 180-degree motion blur.

const FONTS: [string, string, string, string][] = [
  ["DArimo", "Arimo-Bold.ttf", "700", "normal"],
  ["DArchivoX", "Archivo-ExpandedBlack.ttf", "900", "normal"],
  ["DNotoXC", "NotoSerifDisplay-XCondExtraBold.ttf", "800", "normal"],
  ["DTinos", "Tinos-Regular.ttf", "400", "normal"],
  ["DTinos", "Tinos-Bold.ttf", "700", "normal"],
  ["DTinosI", "Tinos-Italic.ttf", "400", "italic"],
  ["DNunito", "Nunito-ExtraBold.ttf", "800", "normal"],
];
const fontHandle = delayRender("Loading fonts for AshtonDistribution");
Promise.all(
  FONTS.map(([family, file, weight, style]) => {
    const face = new FontFace(family, `url(${staticFile(`dist/fonts/${file}`)}) format("truetype")`, { weight, style });
    return face.load().then(() => document.fonts.add(face));
  }),
)
  .then(() => continueRender(fontHandle))
  .catch((err) => {
    console.error("Font load failed", err);
    continueRender(fontHandle);
  });

export const BEATS = { kinetic: [0, 64], network: [64, 117], newspaper: [117, 213], graph: [213, 353] } as const;

const Scene: React.FC<{ shift: number }> = ({ shift }) => {
  const frame = useCurrentFrame() - shift; // shift centres the motion-blur shutter on the frame
  if (frame < BEATS.network[0]) return <Kinetic frame={frame} />;
  if (frame < BEATS.newspaper[0]) return <Network frame={frame} />;
  if (frame < BEATS.graph[0]) return <Newspaper frame={frame} />;
  return <Graph frame={frame} />;
};

// film grain: a noise tile jumping to a new random offset every frame
const Grain: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill
      style={{
        backgroundImage: `url(${staticFile("dist/tex/grain.png")})`,
        backgroundSize: "512px 512px",
        backgroundPosition: `${Math.round(hash(f) * 512)}px ${Math.round(hash(f + 0.5) * 512)}px`,
        mixBlendMode: "overlay",
        opacity: 0.14,
      }}
    />
  );
};

// Motion blur only where things move fast. Stacking many samples in 8-bit tints flat paper, so still
// frames render a single clean sample and only the whips, drops, zoom-cut and plunge get a 180-degree shutter.
const SHUTTER = 216;
export const FAST: [number, number, number][] = [
  [56, 72, 16], [106, 134, 16], [157, 168, 16], [204, 222, 16], [296, 345, 16],
];
const samplesAt = (f: number) => {
  for (const [a, b, n] of FAST) if (f >= a && f < b) return n;
  return 8;
};
// subOffset (frames): render one exact sub-frame with no blur; scripts/render_distribution.sh averages 16 of
// them per fast frame in full precision, which gives the same smear as CameraMotionBlur without its 8-bit tint.
export const AshtonDistribution: React.FC<{ samples?: number; subOffset?: number }> = ({ samples, subOffset }) => {
  const f = useCurrentFrame();
  const n = subOffset !== undefined ? 1 : samples ?? samplesAt(f);
  return (
    <AbsoluteFill style={{ backgroundColor: "#efecef" }}>
      {n <= 1 ? (
        <Scene shift={subOffset !== undefined ? -subOffset : 0} />
      ) : (
        <CameraMotionBlur shutterAngle={SHUTTER} samples={n}>
          <Scene shift={1 - SHUTTER / 720 - SHUTTER / 720 / n} />
        </CameraMotionBlur>
      )}
      {/* the reference's overall softness: a blurred copy of the frame at very low opacity */}
      <AbsoluteFill style={{ backdropFilter: "blur(10px)", WebkitBackdropFilter: "blur(10px)", opacity: 0.24 }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 75% 62% at 50% 50%, rgba(0,0,0,0) 52%, rgba(52,40,52,0.20) 100%)" }} />
      <Grain />
      <Audio src={staticFile("dist/vo.wav")} />
    </AbsoluteFill>
  );
};
