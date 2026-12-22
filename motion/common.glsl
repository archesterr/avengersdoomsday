// SPDX-License-Identifier: GPL-3.0-or-later
// What every effect gets, on GNOME and on KDE.
//   uv()      0..1 inside the picture, y down        uSize  its size in pixels        uPadding  the empty border around the window (shadow)
//   seen()    0 = window gone, 1 = window there      uTime  seconds since the start   uSeed  random, 0..1
uniform float uOpen, uProgress;
#if defined(KWIN) || defined(KWIN_LEGACY)
#ifdef PLASMA6
#include "colormanagement.glsl"
#endif
uniform sampler2D sampler;
uniform int textureWidth, textureHeight;
uniform float uSeed;
#ifdef KWIN
in vec2 texcoord0;
out vec4 fragColor;
#else
varying vec2 texcoord0;
#define fragColor gl_FragColor
#endif
#define uSize vec2(textureWidth, textureHeight)
#define uPadding 0.0
#define uTime (uProgress * 0.8)
vec2 uv() { return vec2(texcoord0.x, 1.0 - texcoord0.y); }
vec4 window(vec2 p) { vec4 c = texture2D(sampler, vec2(p.x, 1.0 - p.y)); if (c.a > 0.0) c.rgb /= c.a; return c; }
void show(vec4 c) {
  c = clamp(c, 0.0, 1.0); fragColor = vec4(c.rgb * c.a, c.a);
#ifdef PLASMA6
  fragColor = sourceEncodingToNitsInDestinationColorspace(fragColor); fragColor = nitsToDestinationEncoding(fragColor);
#endif
}
#else
uniform sampler2D uTexture;
uniform vec2 uSize;
uniform float uPadding, uSeed, uTime;
vec2 uv() { return vec2(cogl_tex_coord_in[0]); }
vec4 window(vec2 p) { vec4 c = texture2D(uTexture, p); if (c.a > 0.0) c.rgb /= c.a; return c; }
void show(vec4 c) { cogl_color_out = clamp(c, 0.0, 1.0); }
#endif

float seen() { return uOpen > 0.5 ? uProgress : 1.0 - uProgress; }
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}
float clouds(vec2 p) { return noise(p) * 0.55 + noise(p * 2.1 + 7.0) * 0.30 + noise(p * 4.3 + 3.0) * 0.15; }
vec2 turn(vec2 p, float a) { return vec2(p.x * cos(a) - p.y * sin(a), p.x * sin(a) + p.y * cos(a)); }
// 1 inside the window's own rectangle, softly 0 at its edge
float inside(vec2 p) { vec2 e = min(p * uSize - uPadding, (1.0 - p) * uSize - uPadding); return smoothstep(0.0, 6.0, min(e.x, e.y)); }
// colored light over a picture (both not premultiplied)
vec4 light(vec4 c, vec3 col, float k) { k = clamp(k, 0.0, 1.0); float a = c.a + k * (1.0 - c.a); return vec4(a > 0.0 ? mix(c.rgb * c.a, col, k) / a : col, a); }

