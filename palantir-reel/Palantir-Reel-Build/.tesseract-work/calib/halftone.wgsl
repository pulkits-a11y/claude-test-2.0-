struct VertexInput {
  @location(0) position: vec2<f32>,
  @location(1) tex_coords: vec2<f32>,
  @location(2) color: vec4<f32>,
};
struct VertexOutput {
  @builtin(position) clip_position: vec4<f32>,
  @location(0) tex_coords: vec2<f32>,
};
@vertex
fn vs_main(input: VertexInput) -> VertexOutput {
  var out: VertexOutput;
  out.clip_position = vec4<f32>(input.position, 0.0, 1.0);
  out.tex_coords = input.tex_coords;
  return out;
}
struct Params {
  pitch: f32,
  strength: f32,
  _pad0: f32,
  _pad1: f32,
};
@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;

fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let content = textureSample(t_texture, s_sampler, uv);
  let dims = vec2<f32>(textureDimensions(t_texture));
  // pitch is authored for a 1080 px wide canvas; scale it to the render width
  let pitch = max(params.pitch * dims.x / 1080.0, 2.0);
  let px = uv * dims;
  let cell = floor(px / pitch);
  let center = (cell + vec2<f32>(0.5)) * pitch;
  let cs = textureSample(t_texture, s_sampler, center / dims);
  let luma = dot(cs.rgb, vec3<f32>(0.299, 0.587, 0.114));
  // darker cells get bigger dots; very dark cells fade the pattern out
  let radius = 0.5 * pitch * sqrt(clamp(1.0 - luma, 0.0, 1.0)) * 0.95;
  let d = distance(px, center);
  let aa = 0.75 * dims.x / 1080.0;
  let dotMask = 1.0 - smoothstep(radius - aa, radius + aa, d);
  let visible = smoothstep(0.03, 0.18, luma);
  let k = 1.0 - params.strength * dotMask * visible;
  return vec4<f32>(content.rgb * k, content.a);
}
@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
