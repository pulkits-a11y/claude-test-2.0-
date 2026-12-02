// GLITCH MICRO-CUT — horizontal slices shifted sideways plus an RGB split.
// Slice layout changes every frame (seeded), so each glitch frame breaks up differently.
struct Params {
  animationTime: f32,
  seed: f32,
  slices: f32,
  shiftMin: f32,
  shiftMax: f32,
  rgbSplit: f32,
  _pad0: f32,
  _pad1: f32,
};

@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;

fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let dims = vec2<f32>(textureDimensions(t_texture));
  let p = uv * dims;
  let frame = u32(max(floor(params.animationTime * 25.0 + 0.5), 0.0));
  let s = u32(params.seed) * 9973u + frame * 7919u + 1u;
  let n = u32(clamp(params.slices, 1.0, 8.0));
  var shift = 0.0;
  for (var k: u32 = 0u; k < 8u; k = k + 1u) {
    if (k < n) {
      let cy = rnd3(k, s, 11u) * dims.y;
      let h = mix(24.0, 150.0, rnd3(k, s, 23u));
      let dir = select(-1.0, 1.0, rnd3(k, s, 37u) > 0.5);
      let mag = mix(params.shiftMin, params.shiftMax, rnd3(k, s, 41u));
      if (abs(p.y - cy) < h * 0.5) {
        shift = dir * mag;
      }
    }
  }
  let uvs = vec2<f32>(uv.x - shift / dims.x, uv.y);
  let half_split = 0.5 * params.rgbSplit / dims.x;
  let cr = textureSample(t_texture, s_sampler, uvs + vec2<f32>(half_split, 0.0));
  let cg = textureSample(t_texture, s_sampler, uvs);
  let cb = textureSample(t_texture, s_sampler, uvs - vec2<f32>(half_split, 0.0));
  let a = max(cg.a, max(cr.a, cb.a));
  return vec4<f32>(cr.r, cg.g, cb.b, a);
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
