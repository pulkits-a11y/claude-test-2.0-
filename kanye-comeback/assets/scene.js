/* "But while the whole world stopped believing in Kanye West, Kanye never stopped believing in himself. So in January 2026, he takes
   out a full-page apology. Then he fills SoFi, goes home to Chicago, sells out Soldier Field twice, and breaks Beyoncé's record.
   That's what Kanye does when he doesn't win."
   One canvas, drawn from the time alone. k is the picture on a 24 a second grid (400 of them), second 0 is 63.75 s of the voiceover.
   Two worlds: the montage, finished like the edit's opening (mesh, soft edges, fringe), and the apology, on white paper like the 350s
   and 700s part, its motion stepped at 16 a second. REFERENCE.md has every measurement. */
(function () {
  const W = 1920, H = 1080, CX = 960, CY = 540, FPS = 24, FRAMES = 400;
  const INK = "#1b181b", RED = "#d8293f", WARM = "#fbf9f4", FLASH = "#fe2402";
  const step = (k) => Math.floor((2 * k) / 3 + 1e-6), clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t;
  const at = (T, i) => T[clamp(i, 0, T.length - 1)];
  const rnd = (i, s = 0) => { const x = Math.sin(i * 127.1 + s * 311.7 + 1.3) * 43758.5453; return x - Math.floor(x); };

  // ---------------------------------------------------------------- the cut: shot, its first picture. Every word below starts on its voice
  const CUT = [["but", 0], ["globe", 5], ["beams", 9], ["crowdc", 12], ["earth", 15], ["dome", 22], ["hands", 30], ["dark", 36], ["sky", 40],
    ["face", 65], ["scream", 70], ["walk0", 74], ["walk1", 77], ["walk2", 80], ["walk3", 83], ["walk4", 86], ["walk5", 88], ["walk6", 91], ["walk7", 94], ["himself", 96],
    ["paper", 113],
    ["fill", 209], ["home", 241], ["bean", 251], ["fans", 265], ["field", 279], ["disc", 294], ["vma0", 310], ["vma1", 315], ["bey", 322], ["rain", 332], ["rocket", 337], ["pyro", 342], ["spark", 346], ["off", 349],
    ["grammy", 352], ["fist", 368], ["alone", 380]];
  const COUNT = { globe: 4, beams: 3, crowdc: 3, earth: 7, dome: 8, hands: 6, dark: 4, sky: 26, face: 5, scream: 4, walk0: 3, walk1: 3, walk2: 3, walk3: 3, walk4: 2, walk5: 3, walk6: 3, walk7: 2, himself: 17,
    fill: 32, home: 10, bean: 14, fans: 14, field: 15, disc: 12, vma0: 5, vma1: 7, bey: 10, rain: 5, rocket: 5, pyro: 4, spark: 3,
    grammy: 16, fist: 12, alone: 20 };

  let P, O, T, out, gl, glc, tex = {}, prog = {}, fbo = {}, F = {}, comp = "", last = -1;
  const img = {}, seq = {};
  const mk = (w, h) => { const c = document.createElement("canvas"); c.width = w; c.height = h; return c; };
  const pic = (n, j) => seq[n][clamp(j, 0, seq[n].length - 1)];
  const fill = (c, s, x = 0, y = 0, w = W, h = H) => { c.fillStyle = s; c.fillRect(x, y, w, h); };
  // a shot's picture, pushed in by z about (cx, cy)
  const put = (c, im, z = 1, cx = CX, cy = CY, dx = 0, dy = 0) => c.drawImage(im, cx - cx * z + dx, cy - cy * z + dy, W * z, H * z);

  // ---------------------------------------------------------------- type: the opening's faces, sizes, spacing and places
  const FACE = { small: ["HerosRegular", 64.5, -.092], hard: ["HerosBoldItalic", 64.5, -.068], loud: ["HerosBoldItalic", 89, -.068], black: ["WittBlack", 132, -.06], big: ["WittBlack", 172, -.068], name: ["WittRegular", 205, -.035], from: ["WittItalic", 75, -.058] };
  const font = (c, f, s) => { const [n, z, ls] = FACE[f]; c.font = `${s || z}px ${n}`; c.letterSpacing = ls * (s || z) + "px"; };
  const wide = (s, f, z) => { O.save(); font(O, f, z); const w = O.measureText(s).width - FACE[f][2] * (z || FACE[f][1]); O.restore(); return w; };
  // o: a alpha, col, soft (blur, px), glow 0..1, al, size, up (px below its place)
  function word(s, f, x, y, o = {}) {
    const c = o.c || O; c.save(); font(c, f, o.size); c.textBaseline = "alphabetic"; if (o.al !== "left") x -= wide(s, f, o.size) / 2; y += o.up || 0; c.globalAlpha = o.a ?? 1; c.fillStyle = o.col || WARM;
    if (o.glow) for (const [b, a] of [[34, .5], [15, .75]]) { c.save(); c.filter = `blur(${b}px)`; c.globalAlpha = a * o.glow; c.fillStyle = "#fff"; c.fillText(s, x, y); c.fillText(s, x, y); c.restore(); }
    if (!o.flat && !o.col) { c.save(); c.shadowOffsetX = 6000; for (const [b, a] of [[30, .5], [9, .55]]) { c.shadowColor = `rgba(0,0,0,${a})`; c.shadowBlur = b; c.fillText(s, x - 6000, y); } c.restore(); }
    if (o.soft) c.filter = `blur(${o.soft}px)`; c.fillText(s, x, y); if (o.soft > 3) c.fillText(s, x, y); c.restore();
  }
  // words of two faces on one line, centred together
  function line(parts, y, o = {}) { const gap = .16 * (o.size || 64.5), w = parts.map(([s, f]) => wide(s, f, o.size)); let x = (o.x ?? CX) - (w.reduce((a, b) => a + b, 0) + gap * (parts.length - 1)) / 2; parts.forEach(([s, f], i) => { word(s, f, x, y, { ...o, al: "left" }); x += w[i] + gap; }); }
  // the opening's glow: a word burns in over three pictures
  const burn = (n) => ({ soft: at([8, 3.4, 0], n), glow: at([1, .7, .32, .12, 0], n) });
  const fade = (n) => at([.22, .55, .85, 1], n);
  // letters come one after another, each a little lower and dim at first (as "2022" does)
  function spell(s, f, y, n, lag = 1, o = {}) { let x = CX - wide(s, f, o.size) / 2; [...s].forEach((ch, i) => { const m = n - i * lag; if (m >= 0) word(ch, f, x, y, { ...o, al: "left", a: at([.3, .66, .92, 1], m), up: at([17, 7, 2, 0], m) }); x += wide(s.slice(0, i + 2), f, o.size) - wide(s.slice(i + 1, i + 2), f, o.size) - (wide(s.slice(0, i + 1), f, o.size) - wide(ch, f, o.size)); }); }
  // the type of "YE / IN / JAKARTA": Helvetica Bold at 54 % width, capitals `cap` px high. Each word [text, its picture] lands, blinks (dark
  // on the pictures in `off` after it lands) and then stands still until `len`; two words stand under each other
  function flash(L, n, cap, off, len) {
    if (n < 0 || n >= len) return; const z = cap / .729, gap = 50, y0 = L.length > 1 ? 560 - (cap * L.length + gap * (L.length - 1)) / 2 + cap : cap > 600 ? 903 : 867;
    L.forEach(([s, from], i) => { if (n < from || off.includes(n - from)) return; O.save(); O.font = `${z}px HerosBold`; O.letterSpacing = "0px"; O.textAlign = "center"; O.fillStyle = FLASH; O.translate(CX, y0 + i * (cap + gap)); O.scale(.545, 1); O.fillText(s, 0, 0); O.restore(); }); F.raw = 1;
  }
  // ---------------------------------------------------------------- the opening's reveal: white tiles run down the frame, one row a picture, on its 256 x 180 grid
  const GX = [192, 448, 704, 959, 1215, 1470, 1727], GY = [181, 361, 539, 718, 898], ROW = [0, 181, 361, 539, 718, 898, 1080];
  function grid(a) { O.save(); O.globalAlpha = a; for (const x of GX) { const g = O.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(.16, "#fff"); g.addColorStop(.84, "#fff"); g.addColorStop(1, "rgba(255,255,255,0)"); fill(O, g, x - 1, 0, 2, H); } for (const y of GY) { const g = O.createLinearGradient(0, 0, W, 0); g.addColorStop(0, "rgba(255,255,255,0)"); g.addColorStop(.1, "#fff"); g.addColorStop(.9, "#fff"); g.addColorStop(1, "rgba(255,255,255,0)"); fill(O, g, 0, y - 1, W, 2); } O.restore(); }
  const SPLIT = [1215, 704, 1215, 960, 1215, 1215];
  function tiles(n, before, after) {   // n: rows done. before / after draw the two pictures on P
    before(P); for (let r = 0; r < 6; r++) { const y = ROW[r], h = ROW[r + 1] - y; if (r > n) break; P.save(); P.beginPath(); P.rect(0, y, W, h); P.clip(); after(P); if (r === n) { fill(P, "rgba(246,247,243,.55)", 0, y, SPLIT[r], h); fill(P, "#f6f7f3", SPLIT[r], y, W, h); } else if (r === n - 1) fill(P, "rgba(246,247,243,.26)", 0, y, W, h); P.restore(); }
  }
  function negTile(x, y, w, h) { P.save(); P.globalCompositeOperation = "difference"; fill(P, "#fff", x, y, w, h); P.restore(); }

  // the globe under him in the sky shot: its circle
  const GLOBE = [928, 3075, 2347];
  // the picture of "breaks", cracked from the microphone outwards
  const SHARDS = (() => { const c = [1010, 610], M = 13, A = [], S = [], p = (a, r) => [c[0] + Math.cos(a) * r, c[1] + Math.sin(a) * r * .82]; for (let i = 0; i < M; i++) A.push((i + .95 * rnd(i, 4)) / M * Math.PI * 2);
    const rad = [150, 470, 2600]; for (let i = 0; i < M; i++) { const n = (i + 1) % M, a = A[i], b = A[n] + (i === M - 1 ? Math.PI * 2 : 0), r = (g, i) => rad[g] * (.62 + .8 * rnd(i, 7 + g)), bow = (a, r, i) => p(a + .1 * (rnd(i, 21) - .5), r); const q1 = bow(a, r(0, i), i), q2 = bow(b, r(0, n), n), w1 = bow(a, r(1, i), i + 40), w2 = bow(b, r(1, n), n + 40);
      S.push({ p: [c, q1, q2], ring: 0 }); if (rnd(i, 31) > .45) S.push({ p: [q1, w1, w2, q2], ring: 1 }); else S.push({ p: [q1, w1, q2], ring: 1 }, { p: [w1, w2, q2], ring: 1 }); S.push({ p: [w1, p(a, 2600), p(b, 2600), w2], ring: 2 }); }
    S.forEach((s) => { s.c = [0, 1].map((d) => s.p.reduce((t, v) => t + Math.max(-300, Math.min(2200, v[d])), 0) / s.p.length); s.m = Math.atan2(s.c[1] - c[1], s.c[0] - c[0]); }); return S; })();
  function shatter(im, n) {
    const d = at([0, 6, 15, 31, 58, 100, 165], n); fill(P, "#000");
    SHARDS.forEach((s, i) => { const go = d * [1.25, .95, .7][s.ring] * (.45 + 1.1 * rnd(i, 2)), rot = d * .0034 * (rnd(i, 5) - .5) * [2.4, 1.3, .3][s.ring], x = Math.cos(s.m) * go, y = Math.sin(s.m) * go + d * d * .0030 * (.4 + 1.2 * rnd(i, 9)); P.save(); P.translate(s.c[0] + x, s.c[1] + y); P.rotate(rot); P.scale(1 + d * .0011 * (rnd(i, 13) - .3), 1 + d * .0011 * (rnd(i, 14) - .3)); P.translate(-s.c[0], -s.c[1]); P.beginPath(); s.p.forEach(([a, b], j) => (j ? P.lineTo(a, b) : P.moveTo(a, b))); P.closePath();
      P.save(); P.clip(); put(P, im, 1.02); const li = (rnd(i, 17) - .45) * Math.min(1, d / 40) * .55; fill(P, li > 0 ? `rgba(255,255,255,${li})` : `rgba(0,0,20,${-li * 1.6})`); P.restore(); P.strokeStyle = `rgba(255,255,255,${n < 4 ? .85 : .55})`; P.lineWidth = n ? 1.5 : 2.2; P.stroke(); P.restore(); });
  }

  // ---------------------------------------------------------------- the montage, one picture
  const NEG = { face: 1, scream: 1 };
  function montage(k, sh, j) {
    const im = seq[sh] ? pic(sh, j) : null, n = j; Object.assign(F, { sat: 1, con: 1.04, gain: 1, gam: 1, neg: 0, mesh: 1, vig: 1, ca: 1, blur: 1, two: 0, raw: 0, zoom: 0, tint: [.955, .95, .925] });
    fill(P, "#000"); if (im && sh !== "himself" && sh !== "disc" && sh !== "vma1" && sh !== "dome" && sh !== "alone") put(P, im, 1.03 + at([.05, .018, .004, 0], n) + .003 * n);
    switch (sh) {
      case "but": if (k >= 1) word("But", "from", CX, 558.5); F.mesh = 0; break;
      case "globe": F.gain = at([2.7, 1.3, 1.08], n); F.sat = 1.12; if (n === 0) word("But", "from", CX, 558.5, { a: .25 }); else line([["while", "small"]], 558); break;
      case "beams": F.neg = n === 0; F.sat = 1.08; line([["while", "small"], ["the", "small"]], 558, n === 0 ? { col: INK, flat: 1 } : {}); break;
      case "crowdc": F.gain = at([1.5, 1.04], n); line([["the", "small"], ["whole", "small"]], 473); break;
      case "earth": put(P, im, 1.05); F.gain = at([1.7, 1.2, 1.1], n); F.sat = 1.2; line([["the", "small"], ["whole", "small"]], 473); if (k >= 16) spell("world", "big", 622, k - 16, .5); break;
      case "dome": {   // switched off: the light catches twice more and dies
        const lit = at([0, .75, 0, .32, 0, 0, 0, 0], n); put(P, pic("dome", n), 1.05); if (lit) { P.save(); P.globalAlpha = lit; put(P, pic("earth", 3), 1.05); P.restore(); }
        F.gain = at([1.5, 1.15, 1.35, 1.1, 1.05, .82, .6, .42], n); F.sat = lit ? 1 : .35; line([["stopped", "loud"]], 565, { a: at([1, .62, 1, .8, 1], n) }); break; }
      case "hands": F.gain = at([1.25, 1], n); line([["believing", "small"]], 558); break;
      case "dark": F.gain = at([.9, .75, .6, .45], n); line(k >= 37 ? [["believing", "small"], ["in", "small"]] : [["believing", "small"]], 558); break;
      case "sky": {    // his name stands in the sky of his own show: KANYE, then WEST
        F.gam = .62; F.gain = at([1.9, 1.5], n) * at([1, 1, .55, .85, .35, .6, .12, 0], n - 17); F.con = 1.12; P.save(); const z = 1.03 + .003 * n, [gx, gy, gr] = GLOBE; P.translate(CX - CX * z, CY - CY * z); P.scale(z, z); P.beginPath(); P.arc(gx, gy, gr, 0, 7); P.clip(); P.globalCompositeOperation = "multiply"; const g = P.createRadialGradient(gx, gy, gr - 420, gx, gy, gr); g.addColorStop(0, "#0c0c0c"); g.addColorStop(.75, "#2e2e2e"); g.addColorStop(1, "#6a6a6a"); fill(P, g, -400, 0, W + 800, H + 400); P.restore();
        line(k < 47 ? [["Kanye", "small"]] : [["Kanye", "small"], ["West", "small"]], 558, { a: at([1, 1, 1, .9, .7, .8, .3, 0], n - 17) }); break; }
      // he never stopped: the words stay, the shows change under them, and he is bigger every time
      case "face": F.gain = at([1, 1.1], n); line([["Kanye", "small"]], 558, n === 0 ? { col: INK, flat: 1 } : {}); break;
      case "scream": line([["Kanye", "small"]], 558, n === 0 ? { col: INK, flat: 1 } : {}); break;
      case "walk0": case "walk1": case "walk2": case "walk3": case "walk4": case "walk5": case "walk6": case "walk7":
        F.two = 1; if (k < 81) line([["never", "loud"]], 575, { size: 128, flat: 1, ...(k < 77 ? { soft: at([7, 3, 0], k - 74) } : {}) }); else if (k < 89) line([["never", "loud"], ["stopped", "loud"]], 575, { size: 128, flat: 1 }); else line(k < 95 ? [["believing", "small"]] : [["believing", "small"], ["in", "small"]], 558, { flat: 1 }); break;
      case "himself": {
        const a = (c) => put(c, pic("himself", n), 1 + .0035 * n, 1335, 420); F.gain = 1.08; F.sat = 1.06;
        if (n < 7) tiles(n, (c) => { put(c, pic("walk7", 1), 1.04); }, a); else a(P);
        grid(.52 * clamp(n / 3)); const y = 513;
        if (n >= 1 && n < 3) { negTile(192, 361, 512, 178); word("him", "name", 287, y, { al: "left", col: INK }); } else if (n >= 3) word("him", "name", 287, y, { al: "left", a: at([.6, 1], n - 3) });
        if (n >= 4 && n < 6) { negTile(192, 539, 512, 179); word("self", "name", 287, y + 159, { al: "left", col: INK }); } else if (n >= 6) word("self", "name", 287, y + 159, { al: "left", a: at([.6, 1], n - 6) });
        if (n >= 12) { const m = n - 12; for (let r = 0; r < 6; r++) if (r <= m + 1) { const b = ROW[r], h = ROW[r + 1] - b; for (const c of [P, O]) { c.save(); if (r === m + 1) { c.globalAlpha = .55; fill(c, "#fff", 0, b, SPLIT[r], h); c.globalAlpha = 1; fill(c, "#fff", SPLIT[r], b, W, h); } else fill(c, "#fff", 0, b, W, h); c.restore(); } } F.vig = lerp(1, 0, clamp(m / 4)); }
        break; }
      // and now the cities, red: six long shots, each pushed in slowly
      case "fill": F.sat = 0; F.con = 1.15; F.gain = n < 11 ? 1.35 : at([1.35, 1.35, 1.3, 1.12, 1], n - 11); if (k < 215) { if (k >= 211) line(k < 213 ? [["Then", "small"]] : [["Then", "small"], ["he", "small"]], 567, { size: 89 }); } else if (k < 222) line([["fills", "loud"]], 567, burn(k - 215)); else flash([["SOFI", 0]], k - 222, 623, [2, 4], 15); break;
      case "home": F.gain = at([1.08, 1], n); if (k >= 242) line(k < 247 ? [["goes", "small"]] : k < 250 ? [["goes", "small"], ["home", "hard"]] : [["home", "hard"], ["to", "small"]], 567, { size: 89 }); break;
      case "bean": F.gain = .94; flash([["CHICAGO", 0]], n, 489, [2, 4], 14); break;
      case "fans": F.sat = 0; F.gain = at([1.1, 1], n); if (k >= 269) line(k < 276 ? [["sells", "small"]] : [["sells", "small"], ["out", "hard"]], 800, { size: 89, x: k < 276 ? 1196 : 1264 }); break;
      case "field": F.sat = 0; F.con = 1.3; F.gain = at([.95, .86, .82], n); flash([["SOLDIER", 0], ["FIELD", 8]], n, 350, [2], 15); break;
      case "disc":     // the same night, twice
        [[0, 0], [1, 4]].forEach(([side, lag]) => { const m = n - lag; if (m < 0) return; const z = 1.04 + .006 * m; P.save(); P.beginPath(); P.rect(side * 960, 0, 960, H); P.clip(); P.drawImage(pic("disc", m), side * 960 + 480 - CX * z, CY - CY * z, W * z, H * z); P.restore(); }); fill(P, "#000", 957, 0, 6, H); F.gain = 1.08; flash([["TWICE", 0]], k - 294, 623, [2, 5], 13); break;
      case "vma0": F.gain = at([1.5, 1.05], n); line([["and", "small"]], 558); break;
      case "vma1": shatter(pic("vma1", n), n); F.gain = at([1.9, 1.15, 1.05], n); line([["breaks", "loud"]], 575, { size: 128, ...burn(n) }); break;
      case "bey": put(P, im, 1.02 + .004 * n, 1500, 500); F.gain = at([1.8, 1.2, 1.05], n); line([["Beyonc\u00e9's", "black"]], 398, { a: fade(n), x: 640, size: 150 }); break;
      case "rain": case "rocket": case "pyro": case "spark": F.gain = at(sh === "rain" ? [2.4, 1.35, 1.12] : [1.6, 1.1], n); F.sat = 1.1; if (sh === "rain" && n === 0) F.zoom = .05; F.two = sh === "spark"; spell("record", "big", 622, k - 332, .34, F.two ? { flat: 1 } : {}); break;
      case "off": F.mesh = 0; break;
      // the same arm in the air: 2005, and now
      case "grammy": put(P, im, 1.03); F.gain = at([1.5, 1.08, .9, .84], n); F.tint = [.97, .985, .83]; F.sat = .96; line(k < 356 ? [["That's", "small"]] : k < 360 ? [["That's", "small"], ["what", "small"]] : [["Kanye", "small"]], 440, { x: 748 }); break;
      case "fist": put(P, im, 1.02); F.gain = at([2, 1.2, 1.05], n); F.sat = 0; if (k < 373) line([["does", "loud"]], 446, { x: 748, ...burn(n) }); else line(k < 376 ? [["when", "small"]] : [["when", "small"], ["he", "small"]], 440, { x: k < 376 ? 795 : 829 }); break;
      case "alone": {
        const a = (c) => c.drawImage(pic("alone", n), 0, 0, W, H); if (n < 6) tiles(n, (c) => put(c, pic("fist", 11), 1.02), a); else a(P); F.sat = 0; F.gain = 1.12; grid(.4 * clamp(n / 3) * (n < 17 ? 1 : 0));
        const y = 513; if (n < 2) { negTile(192, 361, 768, 178); word("doesn't", "name", 287, y, { al: "left", col: INK }); } else word("doesn't", "name", 287, y, { al: "left", a: at([.6, 1], n - 2) });
        if (k >= 386 && k < 388) { negTile(192, 539, 512, 179); word("win", "name", 287, y + 159, { al: "left", col: INK }); } else if (k >= 388) word("win", "name", 287, y + 159, { al: "left", a: at([.6, 1], k - 388) });
        if (n >= 17) { F.gain = at([.5, .16, 0], n - 17); O.globalCompositeOperation = "destination-in"; fill(O, `rgba(0,0,0,${at([.8, .3, 0], n - 17)})`); O.globalCompositeOperation = "source-over"; } break; }
    }
    if (NEG[sh] && n === 0) F.neg = 0;   // these two are negatives already
  }

  // ---------------------------------------------------------------- the apology: one camera over the real page
  // page px (page.webp, 1548 x 2688): where the date is printed, and how it lies
  const DATE = { x: 162, y: 157.4, w: 219, rot: .0205 }, S0 = 16.4, S1 = .372, J0 = step(113), HERO = 187;
  let fs = 18, U = {};                                                           // the date's size and where its words stand
  const ease3 = (t) => t * t * (3 - 2 * t);
  // where along the date the camera looks, step by step: Monday, a whip to January, a whip to 2026
  const look = (j) => { const a = U.mon + .012 * j, b = U.jan + .016 * (j - 11), c = U.y26 + .010 * (j - 19), w1 = clamp((j - 5) / 4.2), w2 = clamp((j - 14.2) / 4), s = (w) => 1 - Math.pow(1 - ease3(w), 1.7); return lerp(lerp(a, b, s(w1)), c, s(w2)); };
  const PULL = [16.4, 14.2, 7.8, 4.3, 2.75, 2.16, 1.96, 1.88, 1.84, 1.80, 1.70, 1.08, .69, .515, .44, .405, .389, .381, .376, .373, .372];
  const TOHEAD = [0, .01, .10, .30, .60, .83, .94, .985, 1], TOSHEET = [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, .04, .32, .62, .81, .91, .96, .985, 1], TITLE = [780, 436];
  const mix = (A, x) => { const i = clamp(Math.floor(x), 0, A.length - 1), t = clamp(x - i); return lerp(A[i], at(A, i + 1), t); }, mixLog = (A, x) => { const i = clamp(Math.floor(x), 0, A.length - 1), t = clamp(x - i); return Math.exp(lerp(Math.log(A[i]), Math.log(at(A, i + 1)), t)); };
  const PULLAT = 26, PAGE = [432, 540];                                             // the page comes to rest on the left
  function cam(j) {   // scale, the page point in the middle of the screen, the turn
    const u = j - PULLAT, d = look(Math.min(j, PULLAT + 1)) * fs, ax = DATE.x + d * Math.cos(DATE.rot), ay = DATE.y + d * Math.sin(DATE.rot) - .24 * fs; if (u <= 0) return { s: S0 * (1 + .0022 * j), x: ax, y: ay, r: -DATE.rot };
    const s = mixLog(PULL, u), w = mix(TOHEAD, u), v = mix(TOSHEET, u), bx = lerp(CX, PAGE[0] + (TITLE[0] - 774) * S1, v), by = lerp(CY, PAGE[1] + (TITLE[1] - 1344) * S1, v);
    return v ? { s, x: TITLE[0] + (CX - bx) / s, y: TITLE[1] + (CY - by) / s, r: 0 } : { s, x: lerp(ax, TITLE[0], w), y: lerp(ay, TITLE[1], w), r: -DATE.rot * (1 - w) };
  }
  // the red pencil round the year
  const RING = (() => { const L = []; for (let q = 0; q <= 90; q++) { const t = q / 90, a = -2.5 + t * 6.95, g = 1 + .07 * Math.sin(a * 1.7 + .6) + .055 * t; L.push([Math.cos(a) * g, Math.sin(a) * (1.02 + .06 * Math.sin(a * .9)) * g - .06 + .1 * t]); } return L; })();
  function drawPage(j) {
    const c = cam(j), D = (x) => { x.setTransform(1, 0, 0, 1, 0, 0); x.translate(CX, CY); x.rotate(c.r); x.scale(c.s, c.s); x.translate(-c.x, -c.y); }; P.setTransform(1, 0, 0, 1, 0, 0); fill(P, "#fff"); label(j);
    if (c.s < 1.5) { P.save(); D(P); P.shadowColor = "rgba(20,16,20,.34)"; P.shadowBlur = 34 * Math.min(1, c.s * 2.2); P.shadowOffsetX = 9; P.shadowOffsetY = 16; P.drawImage(img.page, 0, 0); P.restore(); } else { P.save(); D(P); P.drawImage(img.page, 0, 0); P.restore(); }
    const near = clamp((c.s - 2.2) / 5); if (near) { P.save(); P.globalAlpha = near; const m = new DOMMatrix().translate(CX, CY).rotate(c.r * 57.29578).scale(c.s / S0 * 1.25).translate(-c.x * S0 / 1.25, -c.y * S0 / 1.25); img.news.setTransform(m); P.fillStyle = img.news; P.fillRect(0, 0, W, H); P.restore(); }
    // the top line of the page, set again so that it stays sharp: A18 | Monday, January 26, 2026, and the rule under it
    T.setTransform(1, 0, 0, 1, 0, 0); T.globalCompositeOperation = "source-over"; T.clearRect(0, 0, W, H); T.save(); D(T); T.fillStyle = INK; T.strokeStyle = INK; T.lineWidth = 2.1; T.beginPath(); T.moveTo(118, 163.4); T.quadraticCurveTo(240, 172.5, 402, 168.2); T.stroke(); if (near) { T.globalAlpha = near; T.beginPath(); T.moveTo(401, 168.2); T.quadraticCurveTo(700, 159, 1415, 146); T.stroke(); T.globalAlpha = 1; }
    T.translate(DATE.x, DATE.y); T.rotate(DATE.rot); T.font = `${fs}px WittRegular`; T.letterSpacing = -.012 * fs + "px"; T.fillText("Monday, January 26, 2026", 0, 0); T.font = `${fs * .82}px HerosBold`; T.letterSpacing = "0px"; T.fillText("A18", -fs * 2.42, 0); T.fillRect(-fs * .5, -fs * .72, fs * .05, fs * .82); T.restore();
    if (near) { T.save(); T.globalCompositeOperation = "destination-out"; T.globalAlpha = near * .85; const m = new DOMMatrix().translate(CX, CY).rotate(c.r * 57.29578).scale(c.s / S0 * 1.1).translate(-c.x * S0 / 1.1, -c.y * S0 / 1.1); img.pins.setTransform(m); T.fillStyle = img.pins; T.fillRect(0, 0, W, H); T.restore(); }
    P.save(); P.globalCompositeOperation = "multiply"; P.drawImage(T.canvas, 0, 0); P.restore();
    const p = clamp((j - 19) / 6); if (p) { P.save(); D(P); P.translate(DATE.x, DATE.y); P.rotate(DATE.rot); P.globalCompositeOperation = "multiply"; P.strokeStyle = RED; P.lineWidth = Math.max(1.1, 1.5); P.lineCap = P.lineJoin = "round"; const n = Math.max(2, Math.round(p * 90)), cx = U.y26 * fs, rx = 1.62 * fs, ry = .74 * fs; for (const [o, a] of [[0, .9], [.35, .4]]) { P.globalAlpha = a; P.beginPath(); for (let q = 0; q <= n; q++) { const [a1, b1] = RING[q]; P.lineTo(cx + a1 * rx + o, -.26 * fs + b1 * ry + o * .6); } P.stroke(); } P.restore(); }
    return c;
  }
  // "a full-page": the black label is pulled out from behind the page
  function label(j) {
    const n = j - (step(172) - J0); if (n < 0) return; const x = 806, y0 = 447, h = 190, xf = x + wide("a", "small", 138) + 44, end = xf + wide("full-page", "black", 156) + 74, x0 = 560, w = (end - 716) * at([.05, .16, .31, .48, .66, .82, .93, 1], n) + 156;
    P.save(); P.beginPath(); P.rect(x0, y0, w, h); P.clip(); fill(P, INK, x0, y0, w, h); word("a", "small", x, y0 + 137, { c: P, al: "left", size: 138, col: "#f8f5f8" }); word("full-page", "black", xf, y0 + 137, { c: P, al: "left", size: 156, col: "#f8f5f8" }); P.restore();
  }
  // the word itself: seven letters in the 350s' own random order, the first o his portrait from the page
  const ORDER = [[0, 1, 0, 0, 0, 1, 0], [1, .5, 1, 0, 1, 1, 0], [1, 1, 1, 1, 0, 1, 1], [1, 1, 1, 1, 1, .4, 1], [1, 1, 1, 1, 1, 1, 1]], BIG = [1.42, 1.29, 1.21, 1.16, 1.12, 1.092, 1.07, 1.052, 1.038, 1.027, 1.018, 1.011, 1.006, 1.002, 1];
  const HX = {}; let heroSize = 430;
  function drawHero(q) {
    P.setTransform(1, 0, 0, 1, 0, 0); fill(P, "#fff"); const z = at(BIG, q), S = heroSize, L = [..."apology"], on = at(ORDER, q); P.setTransform(z, 0, 0, z, CX, CY);
    L.forEach((ch, i) => { const a = on[i]; if (!a) return; if (i === 2) { const d = S * .565; P.globalAlpha = a; P.drawImage(img.disc, HX.x[2] + HX.w[2] / 2 - d / 2, HX.y - S * .25 - d / 2, d, d); } else { P.save(); font(P, "black", S); P.fillStyle = INK; P.globalAlpha = a; P.fillText(ch, HX.x[i], HX.y); P.restore(); } }); P.globalAlpha = 1;
  }
  // the page, printed again and again: bent sheets turning as they fall; the last one falls over the lens
  const SHEETS = (() => { let s = 91; const r = () => ((s = (s * 16807) % 2147483647) / 2147483647), L = [];
    for (let i = 0; i < 19; i++) { const near = i % 3 === 2; L.push({ near, x: ((i * .618034 + .2) % 1) * 2300 - 1150, y: -760 - i * 74 + (near ? 120 : 420), v: (near ? 100 : 66) * (.9 + .2 * r()), s: near ? .98 + .3 * r() : .42 + .2 * r(), a: r() * 6.3, b: r() * 6.3, c: r() * 6.3, da: .07 + .1 * r(), db: (r() - .5) * .26, dc: (r() - .5) * .1, bend: (r() - .5) * 1.8, sw: 24 + 30 * r() }); }
    L.push({ over: 1, x: 40, y: -5150, v: 372, s: 7.2, a: .3, b: -.2, c: .13, da: -.012, db: .01, dc: -.006, bend: .6, sw: 0 }); return L; })();
  const NU = 5, NV = 14;
  function sheetMesh(o, i) {
    const a = o.a + o.da * i, b = o.b + o.db * i, c = o.c + o.dc * i, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b), cc = Math.cos(c), sc = Math.sin(c), D = 2300, V = [], w = 300 * o.s, h = 521 * o.s, X = o.x + Math.sin(o.a + i * .33) * o.sw, Y = o.y + o.v * i, pt = [], R = h / (o.bend || 1e-3);
    for (let q = 0; q <= NV; q++) for (let p = 0; p <= NU; p++) { const u = p / NU - .5, v = q / NV - .5, th = v * o.bend; let x = u * w, y = R * Math.sin(th), z = R * (1 - Math.cos(th)), t = y * ca - z * sa; z = y * sa + z * ca; y = t; t = x * cb + z * sb; z = -x * sb + z * cb; x = t; t = x * cc - y * sc; y = x * sc + y * cc; x = t; const k = D / Math.max(600, D + z); pt.push([X + x * k, Y + y * k, p / NU, q / NV, z]); }
    for (let q = 0; q < NV; q++) for (let p = 0; p < NU; p++) { const A = q * (NU + 1) + p, B = A + 1, C = A + NU + 1, E = C + 1; for (const e of [A, B, C, B, E, C]) V.push(pt[e]); } return V;
  }
  function sheets(i, layer) {
    const L = []; for (const o of SHEETS) { if ((o.over ? 2 : o.near ? 1 : 0) !== layer) continue; const V = sheetMesh(o, i), z = V.reduce((s, v) => s + v[4], 0) / V.length; const A = []; for (let q = 0; q < V.length; q += 3) { const [a, b, c] = [V[q], V[q + 1], V[q + 2]], ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]), k = Math.min(1, Math.abs(ar) / (o.s * o.s * 1120)); A.push({ z: a[4] + b[4] + c[4], t: [a, b, c], face: ar > 0 ? 0 : 1, li: .74 + .3 * k }); } A.sort((p, q) => q.z - p.z); L.push({ s: o.s, z, A }); }
    L.sort((p, q) => p.s - q.s); const n = L.reduce((s, o) => s + o.A.length, 0), G = new Float32Array(n * 18); let m = 0; for (const o of L) for (const t of o.A) for (const v of t.t) { G[m++] = v[0] + CX; G[m++] = v[1] + CY; G[m++] = t.face ? 1 - v[2] : v[2]; G[m++] = v[3]; G[m++] = t.face; G[m++] = t.li; } return G;
  }

  // ---------------------------------------------------------------- shaders. Rows run downwards in every buffer; the last pass turns the picture over
  const HEAD = "#version 300 es\nprecision highp float; out vec4 o; uniform sampler2D uI; const vec2 R = vec2(1920., 1080.), C = vec2(960., 540.);\n";
  const SH = {
    // smear: the picture averaged along its own movement
    compose: `uniform int uN; uniform vec4 uS[112]; vec2 mir(vec2 u){ return 1. - abs(1. - mod(abs(u), 2.)); }
      void main(){ vec2 p = gl_FragCoord.xy; vec3 c = vec3(0.); for (int i = 0; i < uN; i++) { vec4 s = uS[i]; c += texture(uI, mir((C + (p - C - s.xy) / s.z) / R)).rgb; } o = vec4(c / float(uN), 1.); }`,
    // lens blur growing outside a circle set a little left of the centre (uK), or the same everywhere (uF)
    lens: `uniform vec2 uD; uniform float uK, uF; void main(){ vec2 p = gl_FragCoord.xy; float g = uF > 0. ? uF : min(16., 50. * max(0., length((p - vec2(915., 540.)) / C) - .95)) * uK; if (g < .35) { o = texture(uI, p / R); return; }
        vec4 c = vec4(0.); float n = 0.; for (int i = -13; i <= 13; i++) { float x = float(i) / 13. * 2.6, w = exp(-.5 * x * x); c += w * texture(uI, (p + uD * x * g) / R); n += w; } o = c / n; }`,
    // circle blur: turned either way about the centre outside an ellipse
    spin: `uniform float uK; void main(){ vec2 p = gl_FragCoord.xy, d = p - C; vec3 a = texture(uI, p / R).rgb; float m = smoothstep(.58, 1.1, length(d / C)) * uK; if (m < .004) { o = vec4(a, 1.); return; }
        vec3 s = vec3(0.); float n = 0.; for (int i = -9; i <= 9; i++) { float t = float(i) / 9. * .0247, w = 1. - .35 * abs(float(i)) / 9.; s += w * texture(uI, (C + vec2(d.x * cos(t) - d.y * sin(t), d.x * sin(t) + d.y * cos(t))) / R).rgb; n += w; } o = vec4(mix(a, s / n, m), 1.); }`,
    note: `uniform sampler2D uA; in vec4 v; void main(){ vec4 c = v.z < .5 ? texture(uI, v.xy) : texture(uA, v.xy); o = vec4(c.rgb * v.w, c.a); }`,
    copy: `void main(){ o = texture(uI, gl_FragCoord.xy / R); }`,
    // the paper's finish, as in the 350s and 700s part: blue a hair lower than red, violet white, flicker, grain; the words on top stay sharp
    paper: `uniform sampler2D uO, uG; uniform float uCa, uFl; uniform vec2 uQ; void main(){ vec2 p = vec2(gl_FragCoord.x, R.y - gl_FragCoord.y); vec2 d = vec2(0., uCa * .5);
        vec3 c = vec3(texture(uI, (p + d) / R).r, texture(uI, p / R).g, texture(uI, (p - d) / R).b); vec4 a = texture(uO, (p + d) / R), b = texture(uO, p / R), e = texture(uO, (p - d) / R); c = c * (1. - vec3(a.a, b.a, e.a)) + vec3(a.r, b.g, e.b);
        c = min(c * vec3(1., .989, 1.004) * uFl, 1.); c += (texture(uG, (p + uQ) / 512.).r - .5) * .2; o = vec4(c, 1.); }`,
    // the montage's finish, measured on the opening: sharp to .74 of the frame's radius, then falling out of focus; a 45 degree mesh of two
    // waves, strongest in the greys; red and blue pulled apart towards the edges; edges a fifth darker; the words over it without the mesh
    print: `uniform sampler2D uO, uG; uniform vec4 uA, uB, uE; uniform vec3 uT; uniform vec2 uQ; const float LW = .7375;
      void main(){ vec2 p = vec2(gl_FragCoord.x, R.y - gl_FragCoord.y), d = (p - C) / C; float r = length(d), e = smoothstep(.72, 1.02, r) * uB.y; vec2 ca = -d / max(r, .001) * uB.x * (.8 + 13.5 * smoothstep(.42, .98, r)); vec3 c = vec3(0.); float n = 0.;
        int N = e > .02 ? 34 : 1; for (int i = 0; i < N; i++) { float f = float(i), a = f * 2.399963, q = sqrt((f + .5) / 34.) * 29. * e; vec2 s = N == 1 ? vec2(0.) : vec2(cos(a), sin(a)) * q; c += vec3(texture(uI, (p + s + ca) / R).r, texture(uI, (p + s) / R).g, texture(uI, (p + s - ca) / R).b); n += 1.; } c /= n;
        float l = dot(c, vec3(.299, .587, .114)); c = mix(vec3(l), c, uA.x); c = pow(max(c, 0.), vec3(uA.w)) * uA.z * uT; c = (c - .5) * uA.y + .5; c = clamp(c, 0., 1.); if (uE.x > .5) c = 1. - c * vec3(1., .985, .97);
        c *= 1. - .19 * uB.w * smoothstep(.12, 1.18, r); l = dot(c, vec3(.299, .587, .114)); float g = (l * 255. - 130.) / 48., m = (5. * exp(-.5 * g * g) + .3) / 255. * uB.z * (1. - smoothstep(.72, .92, r)); c += m * (cos((p.x + p.y) * LW) + cos((p.x - p.y) * LW));
        vec4 b = texture(uO, p / R), a = mix(b, texture(uO, (p + ca) / R), .36), h = mix(b, texture(uO, (p - ca) / R), .36); if (uE.z > .5) { a = b; h = b; }
        vec3 k = vec3(a.a, b.a, h.a), t = vec3(a.r, b.g, h.b); if (uE.y > .5) { float q = l * 2.; for (int i = 0; i < 12; i++) { float a = float(i) * 2.399963; q += dot(texture(uI, (p + vec2(cos(a), sin(a)) * (4. + 1.5 * float(i))) / R).rgb, vec3(.299, .587, .114)); } vec3 v = vec3(1. - smoothstep(.40, .56, q / 14.)); t = mix(vec3(.106, .094, .106), vec3(.984, .976, .957), v) * k; } c = c * (1. - k) + t;
        c += (texture(uG, (p + uQ) / 512.).r - .5) * .17; o = vec4(c, 1.); }`,
  };
  function initGL() {
    glc = mk(W, H); gl = glc.getContext("webgl2", { preserveDrawingBuffer: true, antialias: false, alpha: false }); if (!gl) throw new Error("WebGL 2 is not available: the blurs and the finish need it");
    const sh = (ty, s) => { const q = gl.createShader(ty); gl.shaderSource(q, s); gl.compileShader(q); if (!gl.getShaderParameter(q, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(q)); return q; };
    const VS = "#version 300 es\nin vec2 p; void main(){ gl_Position = vec4(p, 0., 1.); }", VN = "#version 300 es\nin vec4 a; in vec2 b; out vec4 v; void main(){ v = vec4(a.zw, b); gl_Position = vec4(a.x / 960. - 1., a.y / 540. - 1., 0., 1.); }";
    for (const [n, f] of Object.entries(SH)) { const g = gl.createProgram(); gl.attachShader(g, sh(gl.VERTEX_SHADER, n === "note" ? VN : VS)); gl.attachShader(g, sh(gl.FRAGMENT_SHADER, HEAD + f)); if (n !== "note") gl.bindAttribLocation(g, 0, "p"); gl.linkProgram(g); if (!gl.getProgramParameter(g, gl.LINK_STATUS)) throw new Error(n + gl.getProgramInfoLog(g)); prog[n] = { g, u: {} }; }
    const q = gl.createBuffer(); prog.quad = gl.createVertexArray(); gl.bindVertexArray(prog.quad); gl.bindBuffer(gl.ARRAY_BUFFER, q); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    prog.nva = gl.createVertexArray(); prog.nbuf = gl.createBuffer(); gl.bindVertexArray(prog.nva); gl.bindBuffer(gl.ARRAY_BUFFER, prog.nbuf); const la = gl.getAttribLocation(prog.note.g, "a"), lb = gl.getAttribLocation(prog.note.g, "b"); gl.enableVertexAttribArray(la); gl.vertexAttribPointer(la, 4, gl.FLOAT, false, 24, 0); gl.enableVertexAttribArray(lb); gl.vertexAttribPointer(lb, 2, gl.FLOAT, false, 24, 16);
    for (const n of ["a", "b", "n"]) { const t = texture(null, W, H), f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); fbo[n] = { f, t }; }
    let s = 4242; const r = () => ((s = (s * 48271) % 2147483647) / 2147483647), N = 512; let g = new Float32Array(N * N); for (let i = 0; i < N * N; i++) g[i] = Math.sqrt(-2 * Math.log(r() + 1e-9)) * Math.cos(6.2831853 * r());
    const K = [-2, -1, 0, 1, 2].map((x) => Math.exp(-.5 * (x / .85) ** 2)); for (const [dx, dy] of [[1, 0], [0, 1]]) { const h = new Float32Array(N * N); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { let v = 0; K.forEach((k, j) => { v += k * g[((y + dy * (j - 2) + N) % N) * N + ((x + dx * (j - 2) + N) % N)]; }); h[y * N + x] = v; } g = h; }
    let sd = 0; for (const v of g) sd += v * v; sd = Math.sqrt(sd / g.length); const G = new Uint8Array(N * N); for (let i = 0; i < G.length; i++) G[i] = clamp(Math.round(127.5 + (g[i] / sd) * 1.7 / .2), 0, 255);
    tex.grain = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex.grain); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1); gl.texImage2D(gl.TEXTURE_2D, 0, gl.R8, N, N, 0, gl.RED, gl.UNSIGNED_BYTE, G); wrap(gl.REPEAT, gl.NEAREST);
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); tex.p = texture(null, W, H); tex.o = texture(null, W, H); gl.viewport(0, 0, W, H);
  }
  function wrap(w, f) { gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, w); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, f); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, f); }
  function texture(src, w, h) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); if (src) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null); wrap(gl.CLAMP_TO_EDGE, gl.LINEAR); return t; }
  const send = (t, c) => { gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c.canvas); };
  function pass(name, src, dst, u = {}) {
    const g = prog[name]; gl.useProgram(g.g); gl.bindFramebuffer(gl.FRAMEBUFFER, dst ? dst.f : null); gl.bindVertexArray(prog.quad); let unit = 0; const loc = (k) => (g.u[k] !== undefined ? g.u[k] : (g.u[k] = gl.getUniformLocation(g.g, k)));
    const tx = (k, t) => { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc(k), unit++); }; tx("uI", src.t || src);
    for (const [k, v] of Object.entries(u)) { if (v.t) tx(k, v.t); else if (v.i !== undefined) gl.uniform1i(loc(k), v.i); else if (v.v4) gl.uniform4fv(loc(k), v.v4); else if (typeof v === "number") gl.uniform1f(loc(k), v); else gl["uniform" + v.length + "fv"](loc(k), v); }
    if (name !== "note") gl.drawArrays(gl.TRIANGLES, 0, 3);
  }

  // ---------------------------------------------------------------- one step of the apology, blurred, into buffer a
  const SHUT = .55;
  function compose(j, q) {
    const S = []; let n = 1; const spread = (m, f) => { n = clamp(Math.ceil(m), 1, 112); for (let i = 0; i < n; i++) S.push(...f(n === 1 ? 0 : i / (n - 1) - .5)); };
    if (q < 0) {
      const c = drawPage(j); const a = cam(j - SHUT / 2), b = cam(j + SHUT / 2), go = Math.max(Math.hypot(b.x - a.x, b.y - a.y) * c.s, Math.abs(Math.log(b.s / a.s)) * 900);
      spread(go < 1.2 ? 1 : go / 1.7 + 2, (e) => { const m = cam(j + e * SHUT), x = m.x - c.x, y = m.y - c.y, co = Math.cos(c.r), si = Math.sin(c.r); return [-m.s * (x * co - y * si), -m.s * (x * si + y * co), m.s / c.s, 1]; });
    } else { drawHero(q); const r = q === 0 ? .1 : Math.abs(Math.log(at(BIG, q + 1) / at(BIG, q))) * .66; spread(r < .0009 ? 1 : r * 900 + 2, (e) => [0, 0, Math.exp(-e * r), 1]); }
    P.setTransform(1, 0, 0, 1, 0, 0); send(tex.p, P); pass("compose", tex.p, fbo.a, { uN: { i: n }, uS: { v4: S } });
    if (q >= 0) for (const [layer, sg] of [[0, 1.9], [1, 6.5], [2, 11]]) {
      const G = sheets(q, layer); gl.bindFramebuffer(gl.FRAMEBUFFER, fbo.n.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pass("note", tex.front, fbo.n, { uA: { t: tex.back } }); gl.bindVertexArray(prog.nva); gl.bindBuffer(gl.ARRAY_BUFFER, prog.nbuf); gl.bufferData(gl.ARRAY_BUFFER, G, gl.DYNAMIC_DRAW); gl.drawArrays(gl.TRIANGLES, 0, G.length / 6); gl.disable(gl.BLEND);
      pass("lens", fbo.n, fbo.b, { uD: [1, 0], uK: 1, uF: sg }); pass("lens", fbo.b, fbo.n, { uD: [0, 1], uK: 1, uF: sg * 1.35 }); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); pass("copy", fbo.n, fbo.a); gl.disable(gl.BLEND);
    }
    if (q < 0 && j < PULLAT) { pass("spin", fbo.a, fbo.b, { uK: 1 }); pass("copy", fbo.b, fbo.a); }
    const soft = q < 0 ? at([30, 27, 24, 20, 15, 8, 0], j) : 0; if (soft) { pass("lens", fbo.a, fbo.b, { uD: [1, 0], uK: 1, uF: soft }); pass("lens", fbo.b, fbo.a, { uD: [0, 1], uK: 1, uF: soft }); }
    pass("lens", fbo.a, fbo.b, { uD: [1, 0], uK: 1, uF: 0 }); pass("lens", fbo.b, fbo.a, { uD: [0, 1], uK: 1, uF: 0 });
  }
  // the white of the paper breathes, picture by picture, as in the 350s and 700s part (253 = white)
  const FLICKER = [249, 238, 236, 246, 251, 245, 236, 239, 250, 251, 245, 235, 232, 232, 231, 238, 247, 244, 246, 250, 246, 249, 252, 252, 251, 251, 247, 249, 250, 251, 249, 245, 245, 249, 251, 251, 247, 244, 242, 243, 249, 252, 253, 253, 252, 253, 253, 251, 240, 242, 252, 253, 253, 253, 250, 245, 251, 247, 235, 233, 245, 252, 252, 245, 239, 245, 249, 249, 252, 253, 251, 240, 244, 250, 245, 236, 236, 239, 240, 239, 236, 239, 244, 250, 246, 236, 235, 244, 251, 247, 243, 246, 251, 253, 253, 252];
  function paperWords(k, j) {
    if (k >= 119 && k < 125) line(k < 123 ? [["so", "small"]] : [["so", "small"], ["in", "small"]], 276, { col: INK, size: 92, flat: 1 });
    if (k >= 167 && k < HERO) { const x = 806, o = { col: INK, al: "left", size: 86, flat: 1 }, up = (n) => at([46, 22, 8, 0], n), g = 24; let q = x; for (const [w, f] of [["he", 168], ["takes", 168], ["out", 170]]) { if (k >= f) word(w, "small", q, 392, { ...o, up: up(j - (step(f) - J0)) }); q += wide(w, "small", 86) + g; } }
    if (k < 117) { O.save(); O.globalAlpha = at([.86, .6, .34, .14], k - 113); fill(O, "#fff"); O.restore(); }
  }

  function renderAt(t) {
    const k = clamp(Math.floor(t * FPS + .004), 0, FRAMES - 1); if (k === last) return; last = k;      // a 60 fps render holds each picture, as film does
    let c = CUT[0]; for (const q of CUT) if (k >= q[1]) c = q; const n = k - c[1], Q = [(k * 197) % 512, (k * 331) % 512];
    for (const x of [P, O]) { x.setTransform(1, 0, 0, 1, 0, 0); x.globalAlpha = 1; x.globalCompositeOperation = "source-over"; x.filter = "none"; } O.clearRect(0, 0, W, H);
    if (c[0] === "paper") {
      const j = step(k) - J0, q = k >= HERO ? step(k) - step(HERO) : -1, key = q < 0 ? "p" + j : "h" + q; if (key !== comp) { compose(j, q); comp = key; } paperWords(k, j); send(tex.o, O);
      pass("paper", fbo.a, null, { uO: { t: tex.o }, uG: { t: tex.grain }, uCa: q < 0 ? 1.5 : .7, uFl: (at(FLICKER, n) / 253) * .9935, uQ: Q }); out.drawImage(glc, 0, 0); return;
    }
    comp = ""; montage(k, c[0], n); P.setTransform(1, 0, 0, 1, 0, 0); send(tex.p, P); send(tex.o, O); let src = tex.p;
    if (F.zoom) { const S = []; for (let i = 0; i < 40; i++) S.push(0, 0, Math.exp((i / 39 - .5) * F.zoom * 2), 1); pass("compose", tex.p, fbo.a, { uN: { i: 40 }, uS: { v4: S } }); src = fbo.a; }
    pass("print", src, null, { uO: { t: tex.o }, uG: { t: tex.grain }, uA: [F.sat, F.con, F.gain, F.gam], uB: [F.ca, F.blur, F.mesh, F.vig], uT: F.tint, uE: [F.neg ? 1 : 0, F.two, F.raw, 0], uQ: Q }); out.drawImage(glc, 0, 0);
  }

  async function load(canvas, base = "assets/") {
    out = canvas.getContext("2d", { willReadFrequently: true }); P = mk(W, H).getContext("2d", { willReadFrequently: true }); O = mk(W, H).getContext("2d", { willReadFrequently: true }); T = mk(W, H).getContext("2d", { willReadFrequently: true }); P.imageSmoothingQuality = "high";
    const get = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error("missing " + src)); i.src = base + src; });
    const face = async (n, f) => { const q = new FontFace(n, `url(${base}fonts/${f}.woff2)`); await q.load(); document.fonts.add(q); };
    const jobs = [["HerosRegular"], ["HerosBold"], ["HerosBoldItalic"], ["WittRegular", "Wittgenstein-Regular"], ["WittBlack", "Wittgenstein-Black"], ["WittItalic", "Wittgenstein-Italic"]].map(([n, f]) => face(n, f || n));
    for (const n of ["page", "sheet_front", "sheet_back", "disc", "newsprint", "pinholes"]) jobs.push(get(`img/${n}.webp`).then((i) => (img[n] = i)));
    for (const [n, c] of Object.entries(COUNT)) { seq[n] = []; for (let j = 0; j < c; j++) jobs.push(get(`seq/${n}/${String(j).padStart(2, "0")}.webp`).then((i) => (seq[n][j] = i))); }
    await Promise.all(jobs); initGL(); tex.front = texture(img.sheet_front); tex.back = texture(img.sheet_back); img.news = P.createPattern(img.newsprint, "repeat"); img.pins = T.createPattern(img.pinholes, "repeat");
    // the date's size from its printed length, and the middle of each word, in font sizes from its start
    T.font = "100px WittRegular"; T.letterSpacing = "-1.2px"; const w = (s) => T.measureText(s).width / 100, D = "Monday, January 26, 2026"; fs = DATE.w / w(D); U = { mon: w("Mond") + .1, jan: w("Monday, ") + w("January") / 2, y26: w("Monday, January 26, ") + w("2026") / 2 };
    // "apology", the o as wide as the portrait
    P.save(); font(P, "black", 100); const L = [..."apology"]; let x = 0; const X = [], G = []; L.forEach((ch, i) => { const v = i === 2 ? 58 : P.measureText(ch).width; X.push(x); G.push(v); x += v + (i === 1 || i === 2 ? 1 : 0); }); P.restore(); heroSize = (1600 / x) * 100; const z = heroSize / 100; HX.x = X.map((v) => v * z - 800); HX.w = G.map((v) => v * z); HX.y = heroSize * .17;
    last = -1; comp = ""; window.__sceneReady = true;
  }
  window.KanyeComeback = { load, renderAt, FPS, FRAMES, CUT };
})();
