import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { ARIMO_BASE, INK, camTransform, popIn, wiggle } from "./fx";

// Camera: world coordinates; (cx, cy) lands on the frame centre. Includes the reference's tiny handheld wiggle.
export const Camera: React.FC<{ frame: number; cx: number; cy: number; zoom: number; rot?: number; seed: number; children: React.ReactNode; style?: React.CSSProperties }> = ({
  frame, cx, cy, zoom, rot = 0, seed, children, style,
}) => {
  const w = wiggle(frame, seed, 2.2, 0.1);
  return (
    <AbsoluteFill style={{ transformOrigin: "0 0", transform: camTransform(cx + w.x, cy + w.y, zoom, rot + w.r), ...style }}>
      {children}
    </AbsoluteFill>
  );
};

// Paper backdrop (light grey stock, fibres, dust specks) in world units.
export const Paper: React.FC<{ x: number; y: number; w: number; h: number; tint?: string }> = ({ x, y, w, h, tint }) => (
  <>
    <Img src={staticFile("dist/tex/paper_wide.jpg")} style={{ position: "absolute", left: x, top: y, width: w, height: h, objectFit: "cover" }} />
    {tint ? <div style={{ position: "absolute", left: x, top: y, width: w, height: h, background: tint, mixBlendMode: "multiply" }} /> : null}
  </>
);

// A kinetic word placed by its baseline (Arimo Bold, tight tracking), with the focus-in entrance and micro-wiggle.
export const Word: React.FC<{ frame: number; text: string; start: number; x: number; baseline: number; size: number; color?: string; seed: number; opacityMul?: number }> = ({
  frame, text, start, x, baseline, size, color = INK, seed, opacityMul = 1,
}) => {
  if (frame < start) return null;
  const p = popIn(frame, start);
  const w = wiggle(frame, seed, 0.9, 0.25);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: baseline - ARIMO_BASE * size,
        fontFamily: "DArimo",
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1,
        letterSpacing: "-0.075em",
        whiteSpace: "pre",
        color,
        opacity: p.opacity * opacityMul,
        filter: p.blur > 0.05 ? `blur(${p.blur}px)` : undefined,
        transformOrigin: "0% 80%",
        transform: `translate(${w.x}px, ${w.y + p.dy}px) rotate(${w.r}deg) scale(${p.scale})`,
      }}
    >
      {text}
    </div>
  );
};
