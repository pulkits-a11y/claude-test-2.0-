import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { Camera } from "./Common";
import { clamp, easeInCubic, easeInOutCubic, easeInOutSine, easeInQuad, easeOutCubic, lerp, sec, wiggle } from "./fx";

// Beat C: "He was the first person on Twitter to hit a million followers." -- reference 0-2 s (METROMEDIA TIMES):
// papers drop onto a wooden desk, slow push-in, a red marker sweeps the headline as it is read, a focus-pull cut closer.
const INKP = "#1d1b1c";
const SERIF = "DTinos";
const HL_RED = "#d8434b";

// red marker highlight: white-on-red copy of the words, wiped left -> right over the base text
const HL: React.FC<{ p: number; children: string }> = ({ p, children }) => (
  <span style={{ position: "relative", display: "inline-block", whiteSpace: "pre" }}>
    {children}
    {p > 0 ? (
      <span style={{ position: "absolute", left: "-0.09em", top: "-0.03em", padding: "0.03em 0.09em", background: HL_RED, color: "#fbf6f1", whiteSpace: "pre", clipPath: `inset(0 ${(1 - p) * 100}% 0 0)` }}>
        {children}
      </span>
    ) : null}
  </span>
);

const BODY1 =
  "Actor and tech enthusiast Ashton Kutcher has become the first person to reach 1 million followers on Twitter, marking a historic moment in the social media platform's growing journey. Known for his roles on screen and his keen interest in technology, Kutcher's rapid rise on Twitter has highlighted the platform's massive appeal and the power of personal branding in the digital age.";
const BODY2 =
  "The milestone, achieved on Wednesday, comes as Twitter continues to see exponential growth, with more users turning to the platform to follow their favourite personalities, ideas and brands. Kutcher's achievement sets a new benchmark, and signals the increasing influence of social media in global culture.";
const BODY3 =
  "Kutcher had challenged CNN's breaking-news account to a race to the milestone and turned the contest into a charity drive, pledging bed nets for malaria prevention. Fans rallied overnight as the two accounts traded the lead. The final count came in just after midnight, with Kutcher ahead by a few thousand followers. Media analysts say the race shows how quickly a single personality can now gather an audience larger than a newsroom's. Twitter, which counted only a few million users a year ago, has seen sign-ups surge since celebrities began posting directly to fans.";

const Rule: React.FC<{ t?: number; mt?: number; mb?: number; double?: boolean }> = ({ t = 1.4, mt = 0, mb = 0, double }) => (
  <div style={{ marginTop: mt, marginBottom: mb }}>
    <div style={{ height: t, background: INKP, opacity: 0.85 }} />
    {double ? <div style={{ height: 1, background: INKP, opacity: 0.85, marginTop: 3 }} /> : null}
  </div>
);

export const HeroPage: React.FC<{ hl: { first: number; twitter: number; million: number; followers: number } }> = ({ hl }) => (
  <div style={{ position: "relative", width: 980, height: 1420, overflow: "hidden", color: INKP, fontFamily: SERIF }}>
    <Img src={staticFile("dist/tex/newsprint.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
    <div style={{ position: "absolute", inset: 0, padding: "34px 40px" }}>
      <Rule t={1.2} />
      <div style={{ display: "flex", justifyContent: "center", alignItems: "center", marginTop: 22, height: 78 }}>
        <span style={{ fontFamily: "DArchivoX", fontWeight: 900, fontSize: 72, letterSpacing: "-0.01em", lineHeight: 1 }}>RAWCANVAS</span>
        <span style={{ display: "inline-block", width: 21, height: 66, marginLeft: 16, background: "#a6df1e", transform: "skewX(-27deg)" }} />
      </div>
      <div style={{ position: "relative", height: 74, marginTop: 6 }}>
        <div style={{ position: "absolute", left: 0, right: 0, top: 18, display: "flex", alignItems: "center", gap: 14 }}>
          <div style={{ flex: 1, height: 1.2, background: INKP }} />
          <span style={{ fontWeight: 700, fontSize: 27, letterSpacing: "0.3em", lineHeight: 1 }}>THE MEDIA TIMES</span>
          <div style={{ flex: 1, height: 1.2, background: INKP }} />
        </div>
        <span style={{ position: "absolute", right: 4, top: -8, fontSize: 17 }}>Apr 16, 2009</span>
        <span style={{ position: "absolute", left: 4, top: 46, fontSize: 17 }}>Vol. 01, No. 142</span>
        <span style={{ position: "absolute", left: 0, right: 0, top: 44, textAlign: "center", fontSize: 14.5, letterSpacing: "0.12em" }}>TECH &#8226; CULTURE &#8226; BUSINESS &#8226; MEDIA</span>
      </div>
      <Rule t={2.2} mt={8} double />
      <div style={{ display: "flex", gap: 24, marginTop: 22 }}>
        <div style={{ width: 410, height: 548, flex: "none", border: "1px solid #2a2626", overflow: "hidden" }}>
          <Img src={staticFile("dist/img/news_photo.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "contrast(1.05)" }} />
        </div>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: "DNotoXC", fontWeight: 800, fontSize: 43, lineHeight: 1.0, letterSpacing: "0.003em", whiteSpace: "nowrap" }}>
            <div>ASHTON KUTCHER HITS</div>
            <div><HL p={hl.million}>1 MILLION</HL> <HL p={hl.followers}>FOLLOWERS</HL></div>
            <div><HL p={hl.twitter}>ON TWITTER</HL></div>
          </div>
          <Rule t={1.2} mt={14} />
          <div style={{ fontSize: 21.5, letterSpacing: "0.01em", marginTop: 9, marginBottom: 9, whiteSpace: "nowrap" }}>
            <HL p={hl.first}>FIRST PERSON</HL> TO REACH THE MILESTONE
          </div>
          <Rule t={1.2} />
          <div style={{ columnCount: 2, columnGap: 20, columnRule: "1px solid rgba(30,27,28,0.6)", fontSize: 14.6, lineHeight: 1.28, textAlign: "justify", marginTop: 12 }}>
            <p style={{ margin: 0, textIndent: 0 }}>{BODY1}</p>
            <p style={{ margin: "6px 0 0", textIndent: 14 }}>{BODY2}</p>
          </div>
        </div>
      </div>
      <Rule t={1.6} mt={22} />
      <div style={{ display: "flex", gap: 22, marginTop: 14 }}>
        <div style={{ flex: 1 }}>
          <div style={{ fontFamily: "DNotoXC", fontWeight: 800, fontSize: 38, lineHeight: 1.02 }}>THE RACE TO ONE MILLION</div>
          <div style={{ fontStyle: "italic", fontFamily: "DTinosI", fontSize: 16, margin: "6px 0 8px" }}>How a celebrity beat a newsroom to the milestone</div>
          <div style={{ columnCount: 2, columnGap: 18, columnRule: "1px solid rgba(30,27,28,0.5)", fontSize: 14, lineHeight: 1.28, textAlign: "justify" }}>{BODY3} {BODY3}</div>
        </div>
        <div style={{ width: 330, flex: "none" }}>
          <div style={{ width: 330, height: 252, border: "1px solid #2a2626", overflow: "hidden" }}>
            <Img src={staticFile("dist/img/twitpic_bw.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </div>
          <div style={{ fontSize: 12.5, fontStyle: "italic", fontFamily: "DTinosI", marginTop: 5 }}>The count on April 17, 2009: Ashton 1,000,000 &#8212; CNN breaking news 998,238.</div>
        </div>
      </div>
    </div>
    <div style={{ position: "absolute", inset: 0, background: "linear-gradient(104deg, rgba(255,255,255,0.10), rgba(0,0,0,0) 38%, rgba(0,0,0,0.05) 70%, rgba(0,0,0,0.10))" }} />
  </div>
);

const FILLER = [
  "City officials unveiled a long-awaited transit plan on Tuesday, promising new routes and later service across the busiest corridors.",
  "Markets closed mixed as investors weighed fresh earnings reports against a cautious outlook from several large retailers.",
  "A spring storm is expected to bring heavy rain to the coast this weekend, with forecasters urging drivers to plan ahead.",
  "The museum's new wing opens to the public next month, adding galleries for photography and a rooftop sculpture garden.",
  "Local schools will extend their after-hours programmes, giving families more options during the summer months.",
];
const FillerPage: React.FC<{ title: string; seed: number; photo: string }> = ({ title, seed, photo }) => {
  const text = Array.from({ length: 6 }, (_, i) => FILLER[(i + seed) % FILLER.length]).join(" ");
  return (
    <div style={{ position: "relative", width: 900, height: 1300, overflow: "hidden", color: INKP, fontFamily: SERIF }}>
      <Img src={staticFile("dist/tex/newsprint.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", filter: "brightness(0.97)" }} />
      <div style={{ position: "absolute", inset: 0, padding: "30px 36px" }}>
        <Rule />
        <div style={{ textAlign: "center", fontFamily: "DNotoXC", fontWeight: 800, fontSize: 92, lineHeight: 1.05, marginTop: 10 }}>{title}</div>
        <Rule t={2} mt={6} double />
        <div style={{ textAlign: "center", fontFamily: "DNotoXC", fontWeight: 800, fontSize: 46, lineHeight: 1.04, margin: "16px 0 12px" }}>
          {seed % 2 ? "GOVERNMENT ANNOUNCES MAJOR INFRASTRUCTURE OVERHAUL" : "LOCAL MARKETS RALLY AS SPRING SALES BEAT FORECASTS"}
        </div>
        <div style={{ display: "flex", gap: 18 }}>
          <div style={{ width: 400, height: 300, flex: "none", overflow: "hidden", border: "1px solid #2a2626" }}>
            <Img src={staticFile(photo)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: "grayscale(1) contrast(1.08)" }} />
          </div>
          <div style={{ columnCount: 2, columnGap: 16, fontSize: 15, lineHeight: 1.3, textAlign: "justify" }}>{text}</div>
        </div>
        <div style={{ columnCount: 3, columnGap: 16, columnRule: "1px solid rgba(30,27,28,0.5)", fontSize: 15, lineHeight: 1.3, textAlign: "justify", marginTop: 14 }}>{text} {text}</div>
      </div>
    </div>
  );
};

// a page falling onto the desk: scale/offset from above, shadow tightening, a tiny settle
function drop(frame: number, land: number) {
  const p = clamp((frame - (land - 6)) / 6);
  const e = easeInQuad(p);
  const settle = frame >= land ? Math.sin(Math.PI * clamp((frame - land) / 5)) * 0.006 : 0;
  return {
    visible: frame >= land - 6,
    opacity: clamp((frame - (land - 6)) / 2),
    scale: lerp(1.3, 1, e) - settle,
    dy: lerp(-90, 0, e),
    shadow: `0 ${lerp(42, 9, e)}px ${lerp(46, 16, e)}px rgba(25,14,8,${lerp(0.14, 0.42, e)})`,
  };
}
const Placed: React.FC<{ frame: number; land: number; x: number; y: number; w: number; h: number; rot: number; seed: number; children: React.ReactNode }> = ({ frame, land, x, y, w, h, rot, seed, children }) => {
  const d = drop(frame, land);
  if (!d.visible) return null;
  const wg = wiggle(frame, seed, 0.5, 0.06);
  return (
    <div style={{ position: "absolute", left: x - w / 2, top: y - h / 2, width: w, height: h, opacity: d.opacity, boxShadow: d.shadow, transform: `translate(${wg.x}px, ${d.dy + wg.y}px) rotate(${rot + wg.r}deg) scale(${d.scale})` }}>
      {children}
    </div>
  );
};

const HERO = { x: 980, y: 720, rot: -2.5 };
export const Newspaper: React.FC<{ frame: number }> = ({ frame }) => {
  // camera: whip-in settle -> slow push to the headline block -> focus-pull cut to "1 MILLION FOLLOWERS" -> slow push
  const tIn = easeOutCubic((frame - 117) / 7);
  const tPush = easeInOutSine((frame - 122) / 38);
  const tCut = easeInOutCubic((frame - 160) / 5);
  const tEnd = easeInOutSine((frame - 165) / 44);
  let cx = lerp(980 - 520, 980, tIn), cy = lerp(560 + 240, 560, tIn), zoom = lerp(1.1, 0.78, tIn), rot = lerp(4, 0, tIn);
  cx = lerp(cx, 1010, tPush); cy = lerp(cy, 420, tPush); zoom = lerp(zoom, 1.2, tPush);
  cx = lerp(cx, 1180, tCut); cy = lerp(cy, 317, tCut); zoom = lerp(zoom, 2.5, tCut); rot = lerp(rot, 2.3, tCut);
  cx += 46 * tEnd; cy -= 6 * tEnd; zoom *= 1 + 0.14 * tEnd;
  const whipOut = easeInCubic((frame - 207) / 6); // accelerate out into the graph
  cx += 420 * whipOut / zoom; zoom *= 1 + 0.25 * whipOut;
  const defocus = frame >= 159 && frame <= 167 ? Math.sin(Math.PI * clamp((frame - 159) / 8)) * 7 : 0;
  const hl = {
    first: easeOutCubic((frame - sec(4.39)) / 9),
    twitter: easeOutCubic((frame - sec(4.88)) / 9),
    million: easeOutCubic((frame - sec(5.62)) / 8),
    followers: easeOutCubic((frame - sec(6.30)) / 10),
  };
  return (
    <AbsoluteFill style={{ backgroundColor: "#6e5446" }}>
      <Camera frame={frame} seed={41} cx={cx} cy={cy} zoom={zoom} rot={rot} style={{ filter: defocus > 0.05 ? `blur(${defocus}px)` : undefined }}>
        <Img src={staticFile("dist/tex/wood_wide.jpg")} style={{ position: "absolute", left: 960 - 1820, top: 540 - 1024, width: 3640, height: 2048 }} />
        <div style={{ position: "absolute", left: 960 - 1820, top: 540 - 1024, width: 3640, height: 2048, background: "radial-gradient(ellipse at 50% 45%, rgba(255,230,205,0.10), rgba(20,10,5,0.30) 62%)" }} />
        <Placed frame={frame} land={120} x={560} y={470} w={900} h={1300} rot={-9} seed={61}>
          <FillerPage title="THE DAILY CHRONICLE" seed={1} photo="dist/people/p13.jpg" />
        </Placed>
        <Placed frame={frame} land={125} x={1430} y={660} w={900} h={1300} rot={7.5} seed={62}>
          <FillerPage title="WORLD HERALD" seed={2} photo="dist/img/omr_crowd.jpg" />
        </Placed>
        <Placed frame={frame} land={131} x={HERO.x} y={HERO.y} w={980} h={1420} rot={HERO.rot} seed={63}>
          <HeroPage hl={hl} />
        </Placed>
      </Camera>
    </AbsoluteFill>
  );
};
