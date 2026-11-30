import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Camera, Paper, Word } from "./Common";
import { clamp, easeInCubic, easeInOutSine, easeOutCubic, hash, popIn, sec, wiggle, wordWidth } from "./fx";

// Beat B: "he was bringing distribution." -- reference 4.2-5.5 s: paper cutouts pop in, a thin network connects them,
// the word lands in the middle. Detail: Ashton is the hub (Sound Ventures beside him); the web mixes people, media
// snapshots and portfolio logos, and pulses travel outward along every connection.
type Kind = "person" | "media" | "logo" | "brand";
type Node = { x: number; y: number; w: number; kind: Kind; img?: string; aspect?: number };
const HUB: Node = { x: 960, y: 292, w: 112, kind: "person", img: "dist/people/hub_ashton.jpg" };
const person = (x: number, y: number, p: number): Node => ({ x, y, w: 62 + Math.round(hash(p + 3) * 14), kind: "person", img: `dist/people/p${String(p).padStart(2, "0")}.jpg` });
const NODES: Node[] = [
  person(120, 120, 0),
  { x: 430, y: 92, w: 96, kind: "logo", img: "dist/nodes/logo_twitter.jpg", aspect: 1.25 },
  { x: 742, y: 140, w: 152, kind: "logo", img: "dist/nodes/logo_sound.jpg" },
  person(1180, 110, 4),
  { x: 1520, y: 160, w: 138, kind: "logo", img: "dist/nodes/logo_openai.jpg" },
  person(1830, 90, 3),
  { x: 70, y: 470, w: 150, kind: "media", img: "dist/nodes/media_larryking.jpg" },
  person(330, 380, 1),
  person(640, 330, 5),
  { x: 1290, y: 320, w: 150, kind: "logo", img: "dist/nodes/logo_spotify.jpg" },
  person(1610, 410, 7),
  { x: 1870, y: 520, w: 162, kind: "media", img: "dist/nodes/media_crowd.jpg" },
  person(200, 800, 9),
  { x: 520, y: 760, w: 148, kind: "logo", img: "dist/nodes/logo_airbnb.jpg" },
  person(800, 900, 11),
  { x: 1150, y: 880, w: 152, kind: "media", img: "dist/nodes/media_twitpic.jpg" },
  { x: 1450, y: 780, w: 130, kind: "logo", img: "dist/nodes/logo_uber.jpg" },
  person(1760, 900, 15),
  { x: 380, y: 1060, w: 140, kind: "logo", img: "dist/nodes/logo_skype.jpg" },
  person(1000, 1080, 19),
  { x: 1585, y: 985, w: 158, kind: "brand" },
];
const ALL = [HUB, ...NODES]; // index 0 = hub; NODES[i] = ALL[i + 1]
const EDGES: [number, number][] = [
  [0, 3], [0, 4], [0, 9], [0, 10], [0, 14], [0, 15], [0, 16], [0, 17],
  [1, 2], [2, 3], [4, 5], [5, 6], [1, 8], [8, 9], [2, 9], [10, 11], [11, 12], [5, 11], [6, 12], [7, 8], [7, 13], [13, 14], [14, 19],
  [15, 19], [15, 20], [16, 20], [16, 17], [17, 18], [12, 18], [9, 14], [10, 17], [3, 9], [4, 10], [18, 21], [17, 21],
];
const depth = (() => {
  const d = ALL.map(() => 99);
  d[0] = 0;
  for (let it = 0; it < 8; it++) for (const [a, b] of EDGES) { d[b] = Math.min(d[b], d[a] + 1); d[a] = Math.min(d[a], d[b] + 1); }
  return d;
})();
const nodeStart = (i: number) => (i === 0 ? 64 : 67 + depth[i] * 4 + Math.round(hash(i * 1.7) * 5));
const edgeStart = (k: number) => {
  const [a, b] = EDGES[k];
  return 78 + Math.min(depth[a], depth[b]) * 7 + Math.round(hash(k * 2.3) * 5);
};
const EDGE_DUR = 7;
const T_WORD = sec(2.66);
const boxH = (n: Node) => (n.kind === "person" ? n.w * 2.2 : n.kind === "media" ? n.w / 1.38 : n.kind === "brand" ? n.w / 2.5 : n.w / (n.aspect ?? 1.6));

const Cutout: React.FC<{ frame: number; n: Node; i: number; start: number }> = ({ frame, n, i, start }) => {
  if (frame < start) return null;
  const p = popIn(frame, start, 5);
  const wg = wiggle(frame, 200 + i, 0.8, 0.35);
  const h = boxH(n);
  const rot = (hash(i * 9.1) - 0.5) * (n.kind === "person" ? 12 : 9);
  const pad = n.kind === "logo" ? 0 : n.kind === "brand" ? 0 : i === 0 ? 5 : 3.5;
  return (
    <div
      style={{
        position: "absolute", left: n.x - n.w / 2, top: n.y - h / 2, width: n.w, height: h, padding: pad,
        background: n.kind === "brand" ? "#161517" : "#f8f7f3", boxShadow: "0 3px 7px rgba(40,30,40,0.28)",
        opacity: p.opacity, filter: p.blur > 0.05 ? `blur(${p.blur}px)` : undefined,
        transform: `translate(${wg.x}px, ${wg.y + p.dy}px) rotate(${rot + wg.r}deg) scale(${p.scale})`,
        display: "flex", alignItems: "center", justifyContent: "center",
      }}
    >
      {n.kind === "brand" ? (
        <div style={{ display: "flex", alignItems: "center", gap: n.w * 0.035 }}>
          <span style={{ fontFamily: "DArchivoX", fontWeight: 900, fontSize: n.w * 0.112, color: "#f4f3ef", lineHeight: 1 }}>RAWCANVAS</span>
          <span style={{ display: "inline-block", width: n.w * 0.028, height: n.w * 0.1, background: "#a6df1e", transform: "skewX(-27deg)" }} />
        </div>
      ) : (
        <Img src={staticFile(n.img!)} style={{ width: "100%", height: "100%", objectFit: "cover", display: "block" }} />
      )}
    </div>
  );
};

export const Network: React.FC<{ frame: number }> = ({ frame }) => {
  const t = clamp((frame - 64) / 53);
  const whip = easeInCubic((frame - 111) / 6); // fast camera whip out to the newspaper
  const whipIn = 1 - easeOutCubic((frame - 64) / 4.5); // still moving as it arrives from the kinetic shot
  const cx = 960 - 70 * easeInOutSine(t) + 900 * whip - 460 * whipIn;
  const cy = 540 - 55 * easeInOutSine(t) - 260 * whip - 20 * whipIn;
  const zoom = (1.26 - 0.26 * easeOutCubic(t * 1.15)) * (1 + 0.5 * whip) * (1 + 0.1 * whipIn);
  return (
    <AbsoluteFill style={{ backgroundColor: "#f6f4f6" }}>
      <Camera frame={frame} seed={23} cx={cx} cy={cy} zoom={zoom} rot={-2 * whip}>
        <Paper x={-900} y={-560} w={4000} h={2250} />
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          {EDGES.map(([a, b], k) => {
            const s0 = edgeStart(k);
            if (frame < s0) return null;
            const A = ALL[a], B = ALL[b];
            const p = easeOutCubic((frame - s0) / EDGE_DUR);
            const wa = wiggle(frame, 200 + a, 0.8, 0), wb = wiggle(frame, 200 + b, 0.8, 0);
            const x1 = A.x + wa.x, y1 = A.y + wa.y, x2 = B.x + wb.x, y2 = B.y + wb.y;
            return <line key={k} x1={x1} y1={y1} x2={x1 + (x2 - x1) * p} y2={y1 + (y2 - y1) * p} stroke="#58545b" strokeWidth={2.1} strokeOpacity={0.75} strokeLinecap="round" />;
          })}
          {EDGES.map(([a, b], k) => {
            const s0 = edgeStart(k) + EDGE_DUR + 2;
            if (frame < s0) return null;
            const from = depth[a] <= depth[b] ? ALL[a] : ALL[b], to = depth[a] <= depth[b] ? ALL[b] : ALL[a];
            const period = 16 + Math.round(hash(k * 5.5) * 8);
            const u = ((frame - s0) / period) % 1;
            const fade = Math.min(1, (frame - s0) / 4) * Math.sin(Math.PI * u);
            return <circle key={`p${k}`} cx={from.x + (to.x - from.x) * u} cy={from.y + (to.y - from.y) * u} r={4.6} fill="#46434a" opacity={0.85 * fade} />;
          })}
        </svg>
        {ALL.map((n, i) => <Cutout key={i} frame={frame} n={n} i={i} start={nodeStart(i)} />)}
        <div style={{ position: "absolute", left: 960 - wordWidth("Distribution", 112) / 2 - 36, top: 520, width: wordWidth("Distribution", 112) + 72, height: 140, background: "radial-gradient(closest-side, rgba(247,245,247,0.92), rgba(247,245,247,0))", opacity: frame >= T_WORD ? 1 : 0 }} />
        <Word frame={frame} text="Distribution" start={T_WORD} x={960 - wordWidth("Distribution", 112) / 2} baseline={632} size={112} seed={57} />
      </Camera>
    </AbsoluteFill>
  );
};
