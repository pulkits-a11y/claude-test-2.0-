import React from "react";
import { AbsoluteFill } from "remotion";
import { Camera, Paper, Word } from "./Common";
import { INK, clamp, easeInCubic, easeInOutSine, easeOutCubic, sec, wiggle, wordWidth } from "./fx";

// Beat A: "but he wasn't just bringing money," -- reference 3.4-4.2 s ("it fools you into thinking" + doodle icon):
// one centred line that grows word by word and re-centres, then a hand-drawn icon strokes on.
const SIZE = 100; // the reference's kinetic line is ~115 px on screen at 1080p
const BASELINE = 566;
const LINE_CX = 1030; // line centre (world); the camera drifts right through the beat, so this keeps it balanced on screen
const WORDS: [string, number][] = [["but", 0.36], ["he", 0.49], ["wasn't", 0.62], ["just", 0.8], ["bringing", 1.15], ["money", 1.41]];
const ICON_T = 1.5;
const ICON_SCALE = 0.92;
const ICON_W = 192;
const GAP = wordWidth(" ", SIZE);

function lineLayout(frame: number) {
  const items = WORDS.map(([w, t]) => ({ w: wordWidth(w, SIZE), t: sec(t) }));
  items.push({ w: ICON_W, t: sec(ICON_T) });
  const xs: number[] = [];
  let acc = 0;
  items.forEach((it, i) => {
    xs.push(acc);
    acc += it.w + (i < items.length - 1 ? GAP : 0);
  });
  const widthUpTo = (k: number) => (k <= 0 ? 0 : xs[k - 1] + items[k - 1].w);
  let offset = -widthUpTo(1) / 2;
  for (let k = 1; k < items.length; k++) {
    if (frame >= items[k].t) offset = -widthUpTo(k) / 2 + (-widthUpTo(k + 1) / 2 + widthUpTo(k) / 2) * easeOutCubic((frame - items[k].t) / 6);
  }
  return { xs, offset };
}

const PATHS = [
  "M16 36 C 62 28, 118 24, 172 30 C 176 60, 178 90, 175 118 C 120 125, 66 127, 20 121 C 15 93, 13 64, 16 36 Z",
  "M30 48 C 70 43, 120 40, 160 44 C 162 66, 163 88, 161 108 C 120 112, 72 113, 33 109 C 30 89, 29 68, 30 48 Z",
  "M114 60 C 106 53, 88 56, 89 66 C 90 76, 113 74, 113 86 C 113 98, 92 99, 85 91",
  "M100 50 L 100 104",
  "M186 22 L 200 8",
  "M193 46 L 213 40",
  "M170 10 L 172 -8",
];
const Doodle: React.FC<{ frame: number; start: number; x: number; y: number }> = ({ frame, start, x, y }) => {
  const w = wiggle(frame, 91, 0.7, 0.4);
  return (
    <svg width={230 * ICON_SCALE} height={160 * ICON_SCALE} viewBox="-10 -20 230 160" style={{ position: "absolute", left: x, top: y, overflow: "visible", transform: `translate(${w.x}px, ${w.y}px) rotate(${-6 + w.r}deg)` }}>
      {PATHS.map((d, i) => {
        const p = clamp((frame - start - i * 1.6) / 7);
        return <path key={i} d={d} pathLength={1} fill="none" stroke={INK} strokeWidth={6.5} strokeLinecap="round" strokeLinejoin="round" strokeDasharray={1} strokeDashoffset={1 - easeOutCubic(p)} opacity={p > 0 ? 1 : 0} />;
      })}
    </svg>
  );
};

export const Kinetic: React.FC<{ frame: number }> = ({ frame }) => {
  const t = clamp(frame / 64);
  const lay = lineLayout(frame);
  return (
    <AbsoluteFill style={{ backgroundColor: "#f6f4f6" }}>
      <Camera frame={frame} seed={11} cx={960 + 150 * easeInOutSine(t) + 480 * easeInCubic((frame - 59.5) / 4.5)} cy={540 + 10 * t - 24 * easeInCubic((frame - 59.5) / 4.5)} zoom={(1.05 - 0.07 * easeInOutSine(t)) * (1 + 0.12 * easeInCubic((frame - 59.5) / 4.5))}>
        <Paper x={-420} y={-240} w={2760} h={1553} />
        {WORDS.map(([w, ts], wi) => (
          <Word key={wi} frame={frame} text={w} start={sec(ts)} x={LINE_CX + lay.offset + lay.xs[wi]} baseline={BASELINE} size={SIZE} seed={wi + 1} />
        ))}
        <Doodle frame={frame} start={sec(ICON_T)} x={LINE_CX + lay.offset + lay.xs[WORDS.length] - 2} y={BASELINE - 123} />
      </Camera>
    </AbsoluteFill>
  );
};
