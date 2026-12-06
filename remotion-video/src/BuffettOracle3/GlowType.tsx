import React from "react";
import { SANS } from "./fonts";
import type { TitleLayer } from "./Title";

// The words' animation, "greatest"'s for "was the", "greatest" and "The Oracle of Omaha" (reel DgfQe49vPsF's sweep over
// its "2020"):
// a word comes on whole on its frame in the voice, its letters going white-hot two at a time from the left, all of them
// hot for `hold` frames, then plain white again two at a time from the left (the last pair a frame longer).
// Inter Display Medium, tracking -0.04 em, as "greatest". A line is laid out whole, so each word sits where it ends up
// from its first frame and nothing moves as the line fills.
// layer "mask": the hot letters red and the plain ones green, for scripts/oracle3/post_oracle3.py to draw (the plain
// ones flat white, the hot ones burning with a wide mottled halo); "photo": nothing; "full" (Studio): white, with a CSS
// glow on the hot letters
export type GlowWord = { text: string; at: number; hold?: number };

export const HOLD = 3; // "greatest"'s: its white flash (49-51)

// is letter i of an n-letter word white-hot, k frames after the word came on?
export const hotLetter = (i: number, n: number, k: number, hold = HOLD) => {
  const sweep = Math.ceil(n / 2);
  if (k < 0) return false;
  if (k < sweep) return i < 2 * (k + 1);
  if (k < sweep + hold) return true;
  const fronts: number[] = [];
  for (let c = 2; c < n; c += 2) fronts.push(c);
  if (!fronts.length) fronts.push(n - 1);
  fronts.push(fronts[fronts.length - 1]);
  const j = k - sweep - hold;
  return j < fronts.length && i >= fronts[j];
};

// the Studio preview's stand-in for the post glow
const HOT_CSS = "0 0 6px #fff, 0 0 18px rgba(255,255,255,0.9), 0 0 50px rgba(255,255,255,0.7), 0 0 120px rgba(255,255,255,0.5)";

// a line of words centred on x with its baseline at base (Inter's baseline sits 0.864 em down a one-em line box)
export const GlowLine: React.FC<{ words: GlowWord[]; f: number; layer: TitleLayer; size: number; base: number; x?: number }> = ({
  words,
  f,
  layer,
  size,
  base,
  x = 960,
}) => {
  if (layer === "photo" || f < words[0].at) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: x - 1920,
        width: 3840,
        top: base - size * 0.864,
        textAlign: "center",
        fontFamily: SANS,
        fontWeight: 500,
        fontSize: size,
        lineHeight: 1,
        letterSpacing: "-0.04em",
        whiteSpace: "pre",
      }}
    >
      {words.map((w, wi) => (
        <React.Fragment key={w.text + wi}>
          {wi ? " " : ""}
          {w.text.split("").map((c, i) => {
            const on = f >= w.at;
            const hot = on && hotLetter(i, w.text.length, f - w.at, w.hold);
            const color = !on ? "transparent" : layer === "mask" ? (hot ? "#ff0000" : "#00ff00") : "#fff";
            return (
              <span key={i} style={{ color, textShadow: layer === "full" && hot ? HOT_CSS : undefined }}>
                {c}
              </span>
            );
          })}
        </React.Fragment>
      ))}
    </div>
  );
};
