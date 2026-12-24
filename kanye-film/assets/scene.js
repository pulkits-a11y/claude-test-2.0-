/* Two new parts of the Kanye West film, one canvas drawn from the time alone.
   1  "This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums
      packed worldwide."   290 pictures, 24 a second, on the curves of reel DhOLgC5NHF6 (REFERENCE.md), k below; F is the reel's own frame.
   2  "Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So he calls
      the album"           252 pictures, 30 a second, on reel DhDtnooTyWW, f below. */
(function () {
  "use strict";
  const W = 1920, H = 1080, KA = 290, FB = 252, TA = KA / 24, DUR = TA + FB / 30, CX = W / 2, CY = H / 2;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const tab = (T, x) => { x = clamp(x, 0, T.length - 1); const i = Math.min(T.length - 2, Math.floor(x)); return mix(T[i], T[i + 1], x - i); };   // a measured curve, one value a frame
  const rnd = (n) => { const s = Math.sin(n * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  let gl, cv, BASE = "", META = {}, IMG = {}, P = {}, FBO = {}, VAO;

  /* ---------- pictures, sequences, type: all as textures ---------- */
  const TEX = new Map(), KEEP = 90;
  function upload(src, o = {}) {
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
    for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    if (o.flat) gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); else { gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); }
    return t;
  }
  function pic(name) { let T = TEX.get(name); if (T) { TEX.delete(name); TEX.set(name, T); return T; } const im = IMG[name]; if (!im) throw new Error("no picture " + name); T = { t: upload(im, { flat: name.includes("/") && !name.startsWith("spiral") }), w: im.naturalWidth, h: im.naturalHeight, name }; TEX.set(name, T); if (TEX.size > KEEP) for (const [k, v] of TEX) if (k.includes("/")) { gl.deleteTexture(v.t); TEX.delete(k); break; } return T; }
  const seq = (n, i) => pic(`${n}/${String(clamp(Math.floor(i), 0, META["seq_" + n].n - 1)).padStart(3, "0")}`);
  function sprite(key, w, h, draw, z = 2) { let T = TEX.get(key); if (T) return T; const c = document.createElement("canvas"); c.width = Math.ceil(w * z); c.height = Math.ceil(h * z); const x = c.getContext("2d"); x.scale(z, z); draw(x, w, h); T = { t: upload(c), w, h, z }; TEX.set(key, T); return T; }
  const font = (s, o = {}) => `${s}px ${o.r ? "HerosRegular" : "HerosBold"}`; let MC;
  function width(s, size, o = {}) { MC = MC || document.createElement("canvas").getContext("2d"); MC.font = font(size, o); const tr = (o.tr ?? -.02) * size; MC.letterSpacing = tr + "px"; return MC.measureText(s).width - tr; }
  /* one word or line. o: r regular (heavier with o.st), tr tracking, col, glow (the reel's light behind the end of a word), grey (a soft grey start), bar (the box that comes before the word) */
  function word(s, size, o = {}) {
    const key = "T" + JSON.stringify([s, size, o]); let T = TEX.get(key); if (T) return T; const w = width(s, size, o), pad = Math.ceil(size * .45) + 6, tr = (o.tr ?? -.02) * size, by = pad + size * .95;
    T = sprite(key, w + pad * 2, size * 1.35 + pad * 2, (x) => {
      if (o.soft) { x.filter = `blur(${size * .16 * 2}px)`; } const ink = (c, col) => { c.font = font(size, o); c.letterSpacing = tr + "px"; c.fillStyle = c.strokeStyle = col; if (o.bar) return c.fillRect(pad - size * .02, by - size * .76, w + size * .04, size * .79); c.fillText(s, pad, by); if (o.st) { c.lineWidth = o.st * size; c.lineJoin = "round"; c.strokeText(s, pad, by); } }, col = o.col || "#fff";
      if (o.glow) {
        const G = document.createElement("canvas"), z = 2; G.width = Math.ceil((w + pad * 2) * z); G.height = Math.ceil((size * 1.35 + pad * 2) * z); const g = G.getContext("2d"); g.scale(z, z); g.filter = `blur(${size * .17 * z}px)`; ink(g, o.glow); g.filter = `blur(${size * .07 * z}px)`; g.globalAlpha = .6; ink(g, o.glow); g.globalAlpha = 1; g.filter = "none"; g.globalCompositeOperation = "destination-in"; let q = g.createLinearGradient(pad, 0, pad + w, 0); q.addColorStop(0, "rgba(0,0,0,.10)"); q.addColorStop(.35, "rgba(0,0,0,.16)"); q.addColorStop(1, "rgba(0,0,0,.85)"); g.fillStyle = q; g.fillRect(0, 0, w + pad * 2, size * 1.35 + pad * 2); x.drawImage(G, 0, 0, w + pad * 2, size * 1.35 + pad * 2);
      }
      ink(x, col); if (o.glow || o.grey) { x.globalCompositeOperation = "source-atop"; if (o.grey) { const q = x.createLinearGradient(pad, by - size * .7, pad + w, by); q.addColorStop(0, o.grey); q.addColorStop(.55, col); x.fillStyle = q; x.fillRect(0, 0, w + pad * 2, size * 1.35 + pad * 2); } x.globalCompositeOperation = "source-over"; }
      if (o.glow && !o.bar) { x.globalCompositeOperation = "destination-out"; const q = x.createLinearGradient(pad, 0, pad + w, 0); q.addColorStop(.25, "rgba(0,0,0,0)"); q.addColorStop(1, `rgba(0,0,0,${o.fade ?? .22})`); x.fillStyle = q; x.fillRect(pad - 2, by - size, w + 4, size * 1.3); }
    });
    T.ox = pad; T.oy = by; T.adv = w; return T;
  }

  /* ---------- the compositor ---------- */
  const VS = `#version 300 es
  in vec2 p; uniform vec4 box; out vec2 px; void main() { px = mix(box.xy, box.zw, p); gl_Position = vec4(px.x / ${W / 2}. - 1., 1. - px.y / ${H / 2}., 0., 1.); }`;
  const HASH = `float hash(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); }`;
  const FS = {
    /* one picture: a rounded, tilted rectangle, sharp or soft at its edges. fx: 1 cut to colour (threshold), 2 to black and white, 3 burnt out, 4 inverted, 5 broken into blocks, 6 the dimmed concert behind the card, 7 paint on grass, 8 grass in front */
    tile: `in vec2 px; out vec4 o; uniform sampler2D tex, tex2; uniform mat3 inv; uniform vec4 uvr, tint; uniform vec2 size; uniform float rad, soft, al, amt, seed, mesh; uniform int fx; ${HASH}
    vec4 S(vec2 u, vec2 a, vec2 b) { vec4 c = vec4(0.); for (int i = 0; i < 4; i++) { vec2 r = i == 0 ? vec2(.125, .375) : i == 1 ? vec2(-.125, -.375) : i == 2 ? vec2(.375, -.125) : vec2(-.375, .125); c += textureGrad(tex, uvr.xy + (u + a * r.x + b * r.y) * uvr.zw, a * uvr.zw * .55, b * uvr.zw * .55); } return c * .25; }
    void main() {
      vec3 q = inv * vec3(px, 1.); vec2 u = q.xy / q.z, a = dFdx(u), b = dFdy(u), d = abs(u - .5) * size - size * .5 + rad; float sd = length(max(d, 0.)) + min(max(d.x, d.y), 0.) - rad, f = max(fwidth(sd), 1e-4), k = soft > 0. ? smoothstep(soft, -soft, sd / f) : clamp(.5 - sd / f, 0., 1.); if (k <= 0.) discard; vec2 v = clamp(u, 0., 1.); vec4 c;
      if (fx == 5) { vec2 n = vec2(76., 40.), g = floor(v * n), w = floor(g / vec2(4., 1.)); float r = hash(w + seed), s = hash(g * 1.7 + seed); if (r < amt || s < amt * .5) { v = (g + .5) / n + (vec2(hash(w + seed + 3.), hash(w + seed + 9.)) - .5) * vec2(.30, .16); if (s < .3) v = (floor(v * n * .5) + .5) / n * 2.; } c = S(clamp(v, .002, .998), a * .5, b * .5); c.rgb = pow(c.rgb, vec3(1.2)) * (r < amt * .35 ? .35 : .95); }
      else if (fx == 6) { c = vec4(0.); for (int i = 0; i < 12; i++) { float t = float(i) * 2.39996, r = sqrt((float(i) + .5) / 12.) * amt; c += texture(tex, uvr.xy + (v + vec2(cos(t), sin(t)) * r / size) * uvr.zw); } c /= 12.; }
      else c = S(v, a, b);
      if (fx == 1) c.rgb = smoothstep(amt - .035, amt + .035, c.rgb); else if (fx == 2) c.rgb = vec3(smoothstep(amt - .03, amt + .03, dot(c.rgb, vec3(.3, .59, .11)))); else if (fx == 3) c.rgb = min(c.rgb * amt, 1.); else if (fx == 4) c.rgb = clamp((1. - c.rgb) * .92 + .16 - amt * .1, 0., 1.);
      else if (fx == 7) { vec2 s = vec2(px.x / ${W}., px.y / ${H}.); float g = dot(texture(tex2, s).rgb, vec3(.3, .6, .1)), h = hash(floor(px / 90.) + seed); k *= 1. - smoothstep(.26, .50, g) * amt * (.55 + .45 * smoothstep(-.2, .9, sin(px.x * .011 + 2.) + sin(px.y * .02 + px.x * .004))); c.rgb *= .93 + .07 * smoothstep(.0, .3, g); }
      if (fx == 8) { float y = (1. - v.y) * size.y, h = 0.; for (int i = 0; i < 3; i++) { float w = float(i) * 2.3 + 3.1, x = (px.x + y * (float(i) - 1.) * .22) / w, c0 = floor(x), t = hash(vec2(c0, seed + float(i))); h = max(h, smoothstep(1.5, -1.5, y - size.y * (.18 + .80 * t * t)) * smoothstep(.5, .28, abs(fract(x) - .5) * (.4 + y / size.y))); } k *= h * smoothstep(0., 13., y); }      // blades of grass standing in front
      if (mesh > 0.) { vec2 m = abs(fract(px / 5.) - .5); c.rgb *= 1. - mesh * smoothstep(.36, .5, max(m.x, m.y)); }
      o = vec4(mix(c.rgb * tint.rgb, tint.rgb * c.a, 0.), c.a) * (k * al * tint.a);
    }`,
    copy: `in vec2 px; out vec4 o; uniform sampler2D tex; uniform float al; void main() { o = texelFetch(tex, ivec2(gl_FragCoord.xy), 0) * al; }`,
    gauss: `in vec2 px; out vec4 o; uniform sampler2D tex; uniform vec2 dir; uniform float sig; void main() { vec4 c = vec4(0.); float n = 0.; for (int i = -12; i <= 12; i++) { float x = float(i) * sig / 4.; float w = exp(-x * x / (2. * sig * sig)); c += texture(tex, (gl_FragCoord.xy + dir * x) / vec2(${W}., ${H}.)) * w; n += w; } o = c / n; }`,
    /* what the eye of the lens does last: blur growing to the edges, the wipe's two pictures, darkness round the edges, grain */
    lens: `in vec2 px; out vec4 o; uniform sampler2D tex; uniform vec4 blur, vig; uniform float wipe, inv, grain, seed, dim; uniform vec2 ell; ${HASH}
    void main() {
      vec2 q = gl_FragCoord.xy, n = vec2(${W}., ${H}.), d = (q / n - .5); float e = length(d * vec2(blur.w, 1.)), r = blur.z * smoothstep(blur.x, blur.y, e), A = 1.; vec3 c;
      if (r > .4) { vec4 s = vec4(0.); float j = hash(q + seed) * 6.283; for (int i = 0; i < 26; i++) { float t = float(i) * 2.39996 + j, m = sqrt((float(i) + .5) / 26.) * r; s += textureLod(tex, (q + vec2(cos(t), sin(t)) * m * ell) / n, 0.); } s /= 26.; c = s.rgb; A = s.a; } else { vec4 s = texelFetch(tex, ivec2(q), 0); c = s.rgb; A = s.a; }
      float x = q.x / n.x; vec3 W1 = mix(vec3(.972, .978, .982), vec3(.905, .918, .925), smoothstep(.1, .62, length(d)));
      if (wipe > .5 && wipe < 1.5 && x < .661) c = min((1. - c), W1); else if (wipe > 1.5 && x > .337) c = min(c * 2.35, 1.) + W1 * (1. - clamp(A, 0., 1.));
      if (inv > 0.) c = mix(c, 1. - c, inv);
      float v = length(d); c *= mix(1., smoothstep(vig.y, vig.x, v), vig.z); c += (hash(q + seed * 17.) + hash(q * 1.31 + seed * 5.) - 1.) * grain * (.35 + .65 * sqrt(clamp(dot(c, vec3(.33)), 0., 1.))); o = vec4(c * dim, 1.);
    }`,
  };
  function program(fs) {
    const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, "#version 300 es\nprecision highp float; precision highp int;\n" + fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }
    gl.bindAttribLocation(p, 0, "p"); gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p)); const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = [gl.getUniformLocation(p, a.name), a.type]; } return { p, u };
  }
  function use(P_, V) {
    gl.useProgram(P_.p); let unit = 0;
    for (const k in V) { const q = P_.u[k]; if (!q) continue; const v = V[k], t = q[1]; if (t === gl.SAMPLER_2D) { gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, v); gl.uniform1i(q[0], unit++); } else if (t === gl.FLOAT) gl.uniform1f(q[0], v); else if (t === gl.INT) gl.uniform1i(q[0], v); else if (t === gl.FLOAT_VEC2) gl.uniform2fv(q[0], v); else if (t === gl.FLOAT_VEC4) gl.uniform4fv(q[0], v); else if (t === gl.FLOAT_MAT3) gl.uniformMatrix3fv(q[0], false, v); }
    gl.activeTexture(gl.TEXTURE0);
  }
  function target(name, half) { if (FBO[name]) return FBO[name]; const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, half ? gl.RGBA16F : gl.RGBA8, W, H, 0, gl.RGBA, half ? gl.HALF_FLOAT : gl.UNSIGNED_BYTE, null); for (const f of [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER]) gl.texParameteri(gl.TEXTURE_2D, f, gl.LINEAR); for (const w of [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T]) gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); if (gl.checkFramebufferStatus(gl.FRAMEBUFFER) !== gl.FRAMEBUFFER_COMPLETE) throw new Error("no " + name); return (FBO[name] = { f, t }); }
  const bind = (T) => gl.bindFramebuffer(gl.FRAMEBUFFER, T ? T.f : null), full = [0, 0, W, H], tri = () => gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
  const clear = (c) => { gl.clearColor(c[0], c[1], c[2], c[3] ?? 1); gl.clear(gl.COLOR_BUFFER_BIT); };
  function pass(name, dst, V) { bind(dst); gl.disable(gl.BLEND); use(P[name], { box: full, ...V }); tri(); gl.enable(gl.BLEND); }
  /* the open shutter: n moments of the drawing, each worth 1/n; f(dt) draws one, dt in pictures round the middle */
  function shutter(n, open, back, f) {
    const acc = target("acc", true), tmp = target("tmp"); if (n < 2) { bind(acc); clear(back); f(0); return; } bind(acc); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT);
    for (let i = 0; i < n; i++) { bind(tmp); clear(back); f(((i + .5) / n - .5) * open, i); bind(acc); gl.blendFunc(gl.ONE, gl.ONE); use(P.copy, { box: full, tex: tmp.t, al: 1 / n }); tri(); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); }
  }
  function invert3(m) { const [a, b, c, d, e, f, g, h, i] = m, A = e * i - f * h, B = f * g - d * i, C = d * h - e * g, D = a * A + b * B + c * C; return [A / D, (c * h - b * i) / D, (b * f - c * e) / D, B / D, (a * i - c * g) / D, (c * d - a * f) / D, C / D, (b * g - a * h) / D, (a * e - b * d) / D]; }
  /* Q: four corners (top left, top right, bottom right, bottom left) in pixels */
  function quad(T, Q, o = {}) {
    const [a, b, c, d] = Q, sx = a[0] - b[0] + c[0] - d[0], sy = a[1] - b[1] + c[1] - d[1]; let m; const dx1 = b[0] - c[0], dx2 = d[0] - c[0], dy1 = b[1] - c[1], dy2 = d[1] - c[1], D = dx1 * dy2 - dx2 * dy1, g = Math.abs(D) < 1e-9 ? 0 : (sx * dy2 - dx2 * sy) / D, h = Math.abs(D) < 1e-9 ? 0 : (dx1 * sy - sx * dy1) / D;
    m = [b[0] - a[0] + g * b[0], d[0] - a[0] + h * d[0], a[0], b[1] - a[1] + g * b[1], d[1] - a[1] + h * d[1], a[1], g, h, 1]; const v = invert3(m), inv = [v[0], v[3], v[6], v[1], v[4], v[7], v[2], v[5], v[8]];      // column by column
    const s = (o.soft || 0) + 2, X = Q.map((q) => q[0]), Y = Q.map((q) => q[1]), box = [Math.max(0, Math.min(...X) - s), Math.max(0, Math.min(...Y) - s), Math.min(W, Math.max(...X) + s), Math.min(H, Math.max(...Y) + s)]; if (box[2] <= box[0] || box[3] <= box[1]) return;
    const w = Math.hypot(b[0] - a[0], b[1] - a[1]) / 2 + Math.hypot(c[0] - d[0], c[1] - d[1]) / 2, l = Math.hypot(d[0] - a[0], d[1] - a[1]) / 2 + Math.hypot(c[0] - b[0], c[1] - b[1]) / 2;
    use(P.tile, { box, tex: T.t, tex2: o.tex2 ? o.tex2.t : T.t, inv, uvr: o.uv || [0, 0, 1, 1], size: [w, l], rad: o.rad || 0, soft: o.soft || 0, al: o.al ?? 1, fx: o.fx || 0, amt: o.amt ?? .5, seed: o.seed || 0, tint: o.tint || [1, 1, 1, 1], mesh: o.mesh || 0 }); tri();
  }
  const rect = (T, x, y, w, h, o) => quad(T, [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], o), white = () => sprite("white", 4, 4, (x) => { x.fillStyle = "#fff"; x.fillRect(0, 0, 4, 4); });
  /* the part of a picture that fills w x h with (fx, fy) of it at (.5, py) */
  function cover(T, w, h, fx = .5, fy = .5, z = 1, py = .5) { const s = Math.max(w / T.w, h / T.h) * z, u = w / (T.w * s), v = h / (T.h * s); return [clamp(fx - u / 2, 0, 1 - u), clamp(fy - v * py, 0, 1 - v), u, v]; }
  const say = (T, x, y, s = 1, o) => rect(T, x - T.ox * s, y - T.oy * s, T.w * s, T.h * s, o);      // the word's own start and baseline at x, y
  const mid = (s, size, x, y, o, k = 1, q) => { const T = word(s, size, o); say(T, x - (T.adv * k) / 2, y + size * k * .2615, k, q); };      // small letters centred on y
  function line(x0, y0, x1, y1, w, al, soft) { const h = w / 2; if (x0 === x1) rect(white(), x0 - h, y0, w, y1 - y0, { al, soft }); else quad(white(), [[x0, y0 - h], [x1, y1 - h], [x1, y1 + h], [x0, y0 + h]], { al, soft }); }
  /* the finish: a wipe picture is blurred whole first */
  function finish(o = {}) {
    let src = target("acc", true); if (o.wipe) { const g = target("g1", true), h = target("g2", true); pass("gauss", g, { tex: src.t, dir: [1, 0], sig: o.sig || 7 }); pass("gauss", h, { tex: g.t, dir: [0, 1], sig: o.sig || 7 }); src = h; }
    const dst = o.over ? target("out", true) : null; pass("lens", dst, { tex: src.t, blur: o.blur || [0, 1, 0, 1], vig: [...(o.vig || [.32, .76, 0]), 0], wipe: o.wipe || 0, inv: o.inv || 0, grain: o.grain || 0, seed: o.seed || 0, dim: o.dim ?? 1, ell: o.ell || [1, 1] });
    if (o.over) { bind(dst); o.over(); bind(null); gl.disable(gl.BLEND); use(P.copy, { box: full, tex: dst.t, al: 1 }); tri(); gl.enable(gl.BLEND); }
  }

  /* ================================================= part 1: reel DhOLgC5NHF6 ================================================= */
  const GLOW = "#ffffff", MED = { r: 1, st: .026, tr: -.012 }, WORD = { ...MED, glow: GLOW, col: "#f6f8fa" }, YEL = { ...MED, glow: "#e8cf66", col: "#e3cd70", tr: -.02 };
  const slide = (n, d = 28) => d * Math.exp(-Math.max(0, n) / 9);      // every word of the reel lands and keeps sliding left a little
  const flick = (k, a, s) => { const n = k - a; return n < 0 || n >= s.length ? (n < 0 ? "" : "w") : s[n]; };      // how a word comes in, picture by picture: b its box, w the word, - nothing
  function place(s, size, o, x, y, how, dx) { if (how === "w") say(word(s, size, o), x + dx, y); else if (how === "b") say(word(s, size, { ...o, bar: 1 }), x + dx, y); }
  function concert(name, i, k) { rect(seq(name, i), 0, 0, W, H, { fx: 6, amt: name === "stadium" ? 5.5 : 4.5, tint: name === "stadium" ? [.60, .605, .62, 1] : [.66, .67, .69, 1] }); }
  // A  the card: full frame, then closing on his face; a new picture every two or three frames
  const CW = [1420, 1375, 1330, 1281, 1191, 1086, 972, 851, 716, 626, 519, 453, 407, 402, 395, 388, 398, 402, 405, 404, 402, 400, 398, 395, 392, 387, 381, 378, 375, 373, 371, 369, 367, 366, 365, 364, 363, 362, 361, 361, 360, 360, 360], CH = [1062, 1050, 1035, 1009, 967, 903, 853, 807, 761, 711, 659, 626, 601, 591, 590, 589, 589, 589, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590];
  const cardW = (k) => { const w = tab(CW, k); return w <= 410 ? w * 1.03 : 410 * 1.03 + (w - 410) * 1.452; }, CUTS = [0, 3, 5, 8, 10, 13, 15, 18, 20, 23, 25, 28, 30, 33, 35];
  const ORDER = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 11, 12, 10, 14];
  function arrow() { return sprite("arrow", 140, 130, (x) => { x.fillStyle = "#fff"; x.beginPath(); x.moveTo(0, 104); x.bezierCurveTo(38, 92, 70, 62, 92, 34); x.lineTo(74, 24); x.lineTo(118, 0); x.lineTo(113, 50); x.lineTo(102, 41); x.bezierCurveTo(78, 74, 42, 106, 0, 118); x.closePath(); x.fill(); }, 3); }
  function sceneA(k) {
    const R = 960 + 222, L = 960 - 262, still = k < 14 ? 12 : 1;
    shutter(still, .55, [0, 0, 0], (dt) => {
      concert("stadium", k, k); let i = 0; while (i + 1 < CUTS.length && CUTS[i + 1] <= k) i++; const n = `card_${String(ORDER[i]).padStart(2, "0")}`, T = pic(n), f = META[n].face, w = cardW(k + dt), h = tab(CH, k + dt), base = Math.max(405 / T.w, 590 / T.h), z = clamp((ORDER[i] === 0 ? 235 : 205) / (f[2] * T.w * base), 1, 2.1);
      rect(T, 960 - w / 2, 544 - h / 2, w, h, { uv: cover(T, w, h, f[0] + f[2] / 2, f[1] + f[3] / 2, mix(z, 1, ss(560, 1500, w)), .44), soft: k < 3 ? 9 : 0 });
    });
    bind(target("acc", true)); const t1 = word("This is", 64, WORD); if (k >= 0) { say(word("This", 64, WORD), L - t1.adv + slide(k), 563); if (k >= 8) say(word("is", 64, WORD), L - t1.adv + width("This ", 64, WORD) + slide(k), 563); }
    place("THE", 95, WORD, R, 528, flick(k, 10, "bbw"), slide(k - 10)); place("MOST", 95, WORD, R, 621, flick(k, 13, "b-w"), slide(k - 13)); if (k === 13 || k === 15 || k >= 17) rect(arrow(), 960 + cardW(k) / 2 - 1, 640, 140, 130);
    const Y = word("HATED MAN", 160, YEL), x = 966 - Y.adv / 2; place("HATED", 160, YEL, x, 981, flick(k, 24, "w-bw"), slide(k - 24, 14)); place("MAN", 160, YEL, x + width("HATED ", 160, YEL), 981, flick(k, 35, "bw"), slide(k - 24, 14));
    finish({ vig: [.30, .74, 1], grain: .030, seed: k, wipe: k === 1 || k === 41 ? 1 : k === 2 ? 2 : 0, blur: [.40, .62, k < 6 ? 12 : 4, 1] });
  }
  // B, E, G  words on black
  const GROW = (n) => 1 + .045 * (1 - Math.exp(-Math.max(0, n) / 4));
  function black(k, o) { shutter(1, 0, [0, 0, 0, 0], () => o.draw && o.draw()); finish({ wipe: o.wipe }); }
  function sceneB(k) {
    black(k, { wipe: k === 42 ? 2 : k === 72 ? 1 : 0, draw() {
      const big = (s, a, sz) => { const h = flick(k, a, "l-w"); if (h === "l") mid(s, sz * .93, 960, 537, { r: 1, st: .035, tr: -.02 }); else if (h === "w") mid(s, sz, 960, 537, { tr: -.02 }, GROW(k - a - 2)); };
      if (k >= 43 && k < 45) mid("in", 82, 960, 527, MED); else if (k >= 45 && k < 47) mid("in the", 82, 960, 527, MED); else if (k >= 47 && k < 58) big("music", 47, 140); else if (k >= 59 && k < 72) big("industry", 59, 140);
    } });
  }
  function sceneE(k) {
    black(k, { wipe: k === 142 ? 2 : 0, draw() { if (k >= 143 && k < 145 && k !== 144) mid("who", 96, 960, 537, { tr: -.02 }); else if (k >= 145 && k < 149 && k !== 146) mid("built", 104, 960, 537, { tr: -.02 }, GROW(k - 147)); else if (k >= 149) mid("a", 96, 960, 537, { tr: -.02 }); } });
  }
  // C  Kanye West
  const KW = [483, 482, 480, 478, 476, 474, 472, 477, 487, 519, 546, 564, 578, 587, 595, 603, 610, 615, 622, 627, 631, 634, 637, 639, 641, 642, 643], KH = [642, 641, 638, 636, 634, 632, 631, 635, 653, 694, 729, 755, 773, 785, 797, 807, 817, 825, 831, 836, 840, 843, 846, 848, 850, 851, 852];
  function sceneC(k) {
    const at = (x) => (x < 92 ? Math.min(6, (x - 73) / 3.2) : x - 85), O = { ...WORD, tr: -.02, st: .036, fade: .10 };
    shutter(k >= 91 && k < 102 ? 8 : 1, .5, [0, 0, 0], (dt) => { concert("globe", k - 73, k); for (const x of [470, 1450]) rect(shade("dark", 1, 1, .66), x - 330, 385, 660, 300); const T = pic("west"), f = META.west.face, q = at(k + dt), w = tab(KW, q) * 1.02, h = tab(KH, q); rect(T, 960 - w / 2, 539 - h / 2, w, h, { uv: cover(T, w, h, f[0] + f[2] / 2, f[1] + f[3] / 2, 1.0, .40) }); });
    bind(target("acc", true)); const K = word("Kanye", 100, O); place("Kanye", 100, O, 960 - 372 - K.adv, 567, flick(k, 83, "w-w"), slide(k - 83, 22)); place("West", 100, O, 960 + 372, 567, flick(k, 92, "bb-w"), slide(k - 92, 22));
    finish({ vig: [.30, .74, 1], grain: .030, seed: k, wipe: k === 73 ? 2 : k === 115 ? 1 : 0, blur: [.40, .62, 4, 1] });
  }
  // D  his page: The College Dropout, thrown upwards and slowing
  const ROLL = [0, 0, 106, 193, 269, 337, 399, 456, 509, 559, 606, 650, 692, 732, 770, 806, 841, 874, 906, 937, 967, 996, 1024, 1051, 1077, 1102, 1126, 1149];
  const NAMES = ["Kanye West performs All Falls Down", "The College Dropout (Full Album)", "Kanye West backstage, 2004", "Through The Wire (Official Video)", "Slow Jamz live on TV", "The Dropout Bear", "Three Grammys, 2005", "Kanye West on dropping out", "The College Dropout, first pressing", "The bench: shooting the cover", "The New Workout Plan", "Through The Wire, take one", "It Producer: Kanye West", "The College Dropout goes platinum", "Jesus Walks interview", "Paid In Full press day", "Graduation Bear", "In the studio, 2003"];
  const SWAP = { 7: 9, 9: 7 };      // the dark one goes to the middle, under "dropout"
  function page() {
    return sprite("page!", 1920, 3560, (x) => {
      x.fillStyle = "#0b0b0c"; x.fillRect(0, 0, 1920, 3560); x.save(); x.beginPath(); x.arc(196, 112, 100, 0, 7); x.clip(); x.drawImage(IMG.avatar, 96, 12, 200, 200); x.restore(); x.fillStyle = "#f1f1f1"; x.font = "62px HerosBold"; x.fillText("Kanye West", 340, 104); x.font = "30px HerosRegular"; x.fillStyle = "#a0a0a0"; x.fillText("The College Dropout", 342, 156); x.fillStyle = "#f1f1f1"; x.beginPath(); x.roundRect(342, 180, 170, 52, 26); x.fill(); x.fillStyle = "#111"; x.font = "26px HerosBold"; x.fillText("Subscribe", 366, 215);
      x.font = "32px HerosBold"; ["Home", "Videos", "Albums", "Live"].forEach((s, i) => { x.fillStyle = i === 1 ? "#f1f1f1" : "#8a8a8a"; x.fillText(s, 40 + i * 170, 300); }); x.fillStyle = "#f1f1f1"; x.fillRect(210, 318, 118, 4); x.fillStyle = "#2a2a2c"; x.fillRect(0, 322, 1920, 2);
      for (let i = 0; i < 18; i++) { const c = i % 3, r = (i / 3) | 0, X = 12 + c * 642, Y = 356 + r * 533; x.save(); x.beginPath(); x.roundRect(X, Y, 612, 344, 14); x.clip(); const j = SWAP[i] ?? i; x.drawImage(IMG.page, (j % 3) * 624, ((j / 3) | 0) * 351, 624, 351, X, Y, 612, 344); x.restore(); x.fillStyle = "#ececec"; x.font = "30px HerosBold"; x.fillText(NAMES[SWAP[i] ?? i], X + 6, Y + 388); x.fillStyle = "#909090"; x.font = "25px HerosRegular"; x.fillText("Kanye West", X + 6, Y + 424); }
    }, 1);
  }
  function sceneD(k) {
    const T = page(), y = (q) => tab(ROLL, q - 116) * 1.34 - 60; shutter(k < 133 ? 18 : 9, .62, [.04, .04, .045], (dt) => rect(T, 0, -y(k + dt), 1920, 3560));
    bind(target("acc", true)); const s = k < 117 ? "" : k < 120 ? "A" : k < 130 ? "college" : "dropout", O = { tr: -.02 }; if (s && k !== 130) { mid(s, 100, 960, 544, { ...O, soft: 1, col: "#000" }); mid(s, 100, 960, 540, O); }
    finish({ blur: [.20, .60, 15, 1.0], vig: [.22, .72, .80], seed: k, wipe: k === 116 ? 2 : k === 141 ? 1 : 0, sig: 9 });
  }
  // F  the empire: every Yeezy ever made, pushed into fast; then "Power"
  const PUSH = [1, 1.1888, 1.3165, 1.389, 1.4356, 1.4818, 1.4894, 1.4942, 1.499, 1.51, 1.515, 1.5175, 1.5213, 1.5283, 1.5309, 1.5347, 1.5369, 1.5395, 1.542, 1.5445, 1.547, 1.5495, 1.552, 1.5545, 1.557, 1.56], PULL = [1, 1.0028, 1.0031, 1.0052, 1.009, 1.0243, 1.0332, 1.047, 1.062, 1.075, 1.088, 1.101, 1.113, 1.125, 1.137, 1.149, 1.170, 1.205, 1.233, 1.259, 1.285];
  function sceneF(k) {
    const two = k >= 178, n = k - (two ? 178 : 153), z = (q) => (two ? tab(PULL, q) : .86 + .14 * (tab(PUSH, q) - 1) / .5 + (tab(PUSH, q) - 1) * .62), T = seq(two ? "power" : "spiral", n);
    shutter(!two && n < 7 ? 14 : 2, .55, [0, 0, 0], (dt) => { const s = Math.max(1, z(Math.max(0, n + dt)) / z(0)), w = W * s, h = H * s, fx = two ? .5 : Math.min(.602, 1 - .5 / s), fy = two ? .5 - Math.min(.03, .5 - .5 / s) : Math.max(.455, .5 / s); rect(T, 960 - w * fx, 540 - h * fy, w, h); });
    const cap = k < 164 ? "$2" : k < 181 ? "$2 billion" : "empire", O = { ...MED, st: .04, tr: -.02 };
    finish({ blur: [.24, .58, two ? 12 : 17, 1.05], vig: [.24, .70, .72], seed: k, grain: .012, wipe: k === 197 ? 1 : 0, over() { mid(cap, 84, 960, 536, { ...O, col: "#000", soft: 1 }, 1, { al: .9 }); mid(cap, 84, 960, 532, O); } });
  }
  // G, H, I  the wall of nine: the camera eases back, the tiles spark in one by one; then into the black middle and out again
  const SG = [1.89, 1.877, 1.865, 1.85, 1.82, 1.775, 1.706, 1.61, 1.53, 1.46, 1.396, 1.354, 1.306, 1.252, 1.232, 1.203, 1.177, 1.157, 1.136, 1.118, 1.103, 1.088, 1.077, 1.064, 1.055, 1.046, 1.039, 1.031, 1.026, 1.018, 1.015, 1.011, 1.007, 1.006, 1.002, 1, 1, 1, 1, 1, 1, 1, 1, 1];      // from k 198
  const SI = [1.03, 1.103, 1.173, 1.241, 1.295, 1.339, 1.376, 1.405, 1.429, 1.455, 1.477, 1.495, 1.512, 1.527, 1.540, 1.552, 1.564, 1.575, 1.586, 1.597, 1.604, 1.611, 1.619, 1.625, 1.630, 1.635, 1.639, 1.643, 1.646, 1.649, 1.651, 1.651, 1.605, 1.463, 1.32, 1.237, 1.18, 1.142, 1.113, 1.09, 1.075, 1.062, 1.053, 1.045, 1.04, 1.035];      // from k 240
  const CELL = { tl: [-1, -1], tm: [0, -1], tr: [1, -1], ml: [-1, 0], c: [0, 0], mr: [1, 0], bl: [-1, 1], bm: [0, 1], br: [1, 1] }, TW = 724, TH = 374;
  // [cell, sequence, from, up to, { picture: effect }]  effects: t colour threshold, b black and white threshold, x burnt out, i inverted, m blocks, - gone
  const WALL = [
    ["tl", "m_tl", 198, 229, { 198: "t", 199: "t", 200: "-" }, .42], ["tm", "m_tm", 203, 228, { 203: "t", 204: "t", 207: "x", 216: "m", 218: "i" }], ["tr", "m_tr", 207, 240, {}], ["c", "m_c", 207, 227, { 207: "b", 208: "b", 211: "m", 213: "i", 214: "i", 215: "i" }], ["bl", "m_bl", 210, 240, { 210: "t", 211: "t" }], ["bm", "m_bm", 212, 240, { 212: "x", 213: "x", 214: "x" }], ["br", "m_br", 215, 230, { 215: "x", 216: "x", 229: "m" }],
    ["c", "f_c", 227, 239, { 236: "-", 237: "b", 238: "b" }], ["tm", "f_tm", 228, 240, { 231: "m" }], ["tl", "f_tl", 229, 240, {}], ["br", "f_br", 230, 240, { 231: "i", 232: "i", 235: "-" }], ["ml", "s_ml", 238, 240, { 238: "t", 239: "t" }],
    ["tl", "s_tl", 240, 278, { 276: "t", 277: "t" }], ["tm", "s_tm", 240, 279, { 246: "m", 247: "m", 278: "x" }], ["tr", "s_tr", 240, 281, { 279: "t", 280: "t" }], ["ml", "s_ml", 240, 282, { 281: "t" }], ["mr", "s_mr", 240, 285, { 241: "x" }], ["bl", "s_bl", 240, 283, { 281: "t", 282: "t" }], ["bm", "s_bm", 240, 271, {}], ["bm", "s_bm2", 271, 284, { 283: "t" }], ["br", "s_br", 240, 265, { 244: "x" }], ["br", "s_br2", 265, 285, { 265: "x", 283: "t", 284: "t" }],
  ];
  const FX = { t: { fx: 1, amt: .30 }, b: { fx: 2, amt: .36 }, x: { fx: 3, amt: 3.1 }, i: { fx: 4 }, m: { fx: 5, amt: .40 } }, DARK = { m_c: .155, m_tl: .52, m_tm: .30, m_bl: .22, s_tl: .16, s_bl: .14, s_tm: .34, s_ml: .45, f_c: .42 };
  const zoomAt = (q) => (q < 239.5 ? tab(SG, q - 198) : tab(SI, q - 240));
  function wall(k, dt) {
    const S = zoomAt(k + dt), w = TW * S, h = TH * S;
    for (const [c, n, a, b, F] of WALL) { if (k < a || k >= b || F[k] === "-") continue; const [i, j] = CELL[c], x = 960 + i * (TW + 3) * S - w / 2, y = 540 + j * (TH + 3) * S - h / 2, T = seq(n, k - a), e = F[k] ? { ...FX[F[k]], seed: k * 7 + a } : {}; if (e.fx === 1 || e.fx === 2) e.amt = DARK[n] ?? e.amt; if (n === "m_tl" && k < 207 && !F[k]) e.tint = [.3, .3, .3, 1]; rect(T, x, y, w, h, { uv: cover(T, w, h), ...e }); }
    return S;
  }
  function sceneG(k) {
    shutter(k < 204 ? 4 : 8, .5, [0, 0, 0, 0], (dt) => wall(k, dt)); bind(target("acc", true)); if (k >= 199) mid("empire", 92, 960, 536, { tr: -.02 }); finish({ blur: [.36, .62, 7, 1], wipe: k === 198 ? 2 : k === 206 ? 1 : 0 });
  }
  function sceneH(k) {
    shutter(k < 214 ? 12 : k < 224 ? 6 : k < 232 ? 3 : 1, .5, [0, 0, 0, 0], (dt) => { const S = wall(k, dt); mid("Music", 58, 960 - 612 * S, 540, { tr: -.02 }, S); if (k >= 226) mid("Fashion", 58, 960 + 662 * S, 540, { tr: -.02 }, S); }); finish({ blur: [.36, .66, 7, 1], wipe: k === 207 ? 2 : k === 239 ? 1 : 0 });
  }
  function sceneI(k) {
    const s = k < 258 ? "stadiums" : k < 266 ? "packed" : "worldwide"; shutter(k < 248 ? 10 : k > 270 && k < 279 ? 14 : 4, .5, [0, 0, 0, 0], (dt) => { const S = wall(k, dt); if (k < 285 && k > 240) mid(s, 66, 960, 538, { tr: -.02 }, S); }); finish({ blur: [.36, .66, 8, 1], wipe: k === 240 ? 2 : 0 });
  }

  /* ================================================= part 2: reel DhDtnooTyWW ================================================= */
  const X9 = W / 1904, at9 = (x, y, s = 1) => [960 + x * X9 * s, 539 + y * X9 * s], INK = { tr: -.062, col: "#050505" };
  // the turning tiles: corners round the middle of the frame, as they stand when the camera is nearest; when each one comes
  const TURN = [["lm", [[-707, -47], [-515, -49], [-515, 135], [-707, 131]], 1], ["tr", [[438, -443], [636, -428], [648, -258], [442, -269]], 3], ["bl", [[-617, 240], [-420, 252], [-404, 430], [-614, 414]], 6], ["tc", [[-52, -390], [178, -389], [179, -200], [-52, -203]], 9], ["tl", [[-486, -427], [-274, -441], [-283, -261], [-500, -254]], 14], ["rm", [[308, -140], [521, -136], [521, 49], [311, 49]], 20], ["bc", [[-142, 231], [87, 232], [88, 414], [-145, 411]], 27], ["br", [[226, 157], [446, 152], [444, 334], [222, 341]], 34]];
  const AGAIN = { lm: [40, 14], tr: [45, 10], bl: [50, 11], tc: [55, 12], tl: [60, 13], bc: [65, 9] };      // a second photo, brought in the same way
  const NEAR = [1.72, 1.606, 1.349, 1.219, 1.141, 1.095, 1.061, 1.04, 1.025, 1.015, 1.007, 1.003, 1, 1, 1, 1, 1.002, 1.004, 1.007, 1.010, 1.013, 1.016, 1.018, 1.021, 1.023, 1.025, 1.027, 1.030, 1.032, 1.034, 1.036, 1.038, 1.039, 1.040, 1.041, 1.042, 1.043, 1.043, 1.043, 1.043, 1.043, 1.043, 1.044, 1.045, 1.046, 1.047, 1.048, 1.049, 1.050, 1.051, 1.052, 1.053, 1.054, 1.055, 1.056, 1.057, 1.058, 1.059, 1.060, 1.061, 1.062, 1.062, 1.062, 1.062, 1.062, 1.062, 1.062, 1.062, 1.061, 1.060, 1.059, 1.058, 1.054, 1.045, 1.03, 1.0];
  const AWAY = [0, 0, 4, 10, 19, 33, 52, 84, 128, 198, 318], fade4 = (f, a, n = 4) => clamp((f - a + 1) / n);
  function grey() { return sprite("grey", 64, 50, (x) => { const q = x.createLinearGradient(0, 0, 64, 50); q.addColorStop(0, "#e9e9ea"); q.addColorStop(1, "#cfcfd2"); x.fillStyle = q; x.fillRect(0, 0, 64, 50); }, 2); }
  function sceneTurn(f) {
    const B = 122, big = [["Back", 9], ["In", 14], ["2002", 17]], small = [["This", 49], ["College", 54], ["Dropout", 64]], O = { ...INK }, sm = { r: 1, tr: -.05, col: "#0a0a0a", st: .008 };
    shutter(f < 14 || f > 66 ? 10 : 2, .55, [1, 1, 1], (dt) => {
      const S = tab(NEAR, f + dt);
      for (const [n, Q, a] of TURN) {
        if (f < a) continue; const m = f - a, [b, two] = AGAIN[n] || [999], e = f - b, T = m === 0 || m === 2 || e === 0 || e === 2 ? grey() : pic("tile_" + (e > 0 ? two : TURN.findIndex((t) => t[0] === n))); let q = Q.map((p) => p.slice()), dx = n === "rm" ? tab(AWAY, f + dt - 64) : 0;
        if (n === "lm") { const u = tab([.12, .34, .60, .80, .92, .97, 1, 1], Math.max(0, m + dt)), r = q[1][0]; q = q.map(([x, y], i) => [r + (x - r) * u, y * (1 + (1 - u) * (i === 0 || i === 3 ? .30 : .1))]); }
        q = q.map(([x, y]) => at9(x + dx, y, S)); const w = Math.abs(q[1][0] - q[0][0]), h = Math.abs(q[3][1] - q[0][1]); quad(T, q, { uv: T.w > 100 ? cover(T, Math.max(w, 40), h, .5, .45) : null, rad: 17 * S, mesh: .10 });
      }
      const s1 = tab([684, 684, 684, 684, 763, 830, 865, 900, 950, 980], f + dt); if (f < 9 && f > 2) { const y0 = -48, w = 200; quad(pic("tile_8"), [[s1, y0 - 4], [s1 + w, y0], [s1 + w, y0 + 184], [s1, y0 + 178]].map(([x, y]) => at9(x, y, S)), { uv: cover(pic("tile_8"), 200, 182), rad: 17 * S, mesh: .10 }); }
      let x = 0; const full = width("Back In 2002", B, O), x0 = -110 - full / 2; for (const [s, a] of big) { if (f >= a) { const al = fade4(f, a), z = [1.12, 1.05, 1.02][f - a] || 1, T = word(s, B, O); say(T, 960 + (x0 + x + T.adv / 2) * S - (T.adv / 2) * S * z, 539 + (-62 + 0) * S + (z - 1) * 40, S * z, { al }); } x += width(s + " ", B, O); }
      const fs = 63, w2 = width("This College Dropout", fs, sm); let u = x0 + full - w2 + 30; for (const [s, a] of small) { if (f >= a) say(word(s, fs, sm), 960 + u * S, 539 + 2 * S, S); u += width(s + " ", fs, sm); }
    });
    finish({ blur: [.36, .53, 13, 1.0], ell: [1.45, .75], seed: f });
  }
  // the field: he sits at his machines, the label's name stands behind him; nine cells turn it to dusk and the pink polo
  const SLIDE = [-335, -268.6, -212.4, -166.5, -129.9, -101.2, -78.6, -60.9, -47.1, -36, -32, -26, -20, -16, -12, -10, -8, -6, -5, -4, -3, -2, -1.5, -1, 0, 0];
  const LV = [[-40, 1960], [-40, 1960], [57, 1816], [142, 1739], [160, 1724], [170, 1715], [177, 1709], [181, 1705], [184, 1702], [186, 1700], [188, 1698], [189, 1698], [189, 1697], [190, 1697], [191, 1696], [192, 1694], [196, 1691], [206, 1681], [214, 1673], [224, 1662], [240, 1645], [265, 1617], [440, 1432], [472, 1398], [488, 1381], [498, 1370], [505, 1363], [510, 1358], [513, 1355], [515, 1353], [516, 1352], [516, 1352], [516, 1352], [513, 1354], [504, 1362], [482, 1380], [436, 1419], [160, 1652], [-60, 1980], [-60, 1980]];
  const LH = [[7, 1090], [20, 1085], [82, 1056], [143, 1017], [156, 1009], [163, 1004], [168, 1001], [171, 999], [174, 997], [175, 996], [176, 996], [177, 995], [177, 995], [177, 995], [177, 995], [178, 994], [179, 993], [180, 992], [182, 990], [185, 987], [189, 983], [198, 973], [247, 923], [256, 910], [257, 904], [259, 901], [265, 904], [266, 902], [267, 902], [268, 901], [268, 901], [268, 901], [268, 901], [267, 901], [263, 904], [254, 910], [234, 922], [115, 996], [-60, 1140], [-60, 1140]];      // the white lines from the reel's frame 53 on
  const pair = (T, x) => { x = clamp(x, 0, T.length - 1); const i = Math.min(T.length - 2, Math.floor(x)), t = x - i; return [mix(T[i][0], T[i + 1][0], t), mix(T[i][1], T[i + 1][1], t)]; };
  const clock = (f) => (f < 106 ? 53 + (f - 83) * (17 / 23) : f < 119 ? 70 + (f - 106) : f < 131 ? 83 + (f - 119) * (3 / 12) : 86 + (f - 131));      // our frames on the reel's clock
  function shade(name, w, h, a) { return sprite(name, 256, 128, (x) => { x.scale(1, .5); const q = x.createRadialGradient(128, 128, 0, 128, 128, 128); q.addColorStop(0, `rgba(4,10,2,${a})`); q.addColorStop(.55, `rgba(4,10,2,${a * .55})`); q.addColorStop(1, "rgba(4,10,2,0)"); x.fillStyle = q; x.fillRect(0, 0, 256, 256); }, 1); }
  function sceneField(f, invert) {
    const wipe = f - 106, dx = (dt) => tab(SLIDE, f + dt - 75) * X9, RF = 268, O = { tr: -.075, grey: "#dcdee0" }, S2 = { tr: -.06, grey: "#e6e7e8" }, name = word("Roc-A-Fella", RF, O), nx = 948 - name.adv / 2, order = [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [1, 2], [0, 2], [0, 1], [1, 1]], bx = [0, .2975 * W, .67 * W, W], by = [0, .335 * H, .70 * H, H], c = clock(f);
    const day = (dt) => { const d = dx(dt); rect(pic("ground_day"), d, -6, 2264, 1092, { tint: [.97, .97, .97, 1] }); }, dusk = () => rect(pic("ground_dusk"), -160, 0, 2240, 1080);
    const man = (dt) => { const d = dx(dt), T = pic("studio"), h = 432, w = (h * T.w) / T.h, x = 906 - w / 2 + d, y = 476; rect(shade("sh1", 1, 1, .62), x + 20, y + h - 58, w * 1.02, 96); rect(shade("sh2", 1, 1, .75), x + 40, y + h - 34, w * .52, 50); rect(T, x, y, w, h, { tint: [1.0, .98, .90, 1] }); const gx = x - 14, gw = w + 28, gy = y + h - 30; rect(pic("ground_day"), gx, gy, gw, 36, { fx: 8, seed: 4, tint: [.86, .88, .86, 1], uv: [(gx - d) / 2264, (gy + 6) / 1092, gw / 2264, 36 / 1092] }); };
    shutter(f < 88 || (f > 130 && f < 138) ? 10 : f > 105 && f < 118 ? 6 : 1, .5, [0, 0, 0], (dt) => {
      const past = wipe >= 9; if (!past) day(dt); if (wipe >= 0) order.forEach(([i, j], n) => { const m = wipe - n; if (m < 0) return; const x = bx[i], y = by[j], w = bx[i + 1] - x, h = by[j + 1] - y; rect(pic("ground_dusk"), x, y, w, h, { uv: [(x + 160) / 2240, y / 1080, w / 2240, h / 1080] }); });
      if (f >= 91) { const z = f === 91 ? 1.035 : f === 92 ? 1.012 : 1; say(name, nx - ((z - 1) * name.adv) / 2 + dx(dt) * .0, 590 + (z - 1) * 90, z); }
      if (f >= 77) say(word("Walks", 82, S2), nx + 196 + dx(dt) * .35, 424); if (f >= 85) say(word("Into", 82, S2), nx + 196 + width("Walks ", 82, S2) + dx(dt) * .35, 424);
      if (f >= 83) { const [l, r] = pair(LV, c - 53), [t, b] = pair(LH, c - 53); for (const x of [l, r]) line(x * X9, 0, x * X9, H, 3.2, .62, f < 109 ? 4.2 : 2.4); for (const y of [t, b]) line(0, y, W, y - 2, 2.6, .92, 0); }
      if (wipe >= 6) say(word("In A Pink Polo", 82, S2), nx + 8, 700);
      if (wipe < 8) man(dt); if (wipe >= 8) { const T = pic("polo"), h = 768, w = (h * T.w) / T.h; rect(T, 1010 - w * .43, 390, w, h, { tint: [.95, .90, .86, 1] }); }
      if (wipe >= 0) order.forEach(([i, j], n) => { const m = wipe - n; if (m < 0 || m > 2) return; rect(cellwhite(), bx[i], by[j], bx[i + 1] - bx[i], by[j + 1] - by[j], { al: [1, .52, .10][m] }); });
    });
    finish({ blur: [.33, .60, 9, 1.0], ell: [1.5, .8], vig: [.30, .86, wipe >= 9 ? .55 : .45], seed: f, inv: invert || 0, grain: .008 });
  }
  function cellwhite() { return sprite("cellw", 256, 144, (x) => { const q = x.createRadialGradient(128, 72, 10, 128, 72, 170); q.addColorStop(0, "#ffffff"); q.addColorStop(1, "#dfe1e3"); x.fillStyle = q; x.fillRect(0, 0, 256, 144); }, 1); }
  // the lawn: the label's men with the words painted on the grass behind them
  function fly(col) { return sprite("fly" + col, 60, 60, (x) => { x.translate(30, 32); for (const s of [-1, 1]) { x.save(); x.scale(s, 1); x.fillStyle = col; x.beginPath(); x.moveTo(1, 0); x.bezierCurveTo(6, -24, 27, -24, 24, -8); x.bezierCurveTo(23, 0, 10, 2, 1, 1); x.moveTo(1, 1); x.bezierCurveTo(10, 3, 19, 8, 15, 17); x.bezierCurveTo(10, 24, 3, 12, 1, 4); x.fill(); x.restore(); } x.fillStyle = "#20180c"; x.fillRect(-1.3, -8, 2.6, 19); }, 3); }
  function turned(T, cx, cy, w, h, r, o) { const c = Math.cos(r), s = Math.sin(r), q = [[-w / 2, -h / 2], [w / 2, -h / 2], [w / 2, h / 2], [-w / 2, h / 2]].map(([x, y]) => [cx + x * c - y * s, cy + x * s + y * c]); quad(T, q, o); }
  function sceneLawn(f, invert) {
    const G = pic("ground_lawn"), paint = { fx: 7, tex2: G, amt: .80, seed: 3 }, B = 288, b = { tr: -.05 }, s = 128, half = (a) => clamp((f - a + 1) / 2);
    shutter(1, 0, [0, 0, 0], () => {
      rect(G, 0, 0, W, H); const y = 566;
      if (f >= 155) say(word("Street", B, b), 62, y, 1, { ...paint, al: .97 * half(155) }); if (f >= 161) say(word("Guys", B, b), 1226, y, 1, { ...paint, al: .97 * half(161) });
      let x = 72; for (const [t, a] of [["In", 143], ["Front", 146], ["Of", 152]]) { if (f >= a) say(word(t, s, b), x, 306, 1, { ...paint, al: .96 * half(a) }); x += width(t + " ", s, b); }
      const drop = (T, cx, cy, w, h, r) => { turned(shade("sh3", 1, 1, .85), cx + 14, cy + 18, w * 1.34, h * 1.34, r, { al: .8 }); turned(T, cx, cy, w, h, r, { rad: 4, tint: [.96, .97, .93, 1] }); }; drop(pic("blueprint"), 1610, 832, 350, 350, .16); drop(pic("polaroid"), 236, 838, 380, 371, -.13);
      const T = pic("guys"), h = 806, w = (h * T.w) / T.h, gx = 898 - w / 2, gy = 1080 - h + 14; for (const [ox, oy, al] of [[10, 8, .30], [18, 14, .22], [28, 20, .14], [-6, 6, .16]]) rect(T, gx + ox, gy + oy, w, h, { tint: [0, .02, 0, 1], al }); rect(T, gx, gy, w, h, { tint: [.98, .98, .95, 1] });
      for (const [cx, cy, col, r, p] of [[566, 176, "#f2c53d", .5, 0], [1492, 330, "#f3d458", -.4, 1.7], [1318, 1002, "#f08fc0", .2, 3.1]]) { const t = f - 142, wv = Math.abs(Math.sin(t * .9 + p)) * .75 + .25; quad(fly(col), [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([u, v]) => { const X = u * 25 * wv, Y = v * 25; return [cx + X * Math.cos(r) - Y * Math.sin(r) + Math.sin(t * .23 + p) * 14 + t * .7, cy + X * Math.sin(r) + Y * Math.cos(r) - t * .8]; })); }
    });
    finish({ blur: [.36, .62, 9, 1.0], vig: [.30, .84, .62], seed: f, inv: invert || 0, grain: .008 });
  }
  // the ring of records: sixteen tiles on a circle seen from the side
  function ring(x0, y0, R, S, q, ph, al, dt) {
    const L = []; for (let i = 0; i < 16; i++) { const a = ph + (i * Math.PI) / 8, c = Math.cos(a), f = 1 / (1 - q * c); L.push([x0 + R * c * f * (q > .39 ? Math.sqrt(1 - q * q) : 1), y0 + R * Math.sin(a) * f, S * f, i, a]); } L.sort((a, b) => a[2] - b[2]);
    for (const [x, y, s, i, a] of L) { const T = pic(`ring_${String(i).padStart(2, "0")}`), h = s / 2, t = Math.sin(a) * .045 * s, w = h * (1.02 - .05 * Math.abs(Math.sin(a))); quad(T, [[x - w, y - h - t * .2], [x + w, y - h + t * .3], [x + w, y + h + t * .2], [x - w, y + h - t * .3]], { uv: cover(T, 2 * w, 2 * h), rad: s * .075, al, mesh: .06 }); }
  }
  const spin = (f) => { let a = 0; for (let i = 166; i < f; i++) a += (i < 176 ? 7.6 : 1.55 + 8.6 * Math.exp(-(i - 176) / 9.5)) * Math.min(1, f - i); return (a * Math.PI) / 180; };
  function sceneRing(f) {
    const near = f < 176; shutter(f < 190 || f > 216 ? 9 : 4, .5, [1, 1, 1], (dt) => {
      if (f < 167) return; const g = f + dt, al = near ? [.15, .45, .8][f - 167] ?? 1 : [.15, .45, .8][f - 176] ?? 1;
      if (near) ring(906, 540, mix(476, 446, (g - 167) / 9) * X9, 196, .385, spin(g), al); else { const n = g - 176, out = Math.max(0, g - 216), R = (222 + 122 * Math.exp(-n / 13)) * Math.pow(Math.max(.02, 1 - out / 6.2), .9), q = .41 + .15 * ss(12, 36, n), z = R / 343; ring(mix(832, 822, ss(8, 30, n)) + out * 15, 536, R * X9, R * .378, q, spin(g) + .2, al * clamp(1.25 - out / 5)); }
      const s = f < 170 ? "Who" : f < 175 ? "Want" : f < 182 ? "His" : f < 197 ? "Beats" : f < 203 ? "Not" : "Not Him", O = { tr: -.055, col: "#060606" }; if (near) mid(s, 156, 906, 538, O, 1 + .06 * Math.exp(-(g - (f < 170 ? 167 : 170)) / 1.5), { al: f < 170 ? al : 1 }); else { const n = g - 176, out = Math.max(0, g - 216), k = (.66 + .34 * Math.exp(-n / 13)) * Math.max(.05, 1 - out / 6.5); mid(s, s.length > 5 ? 146 : 158, mix(918, 912, ss(8, 30, n)), 533, O, k, { al: clamp(1.2 - out / 6) }); }
    });
    finish({ blur: [.38, .62, 9, 1.0], ell: [1.4, .8], seed: f });
  }
  const LAST = [.955, .962, .97, .978, .985, .992, 1, 1.015, 1.030, 1.043, 1.056, 1.066, 1.08, 1.09, 1.1, 1.113, 1.126, 1.14, 1.156, 1.176, 1.2, 1.229, 1.269, 1.31];
  function sceneLast(f) {
    shutter(f > 246 ? 6 : 1, .5, [1, 1, 1], (dt) => { const S = tab(LAST, f + dt - 230), a = { tr: -.055, col: "#050505" }, s = 76, b = 236, t = "So He Calls", w = width(t, s, a), T = word("The Album", b, { tr: -.07, col: "#050505" }), x1 = T.adv / 2 + 4; let x = x1 - w; for (const [q, at] of [["So", 227], ["He", 231], ["Calls", 233]]) { if (f >= at) say(word(q, s, a), 957 + x * S, 531 + -52 * S, S, { al: fade4(f, at) }); x += width(q + " ", s, a); } if (f >= 238) say(T, 957 - (T.adv / 2) * S, 531 + 116 * S, S, { al: clamp((f - 237) / 8) }); });
    finish({ blur: [.42, .62, 6, 1], seed: f });
  }

  /* ---------- one picture ---------- */
  function draw(i) {
    if (i < KA) { const k = i; return k < 42 ? sceneA(k) : k < 73 ? sceneB(k) : k < 116 ? sceneC(k) : k < 142 ? sceneD(k) : k < 153 ? sceneE(k) : k < 198 ? sceneF(k) : k < 207 ? sceneG(k) : k < 240 ? sceneH(k) : sceneI(k); }
    const f = i - KA; return f < 75 ? sceneTurn(f) : f < 141 ? sceneField(f, { 137: 1, 138: .5, 140: .38 }[f]) : f < 166 ? sceneLawn(f, { 141: .8 }[f]) : f < 224 ? sceneRing(f) : sceneLast(f);
  }
  const indexAt = (t) => (t < TA ? Math.min(KA - 1, Math.floor(t * 24 + 1e-3)) : KA + clamp(Math.floor((t - TA) * 30 + 1e-3), 0, FB - 1)), timeOf = (i) => (i < KA ? i / 24 : TA + (i - KA) / 30);
  let last = -1; function renderAt(t) { const i = indexAt(clamp(t, 0, DUR)); if (i !== last) { gl.viewport(0, 0, W, H); draw(i); last = i; } }
  async function load(canvas, base = "") {
    cv = canvas; BASE = base; gl = cv.getContext("webgl2", { alpha: false, antialias: false, preserveDrawingBuffer: true }); if (!gl) throw new Error("WebGL2 is needed"); gl.getExtension("EXT_color_buffer_float") || gl.getExtension("EXT_color_buffer_half_float");
    const b = gl.createBuffer(); VAO = gl.createVertexArray(); gl.bindVertexArray(VAO); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([0, 0, 1, 0, 0, 1, 1, 1]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); for (const k in FS) P[k] = program(FS[k]);
    META = await (await fetch(BASE + "assets/img/img.json")).json(); const L = []; for (const n in META) if (n.startsWith("seq_")) for (let i = 0; i < META[n].n; i++) L.push([`${n.slice(4)}/${String(i).padStart(3, "0")}`, `assets/seq/${n.slice(4)}/${String(i).padStart(3, "0")}.webp`]); else L.push([n, `assets/img/${n}.webp`]);
    const F = ["Bold", "Regular"].map((w) => new FontFace("Heros" + w, `url(${BASE}assets/fonts/Heros${w}.woff2)`)); await Promise.all(F.map((f) => f.load().then((g) => document.fonts.add(g))));
    let q = 0; await Promise.all(Array.from({ length: 12 }, async () => { while (q < L.length) { const [k, u] = L[q++], im = new Image(); im.src = BASE + u; await new Promise((ok, no) => { im.onload = ok; im.onerror = () => no(new Error("missing " + u)); }); IMG[k] = im; } }));
  }
  window.KanyeFilm = { load, renderAt, indexAt, timeOf, N: KA + FB, KA, FB, DUR };
})();
