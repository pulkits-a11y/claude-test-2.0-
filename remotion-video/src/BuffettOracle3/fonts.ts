import { continueRender, delayRender, staticFile } from "remotion";

// Local copies in public/buffett_oracle3/fonts (both SIL Open Font License, texts alongside):
//   Instrument Serif Italic: the reels' glowing italic serif ("Ari Rastegar", "tonight", "Tomorrow")
//   Instrument Serif (upright): the article cutting and the "$150 billion" countdown
//   Inter Display Light / Regular / Medium / Bold: their grotesks (the small subtitles, the typed red words and the
//   article, the big red word, "If I died")
export const SERIF = "O3Serif";
export const SANS = "O3Inter";
export const SERIF_UP = "O3SerifUp";

const faces: [string, string, string, string][] = [
  [SERIF, "InstrumentSerif-Italic.woff2", "woff2", "400"],
  [SERIF_UP, "InstrumentSerif-Regular.woff2", "woff2", "400"],
  [SANS, "InterDisplay-Light.otf", "opentype", "300"],
  [SANS, "InterDisplay-Regular.otf", "opentype", "400"],
  [SANS, "InterDisplay-Medium.otf", "opentype", "500"],
  [SANS, "InterDisplay-Bold.otf", "opentype", "700"],
];

const handle = delayRender("Loading BuffettOracle3 fonts");
Promise.all(
  faces.map(([family, file, format, weight]) => {
    const face = new FontFace(family, `url(${staticFile(`buffett_oracle3/fonts/${file}`)}) format("${format}")`, {
      weight,
      style: family === SERIF ? "italic" : "normal",
    });
    return face.load().then(() => document.fonts.add(face));
  }),
)
  .then(() => continueRender(handle))
  .catch((e) => {
    console.error(e);
    continueRender(handle);
  });
