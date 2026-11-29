// Vox-style type texture: turbulent displace (boiling fbm warp), a displacement map from a texture layer,
// and grain inside the letters. Premultiplied-alpha in/out.
struct VertexInput { @location(0) position: vec2<f32>, @location(1) tex_coords: vec2<f32>, @location(2) color: vec4<f32>, };
struct VertexOutput { @builtin(position) clip_position: vec4<f32>, @location(0) tex_coords: vec2<f32>, };
@vertex fn vs_main(input: VertexInput) -> VertexOutput { var out: VertexOutput; out.clip_position = vec4<f32>(input.position, 0.0, 1.0); out.tex_coords = input.tex_coords; return out; }

struct Params {
  animationTime: f32,
  displace: f32,
  scale: f32,
  boil: f32,
  mapAmount: f32,
  noise: f32,
  _pad0: f32,
  _pad1: f32,
};
@group(0) @binding(0) var t_content: texture_2d<f32>;
@group(0) @binding(1) var t_map: texture_2d<f32>;
@group(0) @binding(2) var s_sampler: sampler;
@group(0) @binding(3) var<uniform> params: Params;

fn hash2(p: vec2<f32>) -> f32 { return fract(sin(dot(p, vec2<f32>(127.1, 311.7))) * 43758.5453123); }
fn vnoise(p: vec2<f32>) -> f32 {
  let i = floor(p); let f = fract(p);
  let u = f * f * (3.0 - 2.0 * f);
  let a = hash2(i); let b = hash2(i + vec2<f32>(1.0, 0.0));
  let c = hash2(i + vec2<f32>(0.0, 1.0)); let d = hash2(i + vec2<f32>(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}
fn fbm(p: vec2<f32>) -> f32 {
  var v = 0.0; var a = 0.5; var q = p;
  for (var k = 0; k < 4; k = k + 1) { v = v + a * vnoise(q); q = q * 2.03 + vec2<f32>(17.0, 9.0); a = a * 0.5; }
  return v;
}
fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let dims = vec2<f32>(textureDimensions(t_content));
  let px = uv * dims;
  let stepi = floor(params.animationTime * max(params.boil, 0.001));
  let seed = vec2<f32>(stepi * 7.13, stepi * 3.71);
  let q = px / max(params.scale, 1.0) + seed;
  let turb = vec2<f32>(fbm(q), fbm(q + vec2<f32>(5.2, 1.3))) - vec2<f32>(0.5, 0.5);
  let m = textureSample(t_map, s_sampler, fract(px / vec2<f32>(1080.0, 1920.0) + seed * 0.013)).rgb;
  let ml = dot(m, vec3<f32>(0.299, 0.587, 0.114)) - 0.5;
  let d = turb * 2.0 * params.displace + vec2<f32>(ml, -ml) * params.mapAmount;
  let c = textureSample(t_content, s_sampler, uv + d / dims);
  let g = hash2(floor(px / 2.0) + seed * 13.0) - 0.5;
  let k = 1.0 + g * params.noise * 2.0;
  return vec4<f32>(c.rgb * k, c.a);
}
@fragment fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
