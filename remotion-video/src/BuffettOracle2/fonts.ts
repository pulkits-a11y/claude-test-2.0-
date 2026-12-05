import { continueRender, delayRender, staticFile } from "remotion";

// Inter Display Bold (SIL Open Font License), a local copy in public/buffett_oracle2/fonts: the reel's small black
// captions over the card ("Do we", "In a Politics of"). The big display type is drawn as images (Type.tsx).
export const CAPTION_FONT = "OR2InterDisplay";

const handle = delayRender("Loading BuffettOracle2 fonts");
const face = new FontFace(CAPTION_FONT, `url(${staticFile("buffett_oracle2/fonts/InterDisplay-Bold.otf")}) format("opentype")`, { weight: "700" });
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
