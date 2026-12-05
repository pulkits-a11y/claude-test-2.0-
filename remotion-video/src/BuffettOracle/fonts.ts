import { continueRender, delayRender, staticFile } from "remotion";

// Local copies of the two Google fonts (public/buffett/fonts): the render browser cannot reach Google Fonts here.
export const GLOW_FONT = "BONunito"; // Nunito Black: the reel's heavy rounded caption face
export const UI_FONT = "BOInter"; // Inter: the small label above the card (800) and the stage label (500 / 800)

const handle = delayRender("Loading BuffettOracle fonts");
Promise.all(
  [
    [GLOW_FONT, "Nunito-900.woff2", "900"],
    [UI_FONT, "Inter-800.woff2", "800"],
    [UI_FONT, "Inter-500.woff2", "500"],
  ].map(([family, file, weight]) => {
    const face = new FontFace(family, `url(${staticFile(`buffett/fonts/${file}`)}) format("woff2")`, { weight });
    return face.load().then(() => document.fonts.add(face));
  }),
)
  .then(() => continueRender(handle))
  .catch((e) => {
    console.error(e);
    continueRender(handle);
  });
