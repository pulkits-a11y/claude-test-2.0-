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

fn pcg(v: u32) -> u32 {
  let s = v * 747796405u + 2891336453u;
  let w = ((s >> ((s >> 28u) + 4u)) ^ s) * 277803737u;
  return (w >> 22u) ^ w;
}

fn rnd3(x: u32, y: u32, z: u32) -> f32 {
  return f32(pcg(x ^ pcg(y ^ pcg(z)))) / 4294967295.0;
}

fn luma(c: vec3<f32>) -> f32 {
  return dot(c, vec3<f32>(0.2126, 0.7152, 0.0722));
}

fn overlay_blend(b: vec3<f32>, n: f32) -> vec3<f32> {
  let lo = 2.0 * b * n;
  let hi = vec3<f32>(1.0) - 2.0 * (vec3<f32>(1.0) - b) * (1.0 - n);
  return select(hi, lo, b < vec3<f32>(0.5));
}

// Monochrome film grain: triangular-distributed noise around 0.5, new pattern each 25 fps frame.
fn grain_noise(px: vec2<u32>, frame: u32, seed: u32) -> f32 {
  let a = rnd3(px.x, px.y, frame * 7919u + seed * 104729u + 17u);
  let b = rnd3(px.x + 1013u, px.y + 7u, frame * 6151u + seed * 3571u + 29u);
  return 0.5 * (a + b);
}
