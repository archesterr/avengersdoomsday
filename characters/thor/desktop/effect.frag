// Thor: lightning strikes, and the window opens out of the bolt.   duration: 650
float zig(float y, float s) { float x = 0.0, a = 0.060, f = 5.0; for (int i = 0; i < 4; i++) { x += (abs(fract(y * f + s * 7.3 + float(i) * 0.37) - 0.5) * 2.0 - 0.5) * a; a *= 0.52; f *= 2.3; } return x; }
void main() {
  vec2 p = uv(); float v = seen(), asp = uSize.x / uSize.y, s = floor(uSeed * 50.0) + floor(uTime * 14.0) * 0.61, x = 0.5 + zig(p.y, floor(uSeed * 50.0)) + (p.y - 0.5) * 0.10;
  float open_ = pow(smoothstep(0.16, 1.0, v), 1.5) * 0.66, d = abs(p.x - x), jag = (noise(vec2(p.y * uSize.y / 16.0, s * 5.0)) - 0.5) * 0.05 * smoothstep(0.0, 0.1, open_), w = open_ + jag;
  vec4 c = window(p); c.a *= 1.0 - smoothstep(w - 0.004, w, d);
  float near = 1.0 - smoothstep(0.0, 0.16, w - d); c.rgb = mix(c.rgb, vec3(0.62, 0.82, 1.0), near * near * 0.75 * (1.0 - smoothstep(0.75, 1.0, v)));
  float fade = 1.0 - smoothstep(0.80, 1.0, v), strike = smoothstep(0.0, 0.10, v), edge = abs(d - w) * asp * 90.0;
  float core = exp(-edge * edge * 0.55), glow = exp(-edge * 0.42), fall = step(p.y, strike * 1.05);
  c = light(c, vec3(0.36, 0.62, 1.0), glow * 0.75 * fade * fall * inside(p)); c = light(c, vec3(0.96, 0.99, 1.0), core * fade * fall * inside(p));
  float y2 = p.y * 3.0 + s, arc = abs(p.x - x - sign(p.x - x) * (w * (0.35 + 0.65 * noise(vec2(y2 * 6.0, s))))) * asp * 160.0;             // little arcs crawl over the glass
  c = light(c, vec3(0.80, 0.92, 1.0), exp(-arc * arc) * step(0.62, noise(vec2(y2 * 2.0, s * 3.0))) * fade * step(0.04, w) * step(d, w) * inside(p));
  show(light(c, vec3(0.75, 0.88, 1.0), 0.60 * exp(-abs(p.x - x) * 3.2) * smoothstep(0.08, 0.16, v) * (1.0 - smoothstep(0.16, 0.34, v)) * inside(p)));                       // the flash
}
