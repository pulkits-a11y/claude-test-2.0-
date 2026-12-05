import { continueRender, delayRender, staticFile } from "remotion";

// Satoshi Medium (Indian Type Foundry, free under the ITF Free Font License), the reel's typeface.
// Not redistributed in the repo: put Satoshi-Medium.woff2 from fontshare.com/fonts/satoshi in public/buffett2/fonts/.
export const SATOSHI = "Satoshi BV2";

const handle = delayRender("Loading Satoshi");
const face = new FontFace(SATOSHI, `url(${staticFile("buffett2/fonts/Satoshi-Medium.woff2")}) format("woff2")`, { weight: "500" });
face
  .load()
  .then(() => {
    document.fonts.add(face);
    continueRender(handle);
  })
  .catch((e) => {
    console.error(e);
    continueRender(handle);
  });
