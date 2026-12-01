// Face sets, words and hardware for the two versions.
export type Version = "palmer" | "stark";

type Line = { text: string; style: "big" | "small" | "tiny" };
export type Copy = {
  sets: { P1: string[]; P2: string[]; P3: string[]; P4: string[]; P5: string[]; MONT: string[]; CRED1: string[]; CRED2: string[]; LAST: string[] };
  cards: Line[][]; // name1..name5
  credits: Line[][]; // credit1, credit2
  hands: string[][]; // handwriting per name shot (5) + half CU
  header: string[];
  title: { big: string; small: string };
  trans: { id: string; fx: number; fy: number }[]; // fragments the face turns into
  hero: { id: string; x: number; y: number; w: number; h: number; cx: number; cy: number; z: number; zones: [number, number, number, number, number][]; color?: boolean };
  color: string[]; // faces kept in their original colour // the one image the face breaks into
};

export const PAL_MODERN = ["q01", "q03", "q10", "p09", "p01", "m01", "m08", "m16", "m23", "b11", "b20", "w33", "w13", "m29", "m41", "m47", "m53", "m78", "b04", "b27", "b39", "w21", "w28", "w40", "w51"];
export const PAL_YOUNG = ["q02", "q05", "q07", "p02", "p03", "p29", "y_wired", "y_cap", "y_hmd", "y_wired2", "y_cap2", "p45", "p36"];
export const PAL_MID = ["q06", "q08", "q09", "p48", "p49", "p56", "p45", "q05"];
export const PAL_LATE = ["q04", "p16", "t02", "t24", "t30", "t42", "t48", "t59", "c10", "c18", "c25", "c55", "k05", "k12", "j07"];
const PAL_ANDURIL = ["q01", "p01", "q03", "p09", "p11", "c31", "c43", "m35", "b45", "k26", "q10"];
export const TONY = ["r01", "r02", "r03", "r04", "r05", "r06", "r07", "r08", "r10", "s55", "s56", "s58", "s61", "s64", "s65", "s69", "s73", "s76", "s79", "s83"];
export const IRON = ["h16", "h16f", "h19", "h19f", "r09"];

const HW_FOCUS: { id: string; fx: number; fy: number }[] = [
  { id: "hw00", fx: 0.4, fy: 0.4 }, { id: "hw05", fx: 0.5, fy: 0.52 }, { id: "hw13", fx: 0.45, fy: 0.5 },
  { id: "hw04", fx: 0.48, fy: 0.48 }, { id: "hw17", fx: 0.5, fy: 0.5 }, { id: "hw14", fx: 0.52, fy: 0.5 },
  { id: "hw11", fx: 0.72, fy: 0.62 }, { id: "hw03", fx: 0.45, fy: 0.25 }, { id: "hw15", fx: 0.62, fy: 0.5 },
  { id: "hw10", fx: 0.42, fy: 0.45 }, { id: "hw06", fx: 0.45, fy: 0.38 }, { id: "hw02", fx: 0.45, fy: 0.45 },
];
const ARMOR_FOCUS: { id: string; fx: number; fy: number }[] = [
  { id: "ar16", fx: 0.5, fy: 0.3 }, { id: "ar19", fx: 0.5, fy: 0.72 }, { id: "ar14", fx: 0.15, fy: 0.22 },
  { id: "ar23", fx: 0.45, fy: 0.4 }, { id: "ar26", fx: 0.5, fy: 0.5 }, { id: "ar20", fx: 0.5, fy: 0.4 },
  { id: "ar28", fx: 0.5, fy: 0.42 }, { id: "ar15", fx: 0.55, fy: 0.5 }, { id: "ar24", fx: 0.6, fy: 0.4 },
  { id: "ar17", fx: 0.5, fy: 0.55 }, { id: "ar27", fx: 0.5, fy: 0.5 }, { id: "ar02", fx: 0.62, fy: 0.35 },
];

export const COPY: Record<Version, Copy> = {
  palmer: {
    sets: {
      P1: PAL_MODERN, P2: PAL_YOUNG, P3: PAL_MID, P4: PAL_LATE, P5: PAL_ANDURIL,
      MONT: [...PAL_MODERN, ...PAL_YOUNG, ...PAL_MID, ...PAL_LATE],
      CRED1: ["p01", "q01", "q03"], CRED2: ["q02", "p02", "q05"], LAST: PAL_ANDURIL,
    },
    cards: [
      [{ text: "PALMER LUCKEY", style: "big" }, { text: "BORN 1992 · LONG BEACH, CALIFORNIA", style: "small" }],
      [{ text: "OCULUS", style: "big" }, { text: "FOUNDED AT 19", style: "small" }],
      [{ text: "FACEBOOK", style: "big" }, { text: "$2 BILLION · 2014", style: "small" }],
      [{ text: "FIRED", style: "big" }, { text: "2017", style: "small" }],
      [{ text: "ANDURIL", style: "big" }, { text: "FOUNDED 2017", style: "small" }],
    ],
    credits: [
      [{ text: "PRESENTED BY", style: "tiny" }, { text: "RAWCANVAS", style: "big" }, { text: "A FILM ABOUT PALMER LUCKEY", style: "small" }],
      [{ text: "WEAPONS BY", style: "tiny" }, { text: "ANDURIL INDUSTRIES", style: "big" }, { text: "COSTA MESA, CALIFORNIA", style: "small" }],
    ],
    hands: [
      ["Long Beach, CA", "homeschooled", "b. 1992"],
      ["garage prototypes —", "VR headsets"],
      ["Kickstarter", "$2.4M"],
      ["$2,000,000,000", "March 2014"],
      ["out.", "2017"],
      ["Lattice", "Roadrunner", "Fury"],
    ],
    header: ["FILE 1992 · LUCKEY, PALMER F.", "STATUS: ACTIVE"],
    title: { big: "PALMER LUCKEY", small: "THE WAR KING" },
    trans: HW_FOCUS,
    color: [],
    // Anduril Fury in its hangar, nose on the face centre, wings out past the frame (2000x1000 source, 1.85 units/px)
    hero: { id: "hero_fury", x: -1050, y: -40, w: 3700, h: 1850, cx: 500, cy: 680, z: 0.6, zones: [[500, 745, 1350, 100, 0.42], [490, 520, 430, 320, 0.38], [500, 920, 560, 160, 0.2]] },
  },
  stark: {
    sets: {
      P1: PAL_MODERN, P2: TONY, P3: IRON, P4: PAL_YOUNG, P5: ["q01", "p01", "q03", "r01", "r02", "s76", "q10", "r04"],
      MONT: [...PAL_MODERN.slice(0, 8), ...TONY, ...IRON, ...PAL_YOUNG.slice(0, 6)],
      CRED1: ["r02", "r01", "r04"], CRED2: ["q01", "p01", "q03"], LAST: ["q01", "p01", "q03", "q10"],
    },
    cards: [
      [{ text: "PALMER LUCKEY", style: "big" }, { text: "FOUNDER · ANDURIL INDUSTRIES", style: "small" }],
      [{ text: "TONY STARK", style: "big" }, { text: "GENIUS · BILLIONAIRE", style: "small" }, { text: "PLAYBOY · PHILANTHROPIST", style: "small" }],
      [{ text: "IRON MAN", style: "big" }, { text: "MARK III", style: "small" }],
      [{ text: "PALMER LUCKEY", style: "big" }, { text: "BUILT OCULUS AT 19", style: "small" }],
      [{ text: "ANDURIL", style: "big" }, { text: "HIS STARK INDUSTRIES", style: "small" }],
    ],
    credits: [
      [{ text: "IN THE MOVIES", style: "tiny" }, { text: "STARK INDUSTRIES", style: "big" }, { text: "FICTION", style: "small" }],
      [{ text: "IN REAL LIFE", style: "tiny" }, { text: "ANDURIL INDUSTRIES", style: "big" }, { text: "COSTA MESA, CALIFORNIA", style: "small" }],
    ],
    hands: [
      ["Long Beach, CA", "b. 1992"],
      ["built it in a cave", "with a box of scraps"],
      ["genius", "billionaire"],
      ["Mark III", "arc reactor"],
      ["age 19", "Oculus Rift"],
      ["Lattice", "Fury", "Roadrunner"],
    ],
    header: ["FILE 1992 · LUCKEY, PALMER F.", "SEE ALSO: STARK, A."],
    title: { big: "PALMER LUCKEY", small: "THE REAL-LIFE TONY STARK" },
    trans: [...ARMOR_FOCUS, ...HW_FOCUS.slice(0, 5)],
    color: [...TONY, ...IRON],
    // the Iron Man suit (2008 poster), its eye slits on Palmer's eyes (1333x2000 source, 0.9155 units/px)
    hero: { id: "hero_im19", x: -104, y: 167, w: 1220, h: 1831, cx: 500, cy: 860, z: 0.62, zones: [[500, 560, 330, 360, 0.4], [500, 1250, 560, 330, 0.45], [500, 1700, 550, 230, 0.15]], color: true },
  },
};
