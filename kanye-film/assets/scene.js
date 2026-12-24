/* The first part of the Kanye West film, one canvas drawn from the time alone. Every picture in it is a moving clip from the Drive folder (scripts/broll.py).
   1  "This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums
      packed worldwide."   290 pictures, 24 a second: reel DhOLgC5NHF6; "Kanye West" is the grid of the Palmer Luckey film (reel DhA7TGuux7-). k below.
   2  "Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So he calls the
      album The College Dropout and becomes a star overnight. And that's how it went."   385 pictures, 30 a second: reel DhDtnooTyWW. f below. */
(function () {
  "use strict";
  const W = 1920, H = 1080, KA = 290, FB = 385, TA = KA / 24, DUR = TA + FB / 30, CX = W / 2, CY = H / 2;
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
    tile: `in vec2 px; out vec4 o; uniform sampler2D tex, tex2; uniform mat3 inv; uniform vec4 uvr, tint; uniform vec2 size; uniform float rad, soft, al, amt, seed, mesh, side; uniform vec2 crt; uniform vec4 tv; uniform int fx; ${HASH}
    vec4 S(vec2 u, vec2 a, vec2 b) { vec4 c = vec4(0.); for (int i = 0; i < 4; i++) { vec2 r = i == 0 ? vec2(.125, .375) : i == 1 ? vec2(-.125, -.375) : i == 2 ? vec2(.375, -.125) : vec2(-.375, .125); c += textureGrad(tex, uvr.xy + (u + a * r.x + b * r.y) * uvr.zw, a * uvr.zw * .55, b * uvr.zw * .55); } return c * .25; }
    void main() {
      vec3 q = inv * vec3(px, 1.); vec2 u = q.xy / q.z; if (crt.y > 0.) { vec2 t = u * 2. - 1.; t *= 1. + crt * t.yx * t.yx; u = t * .5 + .5; }      // the bulge of a tube
      vec2 a = dFdx(u), b = dFdy(u), d = abs(u - .5) * size - size * .5 + rad; float sd = length(max(d, 0.)) + min(max(d.x, d.y), 0.) - rad, f = max(fwidth(sd), 1e-4), k = soft > 0. ? smoothstep(soft, -soft, sd / f) : clamp(.5 - sd / f, 0., 1.); if (k <= 0.) discard; vec2 v = clamp(u, 0., 1.); vec4 c;
      if (fx == 5) { vec2 n = vec2(76., 40.), g = floor(v * n), w = floor(g / vec2(4., 1.)); float r = hash(w + seed), s = hash(g * 1.7 + seed); if (r < amt || s < amt * .5) { v = (g + .5) / n + (vec2(hash(w + seed + 3.), hash(w + seed + 9.)) - .5) * vec2(.30, .16); if (s < .3) v = (floor(v * n * .5) + .5) / n * 2.; } c = S(clamp(v, .002, .998), a * .5, b * .5); c.rgb = pow(c.rgb, vec3(1.2)) * (r < amt * .35 ? .35 : .95); }
      else if (fx == 9) { vec2 n = size - 2. * amt, g = (v * size - amt) / n, e = max(abs(g - .5) - .5, 0.) * n; c = vec4(0.); float j = hash(px) * 6.283; for (int i = 0; i < 26; i++) { float t = float(i) * 2.39996 + j, m = sqrt((float(i) + .5) / 26.) * .30; c += texture(tex, uvr.xy + clamp(clamp(g, .06, .94) + vec2(cos(t), sin(t)) * m, .01, .99) * uvr.zw); } c /= 26.; c = vec4(mix(vec3(1.), c.rgb / max(max(c.r, max(c.g, c.b)), .08), .85), 1.); float z = length(e); k *= .30 * (exp(-z / 58.) - exp(-amt / 58.)) * smoothstep(amt, amt * .6, z); }      // the light a tube throws on the wall round it
      else if (fx == 6) { c = vec4(0.); for (int i = 0; i < 12; i++) { float t = float(i) * 2.39996, r = sqrt((float(i) + .5) / 12.) * amt; c += texture(tex, uvr.xy + (v + vec2(cos(t), sin(t)) * r / size) * uvr.zw); } c /= 12.; }
      else c = S(v, a, b);
      if (fx == 1) c.rgb = smoothstep(amt - .035, amt + .035, c.rgb); else if (fx == 2) c.rgb = vec3(smoothstep(amt - .03, amt + .03, dot(c.rgb, vec3(.3, .59, .11)))); else if (fx == 3) c.rgb = min(c.rgb * amt, 1.); else if (fx == 4) c.rgb = clamp((1. - c.rgb) * .92 + .16 - amt * .1, 0., 1.);
      else if (fx == 7) { vec2 s = vec2(px.x / ${W}., px.y / ${H}.); float g = dot(texture(tex2, s).rgb, vec3(.3, .6, .1)), h = hash(floor(px / 90.) + seed); k *= 1. - smoothstep(.26, .50, g) * amt * (.55 + .45 * smoothstep(-.2, .9, sin(px.x * .011 + 2.) + sin(px.y * .02 + px.x * .004))); c.rgb *= .93 + .07 * smoothstep(.0, .3, g); }
      if (fx == 8) { float y = (1. - v.y) * size.y, h = 0.; for (int i = 0; i < 3; i++) { float w = float(i) * 2.3 + 3.1, x = (px.x + y * (float(i) - 1.) * .22) / w, c0 = floor(x), t = hash(vec2(c0, seed + float(i))); h = max(h, smoothstep(1.5, -1.5, y - size.y * (.18 + .80 * t * t)) * smoothstep(.5, .28, abs(fract(x) - .5) * (.4 + y / size.y))); } k *= h * smoothstep(0., 13., y); }      // blades of grass standing in front
      if (side != 0.) { vec2 t = (px - tv.xy) / tv.zw; t *= 1. + vec2(.027, .086) * t.yx * t.yx; t = (abs(t) - 1.) * tv.zw; float z = clamp(.5 - max(t.x, t.y), 0., 1.); k *= side > 0. ? z : 1. - z; }      // only on the tube, or only beside it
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
    use(P.tile, { box, tex: T.t, tex2: o.tex2 ? o.tex2.t : T.t, inv, uvr: o.uv || [0, 0, 1, 1], size: [w, l], rad: o.rad || 0, soft: o.soft || 0, al: o.al ?? 1, fx: o.fx || 0, amt: o.amt ?? .5, seed: o.seed || 0, tint: o.tint || [1, 1, 1, 1], mesh: o.mesh || 0, crt: o.crt || [0, 0], tv: o.tv || [0, 0, 1, 1], side: o.side || 0 }); tri();
  }
  const rect = (T, x, y, w, h, o) => quad(T, [[x, y], [x + w, y], [x + w, y + h], [x, y + h]], o), white = () => sprite("white", 4, 4, (x) => { x.fillStyle = "#fff"; x.fillRect(0, 0, 4, 4); });
  /* the part of a picture that fills w x h with (fx, fy) of it at (.5, py) */
  function cover(T, w, h, fx = .5, fy = .5, z = 1, py = .5, px = .5) { const s = Math.max(w / T.w, h / T.h) * z, u = w / (T.w * s), v = h / (T.h * s); return [clamp(fx - u * px, 0, 1 - u), clamp(fy - v * py, 0, 1 - v), u, v]; }
  const say = (T, x, y, s = 1, o) => rect(T, x - T.ox * s, y - T.oy * s, T.w * s, T.h * s, o);      // the word's own start and baseline at x, y
  const mid = (s, size, x, y, o, k = 1, q) => { const T = word(s, size, o); say(T, x - (T.adv * k) / 2, y + size * k * .2615, k, q); };      // small letters centred on y
  function line(x0, y0, x1, y1, w, al, soft) { const h = w / 2; if (x0 === x1) rect(white(), x0 - h, y0, w, y1 - y0, { al, soft }); else quad(white(), [[x0, y0 - h], [x1, y1 - h], [x1, y1 + h], [x0, y0 + h]], { al, soft }); }
  /* the finish: a wipe picture is blurred whole first */
  function finish(o = {}) {
    let src = target("acc", true); if (o.wipe) { const g = target("g1", true), h = target("g2", true); pass("gauss", g, { tex: src.t, dir: [1, 0], sig: o.sig || 7 }); pass("gauss", h, { tex: g.t, dir: [0, 1], sig: o.sig || 7 }); src = h; }
    const dst = o.over ? target("out", true) : null; pass("lens", dst, { tex: src.t, blur: o.blur || [0, 1, 0, 1], vig: [...(o.vig || [.32, .76, 0]), 0], wipe: o.wipe || 0, inv: o.inv || 0, grain: o.grain || 0, seed: o.seed || 0, dim: o.dim ?? 1, ell: o.ell || [1, 1] });
    if (o.over) { bind(dst); o.over(); bind(null); gl.disable(gl.BLEND); use(P.copy, { box: full, tex: dst.t, al: 1 }); tri(); gl.enable(gl.BLEND); }
  }
  /* ---------- clips and type ---------- */
  const at = (T, k) => { let r = T[0]; for (const q of T) if (k >= q[1]) r = q; return r; };      // the entry [name, from, ...] of a timeline that runs at picture k
  const now = (T, k) => { let s = ""; for (const [t, a] of T) if (k >= a) s = t; return s; }, fade4 = (f, a, n = 4) => clamp((f - a + 1) / n);
  /* a clip over the whole frame, at its own speed: i its picture, n pictures since the cut. A cut is a camera flash: burnt out, half burnt, then the picture */
  function roll(name, i, n = 9, o = {}) { const b = o.flash ?? 2.5; rect(seq(name, i), 0, 0, W, H, { tint: o.tint, ...(b && n < 2 ? { fx: 3, amt: n ? 1 + (b - 1) * .22 : b } : {}) }); }
  const CLIP = (k, o = {}) => ({ blur: [.31, .62, 9, 1.05], vig: [.26, .76, .48], seed: k, grain: .012, ...o });
  function small(s, size = 68, y = 534) { if (!s) return; const O = { ...MED, st: .036, tr: -.02 }; mid(s, size, 960, y + 3, { ...O, col: "#000", soft: 1 }, 1, { al: .85 }); mid(s, size, 960, y, O); }      // the reels' small white caption, one word at a time
  /* stacked words set tight to one edge: [text, size, baseline, first picture]; each fades up in n pictures */
  function stack(T, f, x, right, n = 4, dark = .35) { for (const [t, s, y, a] of T) { if (f < a) continue; const O = { tr: -.065 }, w = word(t, s, O), X = right ? x - w.adv : x, al = fade4(f, a, n); if (dark) say(word(t, s, { ...O, col: "#000", soft: 1 }), X, y + 4, 1, { al: al * dark }); say(w, X, y, 1, { al: al * .97 }); } }

  /* ================================================= part 1: reel DhOLgC5NHF6 ================================================= */
  const GLOW = "#ffffff", MED = { r: 1, st: .026, tr: -.012 }, WORD = { ...MED, glow: GLOW, col: "#f6f8fa" }, YEL = { ...MED, glow: "#e8cf66", col: "#e3cd70", tr: -.02 };
  const slide = (n, d = 28) => d * Math.exp(-Math.max(0, n) / 9);      // every word of the reel lands and keeps sliding left a little
  const flick = (k, a, s) => { const n = k - a; return n < 0 || n >= s.length ? (n < 0 ? "" : "w") : s[n]; };      // how a word comes in, picture by picture: b its box, w the word, - nothing
  function place(s, size, o, x, y, how, dx) { if (how === "w") say(word(s, size, o), x + dx, y); else if (how === "b") say(word(s, size, { ...o, bar: 1 }), x + dx, y); }
  // A  the card: full frame, then closing on him; a new clip every two or three pictures, his concert in black and white behind it
  const CW = [1420, 1375, 1330, 1281, 1191, 1086, 972, 851, 716, 626, 519, 453, 407, 402, 395, 388, 398, 402, 405, 404, 402, 400, 398, 395, 392, 387, 381, 378, 375, 373, 371, 369, 367, 366, 365, 364, 363, 362, 361, 361, 360, 360, 360], CH = [1062, 1050, 1035, 1009, 967, 903, 853, 807, 761, 711, 659, 626, 601, 591, 590, 589, 589, 589, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590, 590];
  const cardW = (k) => { const w = tab(CW, k); return w <= 410 ? w * 1.03 : 410 * 1.03 + (w - 410) * 1.452; };
  const CARDS = [["c00", 0, .5, .5], ["c01", 3, .40, .35], ["c02", 5, .5, .4], ["c03", 8, .45, .3], ["c04", 10, .42, .4], ["c05", 13, .5, .3], ["c06", 15, .45, .35], ["c07", 18, .42, .3], ["c08", 20, .5, .35], ["c09", 23, .45, .2], ["c10", 25, .5, .4], ["c11", 28, .4, .4], ["c12", 30, .58, .5], ["c13", 33, .5, .4], ["c14", 35, .45, .35]];
  function arrow() { return sprite("arrow", 140, 130, (x) => { x.fillStyle = "#fff"; x.beginPath(); x.moveTo(0, 104); x.bezierCurveTo(38, 92, 70, 62, 92, 34); x.lineTo(74, 24); x.lineTo(118, 0); x.lineTo(113, 50); x.lineTo(102, 41); x.bezierCurveTo(78, 74, 42, 106, 0, 118); x.closePath(); x.fill(); }, 3); }
  function sceneA(k) {
    const R = 960 + 222, X = 960 - 262, [n, a, fx, fy] = at(CARDS, k);
    shutter(k < 14 ? 12 : 1, .55, [0, 0, 0], (dt) => { rect(seq("bg", k), 0, 0, W, H, { fx: 6, amt: 2.6, tint: [.47, .475, .49, 1] }); const T = seq(n, k - a), w = cardW(k + dt), h = tab(CH, k + dt); rect(T, 960 - w / 2, 544 - h / 2, w, h, { uv: cover(T, w, h, fx, fy, 1, .42), soft: k < 3 ? 9 : 0 }); });
    bind(target("acc", true)); const t1 = word("This is", 64, WORD); say(word("This", 64, WORD), X - t1.adv + slide(k), 563); if (k >= 8) say(word("is", 64, WORD), X - t1.adv + width("This ", 64, WORD) + slide(k), 563);
    place("THE", 95, WORD, R, 528, flick(k, 12, "bw"), slide(k - 12)); place("MOST", 95, WORD, R, 621, flick(k, 14, "bw"), slide(k - 14)); if (k >= 15) rect(arrow(), 960 + cardW(k) / 2 - 1, 640, 140, 130);
    const Y = word("HATED MAN", 160, YEL), x = 966 - Y.adv / 2; place("HATED", 160, YEL, x, 981, flick(k, 25, "bw"), slide(k - 25, 14)); place("MAN", 160, YEL, x + width("HATED ", 160, YEL), 981, flick(k, 35, "bw"), slide(k - 25, 14));
    finish({ vig: [.30, .76, .92], grain: .030, seed: k, wipe: k === 1 || k === 41 ? 1 : k === 2 ? 2 : 0, blur: [.40, .62, k < 6 ? 12 : 3, 1] });
  }
  // B  in the music industry: him, clip after clip
  const HATED = [["i0", 42, 1], ["i1", 50, 0], ["i2", 59, 0], ["q0", 72, 0], ["q1", 78, 0]];
  function sceneB(k) { const [n, a, s] = at(HATED, k); shutter(1, 0, [0, 0, 0], () => roll(n, k - a + s, k === 42 ? 9 : k - a)); finish(CLIP(k, { wipe: k === 42 ? 2 : 0, over() { small(now([["in", 43], ["in the", 45], ["music", 47], ["industry", 59], ["", 72]], k), 72, 792); } })); }
  // C  Kanye West: the Palmer Luckey film's grid. Black, four thin lines, the camera easing back; tile after tile veiled in white, then a negative, then the clip; each word a lump of light first
  const GS = [1.162, 1.142, 1.114, 1.101, 1.085, 1.055, 1.039, 1.024, 1.013, 1, .992, .985, .979, .974, .970, .966, .963, .960, .958, .956, .954, .952, .951, .950, .949, .948, .947, .946, .946, .946, .946], GX = [-80, 528, 1340, 2000], GY = [-60, 324, 770, 1140];
  const NINE = [["n_tl", 0, 0, 0, .30, .32, 1.2], ["n_tm", 1, 0, 1, .46, .30, 1], ["n_tr", 2, 0, 2, .40, .42, 1], ["n_ml", 0, 1, 2, .47, .34, 1], ["n_mc", 1, 1, 3, .5, .5, 1], ["n_mr", 2, 1, 4, .56, .42, 1], ["n_bl", 0, 2, 5, .42, .36, 1], ["n_bm", 1, 2, 6, .5, .40, 1], ["n_br", 2, 2, 7, .52, .30, 1.15]];      // clip, column, row, first picture, where his face is, how close
  function flare(s, size, n) {
    n = Math.min(n, 4); const O = { r: 1, tr: -.02 }, w = width(s, size, O), pad = Math.ceil(size * 1.1), z = 2, by = pad + size * .95, T = sprite(`F${s}${size}|${n}`, w + pad * 2, size * 1.3 + pad * 2, (x) => {
      x.font = font(size, O); x.letterSpacing = -.02 * size + "px"; x.lineJoin = "round"; x.fillStyle = x.strokeStyle = "#fff"; const ink = (b, a, st) => { x.filter = b ? `blur(${b * size * z}px)` : "none"; x.globalAlpha = a; if (st) { x.lineWidth = st * size; x.strokeText(s, pad, by); } x.fillText(s, pad, by); };
      if (n === 0) { ink(.40, .55, .55); ink(.15, .75, .30); ink(.018, 1, .17); } else { if (n < 4) { ink(.36, [0, .48, .30, .14][n], .30); ink(.09, [0, .30, .16, .08][n], .06); } ink(0, .96, .028); }
    }, z); T.ox = pad; T.oy = by; T.adv = w; return T;
  }
  function sceneNine(k) {
    const p = k - 83, S = tab(GS, p), X = GX.map((x) => 960 + (x - 960) * S), Y = GY.map((y) => 540 + (y - 540) * S);
    shutter(1, 0, [0, 0, 0], () => {
      for (const [n, c, l, a, fx, fy, z] of NINE) { const m = p - a; if (m < 0) continue; const T = seq(n, m), w = X[c + 1] - X[c], h = Y[l + 1] - Y[l]; rect(T, X[c], Y[l], w, h, { uv: cover(T, w, h, fx, fy, z, [.578, .5, .419][l], [.566, .5, .439][c]), ...(m === 1 ? { fx: 4 } : {}) }); if (m === 0) rect(white(), X[c], Y[l], w, h, { al: .86, tint: [.905, .895, .91, 1] }); }
      for (const x of [X[1], X[2]]) line(x, 0, x, H, 2.2, .74); for (const y of [Y[1], Y[2]]) line(0, y, W, y, 2.2, .74);
      if (k >= 84) say(flare("Kanye", 148, k - 84), 380, 640); if (k >= 94) say(flare("West", 148, k - 94), 1128, 640);
    }); finish({ seed: k, wipe: k === 112 ? 1 : 0 });
  }
  // D  a college dropout: his page thrown upwards, then the bear in his graduation cap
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
    if (k >= 130) { shutter(1, 0, [0, 0, 0], () => roll("d0", k - 130, k - 130)); return finish(CLIP(k, { wipe: k === 140 ? 1 : 0, over() { small("dropout"); } })); }
    const T = page(), y = (q) => tab(ROLL, q - 113) * 1.34 - 60; shutter(12, .62, [.04, .04, .045], (dt) => rect(T, 0, -y(k + dt), 1920, 3560)); finish({ blur: [.20, .60, 15, 1.0], vig: [.22, .72, .80], seed: k, wipe: k === 113 ? 2 : 0, sig: 9, over() { small(now([["A", 117], ["college", 120]], k)); } });
  }
  // E, F  who built a $2 billion empire: him at work, money, then the empire, clip after clip
  function sceneE(k) { shutter(1, 0, [0, 0, 0], () => roll("b0", k - 141)); finish(CLIP(k, { wipe: k === 141 ? 2 : 0, over() { small(now([["who", 141], ["built", 145], ["a", 149]], k)); } })); }
  const CASH = [["m_rain", 153], ["m_gap", 164], ["e0", 175], ["e1", 181], ["e2", 185], ["e3", 189], ["e4", 192], ["e5", 195]], COUNT = ["$1.3", "$1.7", "$1.1", "$1.9", "$1.4", "$1.8"];
  function sceneF(k) {
    const [n, a] = at(CASH, k); shutter(1, 0, [0, 0, 0], () => roll(n, k - a, k - a, { flash: 2.2, tint: k < 175 ? [.62, .62, .62, 1] : [.80, .80, .80, 1] }));
    finish(CLIP(k, { wipe: k === 197 ? 1 : 0, over() {
      const B = { tr: -.05 }, Z = 208, y = 612, X = 960 - width("$2 billion", Z, B) / 2, put = (s, x) => { say(word(s, Z, { ...B, col: "#000", soft: 1 }), x, y + 5, 1, { al: .72 }); say(word(s, Z, B), x, y); };
      if (k < 181) { const xb = X + width("$2 ", Z, B), n = COUNT[k - 153] || "$2"; put(n, xb - width(n + " ", Z, B)); put("billion", xb); } else put("empire", 960 - width("empire", Z, B) / 2);
    } }));
  }
  // G, H, I  the wall of nine: the camera eases back, the tiles spark in one by one; then into the middle square, where the stadiums play, and out again
  const SG = [1.89, 1.877, 1.865, 1.85, 1.82, 1.775, 1.706, 1.61, 1.53, 1.46, 1.396, 1.354, 1.306, 1.252, 1.232, 1.203, 1.177, 1.157, 1.136, 1.118, 1.103, 1.088, 1.077, 1.064, 1.055, 1.046, 1.039, 1.031, 1.026, 1.018, 1.015, 1.011, 1.007, 1.006, 1.002, 1, 1, 1, 1, 1, 1, 1, 1, 1];      // from k 198
  const SI = [1.03, 1.103, 1.173, 1.241, 1.295, 1.339, 1.376, 1.405, 1.429, 1.455, 1.477, 1.495, 1.512, 1.527, 1.540, 1.552, 1.564, 1.575, 1.586, 1.597, 1.604, 1.611, 1.619, 1.625, 1.630, 1.635, 1.639, 1.643, 1.646, 1.649, 1.651, 1.651, 1.605, 1.463, 1.32, 1.237, 1.18, 1.142, 1.113, 1.09, 1.075, 1.062, 1.053, 1.045, 1.04, 1.035];      // from k 240
  const CELL = { tl: [-1, -1], tm: [0, -1], tr: [1, -1], ml: [-1, 0], c: [0, 0], mr: [1, 0], bl: [-1, 1], bm: [0, 1], br: [1, 1] }, TW = 724, TH = 374;
  // [cell, sequence, from, up to, { picture: effect }]  effects: t colour threshold, b black and white threshold, x burnt out, i inverted, m blocks, - gone
  const WALL = [
    ["bm", "s_bm2", 200, 202, { 200: "t", 201: "x" }], ["tr", "f_tm", 201, 203, { 201: "x", 202: "i" }], ["br", "s_br", 202, 204, { 202: "t", 203: "t" }], ["bl", "f_br", 203, 205, { 203: "x", 204: "i" }], ["c", "s1", 204, 206, { 204: "t", 205: "x" }], ["bm", "f_c", 205, 207, { 205: "t", 206: "i" }],
    ["tl", "m_tl", 198, 229, { 198: "t", 199: "t", 200: "-" }, .42], ["tm", "m_tm", 203, 228, { 203: "t", 204: "t", 207: "x", 216: "m", 218: "i" }], ["tr", "m_tr", 207, 240, {}], ["c", "m_c", 207, 227, { 207: "b", 208: "b", 211: "m", 213: "i", 214: "i", 215: "i" }], ["bl", "m_bl", 210, 240, { 210: "t", 211: "t" }], ["bm", "m_bm", 212, 240, { 212: "x", 213: "x", 214: "x" }], ["br", "m_br", 215, 230, { 215: "x", 216: "x", 229: "m" }],
    ["c", "f_c", 227, 239, { 236: "-", 237: "b", 238: "b" }], ["tm", "f_tm", 228, 240, { 231: "m" }], ["tl", "f_tl", 229, 240, {}], ["br", "f_br", 230, 240, { 231: "i", 232: "i", 235: "-" }], ["ml", "s_ml", 238, 240, { 238: "t", 239: "t" }],
    ["tl", "s_tl", 240, 278, { 276: "t", 277: "t" }], ["tm", "s_tm", 240, 279, { 246: "m", 247: "m", 278: "x" }], ["tr", "s_tr", 240, 281, { 279: "t", 280: "t" }], ["ml", "s_ml", 240, 282, { 281: "t" }], ["mr", "s_mr", 240, 285, { 241: "x" }], ["bl", "s_bl", 240, 283, { 281: "t", 282: "t" }], ["bm", "s_bm", 240, 271, {}], ["bm", "s_bm2", 271, 284, { 283: "t" }], ["c", "s0", 240, 244, {}], ["c", "s1", 244, 249, { 244: "y" }], ["c", "s2", 249, 254, { 249: "y" }], ["c", "s3", 254, 258, { 254: "y" }], ["c", "s7", 258, 262, { 258: "y" }], ["c", "s5", 262, 266, { 262: "y" }], ["c", "s6", 266, 272, { 266: "y" }], ["c", "s8", 272, 287, { 272: "y", 285: "t", 286: "t" }], ["br", "s_br", 240, 265, { 244: "x" }], ["br", "s_br2", 265, 285, { 265: "x", 283: "t", 284: "t" }],
  ];
  const FX = { t: { fx: 1, amt: .30 }, b: { fx: 2, amt: .36 }, x: { fx: 3, amt: 3.1 }, y: { fx: 3, amt: 2 }, i: { fx: 4 }, m: { fx: 5, amt: .40 } }, DARK = { m_c: .155, m_tl: .52, m_tm: .30, m_bl: .22, s_tl: .16, s_bl: .14, s_tm: .34, s_ml: .45, f_c: .42 };
  const zoomAt = (q) => (q < 239.5 ? tab(SG, q - 198) : tab(SI, q - 240));
  function wall(k, dt) {
    const S = zoomAt(k + dt), w = TW * S, h = TH * S;
    for (const [c, n, a, b, F] of WALL) { if (k < a || k >= b || F[k] === "-") continue; const [i, j] = CELL[c], x = 960 + i * (TW + 3) * S - w / 2, y = 540 + j * (TH + 3) * S - h / 2, T = seq(n, k - a), e = F[k] ? { ...FX[F[k]], seed: k * 7 + a } : {}; if (e.fx === 1 || e.fx === 2) e.amt = DARK[n] ?? e.amt; if (n === "m_tl" && k < 207 && !F[k]) e.tint = [.3, .3, .3, 1]; rect(T, x, y, w, h, { uv: cover(T, w, h), ...e }); }
    return S;
  }
  function sceneG(k) { shutter(k < 204 ? 4 : 8, .5, [0, 0, 0, 0], (dt) => wall(k, dt)); finish({ blur: [.36, .62, 7, 1], wipe: k === 198 ? 2 : k === 206 ? 1 : 0 }); }
  function sceneH(k) {
    shutter(k < 214 ? 12 : k < 224 ? 6 : k < 232 ? 3 : 1, .5, [0, 0, 0, 0], (dt) => { const S = wall(k, dt); mid("Music", 58, 960 - 612 * S, 540, { tr: -.02 }, S); if (k >= 226) mid("Fashion", 58, 960 + 662 * S, 540, { tr: -.02 }, S); }); finish({ blur: [.36, .66, 7, 1], wipe: k === 207 ? 2 : k === 239 ? 1 : 0 });
  }
  function sceneI(k) {
    const s = now([["", 240], ["stadiums", 241], ["packed", 258], ["worldwide", 266], ["", 286]], k);
    shutter(k < 248 ? 10 : k > 270 && k < 279 ? 14 : 4, .5, [0, 0, 0, 0], (dt) => { const S = wall(k, dt); if (s) { mid(s, 76, 960, 541, { tr: -.02, col: "#000", soft: 1 }, S, { al: .85 }); mid(s, 76, 960, 537, { tr: -.02 }, S); } }); finish({ blur: [.36, .66, 8, 1], wipe: k === 240 ? 2 : 0 });
  }

  /* ================================================= part 2: reel DhDtnooTyWW ================================================= */
  const X9 = W / 1904, at9 = (x, y, s = 1) => [960 + x * X9 * s, 539 + y * X9 * s], INK = { tr: -.062, col: "#050505" };
  // the turning tiles: corners round the middle of the frame, first picture, clip, then a second clip brought in the same way (grey card, clip, grey card, clip)
  const TURN = [["lm", [[-722, -47], [-530, -49], [-530, 135], [-722, 131]], 1, "t00", 40, "t13"], ["tr", [[438, -443], [636, -428], [648, -258], [442, -269]], 3, "t01", 45, "t09"], ["bl", [[-617, 240], [-420, 252], [-404, 430], [-614, 414]], 6, "t02", 50, "t10"], ["tc", [[-52, -390], [178, -389], [179, -200], [-52, -203]], 9, "t03", 55, "t11"], ["tl", [[-486, -427], [-274, -441], [-283, -261], [-500, -254]], 14, "t04", 60, "t12"], ["rm", [[468, -128], [681, -124], [681, 61], [471, 61]], 20, "t05"], ["bc", [[-152, 251], [77, 252], [78, 434], [-155, 431]], 27, "t06"], ["br", [[296, 187], [516, 182], [514, 364], [292, 371]], 34, "t07"]];
  const NEAR = [1.72, 1.606, 1.349, 1.219, 1.141, 1.095, 1.061, 1.04, 1.025, 1.015, 1.007, 1.003, 1, 1];
  function grey() { return sprite("grey", 64, 50, (x) => { const q = x.createLinearGradient(0, 0, 64, 50); q.addColorStop(0, "#e9e9ea"); q.addColorStop(1, "#cfcfd2"); x.fillStyle = q; x.fillRect(0, 0, 64, 50); }, 2); }
  function sceneTurn(f) {
    const B = 142, big = [["Back", 9], ["In", 14], ["2002", 17]], O = { ...INK }, full = width("Back In 2002", B, O), sm = { r: 1, tr: -.05, col: "#0a0a0a", st: .008 }, fs = 68, w2 = width("This College Dropout", fs, sm);
    shutter(f < 13 ? 10 : 1, .55, [1, 1, 1], (dt) => {
      const S = tab(NEAR, f + dt);
      for (const [n, Q, a, one, b, two] of TURN) {
        if (f < a) continue; const m = f - a, e = b ? f - b : -9, T = m === 0 || m === 2 || e === 0 || e === 2 ? grey() : e > 0 ? seq(two, e) : seq(one, m); const mx = (Q[0][0] + Q[2][0]) / 2, my = (Q[0][1] + Q[2][1]) / 2; let q = Q.map(([x, y]) => [mx + (x - mx) * 1.3, my + (y - my) * 1.3]);
        if (n === "lm") { const u = tab([.12, .34, .60, .80, .92, .97, 1, 1], Math.max(0, m + dt)), r = q[1][0]; q = q.map(([x, y], i) => [r + (x - r) * u, y * (1 + (1 - u) * (i === 0 || i === 3 ? .30 : .1))]); }
        q = q.map(([x, y]) => at9(x, y, S)); const w = Math.abs(q[1][0] - q[0][0]), h = Math.abs(q[3][1] - q[0][1]); quad(T, q, { uv: T.w > 100 ? cover(T, Math.max(w, 40), h, .5, .45) : null, rad: 17 * S, mesh: .10 });
      }
      let x = -full / 2; for (const [s, a] of big) { if (f >= a) { const z = [1.10, 1.04, 1.01][f - a] || 1, T = word(s, B, O); say(T, 960 + (x + T.adv / 2) * S - (T.adv / 2) * S * z, 540 + 36 * S + (z - 1) * 40, S * z, { al: fade4(f, a) }); } x += width(s + " ", B, O); }
      let u = -w2 / 2; for (const [s, a] of [["This", 49], ["College", 54], ["Dropout", 64]]) { if (f >= a) say(word(s, fs, sm), 960 + u, 662); u += width(s + " ", fs, sm); }
    }); finish({ blur: [.40, .56, 12, 1.0], ell: [1.45, .75], seed: f });
  }
  // the label's office in 2002: he walks in, its name stands behind him; nine cells turn the room into dusk and the pink polo
  const LV = [[-40, 1960], [-40, 1960], [57, 1816], [142, 1739], [160, 1724], [170, 1715], [177, 1709], [181, 1705], [184, 1702], [186, 1700], [188, 1698], [189, 1698], [189, 1697], [190, 1697], [191, 1696], [192, 1694], [196, 1691], [206, 1681], [214, 1673], [224, 1662], [240, 1645], [265, 1617], [440, 1432], [472, 1398], [488, 1381], [498, 1370], [505, 1363], [510, 1358], [513, 1355], [515, 1353], [516, 1352], [516, 1352], [516, 1352], [513, 1354], [504, 1362], [482, 1380], [436, 1419], [160, 1652], [-60, 1980], [-60, 1980]];
  const LH = [[7, 1090], [20, 1085], [82, 1056], [143, 1017], [156, 1009], [163, 1004], [168, 1001], [171, 999], [174, 997], [175, 996], [176, 996], [177, 995], [177, 995], [177, 995], [177, 995], [178, 994], [179, 993], [180, 992], [182, 990], [185, 987], [189, 983], [198, 973], [247, 923], [256, 910], [257, 904], [259, 901], [265, 904], [266, 902], [267, 902], [268, 901], [268, 901], [268, 901], [268, 901], [267, 901], [263, 904], [254, 910], [234, 922], [115, 996], [-60, 1140], [-60, 1140]];      // the white lines from the reel's frame 53 on
  const pair = (T, x) => { x = clamp(x, 0, T.length - 1); const i = Math.min(T.length - 2, Math.floor(x)), t = x - i; return [mix(T[i][0], T[i + 1][0], t), mix(T[i][1], T[i + 1][1], t)]; };
  const clock = (f) => (f < 106 ? 53 + (f - 83) * (17 / 23) : f < 119 ? 70 + (f - 106) : f < 131 ? 83 + (f - 119) * (3 / 12) : 86 + (f - 131));      // our frames on the reel's clock
  const CELLS = [[0, 0], [1, 0], [2, 0], [2, 1], [2, 2], [1, 2], [0, 2], [0, 1], [1, 1]], BX = [0, .2975 * W, .67 * W, W].map(Math.round), BY = [0, .335 * H, .70 * H, H].map(Math.round);
  function turnCells(n, old, neu) { if (n < 0) return old(); gl.enable(gl.SCISSOR_TEST); CELLS.forEach(([i, j], q) => { gl.scissor(BX[i], H - BY[j + 1], BX[i + 1] - BX[i], BY[j + 1] - BY[j]); (n >= q ? neu : old)(); }); gl.disable(gl.SCISSOR_TEST); }
  function cellwhite() { return sprite("cellw", 256, 144, (x) => { const q = x.createRadialGradient(128, 72, 10, 128, 72, 170); q.addColorStop(0, "#ffffff"); q.addColorStop(1, "#dfe1e3"); x.fillStyle = q; x.fillRect(0, 0, 256, 144); }, 1); }
  function sceneRoc(f) {
    const n = f - 106, i = f - 75, RF = 268, name = word("Roc-A-Fella", RF, { tr: -.075, grey: "#dcdee0" }), nx = 1868 - name.adv, by = 612, S2 = { tr: -.06, grey: "#eceded" }, ws = 92, w1 = width("Walks Into", ws, S2), wx = nx + name.adv - w1 - 22, wy = by - RF * .729 - 18, c = clock(f);
    const room = () => rect(seq("roc", i), 0, 0, W, H, { tint: [.58, .58, .62, 1] }), him = () => { if (i >= 11) rect(seq("roc_a", i - 11), 0, 0, W, H); }, field = () => rect(pic("ground_dusk"), -160, 0, 2240, 1080), polo = () => { const T = pic("polo"), h = 846, w = (h * T.w) / T.h; rect(T, 338 - w * .46, 242, w, h, { tint: [.97, .93, .90, 1] }); };
    shutter(1, 0, [0, 0, 0], () => {
      turnCells(n, room, field);
      if (f >= 91) { const z = f === 91 ? 1.03 : 1; say(name, nx - ((z - 1) * name.adv) / 2, by + (z - 1) * 90, z); }
      if (f >= 75) say(word("Walks", ws, S2), wx, wy); if (f >= 85) say(word("Into", ws, S2), wx + width("Walks ", ws, S2), wy); if (f >= 113) say(word(f >= 115 ? "In A Pink Polo" : "In A", ws, S2), nx + 10, by + 100);
      if (f >= 83) { const [l, r] = pair(LV, c - 53), [t, b] = pair(LH, c - 53); for (const x of [l, r]) line(x * X9, 0, x * X9, H, 3.2, .62, f < 109 ? 4.2 : 2.4); for (const y of [t, b]) line(0, y, W, y - 2, 2.6, .92, 0); }
      turnCells(n, him, polo);
      if (n >= 0) CELLS.forEach(([x, y], q) => { const m = n - q; if (m < 0 || m > 2) return; rect(cellwhite(), BX[x], BY[y], BX[x + 1] - BX[x], BY[y + 1] - BY[y], { al: [1, .52, .10][m] }); });
    }); finish({ blur: [.36, .62, 7, 1.0], vig: [.30, .86, .45], seed: f, inv: f === 121 ? 1 : 0, grain: .008 });
  }
  function sceneP(f) { const [n, a] = at([["p0", 122], ["p1", 132]], f); shutter(1, 0, [0, 0, 0], () => { roll(n, f - a, f - a); stack([["In A", 118, 430, 122], ["Pink", 262, 640, 122], ["Polo", 262, 838, 124]], f, 1838, true, 2); }); finish(CLIP(f)); }
  // in front of street guys: the words behind them, the street darker than they are
  const CREW = [["g0", 142, [["In", 143], ["Front", 146], ["Of", 152]], 312], ["g1", 154, [["Street", 155], ["Guys", 161]], 312], ["g2", 166, [["Who", 166], ["Want", 170]], 336]];
  function sceneStreet(f) {
    const [n, a, T, B] = at(CREW, f), i = f - a, b = { tr: -.06, grey: "#e6e8ea" }, y = 296;
    shutter(1, 0, [0, 0, 0], () => { roll(n, i, i, { tint: [.44, .45, .47, 1] }); let x = 960 - width(T.map(([t]) => t).join(" "), B, b) / 2; for (const [t, s] of T) { if (f >= s) say(word(t, B, b), x, y); x += width(t + " ", B, b); } rect(seq(n + "_a", i), 0, 0, W, H, i < 2 ? { fx: 3, amt: i ? 1.3 : 2.5 } : {}); }); finish(CLIP(f, { vig: [.28, .80, .40] }));
  }
  // his beats: sixteen of the records he made, on a circle seen from the side
  function ring(x0, y0, R, S, q, ph, al, dt) {
    const L = []; for (let i = 0; i < 16; i++) { const a = ph + (i * Math.PI) / 8, c = Math.cos(a), f = 1 / (1 - q * c); L.push([x0 + R * c * f * (q > .39 ? Math.sqrt(1 - q * q) : 1), y0 + R * Math.sin(a) * f, S * f, i, a]); } L.sort((a, b) => a[2] - b[2]);
    for (const [x, y, s, i, a] of L) { const T = pic(`ring_${String(i).padStart(2, "0")}`), h = s / 2, t = Math.sin(a) * .045 * s, w = h * (1.02 - .05 * Math.abs(Math.sin(a))); quad(T, [[x - w, y - h - t * .2], [x + w, y - h + t * .3], [x + w, y + h + t * .2], [x - w, y + h - t * .3]], { uv: cover(T, 2 * w, 2 * h), rad: s * .075, al, mesh: .06 }); }
  }
  const spin = (f) => { let a = 0; for (let i = 166; i < f; i++) a += (i < 176 ? 7.6 : 1.55 + 8.6 * Math.exp(-(i - 176) / 9.5)) * Math.min(1, f - i); return (a * Math.PI) / 180; };
  function sceneRing(f) {
    shutter(f < 186 ? 9 : 4, .5, [1, 1, 1], (dt) => { const g = f + dt, n = g - 174, R = 222 + 122 * Math.exp(-n / 13); ring(mix(874, 864, ss(8, 30, n)), 538, R * X9, R * .378, .41 + .15 * ss(12, 36, n), spin(g) + .2, [.15, .45, .8][f - 174] ?? 1); if (f >= 175) mid(f < 182 ? "His" : "Beats", 124, 960, 536, { tr: -.055, col: "#060606" }); });
    finish({ blur: [.38, .62, 9, 1.0], ell: [1.4, .8], seed: f });
  }
  function sceneNot(f) { const one = f < 211, i = f - (one ? 197 : 211); shutter(1, 0, [0, 0, 0], () => { roll(one ? "x0" : "x1", i, i, { tint: one ? null : [.86, .86, .88, 1] }); if (one) stack([["Not", 190, 470, 197], ["Him", 344, 742, 203]], f, 104, false, 2, 0); }); finish(CLIP(f)); }
  function sceneLast(f) {
    shutter(1, 0, [1, 1, 1], () => { const a = { tr: -.055, col: "#050505" }, s = 88, T = word("The Album", 262, { tr: -.07, col: "#050505" }), X = 960 + T.adv / 2; let x = 960 - width("So He Calls", s, a) / 2; for (const [q, t] of [["So", 226], ["He", 231], ["Calls", 233]]) { if (f >= t) say(word(q, s, a), x, 433, 1, { al: fade4(f, t) }); x += width(q + " ", s, a); } if (f >= 240) say(T, X - T.adv, 640, 1, { al: fade4(f, 240) }); }); finish({ blur: [.42, .62, 6, 1], seed: f });
  }
  // The College Dropout: clips on a tube, the title stacked over them; then smaller, a clip every four pictures, the big word white on the tube and black beside it
  const TUBE = [363, 122, 1194, 836], TUBE2 = [206, 214, 877, 633], CRT = [.027, .086];
  function tube(T, [x, y, w, h], o = {}) { const uv = cover(T, w, h); rect(T, x - 210, y - 210, w + 420, h + 420, { fx: 9, amt: 210, uv }); rect(T, x, y, w, h, { crt: CRT, soft: 2, uv, ...o }); }
  const blank = ([x, y, w, h]) => rect(white(), x, y, w, h, { crt: CRT, soft: 2, tint: [.52, .52, .52, 1] });
  function sceneTube(f) {
    const [n, a] = at([["v0", 251], ["v1", 263], ["v2", 271], ["v3", 280]], f), i = f - a;
    shutter(1, 0, [1, 1, 1], () => { if (f === 291) return blank(TUBE); tube(seq(n, i), TUBE, f === 290 ? { fx: 4 } : i === 0 && f > 251 ? { fx: 3, amt: 2.2 } : {}); stack([["The", 120, 440, 255], ["College", 178, 584, 258], ["Dropout", 222, 764, 271]], f, 1512, true, 5, .5); }); finish({ seed: f });
  }
  const FAME = [["r0", 292], ["r1", 296], ["r2", 300], ["r3", 304], ["r4", 308], ["r5", 312], ["r6", 316], ["r7", 320], ["r8", 324], ["r9", 338]];
  function sceneStar(f) {
    const [n, a] = at(FAME, f), i = f - a, tv = [TUBE2[0] + TUBE2[2] / 2, TUBE2[1] + TUBE2[3] / 2, TUBE2[2] / 2, TUBE2[3] / 2], K = "#050505", two = (t, s, x, y, al, tr = -.07) => { for (const [col, side] of [[K, -1], ["#fff", 1]]) { const T = word(t, s, { tr, col }); say(T, x - T.adv, y, 1, { al, tv, side }); } }, top = (t, al) => two(t, 132, 1712, 424, al, -.055);
    shutter(1, 0, [1, 1, 1], () => { if (f === 350) return blank(TUBE2); tube(seq(n, i), TUBE2, f === 349 ? { fx: 4 } : i === 0 ? { fx: 3, amt: 1.9 } : {}); if (f < 316) { top(f < 293 ? "And" : "And Becomes", fade4(f, 291, 3)); if (f >= 302) two("A Star", 400, 1716, 822, fade4(f, 302)); } else { top("A Star", 1); two("Overnight", 292, 1716, 800, fade4(f, 316)); } }); finish({ seed: f });
  }
  function sceneWent(f) { const [n, a] = at([["w0", 351], ["w1", 360], ["w2", 367]], f), i = f - a; shutter(1, 0, [0, 0, 0], () => { roll(n, i, f === 351 ? 9 : f === 383 ? 0 : i); if (f === 384) rect(white(), 0, 0, W, H, { al: .84 }); }); finish(CLIP(f, { inv: { 352: .5, 353: .32 }[f] || 0, over() { if (f < 384) small(now([["And", 351], ["that's", 354], ["how", 360], ["it", 365], ["went", 367]], f), 84); } })); }

  /* ---------- one picture ---------- */
  function draw(i) {
    if (i < KA) { const k = i; return k < 42 ? sceneA(k) : k < 83 ? sceneB(k) : k < 113 ? sceneNine(k) : k < 141 ? sceneD(k) : k < 153 ? sceneE(k) : k < 198 ? sceneF(k) : k < 207 ? sceneG(k) : k < 240 ? sceneH(k) : sceneI(k); }
    const f = i - KA; return f < 75 ? sceneTurn(f) : f < 122 ? sceneRoc(f) : f < 142 ? sceneP(f) : f < 174 ? sceneStreet(f) : f < 197 ? sceneRing(f) : f < 226 ? sceneNot(f) : f < 251 ? sceneLast(f) : f < 292 ? sceneTube(f) : f < 351 ? sceneStar(f) : sceneWent(f);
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
