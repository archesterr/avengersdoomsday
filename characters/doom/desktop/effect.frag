// Doom: the window burns up out of emerald hellfire, and burns down again.   duration: 800
void main() {
  vec2 p = uv(); vec2 q = p * uSize / 90.0; float v = seen();
  float n = clouds(vec2(q.x * 1.3, q.y * 0.9 + uTime * 5.0) + uSeed * 40.0);
  float tongue = clouds(vec2(q.x * 0.8 + uSeed * 9.0, uTime * 3.0)) - 0.45;
  float d = p.y - mix(1.18, -0.42, v) + (n - 0.5) * 0.16 + tongue * 0.22;          // below 0: not there yet, above: window
  vec4 c = window(p); c.a *= smoothstep(-0.005, 0.02, d);
  c.rgb *= mix(0.10, 1.0, smoothstep(0.0, 0.16, d));                                // charred next to the fire
  float f = smoothstep(-0.34, 0.0, d) * (1.0 - smoothstep(0.0, 0.05, d)); f *= smoothstep(0.25, 0.75, n + f * 0.55);
  vec3 col = mix(vec3(0.02, 0.28, 0.13), vec3(0.25, 0.92, 0.52), smoothstep(0.1, 0.6, f)); col = mix(col, vec3(0.90, 1.0, 0.93), smoothstep(0.65, 1.0, f));
  c = light(c, col, f * 1.25 * inside(p));
  vec2 g = floor(p * uSize / 5.0 + vec2(0.0, uTime * 70.0)); float s = step(0.992, hash(g + floor(uSeed * 99.0))) * smoothstep(-0.55, -0.12, d) * (1.0 - smoothstep(-0.12, 0.0, d));
  show(light(c, vec3(0.6, 1.0, 0.78), s * inside(p)));                              // sparks
}
