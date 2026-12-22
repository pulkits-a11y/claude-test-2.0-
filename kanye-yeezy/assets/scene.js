/* "The 350s. The 700s. People camping outside stores for days, until almost a tenth of everything Adidas sold was Yeezy."
   One canvas, drawn from the time alone, built on reel DhQRUnbK9u_ (REFERENCE.md). Every table below was measured on the reel.

   Time: the reel is a 24 fps video whose motion is stepped at 16 fps (every third frame repeats the one before). k is the frame
   on the 24 fps grid, step(k) = floor(2k / 3) the motion's own step, i a scene's step counted from its first frame. Only the
   flicker and the grain change on every k. */
(function () {
  const W = 1920, H = 1080, CX = 960, CY = 540, FPS = 24, FRAMES = 190;
  const INK = "#1b181b", RED = "#d8293f";
  const step = (k) => Math.floor((2 * k) / 3 + 1e-6), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  // scene, first frame. The words fall where the reel's own words fall (REFERENCE.md has the table)
  const CUTS = [["w350", 0], ["w700", 27], ["pan", 56], ["wide", 83], ["tenth", 110], ["sold", 137], ["yeezy", 162]];
  // smear, in parts of a step's travel: short on the pan, twice as long on the figures and the ending (measured). The first step of a
  // scene moves faster than its table can say, so its smear is given: px for the slides, parts of the distance from the centre for zooms
  const SHUT = { w350: .58, w700: .58, pan: .31, wide: .5, tenth: .66, sold: .66, yeezy: .66 }, FIRST = { w350: [.17], w700: [.17], pan: [142, 63], tenth: [92, 48], sold: [92, 48], yeezy: [.106] };

  // a table read between its steps (monotone cubic), and beyond them in a straight line
  function curve(T) {
    const n = T.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d.push(T[i + 1] - T[i]);
    m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
    return (x) => { if (x <= 0) return T[0] + m[0] * x; if (x >= n - 1) return T[n - 1] + m[n - 1] * (x - n + 1); const i = Math.floor(x), t = x - i, u = 1 - t; return T[i] * (1 + 2 * t) * u * u + m[i] * t * u * u + T[i + 1] * t * t * (3 - 2 * t) - m[i + 1] * t * t * u; };
  }

  // ---------------------------------------------------------------- tables
  const WALL = {   // zoom of the whole shot; the top row's slide, the bottom row's slide (px from the centre, before the zoom); letter spacing
    z: curve([1.878, 1.463, 1.283, 1.173, 1.112, 1.068, 1.036, 1.015, 1, .9897, .9835, .9792, .9762, .974, .9724, .9712, .9703, .9696, .969]),
    top: curve([286, 268, 238.7, 205.6, 170.2, 134.4, 99.5, 66, 35.5, 9.5, -10.8, -27.5, -41, -52, -61, -68, -73.5, -78, -81.5]),
    bot: curve([-115, -99.5, -74.5, -45, -15.8, 15.3, 45.9, 74.9, 101, 123.7, 141.2, 154.7, 165.7, 174.7, 182, 188, 192.8, 196.7, 199.8]),
    vt: curve([-270, -268, -258, -244, -222, -185, -173, -155, -133, -114, -100, -90, -82, -75, -70, -66, -63, -60, -58]),
    gap: curve([60, 52.4, 45.7, 39, 30.5, 22, 14, 6.3, 0, -4.2, -5.8, -6.6, -7, -7.2, -7.3, -7.4, -7.5, -7.6, -7.7]),
    // which letters show in each step, and how dark: the reel's own order for its seven letters
    on: [[0, 0, 0, 0, 0, 0, 0], [0, .47, 0, 0, 0, 0, 0], [0, 0, 0, 0, 1, 0, 0], [0, 0, 0, 1, 0, 1, .97], [0, 1, .44, 1, 0, 1, 0], [1, .86, 1, 0, 1, 0, 0], [1, 1, 1, .16, 1, 1, 0], [1, 1, 1, .19, 1, 1, 1], [.85, 1, 1, 1, 1, 1, 1]],
  };
  const PAN = {   // how far the camera has gone along the row, and the pull-back it starts before the cut
    x: curve([0, 138, 225, 307, 396, 500, 639, 845, 1176, 1563, 1809, 1959, 2057, 2125, 2171, 2201, 2219, 2229]),
    z: curve([1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, .997, .988, .976, .964, .95]),
  };
  const WIDE = {
    z: curve([1.06, 1.0507, 1.0423, 1.0353, 1.0293, 1.0242, 1.0199, 1.0161, 1.013, 1.0103, 1.0074, 1.0054, 1.004, 1.0028, 1.0017, 1.001, 1.0003, 1]),
    line: [0, 0, 0, 0, 0, .056, .318, .6, .75, .844, .906, .95, .98, 1],
  };
  const SLIDE = curve([448, 349, 290.5, 247, 213, 184, 158, 136, 117, 100, 85, 72, 60.5, 50, 41, 33, 26.5, 20.5, 15]);   // the single shoe's way to its place
  const BIG = curve([1.469, 1.324, 1.241, 1.186, 1.147, 1.12, 1.091, 1.069, 1.053, 1.041, 1.033, 1.027, 1.02, 1.0136, 1.011, 1.008, 1.005, 1.002, 1]);
  // the reel's brightness, frame by frame (253 = its white)
  const FLICKER = [
    251, 251, 252, 253, 253, 250, 243, 240, 239, 239, 250, 250, 245, 245, 249, 252, 253, 253, 247, 242, 243, 249, 252, 253, 254, 253, 253,
    249, 249, 252, 253, 251, 240, 244, 250, 245, 236, 236, 239, 240, 239, 236, 243, 246, 239, 243, 252, 252, 252, 247, 240, 238, 244, 252, 254, 253, 253,
    249, 238, 236, 246, 251, 245, 236, 239, 250, 251, 245, 235, 232, 232, 231, 238, 247, 244, 246, 250, 246, 249, 252, 252, 251, 251, 247,
    249, 250, 251, 249, 245, 245, 249, 251, 251, 247, 244, 242, 243, 249, 252, 253, 253, 252, 253, 253, 251, 240, 242, 252, 253, 253, 253,
    250, 245, 251, 247, 235, 233, 245, 252, 252, 245, 239, 245, 249, 249, 252, 253, 251, 240, 244, 250, 245, 236, 236, 239, 240, 239, 236,
    239, 244, 250, 246, 236, 235, 244, 251, 247, 243, 246, 251, 253, 253, 252, 244, 238, 238, 246, 250, 246, 249, 249, 242, 235,
    245, 252, 247, 244, 252, 247, 236, 235, 237, 243, 250, 250, 250, 252, 252, 249, 251, 253, 253, 253, 252, 252, 252, 252, 252, 250, 246, 246];

  // ---------------------------------------------------------------- what is on the board
  const ROW = ["350_low_turtledove", "350_v2_core_black_red", "350_v2_semi_frozen_yellow", "350_v2_clay", "350_v2_zebra", "wave_runner_700_solid_grey", "700_enflame_amber", "700_bright_blue", "700_inertia", "700_mnvn_phosphor"];
  const SOLD = ["superstar_cloud_white_core_black", "samba_og_cloud_white_core_black", "gazelle_indoor_collegiate_green", "forum_low_white_royal_blue", "handball_spezial_light_blue"];
  const GAP = 157, FEET = -270, SHOE = [145, 136], CAP = -173, CAPSIZE = 70;   // the row: spacing, floor, a shoe's largest width and height; the caption's baseline and size (wide shot's px)
  const CARD = { x: -524, y: -94, w: 984, h: 553.5, r: 14 }, HUB = [12, -93], BEND = [.68, .68, .7, .68, .78, .74, .68, .93, .72, .7];
  const Z2 = 2.23, YC = 335.9;                                           // the pan's camera on the same board

  let P, out, gl, glc, comp = "", tex = {}, prog = {}, fbo = {}, camp = [], meta = {};
  const img = {};
  const mk = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };

  // ---------------------------------------------------------------- drawing
  const curl = (s) => `${s}px YeezyCurl`, heros = (s) => `${s}px HerosBold`;
  function word(s, x, y, size, o = {}) { P.save(); P.font = (o.heros ? heros : curl)(size); P.textAlign = o.al || "left"; P.globalAlpha = o.a ?? 1; P.fillStyle = o.c || INK; P.wordSpacing = (o.ws || 0) + "px"; P.fillText(s, x, y); P.restore(); }
  const wide = (s, size, f = curl) => { P.save(); P.font = f(size); const w = P.measureText(s).width; P.restore(); return w; };
  // a shoe standing on (x, y), its middle and its floor, fitted into w x h
  function shoe(n, x, y, w, h, view = "08") { const m = meta[n + "_" + view], s = Math.min(w / (m[4] - m[2]), h / (m[5] - m[3])); P.drawImage(img["shoe_" + n + "_" + view], x - ((m[2] + m[4]) / 2) * s, y - m[5] * s, m[0] * s, m[1] * s); }
  const white = () => { P.setTransform(1, 0, 0, 1, 0, 0); P.globalAlpha = 1; P.fillStyle = "#fff"; P.fillRect(0, 0, W, H); };

  // "the 350s" / "the 700s": letters in the reel's random order while the spacing closes. The rows are drawn by the shader.
  function drawWall(i, text, rev) {
    P.setTransform(1, 0, 0, 1, 0, 0); P.clearRect(0, 0, W, H);
    const z = WALL.z(i), g = WALL.gap(i), S = 189, tr = -.047 * S, L = [...text]; P.font = heros(S); P.textAlign = "left"; P.fillStyle = INK;
    let x = 0; const X = L.map((c) => { const q = x; x += P.measureText(c).width + tr; return q; }), mid = (x - tr) / 2, on = WALL.on[Math.min(i, 8)], n = L.length; let j = 0;
    P.setTransform(z, 0, 0, z, CX, CY);
    L.forEach((c, q) => { if (c === " ") return; const a = i > 8 ? 1 : on[rev ? 6 - j : j]; j++; if (a) { P.globalAlpha = a; P.fillText(c, X[q] - mid + g * (q - (n - 1) / 2) - 4, 88); } }); P.globalAlpha = 1;
  }

  const LINE = ["people", "camping", "outside", "stores"], CUE = [2, 6, 11, 16];
  function caption(x, y, size, upto) { const gap = wide(" ", size), w = LINE.map((s) => wide(s, size)); let q = x - (w.reduce((a, b) => a + b, 0) + 3 * gap) / 2; LINE.forEach((s, j) => { if (j < upto) word(s, q, y + (j % 2 ? .052 : 0) * size, size); q += w[j] + gap; }); }

  function drawPan(i) {
    white(); const z = PAN.z(i), go = PAN.x(i) * 1.0929; P.setTransform(z, 0, 0, z, CX, CY); const y = (v) => Z2 * (v + YC);
    ROW.forEach((n, j) => { const x = 10 + j * GAP * Z2 - go; if (Math.abs(x) < 1500) shoe(n, x, y(FEET), SHOE[0] * Z2, SHOE[1] * Z2); });
    caption((PAN.x(17) - PAN.x(i)) * .955 - 22, y(CAP), CAPSIZE * Z2, CUE.filter((c) => i >= c).length);
  }

  function lines(p) {
    if (!p) return; P.strokeStyle = INK; P.lineWidth = 1.9; P.lineJoin = "round";
    ROW.forEach((n, j) => {
      const x0 = (j - 4.5) * GAP, y0 = FEET + 3, dx = HUB[0] - x0, dy = HUB[1] - y0, bx = x0 + dx * (.5 - .4 * Math.exp(-Math.abs(dx) / 120)), by = y0 + dy * BEND[j], pt = [];
      for (let q = 0; q <= 60; q++) { const t = q / 60, u = 1 - t; pt.push([u * u * x0 + 2 * u * t * bx + t * t * HUB[0], u * u * y0 + 2 * u * t * by + t * t * HUB[1]]); }
      let L = 0; const s = [0]; for (let q = 1; q < pt.length; q++) s.push((L += Math.hypot(pt[q][0] - pt[q - 1][0], pt[q][1] - pt[q - 1][1])));
      P.beginPath(); P.moveTo(...pt[0]); for (let q = 1; q < pt.length; q++) { if (s[q] <= L * p) { P.lineTo(...pt[q]); continue; } const f = (L * p - s[q - 1]) / (s[q] - s[q - 1]); P.lineTo(pt[q - 1][0] + f * (pt[q][0] - pt[q - 1][0]), pt[q - 1][1] + f * (pt[q][1] - pt[q - 1][1])); break; } P.stroke();
    });
  }
  function drawWide(i) {
    white(); const z = WIDE.z(i); P.setTransform(z, 0, 0, z, CX, CY); lines(WIDE.line[Math.min(i, 13)]);
    ROW.forEach((n, j) => shoe(n, (j - 4.5) * GAP, FEET, ...SHOE));
    const c = CARD; P.save(); P.beginPath(); P.roundRect(c.x, c.y, c.w, c.h, c.r); P.clip(); P.drawImage(camp[Math.min(camp.length - 1, i)], c.x, c.y, c.w, c.h); P.restore();
    if (i < 4) caption(4, CAP, CAPSIZE, 4);
    if (i >= 4) word("for", -684, 175, 86, { al: "center" });
    if (i >= 9) word("days", 652, 175, 86, { al: "center" });
  }

  // one shoe slides in; its words come up from below, one after the other; the black label opens beside it
  function rise(words, starts, x, y, size, i) {
    const gap = wide(" ", size), w = words.map((s) => wide(s, size)); let q = x - (w.reduce((a, b) => a + b, 0) + (words.length - 1) * gap) / 2;
    words.forEach((s, j) => { const n = i - starts[j]; if (n > 0) { const m = Math.min(4, n), up = m < 4 ? 8 : 0; for (let e = 0; e < (up ? 5 : 1); e++) word(s, q, y + (4 - m) * 23 + (up ? (e / 4 - .5) * up : 0), size, { a: up ? 1 - Math.pow(1 - [0, .17, .45, .75][m], .2) : 1 }); } q += w[j] + gap; });
  }
  function drawOne(i, names, words, starts, label, size, from, open) {
    white(); const x = -540 + SLIDE(i); P.setTransform(1, 0, 0, 1, CX, CY); shoe(names(i), x, 240, 462, 440); rise(words, starts, x, 338, 86, i);
    const n = i - from; if (n < 0) return; const ws = 12, wt = wide(label, size) + ws * (label.split(" ").length - 1), full = wt + 172, w = Math.round(full * open(n)), bx = x + 312, by = -51, h = 185;
    P.save(); P.beginPath(); P.rect(bx, by, w, h); P.clip(); P.fillStyle = INK; P.fillRect(bx, by, w, h); word(label, bx + 82, by + 141 - (191 - size) * .27, size, { c: "#f8f5f8", ws }); P.restore();
  }

  // the real box of a 350: brown card, the number in grey strokes
  function box350(x, y, w, h) {
    const f = .046; P.save(); P.beginPath(); P.moveTo(x, y); P.lineTo(x + w, y); P.lineTo(x + w * (1 + f), y + h); P.lineTo(x - w * f, y + h); P.closePath(); P.clip();
    P.drawImage(img.card, x - w * .06, y, w * 1.12, h * 1.06); const g = P.createLinearGradient(0, y, 0, y + h); g.addColorStop(0, "rgba(255,236,206,.16)"); g.addColorStop(.035, "rgba(70,36,10,.0)"); g.addColorStop(1, "rgba(70,36,10,.2)"); P.fillStyle = g; P.fillRect(x - w, y, w * 3, h);
    P.fillStyle = "rgba(60,32,12,.34)"; P.fillRect(x - w, y + 19, w * 3, 2); P.fillStyle = "rgba(255,240,214,.25)"; P.fillRect(x - w, y + 21, w * 3, 1.5);
    P.strokeStyle = "#3a3637"; P.lineWidth = 33; P.lineJoin = "round"; P.lineCap = "butt"; const cx = x + w / 2, t = y + 74, b = t + 262, a = 74;
    P.beginPath(); let u = cx - 196; P.moveTo(u - a, t); P.lineTo(u + a - 4, t); P.lineTo(u - 4, t + 104); P.quadraticCurveTo(u + a, t + 104, u + a, t + 183); P.quadraticCurveTo(u + a, b, u, b); P.quadraticCurveTo(u - a, b, u - a, b - 70); P.stroke();
    P.beginPath(); u = cx; P.moveTo(u + a - 4, t); P.lineTo(u - a + 8, t); P.lineTo(u - a + 2, t + 124); P.quadraticCurveTo(u - 30, t + 98, u + 6, t + 98); P.quadraticCurveTo(u + a, t + 100, u + a, t + 180); P.quadraticCurveTo(u + a, b, u, b); P.quadraticCurveTo(u - a, b, u - a, b - 66); P.stroke();
    P.beginPath(); u = cx + 196; P.moveTo(u, t); P.quadraticCurveTo(u + a, t, u + a, t + 76); P.lineTo(u + a, b - 76); P.quadraticCurveTo(u + a, b, u, b); P.quadraticCurveTo(u - a, b, u - a, b - 76); P.lineTo(u - a, t + 76); P.quadraticCurveTo(u - a, t, u, t); P.closePath(); P.stroke();
    P.lineWidth = 21; P.beginPath(); P.moveTo(u - 40, b - 74); P.lineTo(u + 40, t + 74); P.stroke(); P.restore();
  }
  function drawBig(i) {
    white(); const z = BIG(i), zw = 1 + (z - 1) * 1.12; P.setTransform(zw, 0, 0, zw, CX, CY);
    word("was", -790, -40, 350); if (i >= 3) word("yeezy", 930, -17, 338, { al: "right" });
    P.setTransform(z, 0, 0, z, CX, CY); P.translate(0, (z - 1) * 38); box350(-350, 188, 700, 372); shoe("350_v2_zebra", 0, 200, 620, 450, "07");
  }

  // ---------------------------------------------------------------- the falling notes: bent sheets turning in space
  const NOTES = (() => { let s = 77; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647), L = [];
    for (let j = 0; j < 27; j++) { const near = j % 3 === 1; L.push({ near, x: ((j * .618034 + .72) % 1) * 2240 - 1120, y: -640 - j * 58 - (near ? 60 : 0), v: (near ? 92 : 70) * (.9 + .2 * r()), s: near ? 1.04 + .2 * r() : .62 + .2 * r(), a: r() * 6.3, b: r() * 6.3, c: r() * 6.3, da: .1 + .13 * r(), db: (r() - .5) * .3, dc: (r() - .5) * .12, bend: (r() - .5) * 1.9, sw: 26 + 30 * r() }); } return L; })();
  const NU = 16, NV = 4;
  function noteMesh(o, i) {
    const a = o.a + o.da * i, b = o.b + o.db * i, c = o.c + o.dc * i, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c), F = 1700, V = [], w = 330 * o.s, h = 141 * o.s, X = o.x + Math.sin(o.a + i * .33) * o.sw, Y = o.y + o.v * i, pt = [];
    for (let q = 0; q <= NV; q++) for (let p = 0; p <= NU; p++) {
      const u = p / NU - .5, v = q / NV - .5, th = u * o.bend, R = w / (o.bend || 1e-3); let x = Math.abs(o.bend) < .05 ? u * w : R * Math.sin(th), y = v * h, zz = Math.abs(o.bend) < .05 ? 0 : R * (1 - Math.cos(th));
      let t = y * ca - zz * sa; zz = y * sa + zz * ca; y = t; t = x * cb + zz * sb; zz = -x * sb + zz * cb; x = t; t = x * cc - y * sc; y = x * sc + y * cc; x = t; const k = F / (F + zz); pt.push([X + x * k, Y + y * k, p / NU, q / NV, zz]);
    }
    for (let q = 0; q < NV; q++) for (let p = 0; p < NU; p++) { const A = q * (NU + 1) + p, B = A + 1, C = A + NU + 1, D = C + 1; for (const e of [A, B, C, B, D, C]) V.push(pt[e]); }
    return V;
  }
  function notes(i, near) {   // every triangle of one depth, far to near, into one buffer; the side facing us picks the face of the note
    const T = []; for (const o of NOTES) { if (o.near !== near) continue; const V = noteMesh(o, i); for (let q = 0; q < V.length; q += 3) { const [a, b, c] = [V[q], V[q + 1], V[q + 2]], ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), face = ar > 0 ? 0 : 1, li = .8 + .2 * Math.min(1, Math.abs(ar) / 700); T.push({ z: a[4] + b[4] + c[4], t: [a, b, c], face, li }); } }
    T.sort((p, q) => q.z - p.z); const F = new Float32Array(T.length * 3 * 6); let n = 0; for (const t of T) for (const v of t.t) { F[n++] = v[0] + CX; F[n++] = v[1] + CY; F[n++] = t.face ? 1 - v[2] : v[2]; F[n++] = v[3]; F[n++] = t.face; F[n++] = t.li; } return F;
  }

  // ---------------------------------------------------------------- shaders. Rows run downwards in every buffer; the last pass turns the picture over.
  const HEAD = "#version 300 es\nprecision highp float; out vec4 o; uniform sampler2D uI; const vec2 R = vec2(1920., 1080.), C = vec2(960., 540.);\n";
  const SH = {
    // smear: the picture averaged along its own movement (slides and zooms); for the wall also the two rows of thumbnails, tilted
    compose: `uniform sampler2D uA, uB; uniform int uN, uWall; uniform vec4 uS[112], uW[48]; uniform vec4 uTop, uBot; uniform vec2 uSz;
      vec2 mir(vec2 u){ return 1. - abs(1. - mod(abs(u), 2.)); }
      void main(){ vec2 p = gl_FragCoord.xy; vec3 c = vec3(0.);
        for (int i = 0; i < uN; i++) { vec4 s = uS[i]; vec4 t = texture(uI, mir((C + (p - C - s.xy) / s.z) / R));
          if (uWall == 1) { vec4 w = uW[i]; vec2 q = (p - C) / s.w; vec3 b = vec3(1.); float e = uTop.x - q.y;
            if (e > 0. && e < uTop.w) { float f = 1. - e / uTop.y, x = (w.z + (q.x - w.z) / f - w.x) * uTop.z, v = 1. - (e / f) / (uTop.w / (1. - uTop.w / uTop.y)); if (x > 0. && x < uSz.x) b = texture(uA, vec2(x / uSz.x, v)).rgb; }
            e = q.y - uBot.x; if (e > 0. && e < uBot.w) { float f = 1. + e / uBot.y, x = (w.w + (q.x - w.w) / f - w.y) * uBot.z; if (x > 0. && x < uSz.y) b = texture(uB, vec2(x / uSz.y, e / uBot.w)).rgb; }
            c += t.rgb + b * (1. - t.a); } else c += t.rgb; }
        o = vec4(c / float(uN), 1.); }`,
    // the circle blur of the wall: the picture turned 1.4 degrees either way about the centre and averaged, mixed in outside an ellipse
    spin: `void main(){ vec2 p = gl_FragCoord.xy, d = p - C; vec3 a = texture(uI, p / R).rgb; float m = smoothstep(.58, 1.1, length(d / C)); if (m < .004) { o = vec4(a, 1.); return; }
        vec3 s = vec3(0.); float n = 0.; for (int i = -9; i <= 9; i++) { float t = float(i) / 9. * .0247, w = 1. - .35 * abs(float(i)) / 9.; s += w * texture(uI, (C + vec2(d.x * cos(t) - d.y * sin(t), d.x * sin(t) + d.y * cos(t))) / R).rgb; n += w; } o = vec4(mix(a, s / n, m), 1.); }`,
    // the lens blur of the other shots: a gaussian that grows outside a circle set a little left of the centre
    lens: `uniform vec2 uD; uniform float uK, uF; void main(){ vec2 p = gl_FragCoord.xy; float g = uF > 0. ? uF : min(16., 50. * max(0., length((p - vec2(915., 540.)) / C) - .95)) * uK; if (g < .35) { o = texture(uI, p / R); return; }
        vec4 c = vec4(0.); float n = 0.; for (int i = -13; i <= 13; i++) { float x = float(i) / 13. * 2.6, w = exp(-.5 * x * x); c += w * texture(uI, (p + uD * x * g) / R); n += w; } o = c / n; }`,
    // the glitch: each point takes the lightest value found sideways of it, on the channels in uM
    wide: `uniform float uH; uniform vec3 uM; uniform int uC; void main(){ vec2 p = gl_FragCoord.xy; vec3 a = texture(uI, p / R).rgb, m = a; for (int i = -uC; i <= uC; i++) m = max(m, texture(uI, clamp((p + vec2(float(i) * uH, 0.)) / R, 0., 1.)).rgb); o = vec4(mix(a, m, uM), 1.); }`,
    note: `uniform sampler2D uA; in vec4 v; void main(){ vec3 c = (v.z < .5 ? texture(uI, v.xy) : texture(uA, v.xy)).rgb * v.w; o = vec4(c, 1.); }`,
    copy: `void main(){ o = texture(uI, gl_FragCoord.xy / R); }`,
    // finish: blue a hair lower than red, the reel's violet white, its flicker, its grain
    finish: `uniform sampler2D uG; uniform float uCa, uFl; uniform vec2 uO; void main(){ vec2 p = vec2(gl_FragCoord.x, R.y - gl_FragCoord.y); vec2 d = vec2(0., uCa * .5);
        vec3 c = vec3(texture(uI, (p + d) / R).r, texture(uI, p / R).g, texture(uI, (p - d) / R).b); c = min(c * vec3(1., .989, 1.004) * uFl, 1.); c += (texture(uG, (p + uO) / 512.).r - .5) * .2; o = vec4(c, 1.); }`,
  };
  function initGL() {
    glc = mk(W, H); gl = glc.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false, alpha: false }); if (!gl) throw new Error("WebGL 2 is not available: the blurs and the finish need it");
    const sh = (ty, s) => { const q = gl.createShader(ty); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); return q; };
    const VS = "#version 300 es\nin vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }", VN = "#version 300 es\nin vec4 a; in vec2 b; out vec4 v; void main(){ v = vec4(a.zw, b); gl_Position = vec4(a.x / 960. - 1., a.y / 540. - 1., 0., 1.); }";
    for (const [n, f] of Object.entries(SH)) { const g = gl.createProgram(); gl.attachShader(g, sh(gl.VERTEX_SHADER, n === "note" ? VN : VS)); gl.attachShader(g, sh(gl.FRAGMENT_SHADER, HEAD + f)); if (n !== "note") gl.bindAttribLocation(g, 0, "p"); gl.linkProgram(g); if (!gl.getProgramParameter(g, gl.LINK_STATUS)) throw new Error(n + gl.getProgramInfoLog(g)); prog[n] = { g, u: {} }; }
    const q = gl.createBuffer(); prog.quad = gl.createVertexArray(); gl.bindVertexArray(prog.quad); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    prog.nva = gl.createVertexArray(); prog.nbuf = gl.createBuffer(); gl.bindVertexArray(prog.nva); gl.bindBuffer(gl.ARRAY_BUFFER, prog.nbuf); const la = gl.getAttribLocation(prog.note.g, "a"), lb = gl.getAttribLocation(prog.note.g, "b"); gl.enableVertexAttribArray(la); gl.vertexAttribPointer(la, 4, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(lb); gl.vertexAttribPointer(lb, 2, gl.FLOAT, false, 24, 16);
    for (const n of ["a", "b", "c", "n"]) { const t = texture(null, W, H), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); fbo[n] = { f, t }; }
    // grain: mono, about two pixels wide, a new cut of it on every frame
    let s = 4242; const r = () => ((s = (s * 48271) % 2147483647) / 2147483647), N = 512; let g = new Float32Array(N * N); for (let i = 0; i < N * N; i++) g[i] = Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(6.2831853 * r());
    const K = [-2, -1, 0, 1, 2].map((x) => Math.exp(-.5 * (x / .85) ** 2)); for (const [dx, dy] of [[1, 0], [0, 1]]) { const h = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; K.forEach((k, j) => { v += k * g[((y + dy * (j - 2) + N) % N) * N + ((x + dx * (j - 2) + N) % N)]; }); h[y * N + x] = v; } g = h; }
    let sd = 0; for (const v of g) sd += v * v; sd = Math.sqrt(sd / g.length); const G = new Uint8Array(N * N); for (let i = 0; i < G.length; i++) G[i] = clamp(Math.round(127.5 + (g[i] / sd) * 1.7 / .2), 0, 255);
    tex.grain = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex.grain); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, N, N, 0, gl.RED, gl.UNSIGNED_BYTE, G); wrap(gl.REPEAT, gl.NEAREST);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); tex.p = texture(null, W, H); gl.viewport(0, 0, W, H);
  }
  function wrap(w, f) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); }
  function texture(src, w, h) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); if (src) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); wrap(gl.CLAMP_TO_EDGE, gl.LINEAR); return t; }
  // run a pass from `src` into `dst` (null: the screen). uniforms: numbers, vectors, or {i: int}, {t: texture}
  function pass(name, src, dst, u = {}) {
    const g = prog[name]; gl.useProgram(g.g); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.bindVertexArray(prog.quad); let unit = 0; const at = (k) => (g.u[k] !== undefined ? g.u[k] : (g.u[k] = gl.getUniformLocation(g.g, k)));
    const tx = (k, t) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(at(k), unit++); }; tx("uI", src.t || src);
    for (const [k, v] of Object.entries(u)) { if (v.t) tx(k, v.t); else if (v.i !== undefined) gl.uniform1i(at(k), v.i); else if (v.v4) gl.uniform4fv(at(k), v.v4); else if (typeof v === "number") gl.uniform1f(at(k), v); else gl["uniform" + v.length + "fv"](at(k), v); }
    if (name !== "note") gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  // ---------------------------------------------------------------- one step of a scene, blurred, into buffer a
  const SC = {
    w350: { d: (i) => drawWall(i, "the 350s", false), ca: .95 }, w700: { d: (i) => drawWall(i, "the 700s", true), ca: .95 }, pan: { d: drawPan, ca: .3 }, wide: { d: drawWide, ca: 1.8 },
    tenth: { d: (i) => drawOne(i, () => ROW[2], ["until", "almost"], [2, 4], "a tenth of", 191, 8, (n) => clamp([.03, .115, .23, .365, .52, .68, .845, 1][Math.min(n, 7)])), ca: .9 },
    sold: { d: (i) => drawOne(i, (j) => SOLD[j < 5 ? 0 : j < 8 ? 1 : j < 11 ? 2 : j < 14 ? 3 : 4], ["everything"], [2], "adidas sold", 168, 6, (n) => clamp([.025, .1, .215, .355, .51, .67, .835, 1][Math.min(n, 7)])), ca: .9 },
    yeezy: { d: drawBig, ca: .6 },
  };
  function compose(sc, i) {
    SC[sc].d(i); gl.bindTexture(gl.TEXTURE_2D, tex.p); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, P.canvas);
    const wall = sc === "w350" || sc === "w700", sh = SHUT[sc], first = FIRST[sc] && FIRST[sc][i], S = [], w = [], go = (f) => Math.abs(f(i + sh / 2) - f(i - sh / 2)); let n = 1;
    // n moments of the open shutter; e runs from -.5 (shutter opens) to .5 (closes)
    const spread = (m, f) => { n = m; for (let q = 0; q < m; q++) S.push(...f(m === 1 ? 0 : q / (m - 1) - .5)); };
    if (wall) {
      const m = sc === "w700" ? -1 : 1, z = WALL.z(i), r = first || go((x) => Math.log(WALL.z(x)));
      spread(clamp(Math.ceil(Math.max(r * 1000, go(WALL.top) * z) / 1.6), 3, 48), (e) => { const t = i + e * sh, k = Math.exp(-e * r); w.push(WALL.top(t) * m - 456.5 - 980, WALL.bot(t) * m - 54 - 845 - (m > 0 ? 953.3 : 0), WALL.vt(t) * m, -52 * m); return [0, 0, k, z * k]; });
    } else if (sc === "pan" || sc === "tenth" || sc === "sold") { const L = first || (sc === "pan" ? go(PAN.x) * 1.0929 : go(SLIDE)); spread(clamp(Math.ceil(L * 1.1) + 1, 1, 112), (e) => [-e * L, 0, 1, 1]); }
    else { const Z = sc === "wide" ? WIDE.z : BIG, r = first || go((x) => Math.log(Z(x))); spread(r < .0009 ? 1 : clamp(Math.ceil(r * 950) + 1, 3, 112), (e) => [0, 0, Math.exp(-e * r), 1]); }
    pass("compose", tex.p, fbo.a, { uN: { i: n }, uWall: { i: wall ? 1 : 0 }, uS: { v4: S }, ...(wall ? { uA: { t: tex[sc + "_top"] }, uB: { t: tex[sc + "_bottom"] }, uW: { v4: w }, uTop: [-214, 3690, 1280 / 913, 318], uBot: [231, 3900, 1280 / 845, 470], uSz: [img[sc + "_top"].sw, img[sc + "_bottom"].sw] } : {}) });
    if (wall) { pass("spin", fbo.a, fbo.b); pass("copy", fbo.b, fbo.a); return; }
    if (sc === "yeezy") for (const [near, sg] of [[false, 2.2], [true, 6.5]]) {   // the notes fall in front, out of focus
      const F = notes(i, near); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.n.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); pass("note", tex.front, fbo.n, { uA: { t: tex.back } }); gl.bindVertexArray(prog.nva); gl.bindBuffer(gl.ARRAY_BUFFER, prog.nbuf); gl.bufferData(gl.ARRAY_BUFFER, F, gl.DYNAMIC_DRAW); gl.drawArrays(gl.TRIANGLES, 0, F.length / 6);
      pass("lens", fbo.n, fbo.b, { uD: [1, 0], uK: 1, uF: sg }); pass("lens", fbo.b, fbo.n, { uD: [0, 1], uK: 1, uF: sg * 1.35 }); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pass("copy", fbo.n, fbo.a); gl.disable(gl.BLEND);
    }
    const K = sc === "wide" ? .5 : 1; pass("lens", fbo.a, fbo.b, { uD: [1, 0], uK: K, uF: 0 }); pass("lens", fbo.b, fbo.a, { uD: [0, 1], uK: K, uF: 0 });
  }

  let last = -1;
  function renderAt(t) {
    const k = clamp(Math.floor(t * FPS + .004), 0, FRAMES - 1); if (k === last) return; last = k;      // a 60 fps render holds each frame, as a 24 fps film does
    let c = CUTS[0], e = FRAMES; CUTS.forEach((q, j) => { if (k >= q[1]) { c = q; e = CUTS[j + 1] ? CUTS[j + 1][1] : FRAMES; } });
    const i = step(k) - step(c[1]), key = c[0] + i; if (key !== comp) { compose(c[0], i); comp = key; }
    let src = fbo.a;
    if (c[0][0] === "w" && c[0] !== "wide" && k >= e - 3) {                                          // red, everything, blue: one frame each before the cut
      const g = k - (e - 3), M = [[1, 0, 0], [1, 1, 1], [0, 0, 1]][g]; pass("wide", fbo.a, fbo.c, { uH: 1, uC: { i: 24 }, uM: M }); src = fbo.c; if (g === 1) { pass("wide", fbo.c, fbo.b, { uH: 28, uC: { i: 2 }, uM: M }); src = fbo.b; }
    }
    pass("finish", src, null, { uG: { t: tex.grain }, uCa: SC[c[0]].ca, uFl: (FLICKER[k] / 253) * .9935, uO: [(k * 197) % 512, (k * 331) % 512] }); out.drawImage(glc, 0, 0);
  }

  async function load(canvas, base = "assets/") {
    out = canvas.getContext("2d", { willReadFrequently: true }); P = mk(W, H).getContext("2d", { willReadFrequently: true }); P.imageSmoothingQuality = "high";
    const get = async (n, src) => { const i = new Image(); await new Promise((ok, no) => { i.onload = ok; i.onerror = () => no(new Error("missing " + src)); i.src = base + src; }); if (i.decode) await i.decode().catch(() => {}); if (n) img[n] = i; return i; };
    const face = async (n) => { const f = new FontFace(n, `url(${base}fonts/${n}.woff2)`); await f.load(); document.fonts.add(f); };
    meta = await (await fetch(base + "img/shoes.json")).json();
    await Promise.all([face("YeezyCurl"), face("HerosBold"), get("card", "img/card.webp"), get("front", "img/note_front.webp"), get("back", "img/note_back.webp"), ...["350", "700"].flatMap((w) => ["top", "bottom"].map((r) => get(`w${w}_${r}`, `img/wall_${w}_${r}.webp`))),
      ...[...ROW, ...SOLD].map((n) => n + "_08").concat("350_v2_zebra_07").map((n) => get("shoe_" + n, `img/shoe_${n}.webp`)), ...Array.from({ length: 19 }, (_, j) => get(null, `seq/camp/${String(j + 1).padStart(2, "0")}.webp`).then((i) => (camp[j] = i)))]);
    initGL(); tex.front = texture(img.front); tex.back = texture(img.back);
    for (const n of ["w350_top", "w350_bottom", "w700_top", "w700_bottom"]) { const i = img[n], c = mk(Math.round(i.width * .8), n.endsWith("top") ? 420 : 520), x = c.getContext("2d"); x.imageSmoothingQuality = "high"; x.drawImage(i, 0, 0, c.width, c.height); tex[n] = texture(c); img[n].sw = i.width; }
    last = -1; comp = ""; window.__sceneReady = true;
  }
  window.KanyeYeezy = { load, renderAt, FPS, FRAMES, CUTS };
})();
