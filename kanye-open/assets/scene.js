/* The Kanye West opening: one canvas scene, a pure function of time.
   renderAt(t) draws film second t. Reel A's part runs on its 24 fps frames (k), reel B's and C's on 30 fps frames (b, c). */
(function () {
  const W = 1920, H = 1080, B0 = 8.71, C0 = 11.07;
  const SEQ = { rap: 12, crouch: 4, teeth: 4, jay: 12, fire: 8, spiral: 16, c1: 6, c2: 6, c3: 6, c4: 6, c5: 6, speech: 12, q0: 14, q1: 14, q2: 14, q3: 14, beat: 36 };
  for (let i = 0; i < 24; i++) SEQ["w" + String(i).padStart(2, "0")] = 16;
  const IMG = ["cork", "cover", "duo", "grammys", "two_cut", "hill", "office", "office_man", "p0", "p1", "p2", "p3", "p4", "p5", "p6", "plaque", "win", "portrait",
    "pol_xray", "pol_dentist", "pol_glasses", "pol_kweli", "pol_shut", "pol_film", "shoe0", "shoe1", "shoe2", "shoe3", "shoe4", "shoe5"];
  const FONTS = ["500 40px ID", "600 40px ID", "700 40px ID", "400 40px ID", "400 40px FrThin", "400 40px FrText", "italic 400 40px IS", "400 40px LSans", "italic 700 40px LSans",
    "400 40px LSerif", "700 40px LSerif", "italic 400 40px LSerif", "italic 700 40px LSerif", "400 40px Mono", "400 40px Type"];

  // ---- helpers
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
  const ss = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
  const out3 = (x) => 1 - Math.pow(1 - clamp(x), 3), out5 = (x) => 1 - Math.pow(1 - clamp(x), 5);
  const rnd = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 1.3) * 43758.5453; return x - Math.floor(x); };
  // [[x, y], ...]: step() holds each value until the next key, line() goes straight between them
  const step = (K, x) => { let v = K[0][1]; for (const [a, b] of K) if (x >= a) v = b; return v; };
  const line = (K, x) => { if (x <= K[0][0]) return K[0][1]; for (let i = 1; i < K.length; i++) if (x <= K[i][0]) return lerp(K[i - 1][1], K[i][1], (x - K[i - 1][0]) / (K[i][0] - K[i - 1][0])); return K[K.length - 1][1]; };
  const raw = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
  // drawn by the CPU, not a software GPU: every frame is read back into the finish shader
  const mk = (w = W, h = H) => { const c = raw(w, h); c.getContext("2d", { willReadFrequently: true }); return c; };

  const img = {}, seq = {};
  let out, P, O, tmp, T, page, docs, gl, U, texP, texO, glc;
  const F = {};            // the finish's settings for the frame being drawn
  const fr = (n, i) => seq[n][clamp(Math.floor(i), 0, seq[n].length - 1)];
  const loop = (n, i) => seq[n][((Math.floor(i) % seq[n].length) + seq[n].length) % seq[n].length];

  // picture covering a box, centre (cx, cy), width w, height h; fx, fy choose what is kept
  function cover(c, im, x, y, w, h, z = 1, fx = .5, fy = .5) {
    const iw = im.naturalWidth || im.width, ih = im.naturalHeight || im.height, k = Math.max(w / iw, h / ih) * z, sw = w / k, sh = h / k;
    c.drawImage(im, clamp(fx * iw - sw / 2, 0, iw - sw), clamp(fy * ih - sh / 2, 0, ih - sh), sw, sh, x, y, w, h);
  }
  const fill = (c, s, x = 0, y = 0, w = W, h = H) => { c.fillStyle = s; c.fillRect(x, y, w, h); };
  // motion blur: n moments of draw(u), u in 0..1, averaged on top of black
  function blur(c, n, draw) {
    if (n <= 1) return draw(c, .5);
    const t = tmp.getContext("2d");
    c.save();
    for (let i = 0; i < n; i++) {
      t.setTransform(1, 0, 0, 1, 0, 0); t.globalAlpha = 1; t.filter = "none"; t.clearRect(0, 0, W, H); fill(t, "#000");
      t.save(); draw(t, (i + .5) / n); t.restore();
      c.globalAlpha = 1 / (i + 1); c.drawImage(tmp, 0, 0);
    }
    c.restore();
  }
  // reel A's caption: Inter Display, tight, a soft white halo (30 / 255 beside the letters, gone 160 px out)
  function text(c, s, x, y, size, o = {}) {
    const { w = 600, f = "ID", it = "", ls = -.052, col = "#fbfcfb", glow = 1, a = 1, al = "left", sy = 1, rot = 0, soft = 0, dark = false } = o;
    c.save();
    c.translate(x, y); c.rotate(rot); c.scale(1, sy);
    c.font = `${it} ${w} ${size}px ${f}`; c.letterSpacing = ls * size + "px"; c.textAlign = al; c.textBaseline = "alphabetic"; c.globalAlpha *= a;
    if (al === "center") c.translate(ls * size / 2, 0);
    if (soft) c.filter = `blur(${soft}px)`;
    if (glow > 0) {
      const m = c.getTransform(), g = dark ? "255,255,255" : "255,255,255";
      c.fillStyle = "#000"; c.shadowOffsetX = 6000;
      for (const [b, k] of [[22, .34], [70, .34], [170, .22]]) { c.shadowBlur = b * Math.max(.6, size / 155); c.shadowColor = `rgba(${g},${k * glow})`; c.fillText(s, -6000 / m.a, 0); }
      c.shadowColor = "transparent"; c.shadowOffsetX = 0; c.shadowBlur = 0;
    }
    c.fillStyle = col; c.fillText(s, 0, 0);
    c.restore();
  }
  function width(s, size, o = {}) { const { w = 600, f = "ID", it = "", ls = -.052 } = o; P.save(); P.font = `${it} ${w} ${size}px ${f}`; P.letterSpacing = ls * size + "px"; const m = P.measureText(s).width; P.restore(); return m; }
  // the burst of light that stands where a word is about to appear, one frame before it
  function burst(c, x, y, w, h, o = {}) {
    const { skew = 0, a = 1, k = 1 } = o;
    c.save(); c.translate(x + w / 2, y + h / 2); c.transform(1, 0, skew, 1, 0, 0);
    for (const [b, al, g] of [[70 * k, .5, 1.12], [26 * k, .8, 1.04], [11 * k, 1, 1]]) {
      c.filter = `blur(${b}px)`; c.globalAlpha = al * a; c.fillStyle = "#fdfffd"; c.beginPath(); c.roundRect(-w * g / 2, -h * g / 2, w * g, h * g, h * .28); c.fill();
    }
    c.restore();
  }
  const vignette = (c, r0, r1, col, x = W / 2, y = H / 2) => { const g = c.createRadialGradient(x, y, r0, x, y, r1); g.addColorStop(0, col.replace("A", "0")); g.addColorStop(1, col.replace("A", "1")); fill(c, g); };
  function neg(c, x, y, w, h) { c.save(); c.globalCompositeOperation = "difference"; fill(c, "#fff", x, y, w, h); c.restore(); }
  function silhouette(im, col) { const s = mk(im.naturalWidth || im.width, im.naturalHeight || im.height), c = s.getContext("2d"); c.drawImage(im, 0, 0); c.globalCompositeOperation = "source-in"; fill(c, col, 0, 0, s.width, s.height); return s; }
  const cache = {}; const sil = (key, im, col) => cache[key + col] || (cache[key + col] = silhouette(im, col));
  function gray(im, f) { const s = mk(im.naturalWidth, im.naturalHeight), c = s.getContext("2d"); c.filter = f; c.drawImage(im, 0, 0); return s; }
  const mono = (key, im, f = "grayscale(1) contrast(1.35)") => cache[key] || (cache[key] = gray(im, f));

  // ================================================================ REEL A: "From rapping ... Kanye West had it all"
  const CAP = 156;

  // S1, k 0-17: he slides in at the microphone while the wall behind builds in tiles; negative, light, negative, sticker
  const ROWS = [[0, .34], [.34, .72], [.72, 1]];
  const TILES = [[0, 0, .23, -9, 0], [0, .23, .67, 0, 1], [0, .67, 1, 1, 2], [1, 0, .66, 3, 5], [1, .66, 1, 6, 7], [2, 0, .66, 6, 7], [2, .66, 1, 7, 8]];
  function sRap(kf, k) {
    const lit = k >= 12;
    fill(P, "#000");
    const wall = (c) => { fill(c, "#eceee9"); c.globalCompositeOperation = "multiply"; c.drawImage(cache.hill || (cache.hill = gray(img.hill, "contrast(2) brightness(1.02)")), -40, -20, W + 80, H + 45); c.globalCompositeOperation = "source-over"; if (lit) { c.globalCompositeOperation = "multiply"; const g = c.createRadialGradient(980, 380, 260, 960, 480, 1220); g.addColorStop(0, "#fbfbf9"); g.addColorStop(.42, "#a9aaa8"); g.addColorStop(1, "#1c1d1d"); fill(c, g); } };
    if (k >= 8) { P.save(); wall(P); P.restore(); }
    else for (const [r, x0, x1, kw, ki] of TILES) {
      const [y0, y1] = ROWS[r], X = x0 * W, Y = y0 * H, w = (x1 - x0) * W, h = (y1 - y0) * H;
      if (k < kw) continue;
      P.save(); P.beginPath(); P.rect(X, Y, w, h); P.clip();
      if (k >= ki) wall(P); else if (r === 1 && x0 === 0) { wall(P); fill(P, "rgba(0,0,0,.45)", X, Y, w, h); } else fill(P, "#f1f4ee", X, Y, w, h);
      P.restore();
    }
    const X = (q) => line([[0, -900], [1, -520], [2, -300], [3, -172], [4, -98], [5, -54], [6, -28], [7, -12], [8, -4], [10, 0], [18, 14]], q);
    const push = 1 + .0022 * Math.max(0, kf - 11), i = Math.min(11, Math.floor(k / 2)), im = seq.rap[i];
    const v = X(kf + .5) - X(kf);
    const n = Math.abs(v) > 3 ? 16 : 1;
    const draw = (c, u) => {
      const s = 1.045 * push, x = -84 + X(kf + u * .55), y = H - 1080 * s + 6;
      if (k === 1) return c.drawImage(sil("rap" + i, im, "#fbfbf8"), x, y, 1300 * s, 1080 * s);
      if (lit) { const w = sil("rap" + i, im, "#ffffff"); for (let a = 0; a < 20; a++) c.drawImage(w, x + 12 * Math.cos(a * Math.PI / 10), y + 12 * Math.sin(a * Math.PI / 10), 1300 * s, 1080 * s); }
      c.drawImage(im, x, y, 1300 * s, 1080 * s);
    };
    if (n === 1) draw(P, 0);
    else { const t = T.getContext("2d"); t.clearRect(0, 0, W, H); const L = mk2(); const lc = L.getContext("2d"); t.globalCompositeOperation = "lighter"; for (let j = 0; j < n; j++) { lc.clearRect(0, 0, W, H); draw(lc, (j + .5) / n); t.globalAlpha = 1 / n; t.drawImage(L, 0, 0); } t.globalAlpha = 1; t.globalCompositeOperation = "source-over"; P.drawImage(T, 0, 0); }
    if (k >= 3 && k <= 9) text(P, "From", 1345, 600, CAP);
    const y = 872, wR = width("rapping", CAP);
    if (k === 10) burst(P, 1180, y - 118, wR, 130);
    if (k >= 11) text(P, "rapping", 1180, y, CAP);
    F.inv = k === 9 || k === 11 ? 1 : 0; F.con = 1.02; F.vig = lit ? .3 : 0; F.gain = [1, 1, .985];
  }
  let _l; const mk2 = () => _l || (_l = mk());

  // pictures lying on black round a middle card, seen by a camera at zoom z
  function cards(c, mid, z, cx, cy, list, w0 = 1920, h0 = 1080) {
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-cx, -cy);
    list.forEach(([im, x, y, w, h], i) => { c.globalAlpha = .82; cover(c, im, x - w / 2, y - h / 2, w, h); });
    c.globalAlpha = 1; mid(c); c.restore();
  }
  // S2, k 18-22 "with": the crouched rapper drops back to a card among concert pictures
  function sCrouch(kf, k) {
    const Z = (q) => line([[18, 1.75], [19, 1.4], [20, 1.13], [21, .92], [22, .77], [23, .68]], q);
    const L = [[loop("w14", k), -760, -830, 900, 506], [loop("w03", k), 330, -850, 1180, 560], [loop("w05", k), 1560, -520, 1160, 650], [loop("w09", k), 1540, 260, 1080, 610], [loop("w13", k), -1560, -160, 1130, 640], [loop("w06", k), 200, 870, 1050, 600]];
    blur(P, 10, (c, u) => cards(c, (c) => cover(c, fr("crouch", (k - 18) * .8), -960, -540, 1920, 1080, 1, .5, .4), Z(kf + u * .6), 0, line([[18, 0], [20, -40], [23, -190]], kf), L));
    if (k === 19) burst(P, 400, 560, width("with", CAP), 130);
    if (k >= 20) text(P, "with", 400, 676, CAP);
    if (k === 22) burst(P, 960 - width("his", CAP) / 2, 262, width("his", CAP), 130);
    F.con = 1.12;
  }
  // S3, k 23-31 "his / jaw": a blurred close-up of the teeth snaps back to a card in a grid
  function sTeeth(kf, k) {
    const Z = (q) => line([[23, 2.5], [24, 1.95], [25, 1.5], [26, 1.2], [27, .98], [28, .82], [29, .71], [30, .645], [32, .6]], q);
    const L = [[loop("w12", k), -700, -830, 900, 520], [loop("w20", k), 330, -860, 1100, 600], [loop("w16", k), 1480, -640, 1010, 560], [loop("w17", k), 1520, 60, 1040, 600], [loop("w02", k), -1500, -300, 1040, 580], [loop("w15", k), -1500, 330, 1000, 560], [loop("w11", k), 420, 850, 1060, 580], [loop("w08", k), -760, 840, 960, 560]];
    const soft = step([[23, 26], [24, 11], [25, 4], [26, 0]], k);
    P.save(); if (soft) P.filter = `blur(${soft}px)`;
    blur(P, 9, (c, u) => { const z = Z(kf + u * .6); cards(c, (c) => cover(c, fr("teeth", (k - 23) / 2), -960, -540, 1920, 1080), z, 0, lerp(60, 0, clamp((kf - 23) / 6)), L); });
    P.restore();
    if (k <= 24) text(P, "his", 960, 380, CAP, { al: "center" });
    if (k === 25) burst(P, 960 - width("jaw", CAP) / 2, 262, width("jaw", CAP), 130);
    if (k >= 26) text(P, "jaw", 960, 380, CAP, { al: "center" });
    F.con = 1.08;
  }
  // S4, k 32-52 "wired / shut": the cork board of his own polaroids (Through the Wire), pulled back in two-frame steps
  const POL = [["pol_film", -150, 545, 1100, 680, -.16], ["pol_kweli", 940, 560, 520, 570, .13], ["pol_glasses", -640, 560, 540, 540, .1], ["pol_dentist", -40, -330, 660, 622, -.05], ["pol_xray", -690, -120, 640, 700, -.15], ["pol_shut", 640, -90, 700, 700, .055]];
  function sCork(kf, k) {
    const ks = 32 + Math.floor((k - 32) / 2) * 2;
    const z = step([[32, 4.2], [34, 2.55], [36, 1.78], [38, 1.36], [40, 1.17], [42, 1.09], [44, 1.05], [46, 1.03], [48, 1.015], [50, 1.005], [52, 1]], ks);
    const cx = lerp(-640, 0, 1 - (z - 1) / 3.2), cy = lerp(-150, 10, 1 - (z - 1) / 3.2);
    const soft = step([[32, 16], [33, 13], [34, 5], [36, 0]], k);
    P.save(); if (soft) P.filter = `blur(${soft}px)`;
    const spread = step([[32, .24], [34, .15], [36, .08], [38, .035], [40, 0]], ks);
    blur(P, spread ? 12 : 1, (c, u) => {
      const zz = z * (1 + spread * (u - .5));
      c.save(); c.translate(W / 2, H / 2); c.scale(zz, zz); c.translate(-cx, -cy);
      c.drawImage(img.cork, -1300, -760, 2600, 1520);
      for (const [n, x, y, w, h, r] of POL) {
        c.save(); c.translate(x, y); c.rotate(r);
        c.shadowColor = "rgba(20,6,0,.62)"; c.shadowBlur = 34 * zz; c.shadowOffsetX = 12 * zz; c.shadowOffsetY = 18 * zz;
        fill(c, "#e9ecdf", -w / 2, -h / 2, w, h); c.shadowColor = "transparent";
        c.drawImage(img[n], -w / 2 + 2, -h / 2 + 2, w - 4, h - 4);
        if (n !== "pol_film") { const g = c.createRadialGradient(-5, -h / 2 + 12, 2, 0, -h / 2 + 18, 20); g.addColorStop(0, "#fff7cf"); g.addColorStop(.5, "#e8c235"); g.addColorStop(1, "#7a5a06"); c.shadowColor = "rgba(0,0,0,.6)"; c.shadowBlur = 10 * zz; c.shadowOffsetX = 5 * zz; c.shadowOffsetY = 8 * zz; c.fillStyle = g; c.beginPath(); c.arc(0, -h / 2 + 18, 17, 0, 7); c.fill(); }
        c.restore();
      }
      c.restore();
    });
    P.restore();
    P.save(); P.globalCompositeOperation = "multiply"; const g = P.createRadialGradient(960, 540, 420, 960, 540, 1180); g.addColorStop(0, "#fff"); g.addColorStop(1, "#5a2410"); fill(P, g); P.restore();
    // the words ride on the board
    const word = (s, z, sf) => { P.save(); P.translate(W / 2, H / 2); P.scale(z, z); text(P, s, 0, 66, CAP * 1.12, { al: "center", soft: sf, glow: 1.4 }); P.restore(); };
    if (k >= 33 && k < 40) word("wired", step([[33, 3.1], [34, 2.55], [36, 1.78], [38, 1.36]], k), step([[33, 9], [34, 3], [36, 1], [37, 0]], k));
    if (k === 39) { const w = width("shut", CAP * 1.12) * 1.2; burst(P, 960 - w / 2, 470, w, 160); }
    if (k >= 40) word("shut", z * 1.02, 0);
    F.con = 1.1; F.sat = 1.12;
  }
  // S5, k 53-79: the two of them in the dark, the fire, the white wall, Jay-Z on stage: words held across the cuts
  function sJay(kf, k) {
    const two = (a) => { text(P, "to", 960, 420, CAP, { al: "center", col: a }); };
    if (k < 60) {
      const u = kf - 53, z = 1.5 - .012 * u, soft = step([[53, 14], [54, 5], [55, 0]], k);
      fill(P, "#000"); P.save(); P.filter = `${soft ? `blur(${soft}px) ` : ""}brightness(1.5) contrast(1.06)`;
      const sh = step([[53, 90], [54, 26], [55, 0]], k);
      for (let j = 0; j < (sh ? 6 : 1); j++) { P.globalAlpha = 1 / (j + 1); P.drawImage(img.duo, 960 - 1536 * z * .528 + (sh ? sh * (j / 5 - .5) : 0) + 24, 540 - 864 * z * .47, 1536 * z, 864 * z); }
      P.restore();
      P.save(); P.globalCompositeOperation = "screen"; const g = P.createRadialGradient(960, 230, 20, 960, 330, 620); g.addColorStop(0, "rgba(112,38,226,.95)"); g.addColorStop(.35, "rgba(74,18,176,.6)"); g.addColorStop(1, "rgba(20,0,60,0)"); fill(P, g); P.restore();
      if (k >= 53) text(P, "to", 960, 470, CAP, { al: "center" });
      if (k === 57) burst(P, 960 - width("beating", CAP) / 2, 500, width("beating", CAP), 124);
      if (k >= 58) text(P, "beating", 960, 606, CAP, { al: "center" });
      F.con = 1.12;
    } else if (k < 64) {
      cover(P, fr("fire", (k - 60) * 1.5), 0, 0, W, H, 1.3, .5, .3);
      P.save(); P.globalCompositeOperation = "color"; fill(P, "rgba(255,92,10,.82)"); P.globalCompositeOperation = "multiply"; const g = P.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#ffd9a8"); g.addColorStop(1, "#b4481c"); fill(P, g); P.restore();
      const z = 1 + .006 * (kf - 60);
      P.save(); P.translate(960, 1080); P.scale(z, z); P.drawImage(img.grammys, -966 * 1.02, -1080 * .985 + 130, 1920 * 1.0, 1080 * 1.0); P.restore();
      text(P, "to", 960, 300, CAP, { al: "center" }); text(P, "beating", 960, 436, CAP, { al: "center" });
      F.con = 1.14; F.sat = 1.1;
    } else if (k < 70) {
      fill(P, "#f6f7f4"); const g = P.createRadialGradient(900, 420, 200, 960, 540, 1250); g.addColorStop(0, "#f4f5f1"); g.addColorStop(1, "#e4e6df"); fill(P, g);
      const z = 1.62 + .006 * (kf - 64);
      P.drawImage(img.two_cut, 640 - 605 * z, 1080 - 716 * z + 40, 1268 * z, 720 * z);
      text(P, "Jay-Z", 1210, 880, CAP * 1.12, { col: "#0c0d0d", glow: 0 });
      F.con = 1.1; F.vig = 0;
    } else {
      cover(P, fr("jay", k - 70), 0, 0, W, H, 1.02 + .003 * (kf - 70), .62, .5);
      P.save(); P.globalCompositeOperation = "multiply"; const g = P.createRadialGradient(760, 460, 200, 860, 540, 1250); g.addColorStop(0, "#e8ddd2"); g.addColorStop(1, "#15100e"); fill(P, g); P.restore();
      if (k < 75) text(P, "Jay-Z", 1210, 880, CAP * 1.12);
      if (k === 74) burst(P, 1210, 740, width("for a", CAP * 1.12), 150);
      if (k >= 75 && k < 78) text(P, "for", 1210, 880, CAP * 1.12);
      if (k === 77) burst(P, 1210 + width("for ", CAP * 1.12), 760, 110, 130);
      if (k >= 78) text(P, "for a", 1210, 880, CAP * 1.12);
      F.con = 1.2; F.sat = .8;
    }
  }
  // S6, k 80-96 "Grammy": the category's page, dark like the reel's channel page, scrolled in, held, then passed
  function buildPage() {
    page = mk(1920, 1500); const c = page.getContext("2d"); fill(c, "#0e0f0f", 0, 0, 1920, 1500);
    const t = (s, x, y, z, w = 400, col = "#f1f1f1", ls = -.01) => { c.font = `${w} ${z}px ID`; c.letterSpacing = ls * z + "px"; c.fillStyle = col; c.fillText(s, x, y); };
    ["p5", "p3", "p1", "p4", "p2", "p6", "p0"].forEach((n, i) => { c.save(); c.globalAlpha = i === 3 ? 1 : .55; cover(c, img[n], 150 + i * 232, 0, 232, 200, 1, .5, .35); c.restore(); });
    const g = c.createLinearGradient(0, 60, 0, 204); g.addColorStop(0, "rgba(14,15,15,0)"); g.addColorStop(1, "#0e0f0f"); fill(c, g, 0, 60, 1920, 146);
    c.save(); c.beginPath(); c.arc(276, 350, 96, 0, 7); c.clip(); cover(c, img.win, 180, 254, 192, 192, 2.9, .37, .66); c.restore();
    t("Best Rap Album", 410, 304, 54, 700); t("47th Annual Grammy Awards  \u00b7  February 13, 2005", 410, 350, 25, 500, "#aeaeae"); t("Five albums, one winner", 410, 392, 25, 400, "#aeaeae");
    c.fillStyle = "#f1f1f1"; c.beginPath(); c.roundRect(410, 416, 146, 48, 24); c.fill(); t("Winner", 440, 449, 25, 600, "#0f0f0f");
    c.fillStyle = "#272727"; c.beginPath(); c.roundRect(572, 416, 176, 48, 24); c.fill(); t("Nominees", 602, 449, 25, 500);
    ["Home", "Albums", "Songs", "Rap", "R&B", "Pop", "Rock"].forEach((s, i) => t(s, 190 + i * 142, 524, 25, 500, i === 3 ? "#fff" : "#9a9a9a")); fill(c, "#fff", 612, 540, 60, 4); fill(c, "#2c2c2c", 150, 546, 1620, 2);
    [["Latest", 1], ["2005", 0], ["2004", 0]].forEach(([s, on], i) => { c.fillStyle = on ? "#f1f1f1" : "#272727"; c.beginPath(); c.roundRect(190 + i * 128, 570, 112, 44, 10); c.fill(); t(s, 210 + i * 128, 601, 23, 500, on ? "#0f0f0f" : "#eee"); });
    const card = (i, a, b, who, col, face, cap) => {
      const x = 190 + (i % 3) * 526, y = 646 + Math.floor(i / 3) * 440, w = 500, h = 282;
      c.save(); c.beginPath(); c.roundRect(x, y, w, h, 14); c.clip(); fill(c, "#f2f2ee", x, y, w, h); if (face) face(x, y, w, h); c.restore();
      const L = a.split("|"); L.forEach((s, j) => { c.save(); c.textAlign = "center"; t(s, x + w * (who ? .5 : .5), y + 88 + j * 60 + (L.length === 2 ? 26 : 0), 54, 700, j === col ? "#c81e1e" : "#121212", -.045); c.restore(); });
      t(b, x + 4, y + h + 40, 27, 600); t(cap, x + 4, y + h + 74, 23, 400, "#a4a4a4");
    };
    const f1 = (x, y, w, h) => { c.save(); c.filter = "contrast(1.1)"; cover(c, seq.speech[6], x, y, 150, h, 1.35, .5, .42); c.restore(); cover(c, img.cover, x + w - 136, y, 136, h, 1.05); };
    card(0, "Best|Rap|Album", "The College Dropout", 1, 2, f1, "Kanye West  \u00b7  Winner");
    card(1, "The|Black|Album", "The Black Album", 1, 1, (x, y, w, h) => cover(c, seq.jay[4], x, y, 150, h, 1.7, .5, .3), "Jay-Z  \u00b7  Nominee");
    card(2, "Suit", "Suit", 0, 0, null, "Nelly  \u00b7  Nominee");
    card(3, "The|DEFinition", "The DEFinition", 0, 1, null, "LL Cool J  \u00b7  Nominee"); card(4, "To the 5|Boroughs", "To the 5 Boroughs", 0, 1, null, "Beastie Boys  \u00b7  Nominee"); card(5, "2005", "47th Annual Awards", 0, 0, null, "Los Angeles");
  }
  function sPage(kf, k) {
    const y = (q) => line([[80, -360], [81, -170], [82, -74], [83, -30], [84, -11], [85, -3], [87, 0], [92, 10], [97, 26]], q), z = (q) => line([[80, .86], [82, .93], [84, .985], [87, 1.02], [92, 1.05], [93, 1.066], [94, 1.1], [95, 1.16], [96, 1.27], [97, 1.44]], q);
    const x = (q) => line([[80, 0], [92, 0], [93, 10], [94, 38], [95, 100], [96, 220], [97, 420]], q);
    const fast = k < 85 || k > 92;
    blur(P, fast ? 16 : 1, (c, u) => { const q = kf + u * .7, s = z(q); c.save(); fill(c, "#0b0c0c"); c.translate(960 - x(q), 60); c.scale(s, s); c.drawImage(page, -960, y(q) - 40); c.restore(); });
    P.save(); P.globalCompositeOperation = "multiply"; const g = P.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "#777"); g.addColorStop(.12, "#fff"); g.addColorStop(.62, "#fff"); g.addColorStop(.82, "#4a4a4a"); g.addColorStop(1, "#0c0c0c"); fill(P, g); const v = P.createLinearGradient(0, 700, 0, H); v.addColorStop(0, "#fff"); v.addColorStop(1, "#4c4c4c"); fill(P, v); P.restore();
    if (k === 80) burst(P, 1190, 462, width("Grammy", CAP * 1.1), 150, { a: .9 });
    if (k >= 81) blur2(kf, (q, a, c) => { c.save(); c.translate(1190 + x(q) * 1.7, 596); const s = lerp(1, z(q) / 1.05, clamp((q - 92) / 2)); c.scale(s, s); text(c, "Grammy", 0, 0, CAP * 1.1, { glow: 1.3, a }); c.restore(); }, k > 92 ? 18 : 1);
    F.con = 1.1;
  }
  // a word smeared by its own move: n faint copies
  function blur2(kf, draw, n, sh = .7) { if (n === 1) return draw(kf, 1, P); const t = T.getContext("2d"), L = mk2(), l = L.getContext("2d"); t.clearRect(0, 0, W, H); t.globalCompositeOperation = "lighter"; for (let j = 0; j < n; j++) { l.clearRect(0, 0, W, H); draw(kf + sh * (j + .5) / n, 1, l); t.globalAlpha = 1 / n; t.drawImage(L, 0, 0); } t.globalAlpha = 1; t.globalCompositeOperation = "source-over"; P.drawImage(T, 0, 0); }

  // S7, k 97-127 "to a $1.7 billion": white paper, a skewed burst, then one yellow line held through nine documents
  function sPaper(kf, k) {
    if (k >= 103) { fill(P, "#000"); burst(P, 700, 420, 620, 210, { skew: -.18, k: 1.5, a: k === 103 ? 1 : .8 }); return; }
    fill(P, "#f3f4ef"); P.save(); P.globalAlpha = .05; P.filter = "blur(1px)"; for (let i = 0; i < 26; i++) fill(P, i % 2 ? "#888" : "#bba", 0, rnd(i) * H, W, 1 + 3 * rnd(i, 2)); for (let i = 0; i < 6; i++) fill(P, "#777", rnd(i, 5) * W, 0, 2, H); P.restore();
    const wd = k < 100 ? "to" : "a", k0 = k < 100 ? 97 : 100, x = (q) => line([[0, 260], [1, 90], [2, 20], [3, 0], [9, -8]], q - k0);
    blur2(kf, (q, a, c) => text(c, wd, 960 + x(q), 640, 280, { al: "center", col: "#0b0c0c", glow: 0 }), k - k0 < 2 ? 22 : 1);
    F.mesh = .3; F.con = 1; F.vig = 0;
  }
  const HL = "$1.7 billion", HX = 690, HY = 574;
  function buildDocs() {
    // big: five lines of one size, the money on the third. page: the money's line between two small paragraphs. Every line is true.
    const D = [
      { bg: "#040906", fg: "#37b46a", f: "Mono", s: 100, ls: -.02, pre: "shoe sales of ", post: " in 2020. Up 31%",
        top: ["Yeezy began with one shoe, on sale in February 2015. Adidas made it and Kanye West drew it.", "The money came in yearly. Royalties were paid to the artist on every pair that was sold.", "In 2020 the royalties alone were $191 million."], low: ["A bank valued the whole sneaker business at $3.2 billion to $4.7 billion.", "The figures cover the partnership with Adidas and not the line made with Gap.", "Sales rose by 31 percent on the year before."] },
      { bg: "#040504", fg: "#d2d2cc", f: "LSerif", s: 128, big: [["", "The shoes he drew sold in"], ["", "every size, and brought in"], ["", " a year for the"], ["", "partnership with Adidas in"], ["", "2020, up thirty-one percent"]] },
      { bg: "#efefe9", fg: "#1a1a19", f: "LSerif", s: 128, big: [["In 2020, ", "sneaker sales came"], ["Adidas and ", "Yeezy sold up"], ["close to ", " of shoes in"], ["one year. ", "His own royalties"], ["came to ", "$191 million, and the"]] },
      { bg: "#f1f3f0", fg: "#111", f: "LSerif", s: 126, note: "Sneakers, annual sales", big: [["", ""], ["", ""], ["", " in sneakers, 2020"], ["", "with royalties of $191 million"], ["", "paid to the artist who drew them"]] },
      { bg: "#f7f7f5", fg: "#0d0d0d", f: "ID", w: 600, s: 116, ls: -.045, big: [["", ""], ["Year: ", "2020"], ["Sales: ", " of sneakers"], ["Growth: ", "31% on the year before"], ["Royalties: ", "$191 million"]] },
      { bg: "#e8dfc6", fg: "#1d1812", f: "Type", s: 112, ls: -.03, big: [["RE: ", "YEEZY, the shoe business"], ["Sales with ", "Adidas in 2020"], ["came to ", " or near it"], ["and the ", "royalties for the year"], ["came to ", "$191 million in all"]] },
      { bg: "#050d1a", fg: "#b9cdf0", f: "Mono", s: 100, ls: -.03, pre: "| 2020 | ", post: " | +31% |", top: ["| year | sneaker sales | change | partner | first shoe     | royalties    |", "|------|---------------|--------|---------|----------------|--------------|", "| 2020 | see below     | up     | Adidas  | February 2015  | $191 million |"], low: ["| low estimate of the business  | $3.2 billion |", "| high estimate of the business | $4.7 billion |", "|------|---------------|--------|---------|----------------|--------------|"] },
      { bg: "#050505", fg: "#e6e6e1", f: "LSerif", it: "italic", s: 130, big: [["", "A bank put the business at"], ["", "up to $4.7 billion, after"], ["", " of sales in one"], ["", "year. The first pair went on"], ["", "sale in February of 2015"]] },
      { bg: "#f1f1ec", fg: "#0a0a0a", f: "LSerif", w: 700, s: 126, big: [["", "One rapper, one partner,"], ["", "one shoe line, and nearly"], ["", " in a year of"], ["", "sneaker sales. Nobody in"], ["", "music sold more shoes"]] },
    ];
    D[8].big[3][1] = "sneaker sales in 2020, up"; D[8].big[4][1] = "31 percent on 2019";
    docs = D.map((d) => {
      const cv = mk(), c = cv.getContext("2d"); fill(c, d.bg);
      const { w = 400, it = "", ls = -.02 } = d, set = (z) => { c.font = `${it} ${w} ${z}px ${d.f}`; c.letterSpacing = ls * z + "px"; }, STEP = 262, l = parseInt(d.bg.slice(1, 3), 16) > 120;
      set(d.s); const hw = c.measureText(HL).width; c.fillStyle = d.fg;
      const row = (pre, post, y, hl) => { c.fillText(pre, HX - c.measureText(pre).width, y); c.fillText(post, HX + (hl ? hw : 0), y); };
      if (d.big) d.big.forEach(([a, b], j) => { const e = Math.abs(j - 2); c.save(); c.globalAlpha = e === 2 ? .6 : 1; if (e === 2) c.filter = "blur(5px)"; row(a, b, HY + (j - 2) * STEP, j === 2); c.restore(); });
      else { row(d.pre, d.post, HY, true); [[d.top, HY - 505], [d.low, HY + 345]].forEach(([L, y0], g) => L.forEach((t, j) => { const e = g ? j : 2 - j; c.save(); c.globalAlpha = .9 - e * .22; if (e) c.filter = `blur(${e * 1.8}px)`; c.font = `${w} 44px ${d.f}`; c.letterSpacing = "-1px"; c.fillText(t, 70 - 60 * (j % 2), y0 + j * 84); c.restore(); })); }
      if (d.note) { c.save(); c.globalAlpha = .55; c.font = "italic 400 40px LSerif"; c.letterSpacing = "0px"; c.fillText(d.note, HX, HY - 330); c.fillRect(HX, HY - 240, 1080, 2); c.restore(); }
      // each row sinks into the paper towards both sides, on its own width
      const g = c.createLinearGradient(0, 0, W, 0), h = d.bg; [[0, "ff"], [.05, "e0"], [.2, "70"], [.32, "00"], [.68, "00"], [.86, "90"], [.97, "f0"], [1, "ff"]].forEach(([a, b]) => g.addColorStop(a, h + b)); fill(c, g);
      const yy = c.createLinearGradient(0, 0, 0, H); [[0, "d0"], [.12, "30"], [.24, "00"], [.78, "00"], [.92, "40"], [1, "d0"]].forEach(([a, b]) => yy.addColorStop(a, h + b)); fill(c, yy);
      if (l) { const v = c.createRadialGradient(960, 540, 620, 960, 540, 1200); v.addColorStop(0, "rgba(60,58,44,0)"); v.addColorStop(1, "rgba(60,58,44,.42)"); fill(c, v); }
      c.fillStyle = "#f5e63a"; c.fillRect(HX - 12, HY - d.s * .84, hw + 22, d.s * 1.12);
      if (d.f === "Mono") { c.globalAlpha = .2; c.fillStyle = "#000"; for (let y = 0; y < d.s * 1.12; y += 6) c.fillRect(HX - 12, HY - d.s * .84 + y, hw + 22, 2); c.globalAlpha = 1; }
      set(d.s); c.fillStyle = "#0c0c08"; c.fillText(HL, HX, HY);
      return { cv, light: l, bg: d.bg };
    });
  }
  const DOCK = [105, 108, 111, 114, 117, 120, 122, 124, 126];
  function sDocs(kf, k) {
    let i = 0; DOCK.forEach((a, j) => { if (k >= a) i = j; });
    const d = docs[i], z = 1.02 + .012 * (kf - DOCK[i]) / 3;
    P.save(); P.translate(HX + 300, HY - 40); P.scale(z, z); P.drawImage(d.cv, -(HX + 300), -(HY - 40)); P.restore();
    if (!d.light) { const g = P.createRadialGradient(300, 534, 20, 300, 534, 190); g.addColorStop(0, d.bg + "f0"); g.addColorStop(.55, d.bg + "c0"); g.addColorStop(1, d.bg + "00"); fill(P, g, 80, 340, 440, 390); }
    if (k === 105) burst(P, 232, 480, 136, 76, { k: .7 });
    if (k >= 106 && !d.light) text(P, "to a", 232, 562, 92, { w: 500, glow: 1.6 });
    F.mesh = d.light ? .5 : .8; F.con = 1.04; F.vig = d.light ? 0 : .3;
  }
  // S8, k 128-142 "billion / dollar": his field of shoes from above, seen as an eye that opens and shuts
  function sEye(kf, k) {
    fill(P, "#000");
    if (k === 128) { burst(P, 760, 452, 400, 150, { k: 1.6 }); return; }
    const h = line([[129, 250], [130, 330], [133, 352], [136, 330], [137, 230], [138, 170], [140, 120], [142, 60], [143, 0]], kf), hot = step([[129, 2.4], [130, 1.25], [131, 1.05]], k), soft = step([[129, 9], [130, 0]], k);
    const L = mk2(), c = L.getContext("2d"); c.clearRect(0, 0, W, H);
    c.save(); c.filter = `grayscale(1) contrast(1.75) brightness(${1.05 * hot}) blur(${soft}px)`; const im = fr("spiral", k - 129), z = 1.12 - .01 * (kf - 129); c.translate(960, 520); c.scale(z, z); c.drawImage(im, -1600 * .506, -900 * .412, 1600, 900); c.restore();
    c.save(); c.globalCompositeOperation = "destination-in"; c.filter = "blur(16px)"; c.beginPath(); c.moveTo(430, 548); c.quadraticCurveTo(900, 536 - h * 1.75, 1500, 520); c.quadraticCurveTo(1000, 548 + h * 1.35, 430, 548); c.fill(); c.restore();
    P.drawImage(L, 0, 0); bloom(L, 26, .55);
    P.save(); const g = P.createRadialGradient(960, 520, 90, 960, 520, 330); g.addColorStop(0, "rgba(0,0,0,.72)"); g.addColorStop(.5, "rgba(0,0,0,.35)"); g.addColorStop(1, "rgba(0,0,0,0)"); fill(P, g); P.restore();
    if (k === 129) burst(P, 800, 470, 320, 110, { a: .8 });
    dollar(k, k - 137);
    F.con = 1.05;
  }
  // light spilling out of the bright parts
  function bloom(src, r, a) { const t = T.getContext("2d"); t.globalCompositeOperation = "source-over"; t.globalAlpha = 1; t.filter = "none"; t.clearRect(0, 0, W, H); t.drawImage(src, 0, 0); P.save(); P.globalCompositeOperation = "screen"; P.globalAlpha = a; P.filter = `blur(${r}px) contrast(1.3)`; P.drawImage(T, 0, 0); P.restore(); }
  function dollar(k, j) {
    if (k >= 130) text(P, "billion", 960, 560, 132, { al: "center", w: 400, ls: -.045 });
    const w = width("dollar", 150) * 1.16;
    if (j === 0 || j === 1) burst(P, 960 - w / 2 - (j ? 0 : 14), 590, w + (j ? 0 : 28), j ? 104 : 128, { k: 1.1 });
    if (j > 1) text(P, "dollar", 960, 684, 150, { al: "center", w: 600 });
  }
  // S9, k 143-168 "sneaker / line": his shoes blink on out of the black, all round the words, then shut
  const SH = [[0, 330, 250, 620, 0], [4, 1560, 200, 560, 2], [1, 960, 930, 640, 1], [3, 1640, 640, 600, 4], [2, 300, 760, 580, 3], [5, 960, 160, 560, 6], [1, 1700, 980, 420, 8], [0, 1290, 420, 300, 10], [4, 660, 420, 280, 7], [3, 120, 1010, 420, 9], [2, 1330, 860, 330, 12], [5, 60, 480, 380, 11], [0, 640, 60, 300, 13], [3, 1900, 400, 420, 5]];
  function sShoes(kf, k) {
    fill(P, "#000");
    const z = 1 + .0055 * (kf - 143);
    P.save(); P.translate(960, 540); P.scale(z, z); P.translate(-960, -540);
    SH.forEach(([i, x, y, w, d], n) => {
      const a = 143 + d * .62, open = line([[a - .1, 0], [a + .9, .55], [a + 2, 1], [a + 7 + 6 * rnd(n, 3), 1], [a + 8.4 + 6 * rnd(n, 3), .12], [a + 9.6 + 6 * rnd(n, 3), .95], [161.5 + 2 * rnd(n, 5), .9], [164.2 + 1.6 * rnd(n, 5), 0]], kf);
      if (open <= .02) return;
      const im = mono("shoe" + i, img["shoe" + i], "grayscale(1) contrast(1.55) brightness(.92)"), h = w * im.height / im.width, first = kf < a + 1;
      P.save(); P.translate(x, y); P.rotate((rnd(n, 1) - .5) * .5); P.scale(rnd(n, 2) > .5 ? -1 : 1, open); P.globalAlpha = lerp(.45, 1, rnd(n, 7)) * (open < .5 ? .8 : 1); P.filter = `blur(${lerp(0, 5, rnd(n, 6)) + (first ? 7 : 0)}px)${first ? " brightness(2)" : ""}`;
      P.drawImage(im, -w / 2, -h / 2, w, h); P.restore();
    });
    P.restore(); bloom(P.canvas, 22, .6);
    P.save(); const g = P.createRadialGradient(960, 570, 60, 960, 570, 460); g.addColorStop(0, "rgba(0,0,0,.72)"); g.addColorStop(.6, "rgba(0,0,0,.4)"); g.addColorStop(1, "rgba(0,0,0,0)"); fill(P, g); P.restore();
    if (k < 166) { text(P, "sneaker", 960, 560, 150, { al: "center", w: 400, ls: -.045 }); const w = width("line", 150) * 1.2; if (k === 150) burst(P, 960 - w / 2, 580, w, 120, { k: 1.1 }); if (k >= 151) text(P, "line", 960, 686, 150, { al: "center" }); }
    if (k >= 167) { fill(P, "#000"); k === 167 ? burst(P, 980, 420, 560, 210, { skew: -.18, k: 1.7 }) : burst(P, 560, 370, 800, 330, { skew: -.18, k: 2 }); }
    F.con = 1.12;
  }
  // S10, k 169-187: his name as wide as the frame in a hairline serif, over the stage
  function sName(kf, k) {
    const cut = [[169, "c1", 1.02, .5, .55], [172, "c3", 1.0, .5, .42], [177, "c5", 1.04, .5, .5], [180, "c2", 1.02, .5, .4], [184, "c4", 1.05, .5, .45]]; let c0 = cut[0]; for (const c of cut) if (k >= c[0]) c0 = c;
    const hot = step([[169, 2.1], [170, 1.7], [171, 1.15], [172, 1], [177, 1.9], [178, 1.2], [179, 1]], k), soft = step([[169, 26], [170, 18], [171, 2], [172, 0], [177, 16], [178, 2], [179, 0]], k);
    P.save(); P.filter = `${soft ? `blur(${soft * .7}px) ` : ""}brightness(${(c0[1] === "c2" ? .66 : .86) * hot})`; cover(P, fr(c0[1], k - c0[0]), 0, 0, W, H, c0[2] + .004 * (kf - c0[0]), c0[3], c0[4]); P.restore();
    const one = k < 177, w = one ? "Kanye" : "West", ls = -.045, size = (one ? 1580 : 1500) / width(w, 100, { f: "FrThin", w: 400, ls }) * 100, sy = one ? 1.26 : 1.16, y = one ? 818 : 930, o = { f: "FrThin", w: 400, ls, al: "center", sy };
    if (soft > 10) { P.save(); P.filter = `blur(${soft}px)`; for (let j = 0; j < 14; j++) text(P, w, 960 + 15 * Math.cos(j), y + 15 * Math.sin(j), size, { ...o, glow: 0 }); P.restore(); }
    text(P, w, 960, y, size, { ...o, glow: .75, soft });
    F.con = 1.12;
  }
  // S11, k 188-208 "had / it / all": four screens land one by one, then the camera pulls back over a wall of them
  const FOUR = [["q0", -1, -1], ["q1", 1, -1], ["q2", 1, 1], ["q3", -1, 1]];
// [clip, x, y, width] round the four, in their pixels: uneven on purpose, like the reel's; "crt" is a blue monitor counting
  const WALL = [["w14", -1560, -1170, 1000], ["w12", -560, -850, 820], ["w20", 400, -1000, 640], ["c4", 1150, -770, 1060], ["w01", 2080, -1190, 840], ["w10", -2270, -560, 860], ["w02", -1370, -340, 640], ["w17", 1470, -170, 800], ["w07", 2290, -330, 720],
    ["w13", -2090, 190, 940], ["c2", -1270, 240, 520], ["speech", 1310, 380, 560], ["w06", 2080, 420, 980], ["w18", -1650, 850, 860], ["fire", -720, 850, 960], ["w16", 230, 800, 560], ["w11", 960, 940, 760], ["jay", 1830, 1110, 880], ["w05", 2560, 1020, 560],
    ["w19", -2540, 900, 700], ["c5", -260, 1330, 740], ["w21", 640, 1370, 620], ["w08", -1240, 1390, 700], ["w22", 1330, 1480, 520], ["crt", -2500, -1200, 860], ["crt", 2560, -790, 760]].map((a, n) => [...a, n]);
  function crt(c, x, y, w, h, k, n) { fill(c, "#1238b4", x, y, w, h); c.save(); c.beginPath(); c.rect(x, y, w, h); c.clip(); c.fillStyle = "#dfeaff"; c.font = `700 ${h * .3}px Mono`; c.letterSpacing = "0px"; c.fillText(n % 2 ? "DECK 2" : "DECK 1", x + w * .1, y + h * .42); c.fillText("00:0" + (1 + Math.floor((k - 194) / 12)), x + w * .1, y + h * .84); c.fillStyle = "rgba(0,8,40,.4)"; for (let q = 0; q < h; q += 12) c.fillRect(x, y + q, w, 5); c.restore(); }
  function sFour(kf, k) {
    const z = (q) => line([[188, 1], [194.6, 1.015], [195, .97], [196, .81], [197, .69], [198, .6], [199, .535], [200, .485], [202, .425], [204, .392], [206, .374], [209, .36]], q);
    const st = [[188, 189], [189, 190], [191, 192], [192, 193]];
    blur(P, k >= 194 && k < 203 ? 14 : 1, (c, u) => {
      const s = z(kf + u * .7); fill(c, "#000"); c.save(); c.translate(960, 540); c.scale(s, s);
      if (k >= 194) for (const [src, x, y, w, n] of WALL) {
        const on = 194.7 + 6.5 * clamp((Math.hypot(x, y * 1.4) - 900) / 2300) + 2.2 * rnd(n, 4), h = w * .5625; if (kf < on) continue;
        if (kf < on + 1) fill(c, "#f1f4ee", x - w / 2, y - h / 2, w, h); else if (src === "crt") crt(c, x - w / 2, y - h / 2, w, h, k, n);
        else { c.globalAlpha = lerp(.62, 1, rnd(n, 5)); cover(c, loop(src, (k + n * 3) / 2), x - w / 2, y - h / 2, w, h); c.globalAlpha = 1; }
      }
      FOUR.forEach(([n, x, y], i) => {
        const X = x < 0 ? -960 : 0, Y = y < 0 ? -540 : 0;
        if (i === 1 && k === 188) return; if (k < st[i][0]) return;
        if (k < st[i][1]) return fill(c, "#f1f4ee", i === 0 ? -960 : X, Y, i === 0 ? 1920 : 960, 540);
        c.save(); if (k === st[i][1]) c.filter = "blur(9px)"; c.drawImage(fr(n, (k - 188) / 2), X, Y, 960, 540); c.restore();
      });
      c.restore();
    });
    const at = (s, y = 590) => text(P, s, 960, y, CAP, { al: "center", glow: 1.4 });
    if (k >= 189 && k < 192) at("had"); if (k === 191) burst(P, 890, 480, 140, 120, { k: .9 });
    if (k >= 192 && k < 195) at("it"); if (k === 194) burst(P, 850, 476, 220, 124); if (k >= 195) at("all");
    F.con = 1.1; F.vig = k < 194 ? 0 : .35;
  }

  // ================================================================ REEL B: "until 2022, when he lost"
  // [clip, x, y, width, first b, last b, behind him?, opacity]; everything he had, popping round him, then going out in bursts
  const HAD = ["w09", "speech", "c4", "w20", "fire", "spiral", "win", "c1", "w16", "duo", "c2", "jay", "w23", "cover", "q1", "w03", "beat", "w17", "plaque", "w12", "c3", "w22", "q0", "grammy"], POP = [];
  (function () {
    // clear of the words on the left and of his head; the biggest hang top right and bottom right
    const zone = [[150, 150, 1], [480, 120, .8], [860, 110, .9], [1230, 150, 1], [1600, 200, 1.25], [1790, 480, .8], [1430, 470, 1], [140, 430, .7], [1160, 330, .6], [1700, 760, 1.1], [1330, 800, .9], [130, 760, .8], [420, 950, .9], [1120, 960, .8], [1600, 960, 1], [80, 980, .8], [660, 250, .7], [1030, 200, .6], [1860, 900, .7], [330, 260, .7]];
    for (let i = 0; i < 70; i++) {
      const early = i < 22, s = early ? -8 + Math.floor(rnd(i, 1) * 9) : Math.floor((i - 22) * .92 + rnd(i, 1) * 3), z = zone[(i * 7) % zone.length], w = [170, 230, 290, 360, 480, 640][Math.floor(Math.pow(rnd(i, 2), 1.35) * 6)] * z[2], life = 7 + Math.floor(rnd(i, 3) * 26);
      const end = Math.min(s + life, 47 + Math.floor(rnd(i, 4) * 13));
      if (end > s) POP.push([HAD[(i * 5 + 2) % HAD.length], z[0] + 150 * (rnd(i, 5) - .5), z[1] + 110 * (rnd(i, 6) - .5), w, s, end, rnd(i, 7) > .35, rnd(i, 8) < .22 ? .62 : 1, i]);
    }
  })();
  function sOffice(t) {
    const b = Math.floor((t - B0) * 30 + 1e-6), bf = (t - B0) * 30, z = 1.05 + .035 * out3(bf / 71), dim = lerp(1, .74, ss(50, 68, bf));
    const place = (c, im) => { c.save(); c.translate(960, 560); c.scale(z, z); c.drawImage(im, -960 - 10, -560, W, H); c.restore(); };
    P.save(); P.filter = "saturate(.55) brightness(1.46) contrast(1.42)"; place(P, img.office); P.restore();
    P.save(); P.globalCompositeOperation = "multiply"; let g = P.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "#232c2f"); g.addColorStop(.24, "#5d6c6c"); g.addColorStop(.42, "#e2e6da"); g.addColorStop(.72, "#f4ecd0"); g.addColorStop(1, "#8b8469"); fill(P, g);
    g = P.createRadialGradient(1300, 610, 120, 1300, 610, 1250); g.addColorStop(0, "#fffdf2"); g.addColorStop(.3, "#d8d3bd"); g.addColorStop(.62, "#7c8a86"); g.addColorStop(1, "#40504f"); fill(P, g); P.restore();
    P.save(); P.globalCompositeOperation = "soft-light"; g = P.createRadialGradient(1300, 560, 60, 1300, 560, 900); g.addColorStop(0, "rgba(255,220,150,.95)"); g.addColorStop(1, "rgba(0,46,56,.6)"); fill(P, g); P.restore();
    const pop = (c, back) => { for (const [n, x, y, w, s, e, bk, a, i] of POP) { if (bk !== back || b < s || b >= e) continue; c.globalAlpha = a * clamp((b - s + 1) / (1 + 2 * rnd(i, 9))) * (b === e - 1 ? .5 : 1); const h = w * (rnd(i, 10) > .8 ? 1.18 : .5625); cover(c, n === "grammy" ? img.win : img[n] || loop(n, b / 2 + i), x - w / 2, y - h / 2, w, h, 1.02); c.globalAlpha = 1; } };
    pop(P, true);
    P.save(); P.filter = "brightness(.42) contrast(1.15) sepia(.12)"; place(P, img.office_man); P.restore();
    pop(P, false);
    if (dim < 1) fill(P, `rgba(2,4,5,${1 - dim})`);
    // the year: its last digit on a reel of its own that rolls up from 1 to 2
    const X = 330, Y = 612, S = 272, dg = width("0", S, { w: 700, ls: 0 }) * .93, a = clamp((b - 13) / 3);
    if (b >= 5) { if (b === 5) burst(O, X + 6, Y - 336, width("until", CAP * .74), 92); else text(O, "until", X + 8, Y - 250, CAP * .76, { glow: 1.1 }); }
    if (a > 0) {
      const dl = (s, i, y, al) => text(O, s, X + i * dg, y, S, { w: 700, ls: -.02, a: al, glow: .7 });
      dl("2", 0, Y, a); dl("0", 1, Y, a); dl("2", 2, Y, a);
      const q = b < 27 ? 0 : [.16, .55, .82, .94, .985, 1][Math.min(5, b - 27)], ro = 244;
      dl("1", 3, Y - 28 - (q * ro), a * (b < 34 ? 1 : clamp(1 - (b - 33) / 7))); dl("2", 3, Y - 28 + ro - (q * (ro - 28)), a);
    }
    const line3 = b < 48 ? "" : b < 53 ? "when" : b < 56 ? "when he" : "when he lost";
    if (b === 47) burst(O, X + 6, Y + 52, width("when", CAP * .76), 92); if (b === 55) burst(O, X + 10 + width("when he ", CAP * .76), Y + 48, width("lost", CAP * .76), 96);
    if (line3) text(O, line3, X + 8, Y + 136, CAP * .76, { glow: 1.1 });
    F.mesh = .25; F.con = 1.16; F.sat = .95; F.bri = -.02; F.gain = [1.04, 1.0, .88]; F.ca = .8; F.blur = .6; F.grain = 1.1; F.vig = .35;
  }

  // ================================================================ REEL C: "all of it / to the only man who could ever beat him"
  const U1 = H / 220;       // the reel was measured on a 220-line picture
  const LT = [[1, 214], [2, 119], [4, 82], [6, 57], [8, 39], [10, 26], [12, 18], [14, -52], [16, -87], [17, -109], [18, -111], [20, -127], [21, -140], [23, -241], [25, -284], [27, -309], [29, -328], [30, -341], [32, -351], [34, -356]];
  const RT = [[0, 400], [6, 161], [8, 105], [10, 76], [12, 50], [14, 36], [16, 23], [18, 15], [19, -83], [21, -121], [23, -147], [25, -166], [27, -273], [29, -318], [30, -346], [32, -366], [34, -380]];
  function strip(c, x, top, cells) {
    let y = top; for (const [im, h, fy] of cells) {
      if (y < 220 && y + h > -12) {
        const Y = y * U1, h2 = h * U1; fill(c, "#070b0c", x - 24, Y - 49, 964, h2 + 98);
        c.save(); c.beginPath(); c.roundRect(x, Y, 900, h2, 5); c.clip(); cover(c, im, x, Y, 900, h2, 1, .5, fy); c.restore();
        c.save(); c.translate(x + 932, Y + h2 - 20); c.rotate(-Math.PI / 2); c.font = "700 26px Mono"; c.letterSpacing = "3px"; c.fillStyle = "rgba(38,112,152,.95)"; c.fillText("010021 102104 STS105", 0, 0); c.fillText("701 077", h2 - 190, 0); c.restore();
      }
      y += h + 10;
    }
  }
  function sheets(c, f) {
    fill(c, "#000");
    strip(c, 20, step(LT, f), [[img.p2, 155, .36], [img.p5, 195, .5], [img.p1, 195, .5]]);
    if (f >= 6) strip(c, 972, step(RT, f), [[img.p3, 195, .5], [img.p4, 195, .5], [img.p0, 195, .5]]);
    if (f === 2 || f === 3) { c.save(); c.globalCompositeOperation = "difference"; const g = c.createLinearGradient(0, 0, 640, 500); g.addColorStop(0, "#c9c9c9"); g.addColorStop(1, "#f6f6f6"); fill(c, g, 0, 0, 640, H); c.restore(); }
    if (f === 10 || f === 11) neg(c, 960, step(RT, f) * U1 - 6, 960, H);
    if (f === 25 || f === 26) { const g = c.createRadialGradient(640, 650, 60, 700, 640, 1350); g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(.3, "rgba(250,250,250,.95)"); g.addColorStop(1, "rgba(230,230,230,.12)"); fill(c, g); }
  }
  const VX = [192, 448, 704, 958, 1216, 1470, 1726];
  function portrait(c, q) {
    const z = 1.05 - .0011 * (q - 47), dx = 350 + .5 * (q - 47);
    c.save(); c.filter = "contrast(1.05) saturate(1.05)"; c.translate(960, 540); c.scale(z, z); c.translate(-960, -540); c.drawImage(img.portrait, dx, 0, W, H); c.translate(dx + 1, 0); c.scale(-1, 1); c.drawImage(img.portrait, 0, 0, W, H); c.restore();
    c.save(); const g = c.createLinearGradient(0, 0, 900, 0); g.addColorStop(0, "rgba(6,4,5,.55)"); g.addColorStop(1, "rgba(6,4,5,0)"); fill(c, g, 0, 0, 900, H); c.restore();
  }
  function nameC(c, two, dark, off = 0, o = {}) { const x = 276, s = 205; const col = dark ? "rgba(22,14,30,.86)" : "#eef0ee"; if (two !== 2) text(c, "Kanye", x + off, 512, s, { f: "FrText", w: 400, ls: -.055, col, glow: dark ? 0 : .25, ...o }); if (two) text(c, "West", x + off, 676, s, { f: "FrText", w: 400, ls: -.055, col, glow: dark ? 0 : .25, ...o }); }
  function sSheets(t) {
    const cf = (t - C0) * 30 + 1e-6, f = Math.floor(cf);
    if (f < 36) sheets(P, f);
    else if (f < 59) {
      const S = mk2(), sc = S.getContext("2d"); sc.setTransform(1, 0, 0, 1, 0, 0); sc.globalAlpha = 1; sc.filter = "none";
      if (f < 45) { sheets(sc, 34); P.drawImage(S, 0, 0); }
      sc.clearRect(0, 0, W, H); portrait(sc, cf);
      const put = (x0, x1, r0, r1, veil = 0, col = "236,240,236") => { const y = r0 * 180, w = x1 - x0, h = (r1 - r0) * 180; P.drawImage(S, x0, y, w, h, x0, y, w, h); if (veil) fill(P, `rgba(${col},${veil})`, x0, y, w, h); };
      if (f < 38) { fill(P, "rgba(236,240,236,.34)", 0, 0, 448, 180); }
      else if (f < 40) { put(0, 448, 0, 1); put(448, 1216, 0, 1, .74); }
      else if (f < 42) { put(0, 1216, 0, 1); put(1216, W, 0, 1, .3); put(0, 1216, 1, 2, .92); neg(P, 0, 360, 704, 180); fill(P, "rgba(240,242,240,.35)", 0, 360, 704, 180); }
      else if (f < 44) { put(0, W, 0, 1); put(0, 1216, 1, 2); put(1216, W, 1, 2, .42); put(0, 958, 2, 3, .3); put(958, W, 2, 3, .93); }
      else if (f < 45) { put(0, W, 0, 3); put(0, 1216, 3, 4, .3); put(1216, W, 3, 4, .93); put(0, 958, 4, 5, .93); }
      else if (f < 47) { put(0, W, 0, 5); P.save(); P.beginPath(); P.rect(0, 540, 704, 180); P.clip(); fill(P, "#a78bd8", 0, 540, 704, 180); P.globalAlpha = .5; P.globalCompositeOperation = "screen"; P.drawImage(S, 0, 540, 704, 180, 0, 540, 704, 180); P.restore(); put(0, 958, 5, 6, .3); put(958, W, 5, 6, .93); }
      else put(0, W, 0, 6);
      P.save(); P.fillStyle = "rgba(232,238,232,.55)"; for (const x of VX) P.fillRect(x - 1, 0, 2, H); for (let y = 180; y < H; y += 180) P.fillRect(0, y - 1, W, 2); P.restore();
      if (f >= 40 && f < 42) nameC(O, 0, true); if (f >= 42 && f < 44) nameC(O, 0, false, 14, { a: .85 }); if (f === 44) nameC(O, 1, false, 6, { a: .8 }); if (f === 45 || f === 46) { nameC(O, 0, false); nameC(O, 2, true); } if (f >= 47) nameC(O, 1, false);
      F.con = 1.06;
    } else {
      const g = f, hot = step([[59, 2.35], [60, 1.75], [61, 1.5], [62, 1.36], [63, 1.26], [64, 1.17], [65, 1.08], [66, 1.0], [68, .93], [74, .9]], g), y = step([[59, 176], [60, 92], [61, 84], [62, 60], [63, 40], [64, 22], [65, 10], [66, 0]], g);
      const x = line([[59, 210], [60, 172], [61, 150], [62, 120], [63, 92], [64, 66], [65, 42], [66, 22], [68, 2], [72, -34], [78, -52], [94, -70]], cf);
      const g0 = P.createLinearGradient(0, 0, 0, 190); g0.addColorStop(0, "#bdbdb8"); g0.addColorStop(1, "#f4f4ee"); fill(P, g0);
      P.save(); P.filter = `brightness(${hot}) contrast(1.12) sepia(.36) saturate(1.25)${g < 62 ? " blur(2px)" : ""}`; P.drawImage(fr("beat", g - 59), -300 + x, y, 2360, 1327); P.restore();
      P.save(); P.globalCompositeOperation = "multiply"; const k = clamp((g - 58) / 7), m = P.createRadialGradient(820, 500, 200, 900, 560, 1300); m.addColorStop(0, "#fff"); m.addColorStop(1, `rgb(${255 - 125 * k},${255 - 150 * k},${255 - 185 * k})`); P.fillStyle = m; P.fillRect(0, y, W, H); P.restore();
      if (g >= 59) text(O, "beat", 1090, 640, 128, { f: "LSans", w: 400, ls: -.06, glow: .25 });
      if (g >= 64) { const q = cf - 65, e = out3((q + 1) / 10); text(O, "him", lerp(1500, 1356, e), 640, 188, { f: "LSans", w: 700, it: "italic", ls: -.055, a: lerp(.35, 1, clamp((q + 1) / 11)), glow: .25 }); }
      F.con = 1.08; F.gain = [1.03, .99, .84];
    }
    // the small italic on black, then the bold serif that builds in the gap between the strips
    const it = (s) => { O.save(); O.shadowColor = "rgba(0,0,0,.95)"; O.shadowBlur = 16; O.font = "italic 400 76px IS"; O.letterSpacing = "-1px"; O.textAlign = "center"; O.fillStyle = "#fcfdfc"; for (let j = 0; j < 3; j++) O.fillText(s, 962, 556); O.restore(); };
    if (f < 5) it("all"); else if (f < 13) it("all of it");
    const se = f < 13 ? "" : f < 18 ? "to" : f < 23 ? "to the" : f < 32 ? "the only" : f < 40 ? "the only man" : "";
    if (se && !(f === 25 || f === 26)) { O.save(); O.shadowColor = "rgba(0,0,0,.75)"; O.shadowBlur = 26; O.font = "700 112px LSerif"; O.letterSpacing = "-7px"; O.textAlign = "center"; O.fillStyle = "#fcfdfc"; O.fillText(se, 957, 576); O.restore(); }
    F.mode = 2; F.mesh = 1; F.ca = 1.1; F.blur = 1.05; F.vig = .35; if (f < 47) { F.con = .92; F.bri = .012; }
  }

  // ================================================================ the finish, in one shader pass
  const FS = `precision highp float; varying vec2 v; uniform sampler2D uP, uO; uniform vec2 uR; uniform vec4 uA, uB, uC, uX; uniform vec3 uG; uniform vec2 uK[14], uL[8];
  float hash(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
  void main(){
    vec2 p = v * 2. - 1.; float r = dot(p * vec2(1., .8), p * vec2(1., .8));
    float e = smoothstep(.70, 1.04, sqrt(p.x * p.x + .42 * p.y * p.y)) * .85 + smoothstep(.86, 1.04, abs(p.y)) * .45;
    vec2 ca = p * r * uA.z * vec2(1., uR.x / uR.y) * 5.2 / uR.x; float rad = 10. * uA.w * e;
    vec3 c = vec3(0.), t = vec3(0.), a = vec3(0.); float n = 0.;
    bool B = rad > 4., E = rad > .5, X = v.x > uX.x && v.y > uX.y && v.x < uX.z && v.y < uX.w;   // X: near the overlay's own box
    for (int i = 0; i < 14; i++) {
      vec2 o = vec2(0.); if (i > 0 && !E || i > 7 && !B) break;
      if (E) o = (B ? uK[i] : i < 8 ? uL[i] : vec2(0.)) * rad / uR;
      vec2 u1 = v + o + ca, u2 = v + o, u3 = v + o - ca;
      c += vec3(texture2D(uP, u1).r, texture2D(uP, u2).g, texture2D(uP, u3).b);
      if (X) { vec4 t1 = texture2D(uO, u1), t2 = texture2D(uO, u2), t3 = texture2D(uO, u3); t += vec3(t1.r, t2.g, t3.b); a += vec3(t1.a, t2.a, t3.a); }
      n += 1.;
    }
    c /= n; t /= n; a /= n;
    float l = dot(c, vec3(.299, .587, .114));
    c = mix(vec3(l), c, uB.z); c = (c - .5) * uB.w + .5 + uC.x; c *= uG; c = clamp(c, 0., 1.);
    l = dot(c, vec3(.299, .587, .114)); vec2 g = gl_FragCoord.xy;
    if (uA.x < 1.5) { vec2 q = mat2(.866, -.5, .5, .866) * g * 6.2831853 / 5.7; float m = .5 * (cos(q.x) + cos(q.y)); c *= 1. + uA.y * .78 * pow(1. - l, 2.1) * m * smoothstep(.0, .06, l + .02); c += uA.y * .012 * m * (1. - l); }
    else { float m = .5 * (cos((g.x + g.y) * .7283) + cos((g.x - g.y) * .7283)); c += uA.y * .021 * m; }
    c = c * (1. - a) + t;
    if (uC.y > .5) c = 1. - c;
    c *= 1. - uB.x * smoothstep(.55, 1.75, r) * .9; c += (hash(floor(g * .75) + uC.z) - .5) * .036 * uB.y;
    gl_FragColor = vec4(c, 1.); }`;
  function initGL() {
    glc = raw(W, H); gl = glc.getContext("webgl", { preserveDrawingBuffer: true, antialias: false, alpha: false }); if (!gl) throw new Error("WebGL is not available: the finish needs it");
    const sh = (ty, s) => { const o = gl.createShader(ty); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; };
    const pr = gl.createProgram(); gl.attachShader(pr, sh(gl.VERTEX_SHADER, "attribute vec2 p; varying vec2 v; void main(){ v = p * .5 + .5; gl_Position = vec4(p, 0., 1.); }")); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr); gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); const a = gl.getAttribLocation(pr, "p"); gl.enableVertexAttribArray(a); gl.vertexAttribPointer(a, 2, gl.FLOAT, false, 0, 0);
    U = (n) => gl.getUniformLocation(pr, n);
    const tx = (i, n) => { const o = gl.createTexture(); gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, o); for (const [k, x] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, x); gl.uniform1i(U(n), i); return o; };
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); texP = tx(0, "uP"); texO = tx(1, "uO"); gl.uniform2f(U("uR"), W, H);
    for (const [u, n] of [["uK[0]", 14], ["uL[0]", 8]]) gl.uniform2fv(U(u), Array.from({ length: n }, (_, i) => [Math.cos(i * 2.399963), Math.sin(i * 2.399963)].map((q) => q * Math.sqrt((i + .5) / n))).flat());
    gl.viewport(0, 0, W, H);
  }
  // the overlay's bounding box, so the shader reads it only there (24 px round it: the edge blur and the colour fringe reach that far)
  function box() {
    const d = new Uint32Array(O.getImageData(0, 0, W, H).data.buffer); let x0 = W, x1 = -1, y0 = -1, y1 = -1;
    for (let y = 0; y < H; y++) { const r = y * W; let a = 0; while (a < W && !d[r + a]) a++; if (a === W) continue; let b = W - 1; while (!d[r + b]) b--; if (y0 < 0) y0 = y; y1 = y; if (a < x0) x0 = a; if (b > x1) x1 = b; }
    return y0 < 0 ? [2, 2, 2, 2] : [(x0 - 24) / W, 1 - (y1 + 25) / H, (x1 + 25) / W, 1 - (y0 - 24) / H];
  }
  function finish(seed) {
    gl.uniform4f(U("uX"), ...box());
    gl.activeTexture(gl.TEXTURE0); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, P.canvas); gl.activeTexture(gl.TEXTURE1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, O.canvas);
    gl.uniform4f(U("uA"), F.mode, F.mesh, F.ca, F.blur); gl.uniform4f(U("uB"), F.vig, F.grain, F.sat, F.con); gl.uniform4f(U("uC"), F.bri, F.inv, seed, 0); gl.uniform3f(U("uG"), ...F.gain);
    gl.drawArrays(gl.TRIANGLES, 0, 3); out.drawImage(glc, 0, 0);
  }

  let drawn = -1;
  function renderAt(t) {
    t = clamp(t, 0, 14.12);
    const g = Math.round(t * 60) / 60; if (Math.abs(g - t) < 2e-4) t = g;   // the timeline and the seek event round the same frame's time differently
    if (t === drawn) return; drawn = t;
    for (const c of [P, O]) { c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.globalCompositeOperation = "source-over"; c.filter = "none"; c.clearRect(0, 0, W, H); }
    fill(P, "#000"); Object.assign(F, { mode: 1, mesh: 1, ca: 1, blur: 1, vig: .4, grain: 1, sat: 1, con: 1.05, bri: 0, inv: 0, gain: [1, 1, 1] });
    const kf = t * 24 + 1e-6, k = Math.floor(kf);
    if (t >= C0 - 1e-6) sSheets(t); else if (t >= B0 - 1e-6) sOffice(t);
    else if (k < 18) sRap(kf, k); else if (k < 23) sCrouch(kf, k); else if (k < 32) sTeeth(kf, k); else if (k < 53) sCork(kf, k); else if (k < 80) sJay(kf, k);
    else if (k < 97) sPage(kf, k); else if (k < 105) sPaper(kf, k); else if (k < 128) sDocs(kf, k); else if (k < 143) sEye(kf, k); else if (k < 169) sShoes(kf, k); else if (k < 188) sName(kf, k); else sFour(kf, k);
    finish((k * 7.31) % 61);
  }

  async function load(canvas, base = "assets/") {
    out = canvas.getContext("2d", { willReadFrequently: true }); P = mk().getContext("2d"); O = mk().getContext("2d"); tmp = mk(); T = mk();
    const get = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => (i.decode ? i.decode() : Promise.resolve()).then(() => ok(i), () => ok(i)); i.onerror = () => no(new Error("missing " + src)); i.src = base + src; });
    const jobs = FONTS.map((f) => document.fonts.load(f, "Aa$1"));
    for (const n of IMG) jobs.push(get(`img/${n}.webp`).then((i) => (img[n] = i)));
    for (const [n, c] of Object.entries(SEQ)) { seq[n] = []; for (let j = 0; j < c; j++) jobs.push(get(`seq/${n}/${String(j).padStart(2, "0")}.webp`).then((i) => (seq[n][j] = i))); }
    await Promise.all(jobs); initGL(); buildPage(); buildDocs();
    window.__sceneReady = true;
  }
  window.KanyeOpen = { load, renderAt, C0, B0 };
})();
