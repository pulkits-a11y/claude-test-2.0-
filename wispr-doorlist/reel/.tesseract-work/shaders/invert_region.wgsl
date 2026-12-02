// NEGATIVE — inverts the layers below inside a rectangle (uv units), as in ref_pacing's
// inverted strip wipes and ref_type's negative flash frames.
struct Params {
  animationTime: f32,
  amount: f32,
  x0: f32,
  x1: f32,
  y0: f32,
  y1: f32,
  _pad0: f32,
  _pad1: f32,
};

@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;

fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let src = textureSample(t_texture, s_sampler, uv);
  let a = src.a;
  let inside = uv.x >= params.x0 && uv.x < params.x1 && uv.y >= params.y0 && uv.y < params.y1;
  let inv = vec3<f32>(a) - src.rgb;
  let k = select(0.0, params.amount, inside);
  return vec4<f32>(mix(src.rgb, inv, k), a);
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
