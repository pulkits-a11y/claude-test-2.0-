import React from "react";
import { AbsoluteFill, Audio, Img, OffthreadVideo, continueRender, delayRender, staticFile, useCurrentFrame } from "remotion";
import { CameraMotionBlur } from "@remotion/motion-blur";
import { D, LAYERS, camAt, clamp01, groupStates, layerMatrix, zIndexOf } from "./camera";

// Swap the photos by replacing the files in public/ashton/photos (same names), or edit sceneData.json.
const FONT = "AshtonInterXB";
const fontHandle = delayRender("Loading Inter ExtraBold");
const face = new FontFace(FONT, `url(${staticFile("ashton/fonts/Inter-ExtraBold.ttf")}) format("truetype")`, { weight: "800" });
face
  .load()
  .then(() => {
    document.fonts.add(face);
    continueRender(fontHandle);
  })
  .catch((err) => {
    console.error("Font failed to load", err);
    continueRender(fontHandle);
  });

const RES = D.RES;

// Motion blur matched to the reference: 180-degree shutter, 16 samples. CameraMotionBlur samples the
// window [f + 0.5, f + 1); shifting the scene clock by this much centres that window on each frame.
const SHUTTER_ANGLE = 180;
const SAMPLES = 16;
const SHUTTER_CENTRE = 1 - SHUTTER_ANGLE / 360 / 2 - SHUTTER_ANGLE / 360 / (2 * SAMPLES);

const Scene: React.FC = () => {
  const frame = useCurrentFrame() - SHUTTER_CENTRE; // fractional inside CameraMotionBlur
  const t = frame / 30;
  const cam = camAt(frame);
  const gs = groupStates(cam);
  const capFade = 1 - clamp01((t - D.CAP_FADE[0]) / (D.CAP_FADE[1] - D.CAP_FADE[0]));
  return (
    <AbsoluteFill style={{ backgroundColor: "#ffffff", overflow: "hidden" }}>
      {LAYERS.map((L) => {
        const g = gs[L.g];
        if (!g.ok) return null;
        if (L.g === "card" && frame > 176) return null; // card is far off-screen by then (clip is 6 s)
        const base: React.CSSProperties = {
          position: "absolute",
          left: 0,
          top: 0,
          transformOrigin: "0 0",
          transform: layerMatrix(L, g),
          zIndex: zIndexOf(g, L.sub),
        };
        if (L.kind === "video") {
          return (
            <div key={L.id} style={{ ...base, width: L.w! * RES, height: L.h! * RES, borderRadius: L.radius! * RES, overflow: "hidden", backgroundColor: "#000" }}>
              <OffthreadVideo src={staticFile(L.src!)} muted style={{ display: "block", width: "100%", height: "100%", objectFit: "cover" }} />
            </div>
          );
        }
        if (L.kind === "text") {
          return (
            <div
              key={L.id}
              style={{
                ...base,
                whiteSpace: "nowrap",
                fontFamily: FONT,
                fontWeight: 800,
                fontSize: L.size! * RES,
                letterSpacing: `${L.track}em`,
                lineHeight: 1,
                color: L.color,
                opacity: L.caption ? capFade : 1,
                WebkitFontSmoothing: "antialiased",
              }}
            >
              {L.words!.map((w, i) => (
                <React.Fragment key={i}>
                  {i > 0 ? " " : ""}
                  <span style={{ visibility: t >= w.start && t < w.end ? "visible" : "hidden" }}>{w.text}</span>
                </React.Fragment>
              ))}
            </div>
          );
        }
        return (
          <Img
            key={L.id}
            src={staticFile(L.src!)}
            style={{ ...base, width: L.w! * RES, height: L.h! * RES, objectFit: L.kind === "photo" ? "cover" : "fill" }}
          />
        );
      })}
    </AbsoluteFill>
  );
};

// 1080x1920, 30 fps, 240 frames, true motion blur on the 3D camera.
export const AshtonDots: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#ffffff" }}>
      <CameraMotionBlur shutterAngle={SHUTTER_ANGLE} samples={SAMPLES}>
        <Scene />
      </CameraMotionBlur>
      <Audio src={staticFile("ashton/audio/vo_scene.wav")} />
    </AbsoluteFill>
  );
};
