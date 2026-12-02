// FOOTAGE LOOK — one pass per clip, in the plan's order:
// clip -> house grade -> treatment (sepia / duotone / negative) -> dim layer -> clip grain.
struct Params {
  animationTime: f32,
  seed: f32,
  grade: f32,
  sepia: f32,
  duotone: f32,
  invert: f32,
  dim: f32,
  grain: f32,
  _pad0: f32,
  _pad1: f32,
  _pad2: f32,
  _pad3: f32,
};

@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;

fn house_grade(c0: vec3<f32>) -> vec3<f32> {
  // crush the bottom 3% to true black
  var c = max(c0 - vec3<f32>(0.03), vec3<f32>(0.0)) / 0.97;
  // contrast +15% around mid grey
  c = clamp((c - vec3<f32>(0.5)) * 1.15 + vec3<f32>(0.5), vec3<f32>(0.0), vec3<f32>(1.0));
  // saturation -20%
  let l = luma(c);
  c = mix(vec3<f32>(l), c, 0.8);
  // warm the shadows toward #1B1210 (zero at black, strongest in the low shadows)
  let shadow_tint = vec3<f32>(0.10588, 0.07059, 0.06275);
  let sw = smoothstep(0.0, 0.12, l) * (1.0 - smoothstep(0.12, 0.55, l));
  let tinted = l * shadow_tint / luma(shadow_tint);
  c = mix(c, tinted, sw * 0.45);
  // soft shoulder above 0.7, then white maps to cream #EDE6DC (never pure white)
  let knee = 0.7;
  let t = clamp((c - vec3<f32>(knee)) / (1.0 - knee), vec3<f32>(0.0), vec3<f32>(1.0));
  let g = -t * t * t + t * t + t;
  let shoulder = vec3<f32>(knee) + (1.0 - knee) * g;
  c = select(c, shoulder, c > vec3<f32>(knee));
  let cream = vec3<f32>(0.92941, 0.90196, 0.86275);
  return c * cream;
}

fn gradient_map(c: vec3<f32>, contrast: f32, lo: vec3<f32>, hi: vec3<f32>) -> vec3<f32> {
  let l = clamp((luma(c) - 0.5) * contrast + 0.5, 0.0, 1.0);
  return mix(lo, hi, l);
}

fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let src = textureSample(t_texture, s_sampler, uv);
  let a = src.a;
  var c = select(vec3<f32>(0.0), src.rgb / max(a, 1e-5), a > 0.0);
  // 1. house grade
  c = mix(c, house_grade(c), params.grade);
  // 2. treatments
  let sepia = gradient_map(c, 1.25, vec3<f32>(0.10196, 0.07059, 0.04314), vec3<f32>(0.90980, 0.85098, 0.75294));
  c = mix(c, sepia, params.sepia);
  let duo = gradient_map(c, 1.20, vec3<f32>(0.07843, 0.04314, 0.02353), vec3<f32>(0.94118, 0.54118, 0.14118));
  c = mix(c, duo, params.duotone);
  c = mix(c, vec3<f32>(1.0) - c, params.invert);
  // 3. dim layer (solid black at `dim` opacity)
  c = c * (1.0 - params.dim);
  // 4. clip grain (monochrome, overlay)
  let dims = vec2<f32>(textureDimensions(t_texture));
  let px = vec2<u32>(uv * dims);
  let frame = u32(max(floor(params.animationTime * 25.0 + 0.5), 0.0));
  let n = grain_noise(px, frame, u32(params.seed));
  c = mix(c, overlay_blend(clamp(c, vec3<f32>(0.0), vec3<f32>(1.0)), n), params.grain);
  return vec4<f32>(c * a, a);
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
