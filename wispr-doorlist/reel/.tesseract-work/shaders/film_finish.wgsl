// FILM FINISH — film-wide grain (overlay 0.12, new seeded pattern each frame) then the
// vignette: radial-gradient(ellipse 75% 75% at 50% 50%, transparent 45%, rgba(0,0,0,.30) 75%, rgba(0,0,0,.70) 100%).
struct Params {
  animationTime: f32,
  seed: f32,
  grain: f32,
  vignette: f32,
};

@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;

fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let src = textureSample(t_texture, s_sampler, uv);
  let a = src.a;
  var c = select(vec3<f32>(0.0), src.rgb / max(a, 1e-5), a > 0.0);
  let dims = vec2<f32>(textureDimensions(t_texture));
  let px = vec2<u32>(uv * dims);
  let frame = u32(max(floor(params.animationTime * 25.0 + 0.5), 0.0));
  let n = grain_noise(px, frame, u32(params.seed));
  c = mix(c, overlay_blend(clamp(c, vec3<f32>(0.0), vec3<f32>(1.0)), n), params.grain);
  let d = (uv - vec2<f32>(0.5)) / 0.75;
  let t = length(d);
  var v = 0.30 * clamp((t - 0.45) / 0.30, 0.0, 1.0);
  v = select(v, mix(0.30, 0.70, clamp((t - 0.75) / 0.25, 0.0, 1.0)), t > 0.75);
  c = c * (1.0 - v * params.vignette);
  return vec4<f32>(c * a, a);
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
