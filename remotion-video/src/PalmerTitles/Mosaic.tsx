import React from "react";
import { Img, staticFile } from "remotion";
import { FACE_H, FACE_W, Frag, Layout, REG, Src } from "./engine";

const faceUrl = (id: string, t: string, reg?: string) => staticFile(`palmer/faces/${id}${reg ? "_" + reg : ""}_${t}.webp`);
const hwUrl = (id: string, t: string) => staticFile(`palmer/hw/${id}_${t}.jpg`);
const texUrl = (name: string) => staticFile(`palmer/tex/${name}`);

// the image a fragment shows, in world (face-space) coordinates
const Content: React.FC<{ src: Src; f: Frag }> = ({ src, f }) => {
  if (src.k === "face") {
    const [x, y, w, h] = src.reg ? REG[src.reg] : [0, 0, FACE_W, FACE_H];
    return <Img src={faceUrl(src.id, src.t, src.reg)} style={{ position: "absolute", left: x, top: y, width: w, height: h, maxWidth: "none" }} />;
  }
  if (src.k === "hw") {
    const cx = f.x + f.w / 2, cy = f.y + f.h / 2;
    const w = src.fw, h = src.fw * 0.5625;
    return <Img src={hwUrl(src.id, src.t)} style={{ position: "absolute", left: cx - src.fx * w, top: cy - src.fy * h, width: w, height: h, maxWidth: "none" }} />;
  }
  if (src.k === "hero") {
    // one big image at a fixed place in the world: every window shows its own piece, so the shape is continuous
    return <Img src={hwUrl(src.id, src.t)} style={{ position: "absolute", left: src.x, top: src.y, width: src.w, height: src.h, maxWidth: "none" }} />;
  }
  if (src.k === "tex") {
    const size = src.tex === "dots" ? 260 : src.tex === "ribbed" ? 340 : 560;
    const file = src.tex === "dots" ? "dots.jpg" : src.tex === "ribbed" ? "ribbed.jpg" : "crumple.jpg";
    return <div style={{ position: "absolute", left: f.x - 40, top: f.y - 40, width: f.w + 80, height: f.h + 80, backgroundImage: `url(${texUrl(file)})`, backgroundSize: `${size}px ${size}px` }} />;
  }
  if (src.k === "solid") return <div style={{ position: "absolute", left: f.x - 40, top: f.y - 40, width: f.w + 80, height: f.h + 80, background: src.color }} />;
  // blank: pale paper flash
  return <div style={{ position: "absolute", left: f.x - 40, top: f.y - 40, width: f.w + 80, height: f.h + 80, background: "#dde5e3", backgroundImage: `url(${texUrl("crumple.jpg")})`, backgroundSize: "560px 560px", filter: "brightness(1.12) contrast(0.7)" }} />;
};

export const FragView: React.FC<{ f: Frag }> = ({ f }) => {
  const filt = f.b !== 1 || f.c !== 1 ? `brightness(${f.b.toFixed(3)}) contrast(${f.c.toFixed(3)})` : undefined;
  return (
    <div
      style={{
        position: "absolute", left: f.x, top: f.y, width: f.w, height: f.h, overflow: "hidden",
        clipPath: f.poly, opacity: f.op, filter: filt,
        transform: f.warp, transformOrigin: "50% 50%",
      }}
    >
      <div style={{ position: "absolute", left: -f.x + f.dx, top: -f.y + f.dy, width: FACE_W, height: FACE_H, transform: f.s !== 1 ? `scale(${f.s.toFixed(4)})` : undefined, transformOrigin: `${f.x + f.w / 2}px ${f.y + f.h / 2}px` }}>
        <Content src={f.src} f={f} />
      </div>
    </div>
  );
};

export const MosaicView: React.FC<{ L: Layout }> = ({ L }) => (
  <>
    {L.base ? (
      <Img
        src={faceUrl(L.base.id, L.base.t)}
        style={{ position: "absolute", left: 0, top: 0, width: FACE_W, height: FACE_H, maxWidth: "none", opacity: L.base.op ?? 1, filter: `brightness(${L.base.b.toFixed(3)}) contrast(${L.base.c.toFixed(3)})` }}
      />
    ) : null}
    {L.frags.map((f, i) => (
      <FragView key={i} f={f} />
    ))}
  </>
);
