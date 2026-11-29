// Edge blur: sharp in the centre, blur growing toward the frame edges (elliptical falloff), 13-tap disk.
struct VertexInput { @location(0) position: vec2<f32>, @location(1) tex_coords: vec2<f32>, @location(2) color: vec4<f32>, };
struct VertexOutput { @builtin(position) clip_position: vec4<f32>, @location(0) tex_coords: vec2<f32>, };
@vertex fn vs_main(input: VertexInput) -> VertexOutput { var out: VertexOutput; out.clip_position = vec4<f32>(input.position, 0.0, 1.0); out.tex_coords = input.tex_coords; return out; }
struct Params { radius: f32, inner: f32, outer: f32, _pad0: f32, };
@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;
fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let dims = vec2<f32>(textureDimensions(t_texture));
  let k = dims.x / 1080.0;
  let dx = (uv.x - 0.5) * 1080.0;
  let dy = (uv.y - 0.48) * 1920.0;
  let e = sqrt((dx / 450.0) * (dx / 450.0) + (dy / 730.0) * (dy / 730.0));
  let amt = params.radius * k * smoothstep(params.inner, params.outer, e);
  if (amt < 0.25) { return textureSample(t_texture, s_sampler, uv); }
  var acc = textureSample(t_texture, s_sampler, uv);
  for (var i = 0; i < 12; i = i + 1) {
    let fi = f32(i);
    let ang = fi * 2.39996;
    let r = sqrt((fi + 0.5) / 12.0) * amt;
    let off = vec2<f32>(cos(ang), sin(ang)) * r / dims;
    acc = acc + textureSample(t_texture, s_sampler, uv + off);
  }
  return acc / 13.0;
}
@fragment fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> { let raw = author_frag(input.tex_coords); return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a); }
