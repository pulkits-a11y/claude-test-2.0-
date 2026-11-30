import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Camera, Paper, Word } from "./Common";
import { clamp, easeInOutCubic, easeInOutSine, lerp, popIn, sec, wiggle } from "./fx";

// Beat D: "He sent so much traffic to these companies that their websites would literally crash."
// Reference 5.5-8.0 s: a pin rides a green line, words land along it, the spike, then the line plunges red + "BLINK" flicker.
// Here the pin is Ashton's face; PadMapper and Community cards ride in the foreground and fall when the sites crash.
const PTS: [number, number][] = [
  [-100, 860], [200, 855], [380, 820], [540, 828], [720, 760], [880, 690], [1040, 655], [1200, 560], [1340, 450], [1470, 330], [1590, 200],
  [1610, 1350], [1900, 1440],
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
// pin progress keyframes (seconds -> fraction of the climb), monotone cubic so the speed stays smooth
const KT = [7.1, 7.31, 7.76, 8.03, 8.5, 8.81, 9.4, 9.58, 9.95];
const KS = [0.02, 0.06, 0.2, 0.3, 0.45, 0.56, 0.76, 0.86, 1.0];
const KM = (() => {
  const n = KT.length, d = KT.slice(1).map((t, i) => (KS[i + 1] - KS[i]) / (t - KT[i]));
  return KT.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? 0 : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i])));
})();
function pinFrac(t: number) {
  if (t <= KT[0]) return KS[0];
  if (t >= KT[KT.length - 1]) return 1;
  let i = 0;
  while (KT[i + 1] < t) i++;
  const h = KT[i + 1] - KT[i], u = (t - KT[i]) / h;
  const h00 = 2 * u ** 3 - 3 * u ** 2 + 1, h10 = u ** 3 - 2 * u ** 2 + u, h01 = -2 * u ** 3 + 3 * u ** 2, h11 = u ** 3 - u ** 2;
  return h00 * KS[i] + h10 * h * KM[i] + h01 * KS[i + 1] + h11 * h * KM[i + 1];
}
const pinPos = (t: number) => at(pinFrac(t) * L_CLIMB);
const peak = PTS[PEAK];
// camera: wide at first, then follows the pin (smoothed) up the climb, pans down the plunge and settles on the crash
function camAt(t: number) {
  let fx = 0, fy = 0;
  for (let k = -4; k <= 4; k++) { const [x, y] = pinPos(t + k * 0.045); fx += x; fy += y; }
  fx = fx / 9 + 250; fy = fy / 9 - 110;
  const open = easeInOutSine((t - 7.1) / 0.9); // ease from the wide opening framing into the follow
  const fx2 = lerp(820, fx, open), fy2 = lerp(620, fy, open);
  const zClimb = lerp(0.92, 1.14, easeInOutSine((t - 7.1) / 2.85));
  const d = easeInOutCubic((t - 10.0) / 0.62);
  const hold = easeInOutSine((t - 10.62) / 1.15);
  const cx = lerp(fx2, peak[0] + 300, d) + 20 * hold, cy = lerp(fy2, peak[1] + 400, d) + 24 * hold;
  const zoom = lerp(zClimb, 1.3, d) * (1 + 0.03 * hold);
  const rot = -3 * Math.sin(Math.PI * clamp((t - 10.0) / 0.7));
  return { cx, cy, zoom, rot };
}
const SMALL = 50;
const CLIMB_WORDS: [string, number][] = [["He", 7.31], ["sent", 7.44], ["so", 7.63], ["much", 7.76], ["traffic", 8.03], ["to", 8.38], ["these", 8.5], ["companies", 8.81], ["that", 9.3], ["their", 9.4]];

const Card: React.FC<{ frame: number; start: number; fall: number; x: number; y: number; rot: number; seed: number; children: React.ReactNode }> = ({ frame, start, fall, x, y, rot, seed, children }) => {
  if (frame < start) return null;
  const p = popIn(frame, start, 5);
  const wg = wiggle(frame, seed, 1.0, 0.3);
  const ft = Math.max(0, (frame - fall) / 30);
  const fy = 0.5 * 5200 * ft * ft, fr = (seed % 2 ? 1 : -1) * 70 * ft * ft + (seed % 2 ? 8 : -6) * ft;
  return (
    <div style={{ position: "absolute", left: x, top: y, opacity: p.opacity, filter: p.blur > 0.05 ? `blur(${p.blur}px)` : undefined, transform: `translate(${wg.x}px, ${wg.y + p.dy + fy}px) rotate(${rot + wg.r + fr}deg) scale(${p.scale})`, transformOrigin: "50% 50%" }}>
      <div style={{ background: "#fbfbfa", borderRadius: 16, boxShadow: "0 8px 18px rgba(40,30,40,0.22), 0 1px 3px rgba(40,30,40,0.25)", padding: "20px 30px", display: "flex", alignItems: "center", gap: 16 }}>
        {children}
      </div>
    </div>
  );
};

export const Graph: React.FC<{ frame: number }> = ({ frame }) => {
  const t = frame / 30;
  const cam = camAt(t);
  const [px, py] = pinPos(t);
  const red = easeInOutSine((t - 10.05) / 0.25);
  const g0 = [125, 182, 80], r0 = [214, 79, 83]; // green -> red as the line plunges
  const col = `rgb(${g0.map((c, i) => Math.round(lerp(c, r0[i], red))).join(",")})`;
  const path = PTS.map((p, i) => `${i ? "L" : "M"}${p[0]} ${p[1]}`).join(" ");
  const pinW = wiggle(frame, 301, 0.8, 0.5);
  const crashStart = sec(10.71);
  const flick = [1, 0.55, 0, 1, 0.22, 0.6, 1];
  const crashOp = frame < crashStart ? 0 : flick[Math.min(flick.length - 1, Math.floor(frame - crashStart))];
  // foreground parallax for the logo cards (they sit nearer the lens than the chart)
  const par = { x: -(cam.cx - 1100) * 0.1, y: -(cam.cy - 500) * 0.1 };
  return (
    <AbsoluteFill style={{ backgroundColor: "#ecebed" }}>
      <Camera frame={frame} seed={77} cx={cam.cx} cy={cam.cy} zoom={cam.zoom} rot={cam.rot}>
        <Paper x={-1100} y={-700} w={4400} h={2475} tint="rgba(238,236,239,1)" />
        <svg width={1} height={1} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <line x1={-160} y1={0} x2={-160} y2={960} stroke="#b9b5bb" strokeWidth={5} strokeLinecap="round" />
          <line x1={-160} y1={960} x2={2100} y2={960} stroke="#cdc9cf" strokeWidth={3} strokeLinecap="round" />
          <path d={path} fill="none" stroke={col} strokeWidth={5} strokeLinejoin="round" strokeLinecap="round" />
        </svg>
        {CLIMB_WORDS.map(([w, ts], i) => {
          const [wx, wy] = pinPos(ts);
          return <Word key={i} frame={frame} text={w} start={sec(ts)} x={wx - 30} baseline={wy - 56} size={SMALL} seed={400 + i} />;
        })}
        <Word frame={frame} text="websites" start={sec(9.58)} x={peak[0] + 50} baseline={peak[1] + 40} size={104} seed={420} />
        <Word frame={frame} text="would" start={sec(10.07)} x={peak[0] + 64} baseline={peak[1] + 330} size={SMALL + 4} seed={421} />
        <Word frame={frame} text="literally" start={sec(10.31)} x={peak[0] + 200} baseline={peak[1] + 400} size={SMALL + 4} seed={422} />
        <Word frame={frame} text="CRASH" start={crashStart} x={peak[0] + 96} baseline={peak[1] + 590} size={200} color="#d64f53" seed={423} opacityMul={crashOp} />
        <div style={{ position: "absolute", left: px - 56, top: py - 56, width: 112, height: 112, borderRadius: "50%", background: "#fdfdfc", boxShadow: "0 6px 14px rgba(30,20,30,0.30), 0 1px 3px rgba(30,20,30,0.3)", transform: `translate(${pinW.x}px, ${pinW.y}px) rotate(${pinW.r}deg)` }}>
          <Img src={staticFile("dist/img/pin_face.jpg")} style={{ position: "absolute", left: 8, top: 8, width: 96, height: 96, borderRadius: "50%", objectFit: "cover", filter: "saturate(0.8)" }} />
        </div>
      </Camera>
      <AbsoluteFill style={{ transform: `translate(${par.x}px, ${par.y}px)` }}>
        <Card frame={frame} start={sec(8.5)} fall={sec(10.71)} x={1180} y={820} rot={-4} seed={501}>
          <Img src={staticFile("dist/img/padmapper_frog.png")} style={{ width: 92, height: 92 }} />
          <span style={{ fontFamily: "DNunito", fontWeight: 800, fontSize: 50, color: "#2c3740", letterSpacing: "-0.01em" }}>PadMapper</span>
        </Card>
        <Card frame={frame} start={sec(8.81)} fall={sec(10.78)} x={1500} y={940} rot={3.5} seed={502}>
          <Img src={staticFile("dist/img/community_logo.svg")} style={{ width: 300, height: 44 }} />
        </Card>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
