// DOT MATRIX — redraws the layer's own artwork as a grid of round dots (ref_pacing 0:01.9-0:02.5,
// the orange dot-matrix word). scatter jitters every dot by up to N cells and drop hides a random
// share of dots, both re-seeded every frame, so the word scrambles and then settles; outline keeps
// only the dots on the letters' edges; ring draws each dot as a thin circle.
struct Params {
  animationTime: f32,
  cell: f32,
  radius: f32,
  scatter: f32,
  drop: f32,
  outline: f32,
  seed: f32,
  ring: f32,
  r: f32,
  g: f32,
  b: f32,
  _pad0: f32,
};

@group(0) @binding(0) var t_texture: texture_2d<f32>;
@group(0) @binding(1) var s_sampler: sampler;
@group(0) @binding(2) var<uniform> params: Params;

fn cell_alpha(c: vec2<f32>, cs: f32, dims: vec2<f32>) -> f32 {
  let uvc = (c + vec2<f32>(0.5)) * cs / dims;
  if (uvc.x < 0.0 || uvc.y < 0.0 || uvc.x > 1.0 || uvc.y > 1.0) {
    return 0.0;
  }
  return textureSampleLevel(t_texture, s_sampler, uvc, 0.0).a;
}

fn author_frag(uv: vec2<f32>) -> vec4<f32> {
  let dims = vec2<f32>(textureDimensions(t_texture));
  let p = uv * dims;
  let frame = u32(max(floor(params.animationTime * 25.0 + 0.5), 0.0));
  let cs = max(params.cell, 2.0);
  let base = floor(p / cs);
  let sd = u32(params.seed);
  var a = 0.0;
  for (var dy: i32 = -2; dy <= 2; dy = dy + 1) {
    for (var dx: i32 = -2; dx <= 2; dx = dx + 1) {
      let c = base + vec2<f32>(f32(dx), f32(dy));
      let al = cell_alpha(c, cs, dims);
      if (al < 0.5) {
        continue;
      }
      if (params.outline > 0.5) {
        let n = min(min(cell_alpha(c + vec2<f32>(1.0, 0.0), cs, dims), cell_alpha(c - vec2<f32>(1.0, 0.0), cs, dims)),
                    min(cell_alpha(c + vec2<f32>(0.0, 1.0), cs, dims), cell_alpha(c - vec2<f32>(0.0, 1.0), cs, dims)));
        if (n >= 0.5) {
          continue;
        }
      }
      let cu = vec2<u32>(vec2<i32>(c) + vec2<i32>(4096, 4096));
      if (rnd3(cu.x, cu.y, frame * 13u + sd) < params.drop) {
        continue;
      }
      let jx = (rnd3(cu.x, cu.y, frame * 7u + sd + 1u) - 0.5) * 2.0 * params.scatter * cs;
      let jy = (rnd3(cu.x, cu.y, frame * 5u + sd + 2u) - 0.5) * 2.0 * params.scatter * cs;
      let ctr = (c + vec2<f32>(0.5)) * cs + vec2<f32>(jx, jy);
      let d = length(p - ctr);
      let rr = params.radius;
      var v = clamp(rr + 0.75 - d, 0.0, 1.0);
      if (params.ring > 0.5) {
        v = v * clamp(d - (rr - 2.5), 0.0, 1.0);
      }
      a = max(a, v);
    }
  }
  return vec4<f32>(vec3<f32>(params.r, params.g, params.b) * a, a);
}

@fragment
fn fs_main(input: VertexOutput) -> @location(0) vec4<f32> {
  let raw = author_frag(input.tex_coords);
  return vec4<f32>(clamp(raw.rgb, vec3<f32>(0.0), vec3<f32>(raw.a)), raw.a);
}
