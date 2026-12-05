// The handful of Remotion APIs BuffettV2 uses, for running the same component inside HyperFrames (hosted, not
// translated): HyperFrames owns the clock and calls draw(frame); these stand-ins read that frame.
import React from "react";

let FRAME = 0;
export const __setFrame = (f: number) => {
  FRAME = f;
};
export const useCurrentFrame = () => FRAME;
export const useVideoConfig = () => ({ fps: 30, width: 1080, height: 1080, durationInFrames: 256, id: "BuffettV2", defaultProps: {}, props: {} });

// Remotion's AbsoluteFill: an absolutely positioned full-size flex column
export const AbsoluteFill = React.forwardRef<HTMLDivElement, React.HTMLAttributes<HTMLDivElement>>(({ style, ...rest }, ref) => (
  <div ref={ref} {...rest} style={{ position: "absolute", top: 0, left: 0, right: 0, bottom: 0, width: "100%", height: "100%", display: "flex", flexDirection: "column", ...style }} />
));
AbsoluteFill.displayName = "AbsoluteFill";

export const Img: React.FC<React.ImgHTMLAttributes<HTMLImageElement>> = (props) => <img alt="" {...props} />;

// public/ is served as assets/ in the HyperFrames project
export const staticFile = (p: string) => `assets/${p.replace(/^\//, "")}`;

// fonts and images are loaded before the first draw by the scene, so nothing waits here
export const delayRender = (_label?: string) => 0;
export const continueRender = (_handle: number) => undefined;

// the voiceover is a separate <audio> in the HyperFrames root
export const Audio: React.FC<Record<string, unknown>> = () => null;
