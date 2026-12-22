// Steve Rogers: a turning star opens on the window, with a cream, a red and a blue edge.   duration: 650
float star(vec2 p, float r) {                                                        // distance to a five-pointed star, below 0 inside
  const vec2 k1 = vec2(0.809016994, -0.587785252), k2 = vec2(-0.809016994, -0.587785252);
  p.x = abs(p.x); p -= 2.0 * max(dot(k1, p), 0.0) * k1; p -= 2.0 * max(dot(k2, p), 0.0) * k2; p.x = abs(p.x); p.y -= r;
  vec2 ba = 0.40 * vec2(-k1.y, k1.x) - vec2(0.0, 1.0); float h = clamp(dot(p, ba) / dot(ba, ba), 0.0, r); return length(p - ba * h) * sign(p.y * ba.x - p.x * ba.y);
}
void main() {
  vec2 p = uv(), px = (p - 0.5) * uSize; float v = seen(), full = length(uSize) * 1.32, e = v * v * (3.0 - 2.0 * v), r = full * pow(e, 1.35);
  px.y = -px.y; float d = star(turn(px, (1.0 - e) * 1.9), r), w = min(max(9.0, min(uSize.x, uSize.y) * 0.030), r * 0.13 + 0.5);
  vec4 c = window(p); float k = inside(p); vec4 o = vec4(c.rgb, c.a * (1.0 - smoothstep(-1.5, 0.0, d)));
  o.rgb = mix(o.rgb, o.rgb * 0.45, exp(-max(0.0, -d) / (w * 1.6)) * step(d, 0.0) * (1.0 - smoothstep(0.85, 1.0, v)));                            // the star's edge throws a shadow
  vec3 col = d < w ? vec3(0.94, 0.90, 0.82) : d < 2.4 * w ? vec3(0.72, 0.16, 0.20) : vec3(0.10, 0.17, 0.34); float cloth = 0.92 + 0.08 * noise(px * 0.35);
  float band = smoothstep(-1.0, 0.5, d) * (1.0 - smoothstep(3.6 * w - 1.5, 3.6 * w, d)); show(light(o, col * cloth, band * k * smoothstep(0.0, 0.03, v)));
}
