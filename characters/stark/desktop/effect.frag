// Stark: hexagonal armor plates lock into place from the middle, their seams still hot.   duration: 750
void main() {
  vec2 p = uv(), px = (p - 0.5) * uSize; float v = seen(), R = clamp(uSize.x / 13.0, 44.0, 96.0);
  vec2 s = vec2(1.7320508, 1.0) * R, a = mod(px + s * 0.5, s) - s * 0.5, b = mod(px, s) - s * 0.5, h = dot(a, a) < dot(b, b) ? a : b, id = px - h; h = abs(h);
  float e = max(h.y, dot(h, vec2(0.8660254, 0.5))) / (R * 0.5);                     // 0 middle of a plate, 1 its seam
  float wait = length(id / uSize) * 1.05 + hash(floor(id / R * 2.0 + 0.5) + uSeed) * 0.16, k = clamp((v * 1.42 - wait) / 0.30, 0.0, 1.0);
  float grow = 1.0 - pow(1.0 - clamp(k * 1.7, 0.0, 1.0), 3.0), plate = 1.0 - smoothstep(grow - 0.05, grow, e);
  vec4 c = window(p); float cool = smoothstep(0.45, 1.0, k), shade = 0.62 + 0.5 * (0.5 - (px.y - id.y) / R);
  vec3 metal = mix(vec3(0.62, 0.08, 0.12), vec3(0.94, 0.70, 0.24), smoothstep(0.80, 0.84, e)) * shade;
  vec4 o = vec4(mix(metal, c.rgb, cool), mix(1.0, c.a, max(cool, 1.0 - inside(p))) * plate * mix(inside(p), 1.0, cool) * step(0.001, k));
  if (k >= 1.0) o = c;
  float seam = smoothstep(0.88, 0.97, e) * smoothstep(0.0, 0.25, k) * (1.0 - smoothstep(0.55, 1.0, k));
  o = light(o, vec3(0.55, 0.88, 1.0), seam * 0.95 * inside(p) * plate);
  show(o);
}
