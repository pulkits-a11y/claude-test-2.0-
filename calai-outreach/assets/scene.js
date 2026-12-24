/* "25 assistants sending 100 cold emails each, every single day, for two years. 220,000 creators contacted, and only 2,000 actually signed. 1%.
    But the outreach wasn't the real game. The real game was what he did with the ones who said yes."
   One canvas, drawn from the time alone, in the style of kanye-yeezy (reel DhQRUnbK9u_): its curves, smears, blurs, flicker and grain, with
   a crowd of phones in real space added.

   Time: a 24 fps picture whose motion is stepped at 16 a second. k is the picture, step(k) = floor(2k / 3) the motion's own step, i a
   scene's step counted from its first picture. Only the flicker and the grain change on every k. The voice starts at 40.90 s of the file. */
(function () {
  const W = 1920, H = 1080, CX = 960, CY = 540, FPS = 24, FRAMES = 405;
  const INK = "#1b181b", RED = "#d8293f", PALE = "#f8f5f8";
  const step = (k) => Math.floor((2 * k) / 3 + 1e-6), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const CUTS = [["team", 0], ["mail", 27], ["days", 78], ["crowd", 137], ["signed", 224], ["percent", 251], ["outreach", 284], ["game", 330], ["yes", 365]];
  const random = (s) => () => ((s = (s * 16807) % 2147483647) / 2147483647);

  // a table read between its steps (monotone cubic), and beyond them in a straight line
  function curve(T) {
    const n = T.length, d = [], m = []; for (let i = 0; i < n - 1; i++) d.push(T[i + 1] - T[i]);
    m[0] = d[0]; m[n - 1] = d[n - 2]; for (let i = 1; i < n - 1; i++) m[i] = d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]);
    return (x) => { if (x <= 0) return T[0] + m[0] * x; if (x >= n - 1) return T[n - 1] + m[n - 1] * (x - n + 1); const i = Math.floor(x), t = x - i, u = 1 - t; return T[i] * (1 + 2 * t) * u * u + m[i] * t * u * u + T[i + 1] * t * t * (3 - 2 * t) - m[i + 1] * t * t * u; };
  }
  const sum = (v) => { let s = 0; return [0, ...v.map((x) => (s += x))]; };

  // ---------------------------------------------------------------- tables: the reel's own, measured for kanye-yeezy, but for DAYS, CRANE and DOWN
  const WALL = {   // zoom of the whole shot; the upper rows' slide, the lower rows' slide; the letters' spacing
    z: curve([1.878, 1.463, 1.283, 1.173, 1.112, 1.068, 1.036, 1.015, 1, .9897, .9835, .9792, .9762, .974, .9724, .9712, .9703, .9696, .969]),
    top: curve([286, 268, 238.7, 205.6, 170.2, 134.4, 99.5, 66, 35.5, 9.5, -10.8, -27.5, -41, -52, -61, -68, -73.5, -78, -81.5].map((v) => (v + 81.5) * .8)),
    bot: curve([-115, -99.5, -74.5, -45, -15.8, 15.3, 45.9, 74.9, 101, 123.7, 141.2, 154.7, 165.7, 174.7, 182, 188, 192.8, 196.7, 199.8].map((v) => (v - 199.8) * .8)),
    vt: curve([-270, -268, -258, -244, -222, -185, -173, -155, -133, -114, -100, -90, -82, -75, -70, -66, -63, -60, -58]),
    gap: curve([60, 52.4, 45.7, 39, 30.5, 22, 14, 6.3, 0, -4.2, -5.8, -6.6, -7, -7.2, -7.3, -7.4, -7.5, -7.6, -7.7].map((v) => v * .42)),
    // which letters show in each step, and how dark: "25", then "assistants" out of order
    on: { 1: ".5 0", 2: "1 .47", 3: "1 1", 9: "1 1 0 .47 0 0 0 0 0 0 0 0", 10: "1 1 0 0 0 0 1 0 0 0 1 0", 11: "1 1 0 0 1 0 1 0 1 0 0 .97", 12: "1 1 1 .44 1 0 0 1 1 0 1 0", 13: "1 1 1 1 0 1 1 1 0 1 1 1", 14: "1 1 1 1 1 .16 1 1 1 1 1 0", 15: "1 1 .85 1 1 1 1 1 1 .3 1 1" },
  };
  const PANX = [0, 138, 225, 307, 396, 500, 639, 845, 1176, 1563, 1809, 1959, 2057, 2125, 2171, 2201, 2219, 2229];
  const WIDE = curve([1.06, 1.0507, 1.0423, 1.0353, 1.0293, 1.0242, 1.0199, 1.0161, 1.013, 1.0103, 1.0074, 1.0054, 1.004, 1.0028, 1.0017, 1.001, 1.0003, 1]), LINE = [.056, .318, .6, .75, .844, .906, .95, .98, 1];
  const SLIDE = curve([448, 349, 290.5, 247, 213, 184, 158, 136, 117, 100, 85, 72, 60.5, 50, 41, 33, 26.5, 20.5, 15, 10.5, 7, 4.5, 2.5, 1.2, .4, 0]);
  const BIG = curve([1.469, 1.324, 1.241, 1.186, 1.147, 1.12, 1.091, 1.069, 1.053, 1.041, 1.033, 1.027, 1.02, 1.0136, 1.011, 1.008, 1.005, 1.002, 1]);
  const DAYS = {   // along the calendar: slowly over the first days, then two years in a second
    x: curve(sum([30, 28, 27, 26, 26, 26, 26, 26, 27, 27, 28, 28, 29, 31, 34, 44, 72, 132, 244, 424, 676, 936, 1000, 806, 566, 372, 240, 152, 96, 60, 38, 23, 14, 9, 5, 3, 2, 1])),
    z: curve([...Array(33).fill(1), .997, .988, .976, .964, .95]),
  };
  const CRANE = curve([0, 0, ...PANX.slice(1).map((v) => v / 2229), 1.004, 1.008, 1.012, 1.016]);
  const DOWN = curve([0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 12, 48, 128, 248, 372, 462, 512, 538, 550, 556, 559, 560, 560]);
  // the reel's brightness, frame by frame (253 = its white)
  const FLICKER = [
    251, 251, 252, 253, 253, 250, 243, 240, 239, 239, 250, 250, 245, 245, 249, 252, 253, 253, 247, 242, 243, 249, 252, 253, 254, 253, 253,
    249, 249, 252, 253, 251, 240, 244, 250, 245, 236, 236, 239, 240, 239, 236, 243, 246, 239, 243, 252, 252, 252, 247, 240, 238, 244, 252, 254, 253, 253,
    249, 238, 236, 246, 251, 245, 236, 239, 250, 251, 245, 235, 232, 232, 231, 238, 247, 244, 246, 250, 246, 249, 252, 252, 251, 251, 247,
    249, 250, 251, 249, 245, 245, 249, 251, 251, 247, 244, 242, 243, 249, 252, 253, 253, 252, 253, 253, 251, 240, 242, 252, 253, 253, 253,
    250, 245, 251, 247, 235, 233, 245, 252, 252, 245, 239, 245, 249, 249, 252, 253, 251, 240, 244, 250, 245, 236, 236, 239, 240, 239, 236,
    239, 244, 250, 246, 236, 235, 244, 251, 247, 243, 246, 251, 253, 253, 252, 244, 238, 238, 246, 250, 246, 249, 249, 242, 235,
    245, 252, 247, 244, 252, 247, 236, 235, 237, 243, 250, 250, 250, 252, 252, 249, 251, 253, 253, 253, 252, 252, 252, 252, 252, 250, 246, 246];

  let P, out, gl, glc, comp = "", cut = {}, logo, tex = {}, prog = {}, fbo = {}, seq = {}, crowdN = 0;
  const img = {};
  const mk = (w, h) => { const c = document.createElement("canvas"); c.width = Math.round(w); c.height = Math.round(h); return c; };

  // ---------------------------------------------------------------- drawing
  const curl = (s) => `${s}px CalCurl`, heros = (s) => `${s}px HerosBold`;
  function word(s, x, y, size, o = {}) { const c = o.on || P; c.save(); c.font = (o.f || (o.heros ? heros : curl))(size); c.textAlign = o.al || "left"; c.globalAlpha *= o.a ?? 1; c.fillStyle = o.c || INK; c.letterSpacing = (o.ls || 0) + "px"; c.fillText(s, x, y); c.restore(); }
  const wide = (s, size, f = curl, ls = 0) => { P.save(); P.font = f(size); P.letterSpacing = ls + "px"; const w = P.measureText(s).width; P.restore(); return w; };
  const white = () => { P.setTransform(1, 0, 0, 1, 0, 0); P.globalAlpha = 1; P.fillStyle = "#fff"; P.fillRect(0, 0, W, H); }, clear = () => { P.setTransform(1, 0, 0, 1, 0, 0); P.globalAlpha = 1; P.clearRect(0, 0, W, H); };
  const at = (z = 1, y = 0) => P.setTransform(z, 0, 0, z, CX, CY + y);
  // a cut-out standing on (x, y): its middle and its floor, h high
  function stand(n, x, y, h, c = P) { const m = cut[n], s = h / (m[5] - m[3]); c.drawImage(img[n], x - ((m[2] + m[4]) / 2) * s, y - m[5] * s, m[0] * s, m[1] * s); return s; }
  // words come up from below, one after the other, on a line centred on x
  function rise(words, starts, x, y, size, i, o = {}) {
    const gap = wide(" ", size), w = words.map((s) => wide(s, size)); let q = o.al === "left" ? x : x - (w.reduce((a, b) => a + b, 0) + (words.length - 1) * gap) / 2;
    words.forEach((s, j) => { const n = i - starts[j] + 1; if (n > 0) { const m = Math.min(4, n), up = m < 4 ? 8 : 0; for (let e = 0; e < (up ? 5 : 1); e++) word(s, q, y + (4 - m) * 23 * (o.from || 1) + (up ? (e / 4 - .5) * up : 0), size, { a: up ? 1 - Math.pow(1 - [0, .17, .45, .75][m], .2) : 1, ...o, al: "left" }); } q += w[j] + gap; });
  }
  // one thing drawn along its own path: the average of m moments, laid over the picture as one piece. pos(e), e -.5 to .5: x, y, turn, size
  let T0; const TS = 620;
  function streak(pos, draw, m) {
    if (m < 2) { const [x, y, r, s] = pos(0); P.save(); P.translate(x, y); P.rotate(r); P.scale(s, s); draw(P); P.restore(); return; }
    const [x0, y0] = pos(0); T0.setTransform(1, 0, 0, 1, 0, 0); T0.globalCompositeOperation = "source-over"; T0.globalAlpha = 1; T0.clearRect(0, 0, TS, TS); T0.globalCompositeOperation = "lighter"; T0.globalAlpha = 1 / m;
    for (let q = 0; q < m; q++) { const [x, y, r, s] = pos(q / (m - 1) - .5), c = Math.cos(r) * s, d = Math.sin(r) * s; T0.setTransform(c, d, -d, c, x - x0 + TS / 2, y - y0 + TS / 2); draw(T0); }
    P.drawImage(T0.canvas, x0 - TS / 2, y0 - TS / 2);
  }
  function path(c, pts, cx, cy, s) { c.moveTo(cx + pts[0][0] * s, cy + pts[0][1] * s); for (let i = 1; i < pts.length; i++) c.lineTo(cx + pts[i][0] * s, cy + pts[i][1] * s); c.closePath(); }
  const apple = (c, x, y, h, col) => { c.fillStyle = col; c.beginPath(); path(c, logo.apple, x, y, h / 100); c.fill(); };
  // a line drawn up to the part p of its length
  function drawTo(pt, p) { let L = 0; const s = [0]; for (let q = 1; q < pt.length; q++) s.push((L += Math.hypot(pt[q][0] - pt[q - 1][0], pt[q][1] - pt[q - 1][1]))); P.beginPath(); P.moveTo(...pt[0]); for (let q = 1; q < pt.length; q++) { if (s[q] <= L * p) { P.lineTo(...pt[q]); continue; } const f = (L * p - s[q - 1]) / (s[q] - s[q - 1] || 1); P.lineTo(mix(pt[q - 1][0], pt[q][0], f), mix(pt[q - 1][1], pt[q][1], f)); break; } P.stroke(); }

  // ---- 1  "25 assistants": letters out of order between the rows (the shader draws the rows)
  function drawTeam(i) {
    clear(); const z = WALL.z(i), g = WALL.gap(i), S = 172, tr = -.047 * S, L = [..."25 assistants"], keys = Object.keys(WALL.on).map(Number).filter((q) => q <= i), on = i > 15 ? null : (WALL.on[keys[keys.length - 1]] || "0").split(" ").map(Number);
    P.font = heros(S); P.textAlign = "left"; P.fillStyle = INK; let x = 0; const X = L.map((c) => { const q = x; x += P.measureText(c).width + tr; return q; }), mid = (x - tr) / 2, two = mid - (X[2] - tr) / 2;
    const off = (t) => two * (1 - ss(8, 13.5, t)), mv = Math.abs(off(i + .3) - off(i - .3)), m = mv > 2 ? clamp(Math.ceil(mv * z / 3), 7, 40) : 1; at(z); P.globalCompositeOperation = "lighter";
    for (let e = 0; e < m; e++) { let j = 0; const o = off(i + (m > 1 ? (e / (m - 1) - .5) * .58 : 0)); L.forEach((c, q) => { if (c === " ") return; const a = on ? on[j] || 0 : 1; j++; if (a) { P.globalAlpha = a / m; P.fillText(c, X[q] - mid + o + g * (q < 2 && i < 9 ? q - .5 : q - 6), 60); } }); }
    P.globalAlpha = 1; P.globalCompositeOperation = "source-over";
  }

  // ---- 2  "sending / 100 cold emails / each": one of them slides in, a hundred envelopes leave along thin lines, the label counts
  const TR = 14, bez = (p, t) => { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t; return [a * p[0][0] + b * p[1][0] + c * p[2][0] + d * p[3][0], a * p[0][1] + b * p[1][1] + c * p[2][1] + d * p[3][1]]; };
  const track = (j, x) => { const u = ((j + .35) / TR) * 1990, E = u < 1440 ? [-370 + u, -650] : [1070, -650 + (u - 1440)], A = [x + 96, 40], f = j / (TR - 1); return [A, [A[0] + 4 + 26 * f, -150 - 40 * f], [mix(A[0], E[0], .30 + .12 * f), mix(-470, -330, f)], E]; };
  const MAIL = (() => { const r = random(31), L = []; for (let n = 0; n < 100; n++) L.push({ j: (n * 5) % TR, t: 5 + (n < 14 ? n * .1 : 6.4 + (n - 14) * .165 - 5 + .1) , d: n < 14 ? 11.5 + 1.5 * r() : 12 + 2.5 * r(), a: (r() - .5) * .6, b: (r() - .5) * .14, s: .86 + .3 * r(), face: r() < .3 ? 0 : 1, sx: (r() - .5) * 44, sy: (r() - .5) * 34 }); return L; })();
  const OPEN = [.03, .115, .23, .365, .52, .68, .845, 1], open = (n, T = OPEN) => (n < 0 ? 0 : n >= T.length ? 1 : T[n]);
  function drawMail(i) {
    white(); const x = -540 + SLIDE(i); at(); P.strokeStyle = INK; P.lineWidth = 1.7; P.lineCap = "round"; const go = (o, t) => Math.pow(clamp((t - o.t) / o.d, 0, 1.15), 1.5);
    for (let j = 0; j < TR; j++) { const o = MAIL.find((q) => q.j === j), p = go(o, i); if (p <= 0) continue; const tr = track(j, x), pt = []; for (let q = 0; q <= 48; q++) pt.push(bez(tr, (q / 48) * Math.min(1, p))); drawTo(pt, 1); }
    for (let n = 99; n >= 0; n--) { const o = MAIL[n], p = go(o, i); if (p <= 0 || p >= 1.12) continue; const tr = track(o.j, x), lead = n < TR, c = img[o.face ? "env_back" : "env_front"];
      const pos = (e) => { const t = go(o, i + e * .34), q = bez(tr, t), w = bez(tr, t + .01), dir = Math.atan2(w[1] - q[1], w[0] - q[0]), k = Math.min(1, t * 4); return [q[0] + (lead ? 0 : o.sx * k), q[1] + (lead ? 0 : o.sy * k), clamp(dir + .9, -.55, .75) * .55 + o.a + o.b * i, o.s * (.13 + .42 * Math.pow(t, 1.1))]; };
      const [a, b] = [pos(-.5), pos(.5)]; streak(pos, (g) => g.drawImage(c, -110, -110 * c.height / c.width, 220, 220 * c.height / c.width), clamp(Math.ceil(Math.hypot(a[0] - b[0], a[1] - b[1]) / 3.2), 1, 16)); }
    stand("hero_" + [0, 1, 2, 3, 4, 5][Math.floor(i / 2) % 6], x, 240, 500); rise(["sending"], [1], x, 338, 86, i);
    const n = i - 6; if (n < 0) return; const S = 134, sp = wide(" ", S) * 1.25, c3 = wide("100", S), c2 = wide("cold", S), c1 = wide("emails", S), pad = 62, bx = x + 292, by = -51, h = 185, e1 = c3 + 2 * pad, e2 = e1 + sp + c2, e3 = e2 + sp + c1, F = [.34, .66, .88, 1];
    const w = Math.round(i < 15 ? e1 * open(n) : i < 19 ? mix(e1, e2, open(i - 15, F)) : mix(e2, e3, open(i - 19, F))), count = Math.min(100, Math.round(100 * Math.pow(clamp((i - 4.4) / 8.4), .9)));
    P.save(); P.beginPath(); P.rect(bx, by, w, h); P.clip(); P.fillStyle = INK; P.fillRect(bx, by, w, h); word(String(count), bx + pad + c3, by + 137, S, { c: PALE, al: "right" }); if (i >= 15) word("cold", bx + pad + c3 + sp, by + 137, S, { c: PALE }); if (i >= 19) word("emails", bx + pad + c3 + 2 * sp + c2, by + 137, S, { c: PALE }); P.restore();
    rise(["each"], [25], bx + e3 / 2, 268, 86, i);
  }

  // ---- 3  "every single day for two years": along the calendar, every page crossed out as it is lived
  const PAGES = 20, PG = 338, DAYEND = 30;
  function cross(x, y, r, seed, p) {   // a felt pen, two strokes
    const q = random(seed * 97 + 11), a = () => (q() - .5) * 26; P.save(); P.globalCompositeOperation = "multiply"; P.strokeStyle = RED; P.lineCap = "round"; P.lineWidth = 15;
    [[-r + a(), -r * .92 + a(), r + a(), r * .92 + a(), a()], [r + a(), -r * .95 + a(), -r + a(), r * .9 + a(), a()]].forEach(([x0, y0, x1, y1, b], n) => { const f = clamp(p - n); if (f <= 0) return; const pt = []; for (let e = 0; e <= 14; e++) { const t = e / 14; pt.push([x + mix(x0, x1, t) + b * Math.sin(t * 3.1), y + mix(y0, y1, t) + b * .6 * Math.sin(t * 4)]); } drawTo(pt, f); }); P.restore();
  }
  function drawDays(i) {
    white(); const z = DAYS.z(i), go = DAYS.x(i), end = DAYS.x(38), last = (PAGES - 1) * PG; at(z); const y = 150, k = (last - 150) / end, X = (j) => 10 + j * PG - go * k;
    const cue = [1, 6, 11]; for (let j = 0; j < PAGES; j++) { const x = X(j); if (Math.abs(x) > 1400) continue; stand("cal_" + String(j).padStart(2, "0"), x, y, 372); const p = j < 3 ? (i - cue[j] + 1) : j === PAGES - 1 ? i - DAYEND + 1 : x < 620 ? 2 : 0; if (p > 0) cross(x, y - 160, 118, j + 3, Math.min(2, p)); }
    const say = (words, starts, x, size) => { const gap = wide(" ", size), w = words.map((s) => wide(s, size)); let q = x - (w.reduce((a, b) => a + b, 0) + (words.length - 1) * gap) / 2; words.forEach((s, j) => { if (i >= starts[j]) word(s, q, 366 + (j % 2 ? .052 : 0) * size, size); q += w[j] + gap; }); };
    say(["every", "single", "day"], cue, X(0) + 330, 156); say(["for", "two", "years"], [18, 21, 25], X(PAGES - 1) - 150, 156);
  }

  // ---- 4  "220,000 creators contacted / and only 2,000": the type; the crowd is further down
  const fmt = (n) => String(n).replace(/\B(?=(\d{3})+$)/g, ","), COUNT = (i) => (i < 2 ? 1 : i >= 16 ? 220000 : Math.round(Math.exp(Math.log(220000) * Math.pow((i - 1) / 15, .86)) * (i % 2 ? .97 : 1))), BACK = [220000, 181406, 118230, 56712, 19348, 5127, 2000];
  function drawCrowd(i) {
    clear(); at(); const n = i < 45 ? COUNT(i) : BACK[Math.min(6, i - 45)], d = [0, .3, .72, .94, 1][clamp(i - 39, 0, 4)];
    word(fmt(n), 0, mix(-330, -226, d), 218, { heros: 1, al: "center", ls: -9 }); if (i < 40) rise(["creators", "contacted"], [21, 28], 0, -222, 86, i); else rise(["and", "only"], [42, 44], 0, -424, 86, i, { from: -1 });
  }

  // ---- 5  "actually / signed"
  // a picture on a slanted screen: tl, tr, br, bl, in thin upright slices
  function onto(im, q, r) {
    const n = 34, w = im.width, h = im.height; P.save(); P.beginPath(); const [a, b, c, d] = q, L = (p, s, t) => [mix(p[0], s[0], t), mix(p[1], s[1], t)], rr = r; const c1 = [[a, b, d], [b, a, c], [c, d, b], [d, c, a]];
    c1.forEach(([p, s, t], j) => { const u = [p[0] - s[0], p[1] - s[1]], v = [t[0] - p[0], t[1] - p[1]], lu = Math.hypot(...u), lv = Math.hypot(...v), P1 = j % 2 ? [p[0] - (u[0] / lu) * rr, p[1] - (u[1] / lu) * rr] : [p[0] + (v[0] / lv) * rr, p[1] + (v[1] / lv) * rr], P2 = j % 2 ? [p[0] + (v[0] / lv) * rr, p[1] + (v[1] / lv) * rr] : [p[0] - (u[0] / lu) * rr, p[1] - (u[1] / lu) * rr]; j ? P.lineTo(...(j % 2 ? P1 : P1)) : P.moveTo(...P1); P.quadraticCurveTo(...p, ...P2); }); P.closePath(); P.clip();
    for (let e = 0; e < n; e++) { const t = e / n, u = (e + 1) / n, p = L(a, b, t), s = L(d, c, t), p2 = L(a, b, u); P.save(); P.transform((p2[0] - p[0]) / (w / n), (p2[1] - p[1]) / (w / n), (s[0] - p[0]) / h, (s[1] - p[1]) / h, p[0], p[1]); P.drawImage(im, e * w / n, 0, w / n + 1, h, 0, 0, w / n + 1.2, h); P.restore(); } P.restore();
  }
  function drawSigned(i) {
    white(); const x = -540 + SLIDE(i); at(); const n = "phone_l", m = cut[n], h = 540, s = stand(n, x, 262, h), ox = x - ((m[2] + m[4]) / 2) * s, oy = 262 - m[5] * s; onto(seq.signed[clamp(i * 1.5 | 0, 0, seq.signed.length - 1)], cut.screen_l.map(([a, b]) => [ox + a * s, oy + b * s]), 24);
    rise(["actually"], [1], x, 356, 86, i); const k = i - 5; if (k < 0) return; const bx = x + 252, by = -84, bh = 262, full = 930, w = Math.round(full * open(k));
    P.save(); P.beginPath(); P.rect(bx, by, w, bh); P.clip(); P.fillStyle = INK; P.fillRect(bx, by, w, bh); word("x", bx + 62, by + 166, 74, { c: PALE }); P.fillStyle = "rgba(248,245,248,.75)"; P.fillRect(bx + 122, by + 170, full - 190, 3);
    const p = clamp((i - 7.4) / 6.2); if (p > 0) { P.beginPath(); const e = bx + 150 + p * 700; P.moveTo(bx, by); P.lineTo(e + 60, by); P.lineTo(e - 40, by + bh); P.lineTo(bx, by + bh); P.clip(); word("signed", bx + 232, by + 150, 204, { c: PALE, f: (q) => `${q}px Signature` }); } P.restore();
  }

  // ---- 6  "1%": a hundred of them in white, one in colour
  const FORM = (() => { const r = random(7), L = []; for (let j = 9; j >= 0; j--) for (let c = 0; c < 10; c++) L.push({ j, c, who: j === 0 && c === 5 ? 0 : 1 + ((c * 3 + j * 5 + (r() * 3 | 0)) % 6), p: r() < .5 ? "a" : "b", dx: (r() - .5) * 20, one: j === 0 && c === 5 }); return L; })();
  const NEAR1 = (t) => 1 + (BIG(t) - 1) * .6;
  function drawPercent(i) {
    white(); at(NEAR1(i)); if (i >= 1) word("1", -238, -76, 535, { heros: 1, al: "center" }); if (i >= 7) word("%", 126, -76, 535, { heros: 1, al: "center" });
    for (const o of FORM) { const d = 1 / (1 + .118 * o.j), y = -300 + 810 * d, x = ((o.c - 4.5) * 163 + o.dx) * d; if (o.one) continue; stand(`cr_${o.who}${o.p}_g`, x, y, 250 * d); }
    const e = i - 7, up = e < 0 ? 0 : [.35, .85, 1, .8, .35, 0][Math.min(5, e)], x = .5 * 163; stand(e < 0 ? "cr_0a_g" : "cr_0" + "ab"[Math.floor(e / 3) % 2], x, 510 - up * 46, e < 0 ? 250 : mix(250, 330, ss(-1, 3, e)));
  }

  // ---- 7  "But the outreach / wasn't the real game": struck out, then down to where all that mail ends up
  const HEAP = (() => { const r = random(19), L = []; for (let n = 0; n < 120; n++) { const u = (r() + r() + r()) / 1.5 - 1, x = u * 1000, top = 250 * Math.exp(-((x / 600) ** 2)) + 40, y = 1120 - top * Math.pow(r(), .7); L.push({ x, y, a: (r() - .5) * 1.5 + (r() < .3 ? 3.14 : 0), s: .92 + .3 * r(), f: r() < .42 ? 0 : 1 }); } return L.sort((a, b) => a.y - b.y); })();
  function drawOutreach(i) {
    white(); const d = DOWN(i); at(BIG(i + 5)); P.translate(0, -d); const S = 262, w = wide("the outreach", S, heros, -12);
    if (d < 520) { rise(["But"], [2], -w / 2 + 14, -190, 104, i, { al: "left" }); if (i >= 3) word("the", -w / 2, 62, S, { heros: 1, ls: -12 }); if (i >= 4) word("outreach", w / 2, 62, S, { heros: 1, ls: -12, al: "right" });
      const p = clamp((i - 10) / 3); if (p > 0) { P.strokeStyle = RED; P.lineWidth = 25; P.lineCap = "round"; const pt = []; for (let e = 0; e <= 40; e++) { const t = e / 40; pt.push([mix(-w / 2 - 46, w / 2 + 52, t), -8 + 13 * Math.sin(t * 4.2 + .4) - 26 * (t - .5)]); } P.globalCompositeOperation = "multiply"; drawTo(pt, p); P.globalCompositeOperation = "source-over"; } }
    const words = ["wasn't", "the", "real", "game"]; rise(words, [11, 15, 16, 20], 0, 432, 158, i);
    for (const o of HEAP) { const c = img[o.f ? "env_back" : "env_front"], hh = 236 * c.height / c.width; P.save(); P.translate(o.x, o.y); P.rotate(o.a); P.scale(o.s, o.s); P.shadowColor = "rgba(40,34,44,.34)"; P.shadowBlur = 16; P.shadowOffsetY = 7; P.drawImage(c, -118, -hh / 2, 236, hh); P.restore(); }
  }

  // ---- 8  "The real game was what he did": the ones who signed, a line from each to him
  const SIDE = [4, 1, 3, 0, 2, 5, 6], HUB = [0, 58], ROWY = 500;
  function drawGame(i) {
    white(); at(WIDE(i)); const X = (j) => (j - 3) * 252, hi = [238, 232, 250, 262, 256, 240, 232], p = open(i - 9, LINE); if (i >= 9) { P.strokeStyle = INK; P.lineWidth = 1.9; P.lineJoin = "round";
      SIDE.forEach((w, j) => { const x0 = X(j), y0 = ROWY - hi[j] - 6, dx = HUB[0] - x0, dy = HUB[1] - y0, bx = x0 + dx * (.5 - .4 * Math.exp(-Math.abs(dx) / 120)), by = y0 + dy * [.62, .68, .76, .8, .76, .68, .62][j], pt = []; for (let q = 0; q <= 60; q++) { const t = q / 60, u = 1 - t; pt.push([u * u * x0 + 2 * u * t * bx + t * t * HUB[0], u * u * y0 + 2 * u * t * by + t * t * HUB[1]]); } drawTo(pt, p); }); }
    SIDE.forEach((w, j) => stand(`cr_${w}${"ab"[Math.floor((i + j * 5) / 4) % 2]}`, X(j), ROWY, hi[j]));
    const c = { x: -470, y: -474, w: 940, h: 529 }; P.save(); P.beginPath(); P.roundRect(c.x, c.y, c.w, c.h, 14); P.clip(); P.drawImage(seq.alfie[clamp(i + 1, 0, seq.alfie.length - 1)], c.x, c.y, c.w, c.h); P.restore();
    const L = (s, x, y, n) => { if (i >= n) word(s, x, y, 86, { al: "center" }); }; L("the real", -712, -232, 3); if (i >= 1 && i < 3) word("the", -712 - wide("the real", 86) / 2, -232, 86); L("game was", -712, -138, 12); if (i >= 8 && i < 12) word("game", -712 - wide("game was", 86) / 2, -138, 86); L("what", 712, -232, 14); L("he did", 712, -138, 18); if (i >= 16 && i < 18) word("he", 712 - wide("he did", 86) / 2, -138, 86);
  }

  // ---- 9  "with the ones who said yes"
  function drawYes(i) {
    white(); const z = BIG(i), zw = 1 + (z - 1) * 1.12; at(1 + (z - 1) * .35); rise(["the", "ones", "who"], [0, 1, 5], -846, -322, 98, i, { al: "left" }); at(zw); if (i >= 6) word("said", -862, -40, 330); if (i >= 11) word("yes", 872, -30, 372, { al: "right" });
    at(z); P.translate(0, (z - 1) * 38); const cheer = i >= 11, Q = [[4, -792, 520, 372], [2, -560, 534, 396], [6, 786, 520, 366], [5, 560, 534, 392], [1, -392, 566, 372], [3, 392, 566, 404]];
    Q.forEach(([w, x, y, h], j) => { const b = cheer ? Math.max(0, Math.sin((i - 11 - (j % 3) * .7) * 1.05)) * 26 : 0; stand(`cr_${w}${"ab"[Math.floor((i + j * 3) / (cheer ? 2 : 4)) % 2]}`, x, y - b, h); });
    const bh = 330, bw = stand("box", 0, 560, bh); const f = cheer ? [2, 1, 1, 2, 3, 4, 4, 3][(i - 11) % 8] : [0, 5, 4, 5][Math.floor(i / 3) % 4]; stand("body_" + f, 0, 560 - bh + 34, 620);
  }

  // ---------------------------------------------------------------- falling sheets: bent, turning in space
  const NU = 16, NV = 4;
  const sheets = (n, seed, o) => { const r = random(seed), L = []; for (let j = 0; j < n; j++) { const near = j % (o.every || 3) === 1; L.push({ near, x: o.xs ? (near ? o.xs[Math.floor(j / 3) % 5] : o.far[(j - Math.ceil(j / 3)) % 10]) : ((j * .618034 + .72) % 1) * 2240 - 1120, y: (o.y0 ?? -640) - j * (o.gap ?? 58) - (near ? 60 : 0), v: (near ? 92 : 70) * (.9 + .2 * r()), s: near ? 1.04 + .2 * r() : .62 + .2 * r(), a: r() * 6.3, b: r() * 6.3, c: r() * 6.3, da: .1 + .13 * r(), db: (r() - .5) * .3, dc: (r() - .5) * .12, bend: (r() - .5) * (o.bend ?? 1.9), sw: 26 + 30 * r() }); } return L; };
  const FALL = { outreach: { L: sheets(16, 77, { y0: -430, gap: 58, bend: .9, every: 5 }), w: 300, k: .706, sg: [1.8, 6], y: (i, near) => -DOWN(i) * (near ? 1.3 : .85), t: (i) => i }, yes: { L: sheets(14, 41, { y0: -590, gap: 78, bend: .7, xs: [1012, -1022, 1004, -1016, 1012], far: [620, -700, 236, -430, 850, -238, 480, -890, 340, -600] }), w: 290, k: .66, sg: [1.1, 4.6], y: () => 0, t: (i) => i - 10, sway: 1 } };
  function mesh(o, i, w0, h0, dy, sway) {
    const [a, b, c] = sway ? [.55 * Math.sin(o.a + i * .31), .7 * Math.sin(o.b + i * .27) + (o.a > 4.2 ? Math.PI : 0), .34 * Math.sin(o.c + i * .2)] : [o.a + o.da * i, o.b + o.db * i, o.c + o.dc * i], ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c), F = 1700, V = [], w = w0 * o.s, h = h0 * o.s, X = o.x + Math.sin(o.a + i * .33) * o.sw, Y = o.y + o.v * i + dy, pt = [];
    for (let q = 0; q <= NV; q++) for (let p = 0; p <= NU; p++) {
      const u = p / NU - .5, v = q / NV - .5, th = u * o.bend, R = w / (o.bend || 1e-3); let x = Math.abs(o.bend) < .05 ? u * w : R * Math.sin(th), y = v * h, zz = Math.abs(o.bend) < .05 ? 0 : R * (1 - Math.cos(th));
      let t = y * ca - zz * sa; zz = y * sa + zz * ca; y = t; t = x * cb + zz * sb; zz = -x * sb + zz * cb; x = t; t = x * cc - y * sc; y = x * sc + y * cc; x = t; const k = F / (F + zz); pt.push([X + x * k, Y + y * k, p / NU, q / NV, zz]);
    }
    for (let q = 0; q < NV; q++) for (let p = 0; p < NU; p++) { const A = q * (NU + 1) + p, B = A + 1, C = A + NU + 1, D = C + 1; for (const e of [A, B, C, B, D, C]) V.push(pt[e]); }
    return V;
  }
  function sheetTris(S, i, near) {   // every triangle of one depth, far to near; the side facing us picks the face of the sheet
    const T = []; for (const o of S.L) { if (o.near !== near) continue; const V = mesh(o, S.t(i), S.w, S.w * S.k, S.y(i, near), S.sway); for (let q = 0; q < V.length; q += 3) { const [a, b, c] = [V[q], V[q + 1], V[q + 2]], ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]); T.push({ z: a[4] + b[4] + c[4], t: [a, b, c], face: ar > 0 ? 0 : 1, side: S.sway ? (Math.abs(o.x) < 260 || o.x < -880 ? 0 : 1) : ar > 0 ? 0 : 1, li: .84 + .16 * Math.min(1, Math.abs(ar) / 700) }); } }
    T.sort((p, q) => q.z - p.z); const F = new Float32Array(T.length * 3 * 6); let n = 0; for (const t of T) for (const v of t.t) { F[n++] = v[0] + CX; F[n++] = v[1] + CY; F[n++] = t.face ? 1 - v[2] : v[2]; F[n++] = v[3]; F[n++] = t.side; F[n++] = t.li; } return F;
  }

  // ---------------------------------------------------------------- the crowd: phones standing on the paper as far as one can see
  const FOC = 1883, TH = Math.atan(130 / FOC), ROW = 3, PITCH = 1.35;
  const cam = (i) => { const q = CRANE(i), D = 3.92 * Math.pow(15.9 / 3.92, q); return { D, h: 1.83 + (D - 3.92) * .323 }; };
  function crowdData() {
    const r = random(90210), A = [], keep = new Set(["0,0", "1,-4", "2,4", "4,-1", "5,6", "7,-6", "9,3"]); let n = 0;
    for (let q = 0; q < 70; q++) { const z = q * ROW, m = Math.ceil((.51 * (17.5 + z) + 2) / PITCH); for (let c = -m; c <= m; c++) { const hero = !q && !c, x = hero ? 0 : (c + (q ? ((q * .618034 + .5) % 1) - .5 : 0)) * PITCH + (r() - .5) * .3, zz = hero ? 0 : z + (r() - .5) * .7, stays = keep.has(q + "," + c) || r() < .0088; n++;
      const tile = hero ? 0 : q < 7 ? 1 + ((n * 7 + q * 3) % 23) : 1 + ((n * 11 + q * 5) % 47);
      A.push(x, zz, hero ? 0 : (r() - .5) * .42, tile, hero ? -99 : 1.1 + 13.2 * (1 - Math.exp(-zz / 40)) + 1.4 * r(), hero ? 28 : 28.2 + 8.5 * (1 - Math.exp(-zz / 46)) + 1.1 * r(), stays ? 1e4 : 44 + 6 * (1 - Math.exp(-zz / 40)) + 1.3 * r(), r()); } }
    return new Float32Array(A);
  }
  let AT, HT, OVER;   // the crowd's clips and the first creator's with what every screen carries drawn over them
  function crowdTextures() {   // what every screen carries, and the message
    const u = mk(454, 979), c = u.getContext("2d"); c.fillStyle = "#fff"; c.strokeStyle = "#fff"; c.lineJoin = "round"; c.lineCap = "round"; c.shadowColor = "rgba(0,0,0,.35)"; c.shadowBlur = 10;
    const x = 404; let g = c.createLinearGradient(0, 700, 0, 979); g.addColorStop(0, "rgba(0,0,0,0)"); g.addColorStop(1, "rgba(0,0,0,.42)"); c.save(); c.shadowBlur = 0; c.fillStyle = g; c.fillRect(0, 700, 454, 279); c.restore();
    c.beginPath(); c.moveTo(x, 602); c.bezierCurveTo(x - 46, 566, x - 26, 536, x, 556); c.bezierCurveTo(x + 26, 536, x + 46, 566, x, 602); c.fill();                          // heart, speech, share
    c.beginPath(); c.ellipse(x, 674, 27, 23, 0, 0, 7); c.fill(); c.beginPath(); c.moveTo(x - 22, 684); c.lineTo(x - 24, 706); c.lineTo(x - 4, 695); c.fill();
    c.beginPath(); c.moveTo(x - 24, 752); c.lineTo(x + 27, 737); c.lineTo(x + 6, 786); c.lineTo(x - 2, 764); c.closePath(); c.fill();
    c.beginPath(); c.arc(48, 868, 23, 0, 7); c.fill(); c.globalAlpha = .95; c.beginPath(); c.roundRect(84, 859, 128, 17, 9); c.fill(); c.globalAlpha = .7; c.beginPath(); c.roundRect(28, 908, 280, 14, 7); c.fill(); c.beginPath(); c.roundRect(28, 934, 196, 14, 7); c.fill();
    c.globalAlpha = 1; c.shadowBlur = 0; c.fillStyle = "#050505"; c.beginPath(); c.roundRect(163, 23.5, 128, 36, 18); c.fill(); g = c.createLinearGradient(330, 0, 120, 520); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(.49, "rgba(255,255,255,0)"); g.addColorStop(.51, "rgba(255,255,255,.055)"); g.addColorStop(1, "rgba(255,255,255,.03)"); c.fillStyle = g; c.fillRect(0, 0, 454, 979);
    const pen = (w, h) => { const q = mk(w, h).getContext("2d", { willReadFrequently: true }); q.imageSmoothingQuality = "high"; return q; }, put = (q, x, y, w, h) => q.drawImage(u, x + w * .0185, y, w * .963, h); AT = pen(2080, 1296); HT = pen(416, 864); OVER = pen(2080, 1296);
    for (let j = 0; j < 24; j++) { put(OVER, (j % 10) * 208, Math.floor(j / 10) * 432, 208, 432); put(OVER, 832 + (j % 12) * 104, 864 + Math.floor(j / 12) * 216, 104, 216); }
    const b = mk(744, 234), d = b.getContext("2d"); d.fillStyle = "#fdfcfd"; d.beginPath(); d.roundRect(2, 2, 740, 230, 66); d.fill(); d.fillStyle = "#121013"; d.beginPath(); d.roundRect(32, 35, 164, 164, 40); d.fill(); apple(d, 114, 114, 104, "#fff");
    d.fillStyle = INK; d.font = heros(68); d.fillText("Cal AI", 226, 104); d.fillStyle = "#4a454c"; d.font = heros(47); d.fillText("Want to work with us?", 226, 176); d.fillStyle = "#9a959e"; d.font = heros(38); d.textAlign = "right"; d.fillText("now", 700, 92); return [u, b];
  }

  // ---------------------------------------------------------------- shaders. Rows run downwards in every buffer; the last pass turns the picture over.
  const HEAD = "#version 300 es\nprecision highp float; out vec4 o; uniform sampler2D uI; const vec2 R = vec2(1920., 1080.), C = vec2(960., 540.);\n";
  const SH = {
    // smear: the picture averaged along its own movement; for the wall also the two strips of assistants, tilted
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
    spin: `void main(){ vec2 p = gl_FragCoord.xy, d = p - C; vec3 a = texture(uI, p / R).rgb; float m = smoothstep(.62, 1.14, length(d / C)); if (m < .004) { o = vec4(a, 1.); return; }
        vec3 s = vec3(0.); float n = 0.; for (int i = -9; i <= 9; i++) { float t = float(i) / 9. * .0247, w = 1. - .35 * abs(float(i)) / 9.; s += w * texture(uI, (C + vec2(d.x * cos(t) - d.y * sin(t), d.x * sin(t) + d.y * cos(t))) / R).rgb; n += w; } o = vec4(mix(a, s / n, m), 1.); }`,
    // the lens blur of the other shots: a gaussian that grows outside a circle set a little left of the centre
    lens: `uniform vec2 uD; uniform float uK, uF; void main(){ vec2 p = gl_FragCoord.xy; float g = uF > 0. ? uF : min(16., 50. * max(0., length((p - vec2(915., 540.)) / C) - .95)) * uK; if (g < .35) { o = texture(uI, p / R); return; }
        vec4 c = vec4(0.); float n = 0.; for (int i = -13; i <= 13; i++) { float x = float(i) / 13. * 2.6, w = exp(-.5 * x * x); c += w * texture(uI, (p + uD * x * g) / R); n += w; } o = c / n; }`,
    // the glitch: each point takes the lightest value found sideways of it, on the channels in uM
    wide: `uniform float uH; uniform vec3 uM; uniform int uC; void main(){ vec2 p = gl_FragCoord.xy; vec3 a = texture(uI, p / R).rgb, m = a; for (int i = -uC; i <= uC; i++) m = max(m, texture(uI, clamp((p + vec2(float(i) * uH, 0.)) / R, 0., 1.)).rgb); o = vec4(mix(a, m, uM), 1.); }`,
    note: `uniform sampler2D uA; in vec4 v; void main(){ vec4 c = v.z < .5 ? texture(uI, v.xy) : texture(uA, v.xy); o = vec4(c.rgb * v.w, c.a); }`,
    copy: `uniform float uG; void main(){ o = texture(uI, gl_FragCoord.xy / R) * uG; }`,
    // a phone: its metal edge, its black frame, the reel on its screen with the icons over it; the message; the shadow on the paper; all fading into the white
    crowd: `uniform sampler2D uH, uM; uniform vec2 uX; in vec2 q; in float d; in float fd; flat in vec2 f; in float al;
      float rr(vec2 p, vec2 b, float r){ vec2 e = abs(p) - b + r; return length(max(e, 0.)) + min(max(e.x, e.y), 0.) - r; }
      void main(){ vec3 c; float fog = exp(-pow(d / uX.y, 1.7));
        if (f.x == 4.) { float a = al * exp(-2.6 * dot(q, q)) * smoothstep(1., .55, length(q)) * fog; o = vec4(vec3(.17, .15, .19) * a, a); return; }
        if (f.x == 5.) { vec4 m = texture(uM, vec2(q.x, 1. - q.y)); if (m.a < .5) discard; c = m.rgb / m.a; }
        else if (f.x == 3.) c = vec3(.78, .78, .81); else if (f.x > .5) c = vec3(.47, .47, .50);
        else { vec2 p = q - vec2(0., 1.025); float e = rr(p, vec2(.5, 1.025), .155); if (e > 0.) discard;
          vec2 k = vec2(p.x / .908 * .963 + .5, .5 - p.y / 1.958), g; vec4 r; vec3 t;
          if (f.y < 24.) r = vec4(mod(f.y, 10.) * 208., floor(f.y / 10.) * 432., 208., 432.); else { float j = f.y - 24.; r = vec4(832. + mod(j, 12.) * 104., 864. + floor(j / 12.) * 216., 104., 216.); }
          vec2 dx = dFdx(k), dy = dFdy(k); float l = max(1., max(length(dx * r.zw), length(dy * r.zw))); g = clamp(k * r.zw, vec2(.5 * l), r.zw - .5 * l) + r.xy;
          if (f.y < .5 && uX.x > .5) t = texture(uH, k).rgb; else t = texture(uI, g / vec2(2080., 1296.)).rgb;
          c = e > -.011 ? vec3(.64, .64, .67) : e > -.046 ? vec3(.05, .048, .055) : t; }
        o = vec4(mix(vec3(1.), c, fog * (1. - fd)), 1.); }`,
    // finish: blue a hair lower than red, the reel's violet white, its flicker, its grain
    finish: `uniform sampler2D uG; uniform float uCa, uFl; uniform vec2 uO; void main(){ vec2 p = vec2(gl_FragCoord.x, R.y - gl_FragCoord.y); vec2 d = vec2(0., uCa * .5);
        vec3 c = vec3(texture(uI, (p + d) / R).r, texture(uI, p / R).g, texture(uI, (p - d) / R).b); c = min(c * vec3(1., .989, 1.004) * uFl, 1.); c += (texture(uG, (p + uO) / 512.).r - .5) * .2; o = vec4(c, 1.); }`,
  };
  const VS = { quad: "#version 300 es\nin vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }", note: "#version 300 es\nin vec4 a; in vec2 b; out vec4 v; void main(){ v = vec4(a.zw, b); gl_Position = vec4(a.x / 960. - 1., a.y / 540. - 1., 0., 1.); }",
    crowd: `#version 300 es
      precision highp float; in vec3 c; in vec4 a, b; uniform vec4 uCam, uT; out vec2 q; out float d; out float fd; flat out vec2 f; out float al; const float T = .045, HP = 1.5708;
      void main(){ float t = uT.x, up = clamp((t - b.x) / 3.2, 0., 1.), w = up - 1., an = HP * (1. - (1. + 2.1 * w * w * w + 1.1 * w * w)), fl = max(0., (t - b.z) / 4.4), age = t - b.y; an += HP * min(1., fl * fl); fd = max(1. - smoothstep(0., .5, up), smoothstep(0., 1., (t - b.z - 3.4) / 3.4)); f = vec2(c.x, a.w); vec3 p; al = 0.;
        if (c.x == 0.) { p = vec3(c.y - .5, c.z * 2.05, -T); q = p.xy; }
        else if (c.x == 1.) p = vec3(-.5, mix(.155, 1.895, c.z), mix(T, -T, c.y)); else if (c.x == 2.) p = vec3(.5, mix(.155, 1.895, c.z), mix(-T, T, c.y)); else if (c.x == 3.) p = vec3(mix(-.345, .345, c.y), 2.05, mix(-T, T, c.z));
        else if (c.x == 4.) { q = c.yz * 2. - 1.; p = vec3(q.x * .92 + .13, .002, q.y * .62 + .12); al = .62 * (1. - fd) * max(0., cos(an)); }
        else { float s = age < 0. ? 0. : age < 1. ? .72 : age < 2. ? 1.1 : age < 3. ? 1.03 : 1.; q = c.yz; p = vec3((c.y - .5) * 1.26 * s, 1.44 + (1. - s) * .5 + (c.z - .5) * .396 * s, -T - .12); }
        if (c.x != 4.) { float z = age > 0. && age < 4. ? sin(age * 9.4) * .055 * (1. - age / 4.) : 0.; p.xy = vec2(p.x * cos(z) - p.y * sin(z), p.y * cos(z) + p.x * sin(z)); float s = sin(an), k = cos(an), h = p.z - T; p = vec3(p.x, p.y * k - h * s, h * k + p.y * s + T); }
        float s = sin(a.z), k = cos(a.z); p = vec3(p.x * k + p.z * s + a.x, max(p.y, .001), -p.x * s + p.z * k + a.y); vec3 r = p - vec3(0., uCam.x, -uCam.y); d = r.z * uCam.w - r.y * uCam.z; float y = r.y * uCam.w + r.z * uCam.z;
        gl_Position = vec4((${FOC}. * r.x + uT.y * d) / 960., (-${FOC}. * y + uT.z * d) / 540., d * 1.0016 - .8, d); }` };
  function initGL() {
    glc = mk(W, H); gl = glc.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false, alpha: false }); if (!gl) throw new Error("WebGL 2 is not available: the crowd, the blurs and the finish need it"); if (!gl.getExtension("EXT_color_buffer_float")) throw new Error("no float buffers");
    const sh = (ty, s) => { const q = gl.createShader(ty); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); return q; };
    for (const [n, f] of Object.entries(SH)) { const g = gl.createProgram(); gl.attachShader(g, sh(gl.VERTEX_SHADER, VS[n] || VS.quad)); gl.attachShader(g, sh(gl.FRAGMENT_SHADER, HEAD + f)); if (!VS[n]) gl.bindAttribLocation(g, 0, "p"); gl.linkProgram(g); if (!gl.getProgramParameter(g, gl.LINK_STATUS)) throw new Error(n + gl.getProgramInfoLog(g)); prog[n] = { g, u: {} }; }
    const q = gl.createBuffer(); prog.quad = gl.createVertexArray(); gl.bindVertexArray(prog.quad); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    const attr = (p, n, size, stride, off, div) => { const l = gl.getAttribLocation(prog[p].g, n); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, size, gl.FLOAT, false, stride, off); if (div) gl.vertexAttribDivisor(l, 1); };
    prog.nva = gl.createVertexArray(); prog.nbuf = gl.createBuffer(); gl.bindVertexArray(prog.nva); gl.bindBuffer(gl.ARRAY_BUFFER, prog.nbuf); attr("note", "a", 4, 24, 0); attr("note", "b", 2, 24, 16);
    const face = (n) => [[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]].flatMap(([u, v]) => [n, u, v]), D = crowdData(); crowdN = D.length / 8;       // the shadow first, then the phone's four faces, then the message
    prog.cva = gl.createVertexArray(); gl.bindVertexArray(prog.cva); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([4, 0, 1, 2, 3, 5].flatMap(face)), gl.STATIC_DRAW); attr("crowd", "c", 3, 12, 0); gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, D, gl.STATIC_DRAW); attr("crowd", "a", 4, 32, 0, 1); attr("crowd", "b", 4, 32, 16, 1);
    for (const n of ["a", "b", "c", "n", "m", "acc"]) { const t = n === "acc" ? half() : texture(null, W, H), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); if (n === "m") { const r = gl.createRenderbuffer(); gl.bindRenderbuffer(gl.RENDERBUFFER, r); gl.renderbufferStorage(gl.RENDERBUFFER, gl.DEPTH_COMPONENT24, W, H); gl.framebufferRenderbuffer(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.RENDERBUFFER, r); } fbo[n] = { f, t }; }
    // grain: mono, about two pixels wide, a new cut of it on every frame
    let s = 4242; const r = () => ((s = (s * 48271) % 2147483647) / 2147483647), N = 512; let g = new Float32Array(N * N); for (let i = 0; i < N * N; i++) g[i] = Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(6.2831853 * r());
    const K = [-2, -1, 0, 1, 2].map((x) => Math.exp(-.5 * (x / .85) ** 2)); for (const [dx, dy] of [[1, 0], [0, 1]]) { const h = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; K.forEach((k, j) => { v += k * g[((y + dy * (j - 2) + N) % N) * N + ((x + dx * (j - 2) + N) % N)]; }); h[y * N + x] = v; } g = h; }
    let sd = 0; for (const v of g) sd += v * v; sd = Math.sqrt(sd / g.length); const G = new Uint8Array(N * N); for (let i = 0; i < G.length; i++) G[i] = clamp(Math.round(127.5 + (g[i] / sd) * 1.7 / .2), 0, 255);
    tex.grain = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex.grain); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, N, N, 0, gl.RED, gl.UNSIGNED_BYTE, G); wrap(gl.REPEAT, gl.NEAREST);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); tex.p = texture(null, W, H); gl.viewport(0, 0, W, H);
  }
  function wrap(w, f) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); }
  function texture(src, w, h) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); if (src) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); wrap(gl.CLAMP_TO_EDGE, gl.LINEAR); return t; }
  const half = () => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, W, H, 0, gl.RGBA, gl.HALF_FLOAT, null); wrap(gl.CLAMP_TO_EDGE, gl.NEAREST); return t; };
  const mips = (t, src) => { gl.bindTexture(gl.TEXTURE_2D, t); if (src) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_NEAREST); };
  // run a pass from `src` into `dst` (null: the screen). uniforms: numbers, vectors, or {i: int}, {t: texture}
  function pass(name, src, dst, u = {}) {
    const g = prog[name]; gl.useProgram(g.g); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.bindVertexArray(prog.quad); let unit = 0; const loc = (k) => (g.u[k] !== undefined ? g.u[k] : (g.u[k] = gl.getUniformLocation(g.g, k)));
    const tx = (k, t) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc(k), unit++); }; tx("uI", src.t || src); if (name === "copy") gl.uniform1f(loc("uG"), u.uG ?? 1);
    for (const [k, v] of Object.entries(u)) { if (v.t) tx(k, v.t); else if (v.i !== undefined) gl.uniform1i(loc(k), v.i); else if (v.v4) gl.uniform4fv(loc(k), v.v4); else if (typeof v === "number") gl.uniform1f(loc(k), v); else gl["uniform" + v.length + "fv"](loc(k), v); }
    if (!VS[name]) gl.drawArrays(gl.TRIANGLES, 0, 3); return loc;
  }

  const SHUTTER = .5;
  function crowd(i) {   // the open shutter in moments: the camera, the phones and a shift of less than a pixel (smooth edges) change in each
    gl.activeTexture(gl.TEXTURE0); AT.drawImage(seq.crowd[clamp(i, 0, seq.crowd.length - 1)], 0, 0); AT.drawImage(OVER.canvas, 0, 0); mips(tex.atlas, AT.canvas); const hero = i < seq.hero.length; if (hero) { HT.drawImage(seq.hero[i], 0, 0); HT.drawImage(tex.uiCanvas, 416 * .0185, 0, 416 * .963, 864); mips(tex.hero, HT.canvas); }
    const A = cam(i - SHUTTER / 2), B = cam(i + SHUTTER / 2), mv = Math.max(Math.abs(FOC / A.D - FOC / B.D) * 1.05, Math.abs(A.h / A.D - B.h / B.D) * FOC), N = Math.round(clamp(mv / 2.6, i > 43 || i < 19 ? 16 : 10, 44)), F = fbo.m;
    gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.acc.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    for (let n = 0; n < N; n++) {
      const t = i + ((n + .5) / N - .5) * SHUTTER, c = cam(t); gl.bindFramebuffer(gl.FRAMEBUFFER, F.f); gl.clearColor(1, 1, 1, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      pass("crowd", tex.atlas, F, { uH: { t: tex.hero }, uM: { t: tex.msg }, uX: [hero ? 1 : 0, 112], uCam: [c.h, c.D, Math.sin(TH), Math.cos(TH)], uT: [t, ((n * .7548777) % 1) - .5, ((n * .5698403) % 1) - .5, 0] });
      gl.bindVertexArray(prog.cva); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.drawArraysInstanced(gl.TRIANGLES, 0, 6, crowdN); gl.disable(gl.BLEND); gl.enable(gl.DEPTH_TEST); gl.drawArraysInstanced(gl.TRIANGLES, 6, i >= 27 ? 30 : 24, crowdN); gl.disable(gl.DEPTH_TEST);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE); pass("copy", F, fbo.acc, { uG: 1 / N }); gl.disable(gl.BLEND);
    }
    pass("copy", fbo.acc, fbo.a);
  }

  // ---------------------------------------------------------------- the scenes: what draws them, the colour fringe, the shutter, the first steps' own smear, the camera (px right, px down, log zoom)
  const SC = {
    team: { d: drawTeam, ca: .95, sh: .58, first: [.17], wall: 1 },
    mail: { d: drawMail, ca: .9, sh: .66, first: [92, 48], m: (t) => [SLIDE(t), 0, 0] },
    days: { d: drawDays, ca: .3, sh: .33, m: (t) => [-DAYS.x(t) * ((PAGES - 1) * PG - 150) / DAYS.x(38), 0, 0] },
    crowd: { d: drawCrowd, ca: .8, three: 1 },
    signed: { d: drawSigned, ca: .9, sh: .66, first: [92, 48], m: (t) => [SLIDE(t), 0, 0] },
    percent: { d: drawPercent, ca: .8, sh: .66, first: [0, 0, .07], m: (t) => [0, 0, Math.log(NEAR1(t))] },
    outreach: { d: drawOutreach, ca: .7, sh: .5, m: (t) => [0, -DOWN(t), Math.log(BIG(t + 5))] },
    game: { d: drawGame, ca: 1.6, sh: .5, m: (t) => [0, 0, Math.log(WIDE(t))], lens: .5 },
    yes: { d: drawYes, ca: .6, sh: .66, first: [0, 0, .106], m: (t) => [0, 0, Math.log(BIG(t))] },
  };
  function compose(sc, i) {
    const q = SC[sc]; if (q.three) crowd(i); q.d(i); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex.p); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, P.canvas);
    if (q.three) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pass("copy", tex.p, fbo.a); gl.disable(gl.BLEND); }
    else {
      const sh = q.sh, S = [], w = []; let n;
      if (q.wall) { const go = (f) => Math.abs(f(i + sh / 2) - f(i - sh / 2)), r = q.first[i] || go((x) => Math.log(WALL.z(x))), z = WALL.z(i); n = clamp(Math.ceil(Math.max(r * 1000, go(WALL.top) * z) / 1.6), 3, 48);
        for (let j = 0; j < n; j++) { const e = j / (n - 1) - .5, t = i + e * sh, k = Math.exp(-e * r); S.push(0, 0, k, z * k); w.push(WALL.top(t) - 1011.5, WALL.bot(t) - 1011.5, WALL.vt(t), -52); }
        pass("compose", tex.p, fbo.a, { uN: { i: n }, uWall: { i: 1 }, uS: { v4: S }, uA: { t: tex.top }, uB: { t: tex.bottom }, uW: { v4: w }, uTop: [-126, 3690, 2, 408], uBot: [128, 3900, 2, 426], uSz: [4046, 4046] }); pass("spin", fbo.a, fbo.b); pass("copy", fbo.b, fbo.a); return; }
      const f = q.first && (q.first.length === 3 ? (i ? 0 : [0, 0, q.first[2]]) : q.first[i] && [q.first[i], 0, 0]), c = q.m(i), M = f ? (e) => [-e * f[0], 0, -e * f[2]] : (e) => { const a = q.m(i + e * sh); return a.map((v, j) => v - c[j]); }, a = M(-.5), b = M(.5), L = Math.hypot(a[0] - b[0], a[1] - b[1]) + Math.abs(a[2] - b[2]) * 950;
      n = L < .8 ? 1 : clamp(Math.ceil(L * 1.05) + 1, 3, 112); for (let j = 0; j < n; j++) { const v = n === 1 ? [0, 0, 0] : M(j / (n - 1) - .5); S.push(v[0], v[1], Math.exp(v[2]), 1); }
      pass("compose", tex.p, fbo.a, { uN: { i: n }, uWall: { i: 0 }, uS: { v4: S } });
    }
    const B = FALL[sc]; if (B) for (const near of [false, true]) {   // the sheets fall in front, out of focus
      const V = sheetTris(B, i, near), sg = B.sg[near ? 1 : 0]; gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.n.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pass("note", tex[sc + "_front"], fbo.n, { uA: { t: tex[sc + "_back"] } }); gl.bindVertexArray(prog.nva); gl.bindBuffer(gl.ARRAY_BUFFER, prog.nbuf); gl.bufferData(gl.ARRAY_BUFFER, V, gl.DYNAMIC_DRAW); gl.drawArrays(gl.TRIANGLES, 0, V.length / 6); gl.disable(gl.BLEND);
      pass("lens", fbo.n, fbo.b, { uD: [1, 0], uK: 1, uF: sg }); pass("lens", fbo.b, fbo.n, { uD: [0, 1], uK: 1, uF: sg * 1.35 }); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pass("copy", fbo.n, fbo.a); gl.disable(gl.BLEND);
    }
    const K = q.lens || (q.three ? .8 : 1); pass("lens", fbo.a, fbo.b, { uD: [1, 0], uK: K, uF: 0 }); pass("lens", fbo.b, fbo.a, { uD: [0, 1], uK: K, uF: 0 });
  }

  let last = -1;
  function renderAt(t) {
    const k = clamp(Math.floor(t * FPS + .004), 0, FRAMES - 1); if (k === last) return; last = k;      // a 60 fps render holds each picture, as a 24 fps film does
    let c = CUTS[0], e = FRAMES; CUTS.forEach((q, j) => { if (k >= q[1]) { c = q; e = CUTS[j + 1] ? CUTS[j + 1][1] : FRAMES; } });
    const i = step(k) - step(c[1]), key = c[0] + i; if (key !== comp) { compose(c[0], i); comp = key; }
    let src = fbo.a;
    if ((c[0] === "team" || c[0] === "percent") && k >= e - 3) {                                       // red, everything, blue: one frame each before the cut
      const g = k - (e - 3), M = [[1, 0, 0], [1, 1, 1], [0, 0, 1]][g]; pass("wide", fbo.a, fbo.c, { uH: 1, uC: { i: 24 }, uM: M }); src = fbo.c; if (g === 1) { pass("wide", fbo.c, fbo.b, { uH: 28, uC: { i: 2 }, uM: M }); src = fbo.b; }
    }
    pass("finish", src, null, { uG: { t: tex.grain }, uCa: SC[c[0]].ca, uFl: ((253 - (253 - FLICKER[k % 190]) * .85) / 253) * .9935, uO: [(k * 197) % 512, (k * 331) % 512] }); out.drawImage(glc, 0, 0);
  }

  async function load(canvas, base = "assets/") {
    out = canvas.getContext("2d", { willReadFrequently: true }); P = mk(W, H).getContext("2d", { willReadFrequently: true }); P.imageSmoothingQuality = "high"; T0 = mk(TS, TS).getContext("2d", { willReadFrequently: true });
    const get = async (n, src) => { const i = new Image(); await new Promise((ok, no) => { i.onload = ok; i.onerror = () => no(new Error("missing " + src)); i.src = base + src; }); if (i.decode) await i.decode().catch(() => {}); if (n) img[n] = i; return i; };
    const face = async (n) => { const f = new FontFace(n, `url(${base}fonts/${n}.woff2)`); await f.load(); document.fonts.add(f); }, two = (n) => String(n).padStart(2, "0"), range = (n) => Array.from({ length: n }, (_, j) => j);
    [cut, logo] = await Promise.all(["img/cut.json", "logo.json"].map(async (f) => (await fetch(base + f)).json()));
    const one = ["envelope_front", "envelope_back", "box", "phone_l", "wall_top", "wall_bottom", ...range(6).flatMap((n) => ["hero_" + n, "body_" + n]), ...range(7).flatMap((n) => ["a", "b"].flatMap((p) => [`cr_${n}${p}`, `cr_${n}${p}_g`])), ...range(20).map((n) => "cal_" + two(n))], S = { crowd: 58, hero: 22, signed: 36, alfie: 30 };
    await Promise.all([face("CalCurl"), face("HerosBold"), face("Signature"), ...one.map((n) => get(n, `img/${n}.webp`)), ...Object.entries(S).map(async ([n, c]) => { seq[n] = await Promise.all(range(c).map((j) => get(null, `seq/${n}/${two(j)}.webp`))); })]);
    for (const n of ["front", "back"]) { const m = cut["envelope_" + n], c = mk(m[4] - m[2], m[5] - m[3]); c.getContext("2d").drawImage(img["envelope_" + n], -m[2], -m[3]); img["env_" + n] = c; }
    initGL(); tex.top = texture(img.wall_top); tex.bottom = texture(img.wall_bottom); tex.atlas = texture(null, 4, 4); tex.hero = texture(null, 4, 4); const [u, b] = crowdTextures(); tex.uiCanvas = u; tex.msg = texture(b); mips(tex.msg);
    tex.outreach_front = texture(img.env_front); tex.outreach_back = texture(img.env_back); FALL.outreach.k = img.env_back.height / img.env_back.width;
    for (const [n, c, t] of [["front", INK, PALE], ["back", RED, "#fff"]]) { const g = mk(500, 330), x = g.getContext("2d"); x.fillStyle = c; x.beginPath(); x.roundRect(6, 6, 488, 262, 96); x.fill(); x.beginPath(); x.moveTo(84, 220); x.quadraticCurveTo(80, 300, 30, 322); x.quadraticCurveTo(130, 322, 180, 250); x.fill(); x.fillStyle = t; x.font = curl(196); x.textAlign = "center"; x.fillText("yes", 250, 184); tex["yes_" + n] = texture(g); }
    last = -1; comp = ""; window.__sceneReady = true;
  }
  window.CalOutreach = { load, renderAt, FPS, FRAMES, CUTS };
})();
