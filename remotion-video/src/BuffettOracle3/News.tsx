import React from "react";
import { AbsoluteFill } from "remotion";
import { SANS } from "./fonts";
import { NEWS_START, frameOf, table } from "./timing";

// 99-110 after "of all time": reel DgfQe49vPsF's article cutout (its 43-65, two of its frames to one of ours, so it
// settles before "The Oracle of Omaha"), with the BBC's obituary of Buffett ("Warren Buffett: 'The world's greatest
// investor' who pledged to give his fortune away", Tim Bowler, BBC News): a light grey page of big black type
// drifting left and settling (an ease-out, 665 px), a blue highlight stretching over "investors of all time", the
// first two frames out of focus. Measured on the reel at 720p,
// scaled 1.5x: the highlight's left edge (fixed to the page) and its width each frame; type ~120 px with lines every
// 168.75 px, the highlighted line's baseline at 556; page #e5e5e5, ink (20,14,24), highlight #133FD5 with white type.
// Lines above and below run off both sides of the frame, like the reel's: the end of the first paragraph, a blank
// line, then the second (and the third run on after it).
const BOX_L = [746, 687, 632, 584, 542, 506, 474, 447, 423, 403, 385, 369, 356, 345, 335, 327, 320, 315, 310, 307, 305, 304, 303];
const BOX_W = [252, 321, 390, 445, 495, 540, 576, 610, 639, 665, 686, 707, 723, 735, 749, 759, 768, 774, 782, 786, 789, 791, 793];
const PAD = 16;
const SIZE = 120;
const INK = "rgb(20,14,24)";
const BLUE = "#133FD5";
const PITCH = 168.75;
const BASE_C = 556;

// each line: the text left of the page's anchor (the highlight's start) and the text right of it
const LINES: { base: number; before: string; after: string }[] = [
  { base: BASE_C - 3 * PITCH, before: "magnate and philanthropist Warren Buffett, who has died", after: " at the age of 96, was often described as the" },
  { base: BASE_C + PITCH, before: "Born in 1930, he started his investment career at an", after: " early age, buying his first shares aged just 11 and" },
  { base: BASE_C + 2 * PITCH, before: "filing his first tax return aged 13. He never looked back.", after: " When he retired in 2026, he was worth $144.6bn" },
  { base: BASE_C + 3 * PITCH, before: "(£108bn), according to the US magazine Forbes. Based in his", after: " hometown of Omaha, Nebraska, Buffett built a huge" },
];
const LINE_B = "as the world's greatest money-maker."; // the paragraph's last line, ending just inside the left edge at first
const B_END = 1055; // px left of the anchor
const C_BEFORE = "He was certainly one of the most successful ";
const PHRASE = "investors of all time";
const C_AFTER = " and one of the planet's richest people.";

const type: React.CSSProperties = {
  fontFamily: SANS,
  fontWeight: 400,
  fontSize: SIZE,
  lineHeight: 1,
  letterSpacing: "-0.015em",
  whiteSpace: "pre",
  color: INK,
};
const top = (base: number) => base - SIZE * 0.864;

export const News: React.FC<{ t: number }> = ({ t }) => {
  const f = frameOf(t);
  const r = 43 + 2 * (t - NEWS_START); // the reel's frame
  const x = table(BOX_L, 43, r) * 1.5 + PAD; // the anchor on screen
  const grow = table(BOX_W, 43, r) / 793; // how much of the phrase the highlight covers (793 at the end)
  const blur = f <= NEWS_START ? 5 : f === NEWS_START + 1 ? 2.5 : 0;
  return (
    <AbsoluteFill style={{ backgroundColor: "#e5e5e5", overflow: "hidden" }}>
      <AbsoluteFill style={{ filter: blur ? `blur(${blur}px)` : undefined }}>
        {LINES.map((l, i) => (
          <div key={i} style={{ position: "absolute", left: x, top: top(l.base), ...type }}>
            <span style={{ position: "absolute", right: "100%", top: 0 }}>{l.before}</span>
            {l.after}
          </div>
        ))}
        <div style={{ position: "absolute", left: x - B_END, top: top(BASE_C - 2 * PITCH), ...type }}>
          <span style={{ position: "absolute", right: "100%", top: 0 }}>{LINE_B}</span>
        </div>
        <div style={{ position: "absolute", left: x, top: top(BASE_C), ...type }}>
          <span style={{ position: "absolute", right: "100%", top: 0 }}>{C_BEFORE}</span>
          <span style={{ position: "relative", display: "inline-block" }}>
            {PHRASE}
            {/* the highlight: 433-585 on the frame, from PAD before the phrase over `grow` of it and its padding */}
            <span
              style={{
                position: "absolute",
                left: -PAD,
                top: 433 - top(BASE_C),
                height: 152,
                width: `calc((100% + ${2 * PAD}px) * ${grow.toFixed(4)})`,
                background: BLUE,
                overflow: "hidden",
              }}
            >
              <span style={{ position: "absolute", left: PAD, top: top(BASE_C) - 433, color: "#fff" }}>{PHRASE}</span>
            </span>
          </span>
          {C_AFTER}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
