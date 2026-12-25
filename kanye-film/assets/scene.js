/* The new pictures of the Kanye West film, one canvas drawn from the time alone. Every shot is a moving clip from the Drive folder.
   1  "This is the most hated man in the music industry. Kanye West. A college dropout who built a $2 billion empire. Music, fashion, stadiums packed
      worldwide, until 2022, when he lost all of it."   891 pictures, 60 a second: the first eleven seconds of reel De4q8RtoL29 (scripts/start_clips.py).
   2  "Back in 2002, this college dropout walks into Roc-A-Fella in a pink polo, in front of street guys who want his beats, not him. So he calls the
      album The College Dropout and becomes a star overnight. And that's how it went."   385 pictures, 30 a second: reel DhDtnooTyWW (scripts/broll.py). f below. */
(function () {
  "use strict";
  const W = 1920, H = 1080, KA = 891, FB = 385, TA = KA / 60, DUR = TA + FB / 30, CX = W / 2, CY = H / 2;
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * t, ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
  const tab = (T, x) => { x = clamp(x, 0, T.length - 1); const i = Math.min(T.length - 2, Math.floor(x)); return mix(T[i], T[i + 1], x - i); };   // a measured curve, one value a frame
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
  /* one word or line. o: r regular (heavier with o.st), tr tracking, col, soft (blurred, for a shadow or an entrance), grey (a soft grey start) */
  function word(s, size, o = {}) {
    const key = "T" + JSON.stringify([s, size, o]); let T = TEX.get(key); if (T) return T; const w = width(s, size, o), pad = Math.ceil(size * .45) + 6, tr = (o.tr ?? -.02) * size, by = pad + size * .95;
    T = sprite(key, w + pad * 2, size * 1.35 + pad * 2, (x) => {
      if (o.soft) { x.filter = `blur(${size * .16 * 2 * o.soft}px)`; } const ink = (c, col) => { c.font = font(size, o); c.letterSpacing = tr + "px"; c.fillStyle = c.strokeStyle = col; c.fillText(s, pad, by); if (o.st) { c.lineWidth = o.st * size; c.lineJoin = "round"; c.strokeText(s, pad, by); } }, col = o.col || "#fff";
      ink(x, col); if (o.grey) { x.globalCompositeOperation = "source-atop"; { const q = x.createLinearGradient(pad, by - size * .7, pad + w, by); q.addColorStop(0, o.grey); q.addColorStop(.55, col); x.fillStyle = q; x.fillRect(0, 0, w + pad * 2, size * 1.35 + pad * 2); } x.globalCompositeOperation = "source-over"; }
    });
    T.ox = pad; T.oy = by; T.adv = w; return T;
  }

  /* ---------- the compositor ---------- */
  const VS = `#version 300 es
  in vec2 p; uniform vec4 box; out vec2 px; void main() { px = mix(box.xy, box.zw, p); gl_Position = vec4(px.x / ${W / 2}. - 1., 1. - px.y / ${H / 2}., 0., 1.); }`;
  const HASH = `float hash(vec2 p) { p = fract(p * vec2(.1031, .1030)); p += dot(p, p.yx + 33.33); return fract((p.x + p.y) * p.x * 7.13); }`;
  const FS = {
    /* one picture: a rounded, tilted rectangle, sharp or soft at its edges. fx: 1 cut to colour (threshold), 2 to black and white, 3 burnt out, 4 inverted, 5 broken into blocks, 6 the dimmed concert behind the card, 7 paint on grass, 8 grass in front, 9 the light a tube throws, 10 the reel's burn; sat: how much of its colour is left */
    tile: `const float BX[10] = float[10](0., .031, .094, .188, .314, .471, .627, .784, .922, 1.), BY[10] = float[10](.01, .047, .125, .267, .51, .839, .894, .914, .945, .97);      // how the reel burns a picture out
    float brn(float x) { for (int i = 1; i < 10; i++) if (x <= BX[i]) return mix(BY[i - 1], BY[i], (x - BX[i - 1]) / (BX[i] - BX[i - 1])); return .97; }
    in vec2 px; out vec4 o; uniform sampler2D tex, tex2; uniform mat3 inv; uniform vec4 uvr, tint; uniform vec2 size; uniform float rad, soft, al, amt, seed, mesh, side, sat; uniform vec2 crt; uniform vec4 tv; uniform int fx; ${HASH}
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
      else if (fx == 10) { c.rgb = min(c.rgb * amt, 1.); c.rgb = vec3(brn(c.r), brn(c.g), brn(c.b)); }
      if (sat < 1.) c.rgb = mix(vec3(dot(c.rgb, vec3(.3, .59, .11))), c.rgb, sat);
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
    /* the finish of part 1: softer towards the edges, a little darker there; up: the swell of light in a soft cut; then the reel's highlights and its breath of magenta; neg, dark: the two pictures round a hard cut */
    cine: `in vec2 px; out vec4 o; uniform sampler2D tex; uniform vec4 blur; uniform float up, neg, dark, vig, grain, seed; ${HASH}
    void main() {
      vec2 q = gl_FragCoord.xy, n = vec2(${W}., ${H}.), d = q / n - .5; float r = blur.z * smoothstep(blur.x, blur.y, length(d * vec2(blur.w, 1.))); vec3 c;
      if (r > .5) { vec3 s = vec3(0.); float j = hash(q + seed) * 6.283; for (int i = 0; i < 26; i++) { float t = float(i) * 2.39996 + j, m = sqrt((float(i) + .5) / 26.) * r; s += textureLod(tex, (q + vec2(cos(t), sin(t)) * m) / n, 0.).rgb; } c = s / 26.; } else c = texelFetch(tex, ivec2(q), 0).rgb;
      c = clamp(c, 0., 1.); c *= 1. - vig * smoothstep(.32, .80, length(d)); c += up * .122 * pow(max(sin(3.14159 * c), 0.), vec3(.75)); c = min(c, 1.) - .031 * smoothstep(.85, 1., c);
      if (neg > .5) c = 1. - c; c *= vec3(.996, .984, 1.); if (dark > .5) c = vec3(.063, .051, .067) - .06 * c;
      c += (hash(q + seed * 17.) + hash(q * 1.31 + seed * 5.) - 1.) * grain * (.35 + .65 * sqrt(clamp(dot(c, vec3(.33)), 0., 1.))); o = vec4(c, 1.);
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
    use(P.tile, { box, tex: T.t, tex2: o.tex2 ? o.tex2.t : T.t, inv, uvr: o.uv || [0, 0, 1, 1], size: [w, l], rad: o.rad || 0, soft: o.soft || 0, al: o.al ?? 1, fx: o.fx || 0, amt: o.amt ?? .5, seed: o.seed || 0, tint: o.tint || [1, 1, 1, 1], mesh: o.mesh || 0, crt: o.crt || [0, 0], tv: o.tv || [0, 0, 1, 1], side: o.side || 0, sat: o.sat ?? 1 }); tri();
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

  /* ================================================= part 1: reel De4q8RtoL29 =================================================
     Its first eleven seconds, measured picture by picture. It is drawn 60 times a second, so the camera glides; everything that jumps (cuts, negatives, dark
     pictures, words) keeps the reel's own grid of 24 a second. u: time in those pictures, g: the one that runs, n: time since the shot began. */
  const MED = { r: 1, st: .026, tr: -.012 }, CAP = { tr: -.054 }, CS = 90;      // the small caption of part 2; the reel's caption: 90 px, tight
  /* the shots, by the reel's picture they start on, and the pictures that flash: the last one of a shot turned negative, the second one of the next almost black */
  const CUT = { a: 0, b: 25, c: 43, d: 59, e: 71, i: 84, f: 117, g: 141, j: 241, k: 256, l: 264, h: 294, m: 329, end: 356.4 }, NEG = new Set([42, 58, 83, 116, 140, 240, 293, 355, 356]), DARK = new Set([44, 60, 85, 118, 142, 242, 295]);
  const SL = new Map();
  function cur(T, x) {      // a measured curve, one value a picture, smooth in between; past its last value it glides on, slower and slower
    const n = T.length; let m = SL.get(T); if (!m) { const d = T.slice(1).map((v, i) => v - T[i]); m = T.map((_, i) => (i === 0 ? d[0] : i === n - 1 ? d[n - 2] : d[i - 1] * d[i] <= 0 ? 0 : (2 * d[i - 1] * d[i]) / (d[i - 1] + d[i]))); SL.set(T, m); }
    if (x <= 0) return T[0] + m[0] * x; if (x >= n - 1) return T[n - 1] + m[n - 1] * 12 * (1 - Math.exp(-(x - n + 1) / 12)); const i = Math.floor(x), t = x - i, a = t * t, b = a * t; return T[i] * (2 * b - 3 * a + 1) + m[i] * (b - 2 * a + t) + T[i + 1] * (3 * a - 2 * b) + m[i + 1] * (b - a);
  }
  const YA = [-.1645, -.1167, -.0935, -.076, -.062, -.0502, -.040, -.031, -.0231, -.0163, -.010, -.0048, 0, .0042, .0079, .0113], XA = [-.0029, -.0027, -.0024, -.0020, -.0016, -.0012, -.0008, -.0004, 0, .0003, .0006, .0008, .0010, .0011, .0012, .0012];
  const YB = [-.056, -.033, -.0236, -.0165, -.0119, -.0084, -.0058, -.0039, -.0024, -.0014, -.0008, -.0003, 0], XB = [0, -.0004, -.0012, -.0026, -.0049, -.0085];
  const XC = [.0649, .0498, .0374, .0306, .0251, .0204, .0163, .0126, .0095, .0066, .0041, .0019, 0, -.0016, -.003, -.0042, -.0052, -.0059, -.0063, -.0065, -.0066], SD = [.9826, .9902, .9955, .9985, 1, 1], YE = [.062, .038, .0268, .0194, .0135, .0095, .0066, .0043, .0024, .001, 0, -.0009, -.0015, -.0022];
  const XF = [.0371, .0342, .0313, .0285, .0256, .0226, .0197, .0167, .0138, .011, .0081, .0054, .0027, 0, -.0024, -.0048, -.0072, -.0095, -.0117, -.0137, -.0156, -.0174, -.0192, -.0209];
  const CZ = [.575, .662, .7346, .780, .812, .842, .8634, .8855, .9053, .9207, .9361, .9471, .9546, .9620, .9702, .9777, .9832, .9880, .9908, .9932, .9954, .9971, .9985, .9995, 1, .9995, .9965, .9905, .9774, .9545, .9310, .9128, .8982, .8885, .8815, .8752, .8698, .8659, .8627, .8599, .8576, .8556, .8541, .8529, .8519, .8510, .8504, .850, .850];
  const QL = [.05, .13, .266, .375, .463, .524, .567, .603, .636, .665, .692, .717, .740, .761, .780, .798, .815, .831, .846, .861, .875, .888, .901, .913, .924, .934, .944, .953, .961, .968, .974, .980, .985, .989, .992, .995, .997, .999, 1, 1];
  const SJ = [1.2672, 1.2009, 1.1593, 1.1289, 1.1012, 1.0816, 1.0644, 1.0501, 1.0383, 1.0281, 1.0196, 1.0129, 1.0075, 1.0032, 1, .9976, .996, .9948], SK = [1.1763, 1.1285, 1.099, 1.0755, 1.0575, 1.0435, 1.0316, 1.022, 1.0135, 1.0062, 1, .9953, .9911, .9883], XH = [768, 725, 694, 673, 657.5, 645.5, 635.5, 627, 619.5, 613, 607.2, 602, 597.3, 593];
  const live = (name, a, u) => seq(name, ((u - a) / 24) * (META["seq_" + name].fps || 24) + .02);      // a clip at its own speed, from the picture its shot began on
  /* the caption: words of one line that come in one after another ([word, picture, strength]), standing on the picture and moving with it: M = [scale, dx, dy] */
  const adv = (w, size) => width(w + " ", size, CAP) + CAP.tr * size, long = (L, size = CS) => L.reduce((s, [w], i) => s + (i < L.length - 1 ? adv(w, size) : width(w, size, CAP)), 0);
  function cap(L, g, x, y, [s, dx, dy] = [1, 0, 0], size = CS) { let X = x ?? 959 - long(L, size) / 2; for (const [w, a, al] of L) { if (g >= a && al !== 0) say(word(w, size, CAP), 960 + (X - 960) * s + dx, 540 + (y - 540) * s + dy, s, { al: al ?? 1 }); X += adv(w, size); } }
  /* a picture as large as the frame (z times), then k times as large round the middle; py: which part of its height stays when it is too tall */
  function plane(T, z = 1, k = 1, py = .5, o) { const s = Math.max(W / T.w, H / T.h) * z, w = T.w * s, h = T.h * s, x = (W - w) / 2, y = (H - h) * py; rect(T, CX + (x - CX) * k, CY + (y - CY) * k, w * k, h * k, o); }
  function framed(T, cx, cy, w, h, b, o = {}) { rect(white(), cx - w / 2, cy - h / 2, w, h, { soft: o.soft || 0 }); rect(T, cx - w / 2 + b, cy - h / 2 + b, w - 2 * b, h - 2 * b, { uv: cover(T, w - 2 * b, h - 2 * b, o.fx ?? .5, o.fy ?? .5, o.z || 1), ...o.pic }); }
  /* what every picture of the reel has: softer towards the edges, a little darker there, a breath of magenta; then what the cut does to it */
  function film(g, o = {}) {
    let src = target("acc", true); if (o.sig > .3) { const a = target("g1", true), b = target("g2", true); pass("gauss", a, { tex: src.t, dir: [1, 0], sig: o.sig }); pass("gauss", b, { tex: a.t, dir: [0, 1], sig: o.sig }); src = b; }
    pass("cine", null, { tex: src.t, blur: o.blur || [.30, .62, 9, 1.05], up: o.up || 0, neg: NEG.has(g) ? 1 : 0, dark: DARK.has(g) ? 1 : 0, vig: o.vig ?? .26, grain: .011, seed: g });
  }
  const out = (u, end) => { const k = clamp((u - end + 4) / 6); return { up: k, sig: k > 0 ? Math.min(12 * k, 1 + 6 * k) : 0 }; }, into = (n) => { const k = clamp(1 - n / 5); return { up: k, sig: 4 * Math.pow(k, .7) }; };      // the soft cut: the last pictures swell and blur, the first ones clear up
  const L1 = [["This", 0], ["is", 8], ["the", 12], ["most", 14]], L2 = [["hated", 25], ["man", 36]], L3 = [["in", 43], ["the", 45], ["music", 47]], L4 = [["industry", 59]], L5 = [["Kanye", 84], ["West", 93]], L6 = [["A", 117], ["college", 119], ["dropout", 129]], L7 = [["stadiums", 241]], L8 = [["packed", 258]], L9 = [["worldwide", 266]], L10 = [["until", 294], ["2022", 301]], L11 = [["when", 329], ["he", 331], ["lost", 333]], L12 = [["all", 344], ["of", 351], ["it", 353]];
  const FLICK = [0, .5, 1, 0, .5, 0];      // "hated" lands like a loose contact

  /* one shot after another */
  function shotA(u, g) { const y = cur(YA, u) * H, x = cur(XA, u) * W; shutter(1, 0, [0, 0, 0], () => { const T = live("s_a", 0, u), z = 1.012, w = W * z, h = (T.h / T.w) * w; rect(T, (W - w) / 2 + x, -56 + y, w, h); cap(L1, g, null, 527, [1, x, y]); }); film(g, out(u, CUT.b)); }
  function shotB(u, g) { const n = u - CUT.b, y = cur(YB, n) * H, x = (n > 12 ? cur(XB, n - 12) : 0) * W, f = FLICK[g - CUT.b] ?? 1; shutter(1, 0, [0, 0, 0], () => { const T = live("s_b", CUT.b, u), z = 1.03, w = W * z, h = (T.h / T.w) * w; rect(T, (W - w) / 2 + x, -62 + y, w, h); cap([["hated", 25, f], L2[1]], g, 872, 555, [1, x, y]); }); film(g, into(n)); }
  function shotC(u, g) {
    const n = u - CUT.c, T = live("s_c", CUT.c, u), x = cur(XC, n) * W, s = .9745 + .0021 * n, a = target("b0", true), b = target("g1", true), c = target("g2", true), w = 2360 * s, h = (w * T.h) / T.w;
    bind(a); clear([0, 0, 0]); rect(T, 966 - 190 * s + x - w / 2, 540 - h / 2, w, h, { sat: 0, tint: [1.7, 1.7, 1.7, 1] }); pass("gauss", b, { tex: a.t, dir: [1, 0], sig: 22 }); pass("gauss", c, { tex: b.t, dir: [0, 1], sig: 22 });
    shutter(1, 0, [0, 0, 0], () => { gl.disable(gl.BLEND); use(P.copy, { box: full, tex: c.t, al: 1 }); tri(); gl.enable(gl.BLEND); framed(T, 968 + x, 540, 805 * s, 545 * s, 26 * s); cap(L3, g, 572, 248, [s, x, 0]); }); film(g, { blur: [.4, .7, 5, 1] });
  }
  function shotD(u, g) { const n = u - CUT.d, s = cur(SD, Math.min(n, 5)), q = 1 - ss(0, 4, n); shutter(1, 0, [0, 0, 0], () => { plane(live("s_d", CUT.d, u), 1.03, s); cap(L4, g, null, 572, [1, -8 * q, -7 * q]); }); film(g, out(u, CUT.e)); }
  function shotE(u, g) { const n = u - CUT.e, y = cur(YE, n) * H; shutter(1, 0, [0, 0, 0], () => { const T = live("s_e", CUT.e, u), z = 1.076; rect(T, (W - W * z) / 2, -71 + y, W * z, H * z); cap(L4, g, null, 575, [1, 4, y]); }); film(g, into(n)); }
  /* a name, or what he lost: the clip in a white frame, burnt out, then closer over the whole frame */
  function burn(u, g, a, b, one, two, words, o = {}) {
    const n = u - a, s = 1 + .0024 * n; shutter(1, 0, [0, 0, 0], () => {
      if (g < b) framed(live(one, a, u), 962, 538, 1261 * s, 859 * s, 22 * s, { soft: 5, fx: o.fx, fy: o.fy, z: o.z, pic: g === b - 1 ? { fx: 10, amt: o.gain || 1 } : {} }); else plane(live(two, b, u), 1.02, 1 + .0023 * (u - b), o.py, g < b + 2 ? { fx: 10, amt: o.gain || 1 } : {});
      for (const [L, y] of words) if (g >= L[0][1] && (L === words[words.length - 1][0] || g < words[words.length - 1][0][0][1])) cap(L, g, o.x ? o.x - long(L) / 2 : null, y, [s, 0, 0]);
    }); film(g, g < b ? { blur: [.5, .8, 2, 1] } : {});
  }
  function shotF(u, g) {      // depth: the wall behind him slides half as far as he does and loses its colour; the line stands between them
    const n = u - CUT.f, x = cur(XF, n) * W, z = 1.30, X0 = -40, Y0 = -44, sat = 1 - .75 * clamp(n / 23); shutter(1, 0, [0, 0, 0], () => { rect(live("s_f_b", CUT.f, u), X0 + x / 2, Y0, W * z, H * z, { sat }); cap(L6, g, 510, 563, [1, x * .06, 0]); rect(live("s_f_a", CUT.f, u), X0 + x, Y0, W * z, H * z); }); film(g);
  }
  const TILES = [["s_t1", 141, 312, 373], ["s_t2", 147, 358, 454], ["s_t3", 153, 414, 537], ["s_t4", 159, 475, 580], ["s_t5", 165, 533, 619], ["s_mus", 208, 533, 619], ["s_fas", 227, 533, 619]], LOGOS = [["logo_roc", 428, 292, 122], ["logo_nike", 452, 776, 246], ["logo_adidas", 1512, 292, 214], ["logo_yzy", 1512, 792, 124]];
  const LEFT = [[["who", 141]], [["built", 145], ["a", 149]], [["$2", 153], ["billion", 164]]], RIGHT = [[["empire", 181]], [["music", 208]], [["fashion", 227]]], TS = 80, SOFT = .16, INK1 = { tr: CAP.tr, col: "#2b2a2c" };
  function paper() { return sprite("paper1", 480, 270, (x, w, h) => { const D = x.getImageData(0, 0, 480, 270), d = D.data; for (let j = 0; j < 270; j++) for (let i = 0; i < 480; i++) { const r = Math.hypot((i + .5) * 4 - 960, (j + .5) * 4 - 540), v = 248 - .00796 * Math.pow(Math.max(0, r - 180), 1.35), k = (j * 480 + i) * 4; d[k] = d[k + 1] = d[k + 2] = v; d[k + 3] = 255; } x.putImageData(D, 0, 0); }, 1); }
  function mark(name, w) { const im = IMG[name], h = (w * im.naturalHeight) / im.naturalWidth, p = 14; return sprite("mark" + name, w + p * 2, h + p * 2, (x) => { x.filter = "blur(6px)"; x.drawImage(im, p, p, w, h); }); }
  function shotG(u, g) {
    const N = u - CUT.g, [name, a, size, R] = at(TILES, g), fast = N < 8 || (N > 25 && N < 38); shutter(N < 3 ? 14 : fast ? 7 : 1, fast ? .55 : 0, [0, 0, 0], (dt) => {
      const n = N + dt, c = cur(CZ, Math.min(n, 48)), X = 961.5 - 8.5 * Math.cos((2 * Math.PI * (n - 14)) / 50), Y = 538.8 + 4 * Math.cos((2 * Math.PI * (n - 18.5)) / 52); rect(paper(), 0, 0, W, H);
      if (n > 24) { const q = cur(QL, Math.min(n - 24, 39)); for (const [m, x, y, w] of LOGOS) { const T = mark(m, w), k = c / .85; rect(T, X + (x - 960) * q - (T.w * k) / 2, Y + (y - 540) * q - (T.h * k) / 2, T.w * k, T.h * k, { al: .62 }); } }
      const nxt = TILES[TILES.findIndex((t) => t[0] === name) + 1], late = a >= 208, last = nxt && nxt[1] >= 208 && g === nxt[1] - 1, T = live(name, a, u), S = size * c; rect(T, X - S / 2, Y - S / 2, S, S, { uv: cover(T, 1, 1, .5, name === "s_mus" ? .3 : .42), ...(last ? { fx: 4, amt: 1.6 } : late && g === a + 1 ? { tint: [.08, .07, .08, 1] } : {}) });
      const rw = (R * c) / 2, rh = rw * .9775, k = 19 * c; for (const sx of [-1, 1]) for (const sy of [-1, 1]) rect(white(), X + sx * rw - k / 2, Y + sy * rh - k / 2, k, k, { tint: [.02, .02, .02, 1] });
      for (const [S_, side] of [[LEFT, -1], [RIGHT, 1]]) S_.forEach((L, i) => { let x = side < 0 ? (i < 2 ? -308 : -286) - long(L, TS) : 306; const y = [-68, -3.5, 61][i]; for (const [w, a] of L) { const m = n - a + CUT.g; if (g >= a) { const al = 1 - .55 * Math.exp(-m / 3.2), dy = 8 * Math.exp(-m / 3), b = ss(0, 4, m), px = X + x * c, py = Y + (y + dy) * c; if (b < 1) say(word(w, TS, { ...INK1, soft: SOFT }), px, py, c, { al: al * (1 - b) }); if (b > 0) say(word(w, TS, INK1), px, py, c, { al: al * b }); } x += adv(w, TS); } });
    }); film(g, { blur: [.6, .9, 0, 1], vig: 0 });
  }
  /* he pulls back from the stadium, three times */
  function pull(u, g, a, name, S, words, o = {}) { const N = u - a; shutter(N < 5 ? 14 : N < 10 ? 8 : 4, .55, [0, 0, 0], (dt) => { const s = cur(S, N + dt); plane(live(name, a, u), o.z || 1.03, s, o.py ?? .5); const L = [...words].reverse().find((L) => g >= L[0][1]); if (L) cap(L, g, null, 554, [1 + .82 * (s - 1), 0, 0]); }); film(g, { blur: [.24, .56, 15, 1.1], ...o }); }
  function shotH(u, g) {      // the year in a small window, two white flashes, and nearly twice as large
    const n = u - CUT.h, T = live("s_h", CUT.h, u); shutter(1, 0, [0, 0, 0], () => {
      if (g === 308 || g === 310) return rect(white(), 0, 0, W, H); const big = g > 308, x = big ? 960 : cur(XH, n) + 384.5, s = big ? 1 + .0011 * (u - 309) : 1, k = big ? 1.89 * s : 1; rect(T, x - 384.5 * k, 540 - 286.5 * k, 769 * k, 573 * k); cap(L10, g, x - long(L10, big ? 90 : 45) / 2, big ? 558 : 547, [s, 0, big ? (u - 309) * .22 : 0], big ? 90 : 45);
    }); film(g, { blur: [.5, .8, 3, 1], vig: g > 310 ? .2 : 0 });
  }
  function start(i) {
    const u = (i / 60) * 24, g = Math.floor(u + 1e-3), C = CUT; if (g < C.b) return shotA(u, g); if (g < C.c) return shotB(u, g); if (g < C.d) return shotC(u, g); if (g < C.e) return shotD(u, g); if (g < C.i) return shotE(u, g); if (g < C.f) return burn(u, g, C.i, 99, "s_i", "s_i2", [[L5, 558]], { py: .3, fx: 0, gain: 2.1, x: 912 }); if (g < C.g) return shotF(u, g); if (g < C.j) return shotG(u, g);
    if (g < C.k) return pull(u, g, C.j, "s_j", SJ, [L7], { z: 1.13, py: .93 }); if (g < C.l) return pull(u, g, C.k, "s_k", SK, [L7, L8]); if (g < C.h) return pull(u, g, C.l, "s_l", SJ, [L8, L9], { z: 1.15, py: .06 }); if (g < C.m) return shotH(u, g); return burn(u, g, C.m, 343, "s_m", "s_n", [[L11, 558], [L12, 558]], { z: 1.28, fy: .36 });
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
    if (i < KA) return start(i);
    const f = i - KA; return f < 75 ? sceneTurn(f) : f < 122 ? sceneRoc(f) : f < 142 ? sceneP(f) : f < 174 ? sceneStreet(f) : f < 197 ? sceneRing(f) : f < 226 ? sceneNot(f) : f < 251 ? sceneLast(f) : f < 292 ? sceneTube(f) : f < 351 ? sceneStar(f) : sceneWent(f);
  }
  const indexAt = (t) => (t < TA - 1e-6 ? Math.min(KA - 1, Math.floor(t * 60 + 1e-3)) : KA + clamp(Math.floor((t - TA) * 30 + 1e-3), 0, FB - 1)), timeOf = (i) => (i < KA ? i / 60 : TA + (i - KA) / 30);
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
