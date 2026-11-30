import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Camera, Paper, Word } from "./Common";
import { clamp, easeInOutCubic, easeInOutSine, easeOutCubic, lerp, popIn, sec, wiggle, wordWidth } from "./fx";

// Beat D: "He sent so much traffic to these companies that their websites would literally crash."
// Reference 5.5-8.0 s: a pin rides a green line while words land along it, the spike, then the camera swoops down the
// plunge: the line drops, bends into a shallow diagonal towards "BLINK" (here CRASH), the pin settles part-way down.
// Ashton's face is the pin. The companies' logos land as the sites are named and fall away at "crash".
const PTS: [number, number][] = [
  [-100, 860], [200, 855], [380, 820], [540, 828], [720, 760], [880, 690], [1040, 655], [1200, 560], [1340, 450], [1470, 330], [1590, 200],
  [1672, 731], // the elbow (reference: 86% down the frame, 22% across)
  [2400, 1070], // shallow diagonal under the payoff word (~25 degrees)
];
const PEAK = 10;
const SEG = PTS.slice(1).map((p, i) => Math.hypot(p[0] - PTS[i][0], p[1] - PTS[i][1]));
const CUM = SEG.reduce<number[]>((a, l) => [...a, a[a.length - 1] + l], [0]);
const L_CLIMB = CUM[PEAK];
const at = (s: number): [number, number] => {
  const x = clamp(s, 0, CUM[CUM.length - 1]);
  let i = 0;
  while (i < SEG.length - 1 && CUM[i + 1] < x) i++;
  const u = (x - CUM[i]) / SEG[i];
  return [lerp(PTS[i][0], PTS[i + 1][0], u), lerp(PTS[i][1], PTS[i + 1][1], u)];
};
const KT = [7.1, 7.31, 7.76, 8.03, 8.5, 8.81, 9.4, 9.58, 9.95];
const KS = [0.02, 0.06, 0.2, 0.3, 0.45, 0.56, 0.76, 0.86, 1.0];
const KM = (() => {
  const n = KT.length, d = KT.slice(1).map((t, i) => (KS[i + 1] - KS[i]) / (t - KT[i]));
  return KT.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? 0 : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])));
})();
function climbFrac(t: number) {
  if (t <= KT[0]) return KS[0];
  if (t >= KT[KT.length - 1]) return 1;
  let i = 0;
  while (KT[i + 1] < t) i++;
  const h = KT[i + 1] - KT[i], u = (t - KT[i]) / h;
  const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2, h11 = u ** 3 - u ** 2;
  return h00 * KS[i] + h10 * h * KM[i] + h01 * KS[i + 1] + h11 * h * KM[i + 1];
}
// after the spike the pin slips 43% of the way down the plunge (like the reference) and stays there
const DROP_STOP = 0.43;
const pinS = (t: number) => climbFrac(t) * L_CLIMB + DROP_STOP * SEG[PEAK] * easeInOutCubic((t - 10.02) / 0.4);
const pinPos = (t: number) => at(pinS(t));
const peak = PTS[PEAK];
// final framing (matches the BLINK frame): pin at (330, 400) on screen, zoom 1.75
const FIN = { cx: 1985, cy: 508, zoom: 1.75 };
function camAt(t: number) {
  let fx = 0, fy = 0;
  for (let k = -4; k <= 4; k++) { const [x, y] = pinPos(Math.min(t, 9.98) + k * 0.045); fx += x; fy += y; }
  fx = fx / 9 + 250; fy = fy / 9 - 110;
  const open = easeInOutSine((t - 7.1) / 0.9);
  const fx2 = lerp(820, fx, open), fy2 = lerp(620, fy, open);
  const zClimb = lerp(1.05, 1.6, easeInOutSine((t - 7.1) / 2.85));
  const d = easeInOutCubic((t - 10.0) / 0.62);
  const hold = easeInOutSine((t - 10.62) / 1.15);
  const whipIn = 1 - easeOutCubic((t - 7.1) / 0.18); // arrive from the left, still moving (whip from the newspaper)
  const cx = lerp(fx2, FIN.cx, d) + 12 * hold - 560 * whipIn, cy = lerp(fy2, FIN.cy, d) + 8 * hold - 40 * whipIn;
  const zoom = lerp(zClimb, FIN.zoom, d) * (1 + 0.045 * hold) * (1 + 0.12 * whipIn);
  const rot = -3 * Math.sin(Math.PI * clamp((t - 10.0) / 0.7));
  return { cx, cy, zoom, rot };
}
const CLIMB_WORDS: [string, number][] = [["He", 7.31], ["sent", 7.44], ["so", 7.63], ["much", 7.76], ["traffic", 8.03], ["to", 8.38], ["these", 8.5], ["companies", 8.81], ["that", 9.3], ["their", 9.4]];

// words along the climb: placed where the pin is when they are spoken, but never on top of the previous word
const lineYAt = (x: number) => {
  for (let i = 0; i < PEAK; i++) if (x <= PTS[i + 1][0]) return lerp(PTS[i][1], PTS[i + 1][1], (x - PTS[i][0]) / (PTS[i + 1][0] - PTS[i][0]));
  return PTS[PEAK][1];
};
const CLIMB_LAYOUT = (() => {
  const out: { w: string; ts: number; x: number; y: number }[] = [];
  let end = -1e9;
  for (const [w, ts] of CLIMB_WORDS) {
    const x = Math.max(pinPos(ts)[0] - 36, end + 16);
    out.push({ w, ts, x, y: lineYAt(x + 20) - 64 });
    end = x + wordWidth(w, 62);
  }
  return out;
})();

// logo cards: land as "their websites" is said, crash (fall + tumble) on "crash"
type Logo = { x: number; y: number; rot: number; node: React.ReactNode };
const LOGOS: Logo[] = [
  { x: 1170, y: 868, rot: -5, node: (<><Img src={staticFile("dist/img/padmapper_frog.png")} style={{ width: 86, height: 86 }} /><span style={{ fontFamily: "DNunito", fontWeight: 800, fontSize: 46, color: "#2c3740" }}>PadMapper</span></>) },
  { x: 1560, y: 850, rot: 4, node: <Img src={staticFile("dist/img/community_logo.svg")} style={{ width: 290, height: 43 }} /> },
  { x: 1370, y: 985, rot: -2.5, node: <Img src={staticFile("dist/img/flipboard_logo.png")} style={{ width: 300, height: 60 }} /> },
  { x: 1735, y: 965, rot: 5.5, node: <Img src={staticFile("dist/img/foursquare_logo.svg")} style={{ width: 280, height: 34 }} /> },
  { x: 990, y: 1000, rot: -6.5, node: (<><Img src={staticFile("dist/img/grumo_monster.png")} style={{ width: 82, height: 80 }} /><span style={{ fontFamily: "DArimo", fontWeight: 700, fontSize: 40, color: "#1d1c1f", letterSpacing: "-0.03em" }}>Grumo Media</span></>) },
];
const LOGO_IN = 9.5, LOGO_FALL = 10.71;
const Card: React.FC<{ frame: number; i: number; L: Logo }> = ({ frame, i, L }) => {
  const start = sec(LOGO_IN + i * 0.07), fall = sec(LOGO_FALL + [0, 0.06, 0.03, 0.09, 0.12][i]);
  if (frame < start) return null;
  const p = popIn(frame, start, 5);
  const wg = wiggle(frame, 500 + i, 1.0, 0.3);
  const ft = Math.max(0, (frame - fall) / 30);
  const dir = i % 2 ? 1 : -1;
  const fy = 0.5 * 6200 * ft * ft - 260 * ft * (ft < 0.08 ? 1 : 0), fx = dir * 120 * ft, fr = dir * (95 * ft * ft + 20 * ft);
  return (
    <div style={{ position: "absolute", left: L.x, top: L.y, opacity: p.opacity, filter: p.blur > 0.05 ? `blur(${p.blur}px)` : undefined, transform: `translate(-50%, -50%) translate(${wg.x + fx}px, ${wg.y + p.dy + fy}px) rotate(${L.rot + wg.r + fr}deg) scale(${p.scale})` }}>
      <div style={{ background: "#fbfbfa", borderRadius: 14, boxShadow: "0 8px 18px rgba(40,30,40,0.22), 0 1px 3px rgba(40,30,40,0.25)", padding: "18px 26px", display: "flex", alignItems: "center", gap: 14, whiteSpace: "nowrap" }}>{L.node}</div>
    </div>
  );
};

export const Graph: React.FC<{ frame: number }> = ({ frame }) => {
  const t = frame / 30;
  const cam = camAt(t);
  const [px, py] = pinPos(t);
  const red = easeInOutSine((t - 10.05) / 0.25);
  const g0 = [125, 182, 80], r0 = [214, 79, 83];
  const col = `rgb(${g0.map((c, i) => Math.round(lerp(c, r0[i], red))).join(",")})`;
  const path = PTS.map((p, i) => `${i ? "L" : "M"}${p[0]} ${p[1]}`).join(" ");
  const pinW = wiggle(frame, 301, 0.8, 0.5);
  const crashStart = sec(10.71);
  const flick = [1, 0.55, 0, 1, 0.22, 0.6, 1];
  const crashOp = frame < crashStart ? 0 : flick[Math.min(flick.length - 1, Math.floor(frame - crashStart))];
  const par = { x: -(cam.cx - 1500) * 0.08, y: -(cam.cy - 500) * 0.08 };
  return (
    <AbsoluteFill style={{ backgroundColor: "#ecebed" }}>
      <Camera frame={frame} seed={77} cx={cam.cx} cy={cam.cy} zoom={cam.zoom} rot={cam.rot}>
        <Paper x={-1300} y={-800} w={4800} h={2700} tint="rgba(238,236,239,1)" />
        <svg width={1} height={1} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <line x1={-160} y1={0} x2={-160} y2={960} stroke="#b9b5bb" strokeWidth={5} strokeLinecap="round" />
          <line x1={-160} y1={960} x2={1500} y2={960} stroke="#cdc9cf" strokeWidth={3} strokeLinecap="round" />
          <path d={path} fill="none" stroke={col} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" />
        </svg>
        {CLIMB_LAYOUT.map(({ w, ts, x, y }, i) => <Word key={i} frame={frame} text={w} start={sec(ts)} x={x} baseline={y} size={62} seed={400 + i} />)}
        {/* like "spike" in the reference: sits on the peak level and leaves through the top as the camera drops */}
        <Word frame={frame} text="websites" start={sec(9.58)} x={peak[0] + 62} baseline={peak[1] - 8} size={150} seed={420} />
        <Word frame={frame} text="would" start={sec(10.07)} x={1792} baseline={358} size={74} seed={421} />
        <Word frame={frame} text="literally" start={sec(10.31)} x={2064} baseline={428} size={74} seed={422} />
        <Word frame={frame} text="CRASH" start={crashStart} x={1952} baseline={619} size={160} color="#d64f53" seed={423} opacityMul={crashOp} />
        <div style={{ position: "absolute", left: px - 56, top: py - 56, width: 112, height: 112, borderRadius: "50%", background: "#fdfdfc", boxShadow: "0 6px 14px rgba(30,20,30,0.30), 0 1px 3px rgba(30,20,30,0.3)", transform: `translate(${pinW.x}px, ${pinW.y}px) rotate(${pinW.r}deg)` }}>
          <Img src={staticFile("dist/img/pin_face.jpg")} style={{ position: "absolute", left: 8, top: 8, width: 96, height: 96, borderRadius: "50%", objectFit: "cover", filter: "saturate(0.8)" }} />
        </div>
      </Camera>
      <AbsoluteFill style={{ transform: `translate(${par.x}px, ${par.y}px)` }}>
        {LOGOS.map((L, i) => <Card key={i} frame={frame} i={i} L={L} />)}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
