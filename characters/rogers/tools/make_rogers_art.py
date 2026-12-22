#!/usr/bin/env python3
"""Generate Steve Rogers' default (original) art: wallpaper, breathing pulse, login background, avatar, new-tab picture.
No third-party art: a night drop through searchlights (left screen), a faceted star in poster colors (right screen).
Usage: make_rogers_art.py OUTDIR   (needs numpy, opencv, cairocffi)"""
import math, pathlib, random, sys
import cairocffi as cairo, cv2, numpy as np

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
W, H = 3840, 1080


def fbm(w, h, seed, base=4, octaves=6, stretch=2.0):
    """Cloud noise 0..1."""
    rng = np.random.default_rng(seed); y = np.zeros((h, w), np.float32); a = 1.0
    for o in range(octaves):
        n = base * 2 ** o; g = rng.random((max(2, int(n)), max(2, int(n * w / h / stretch))), np.float32); y += a * cv2.resize(g, (w, h), interpolation=cv2.INTER_CUBIC); a *= .52
    return (y - y.min()) / (y.max() - y.min())


def draw(w, h, fn):
    """fn(ctx) on a transparent cairo layer -> BGR float, alpha 0..1."""
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h); fn(cairo.Context(s)); a = np.frombuffer(s.get_data(), np.uint8).reshape(h, s.get_stride() // 4, 4)[:, :w].astype(np.float32)
    return a[..., :3], a[..., 3:] / 255


def over(img, layer): rgb, a = layer; return img * (1 - a) + rgb


def glow(layer, *sig):
    s = cv2.resize(layer, None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
    return sum(cv2.resize(cv2.GaussianBlur(s, (0, 0), g / 4), layer.shape[1::-1]) * k for g, k in sig)


NAVY, DEEP, RED, CREAM = (62, 38, 22), (34, 20, 11), (58, 48, 158), (196, 220, 232)      # BGR


def rgb(c, k=1.0): return tuple(min(1.0, v * k / 255) for v in c)                     # BGR numbers go to cairo as they are: its bytes are BGR too


def star_points(cx, cy, R, r=.40):
    return [(cx + (R if i % 2 == 0 else R * r) * math.sin(i * math.pi / 5), cy - (R if i % 2 == 0 else R * r) * math.cos(i * math.pi / 5)) for i in range(10)]


def src(ctx, c, k=1.0, a=1.0): b, g, r = rgb(c, k); ctx.set_source_rgba(r, g, b, a)


def star(ctx, cx, cy, R):
    """Five points, ten facets, lit from the upper left."""
    P = star_points(cx, cy, R)
    for i in range(10):
        a, b = P[i], P[(i + 1) % 10]; mx, my = (a[0] + b[0]) / 2 - cx, (a[1] + b[1]) / 2 - cy; n = math.hypot(mx, my); side = 1 if i % 2 == 0 else -1
        k = .74 + .20 * (-.6 * mx - .8 * my) / n + .15 * side * (1 if mx < 0 else -1) * -1
        g = cairo.LinearGradient(cx, cy, *(a if i % 2 == 0 else b)); lo, hi = rgb(CREAM, k * .86), rgb(CREAM, k * 1.06); g.add_color_stop_rgb(0, *lo[::-1]); g.add_color_stop_rgb(1, *hi[::-1])
        ctx.set_source(g); ctx.move_to(cx, cy); ctx.line_to(*a); ctx.line_to(*b); ctx.close_path(); ctx.fill_preserve(); ctx.set_line_width(1); ctx.stroke()


def rays(ctx, cx, cy, n=36):
    for i in range(n):
        a = 2 * math.pi * i / n; b = a + math.pi / n; src(ctx, NAVY, 1.45, .55); ctx.move_to(cx, cy); ctx.line_to(cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)); ctx.line_to(cx + 2600 * math.cos(b), cy + 2600 * math.sin(b)); ctx.close_path(); ctx.fill()


def ribbons(ctx):
    """Red and cream stripes flowing along the bottom of both screens."""
    f = lambda x, i: 905 + i * 36 + (58 - i * 5) * math.sin(x / 430 + .5) + 22 * math.sin(x / 190 + 1)
    for i in range(6):
        src(ctx, RED if i % 2 == 0 else CREAM, 1 - .05 * i if i % 2 == 0 else .80 - .05 * i); ctx.move_to(-5, f(-5, i))
        for x in range(0, W + 20, 16): ctx.line_to(x, f(x, i))
        for x in range(W + 16, -20, -16): ctx.line_to(x, f(x, i + 1) + 1 if i < 5 else H + 5)
        ctx.close_path(); ctx.fill()


def plane(ctx, x, y, s, k):
    """A plain twin-engine transport seen from the side."""
    ctx.save(); ctx.translate(x, y); ctx.scale(s, s); ctx.rotate(-.05); src(ctx, (104, 88, 76), k)
    ctx.move_to(-100, -4); ctx.curve_to(-60, -17, 40, -21, 78, -13); ctx.curve_to(100, -8, 104, 2, 92, 7); ctx.curve_to(40, 15, -40, 12, -100, 2); ctx.close_path(); ctx.fill()
    ctx.move_to(-100, -3); ctx.line_to(-112, -44); ctx.line_to(-92, -44); ctx.curve_to(-84, -30, -74, -16, -62, -12); ctx.close_path(); ctx.fill()
    ctx.move_to(34, 2); ctx.line_to(-30, 30); ctx.line_to(-46, 30); ctx.line_to(-10, 0); ctx.close_path(); ctx.fill(); ctx.rectangle(8, 6, 40, 11); ctx.fill(); ctx.set_line_width(2.4); ctx.move_to(50, -10); ctx.line_to(50, 32); ctx.stroke()
    src(ctx, (120, 190, 225), .8); [ctx.rectangle(-44 + 17 * i, -10, 7, 5) for i in range(6)]; ctx.fill(); ctx.restore()


def chute(ctx, x, y, s, sway):
    ctx.save(); ctx.translate(x, y); ctx.rotate(sway); ctx.scale(s, s)
    for i in range(5):
        a, b = -40 + 16 * i, -24 + 16 * i; src(ctx, CREAM, .92 - .09 * i); ctx.move_to(a, 0); ctx.curve_to(a * .92, -30, a * .35, -44, 0, -44); ctx.curve_to(b * .35, -44, b * .92, -30, b, 0); ctx.curve_to((a + b) / 2 + 3, -6, (a + b) / 2 - 3, -6, a, 0); ctx.close_path(); ctx.fill()
    src(ctx, CREAM, .6); ctx.set_line_width(.8); [(ctx.move_to(a, 0), ctx.line_to(0, 50)) for a in (-40, -24, -8, 8, 24, 40)]; ctx.stroke(); src(ctx, (30, 22, 18)); ctx.arc(0, 50, 4.5, 0, 7); ctx.fill(); ctx.set_line_width(9); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.move_to(0, 58); ctx.line_to(0, 68); ctx.stroke(); ctx.set_line_width(4); ctx.move_to(-2, 70); ctx.line_to(-4, 84); ctx.move_to(2, 70); ctx.line_to(5, 83); ctx.stroke(); ctx.restore()


def beam(ctx, x, y, a, spread, k):
    g = cairo.LinearGradient(x, y, x + 1100 * math.sin(a), y - 1100 * math.cos(a)); c = rgb((170, 205, 225)); g.add_color_stop_rgba(0, *c[::-1], .42 * k); g.add_color_stop_rgba(1, *c[::-1], 0); ctx.set_source(g)
    ctx.move_to(x - 7, y); ctx.line_to(x + 1300 * math.sin(a - spread), y - 1300 * math.cos(a - spread)); ctx.line_to(x + 1300 * math.sin(a + spread), y - 1300 * math.cos(a + spread)); ctx.line_to(x + 7, y); ctx.close_path(); ctx.fill()


def wallpaper(gain=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = yy / H; right = np.clip((xx - 1800) / 240, 0, 1); right = right * right * (3 - 2 * right); CX, CY = 2880, 455
    img = np.array(DEEP, np.float32) + (np.array(NAVY, np.float32) * 1.25 - np.array(DEEP, np.float32)) * (v ** 1.2)[..., None]
    rng = np.random.default_rng(6)
    for _ in range(420): x, y, m = rng.integers(0, 1900), rng.integers(0, 700), rng.random() ** 4; cv2.circle(img, (int(x), int(y)), 1 if m < .6 else 2, (90 + 130 * m, 90 + 130 * m, 80 + 130 * m), -1, cv2.LINE_AA)
    # left: searchlights through broken cloud
    n = fbm(W, H, 9, 4, 6, 3.0); cloud = np.clip(n * 1.9 - .95, 0, 1) * np.exp(-((v - .42) / .30) ** 2) * (1 - right)
    L, _ = draw(W, H, lambda c: [beam(c, x, 1010, a, s, gain) for x, a, s in ((330, .42, .045), (860, -.36, .05), (1310, .16, .04), (1640, -.52, .045))]); L *= (1 - right)[..., None]
    img += L * (.8 + 1.5 * cloud[..., None]); img = img * (1 - .55 * cloud[..., None]) + np.array([112, 88, 70], np.float32) * (cloud * (.35 + .5 * n))[..., None]
    def drop(c):
        for x, y, s, k in ((1430, 210, 1.35, 1.0), (1090, 135, .95, .85), (1700, 120, .72, .75)): plane(c, x, y, s, k)
        for x, y, s, w in ((1180, 330, .62, .1), (1010, 420, .85, -.12), (800, 480, 1.05, .08), (560, 600, 1.45, -.10), (330, 470, .9, .13), (690, 300, .5, -.05), (1330, 560, 1.1, .06)): chute(c, x, y, s, w)
    img = over(img, draw(W, H, drop))
    # right: the star on a sunburst
    R, a = draw(W, H, lambda c: (src(c, NAVY), c.paint(), rays(c, CX, CY))); d = np.hypot(xx - CX, yy - CY); fall = (.55 + .85 * np.exp(-(d / 620) ** 2))[..., None]; img = img * (1 - right[..., None]) + R * fall * right[..., None]
    S, a = draw(W, H, lambda c: star(c, CX, CY + 20, 370)); shadow = np.roll(cv2.resize(cv2.GaussianBlur(cv2.resize(a, None, fx=.25, fy=.25), (0, 0), 7), (W, H)), (22, 14), (0, 1))[..., None]
    halo = glow(S, (120, .55 * gain)) * np.array([.80, .9, 1.0], np.float32); img = img * (1 - .55 * shadow) + halo; img = img * (1 - a) + S
    rib = draw(W, H, ribbons); sh = np.roll(cv2.resize(cv2.GaussianBlur(cv2.resize(rib[1], None, fx=.25, fy=.25), (0, 0), 6), (W, H)), -10, 0)[..., None]; img = img * (1 - .5 * sh); fold = (.80 + .20 * np.cos(xx / 430 + .5) + .08 * np.cos(xx / 95 + yy / 60))[..., None]; img = img * (1 - rib[1]) + rib[0] * fold
    vig = 1 - .38 * (np.abs((xx % (W / 2)) - W / 4) / (W / 4)) ** 3; paper = 1 + (fbm(W, H, 31, 60, 4, 1.0) - .5) * .10
    img = img * (vig * paper)[..., None] + np.random.default_rng(1).normal(0, 2.4, (H, W, 1)); return np.clip(img, 0, 255).astype(np.uint8)


def avatar(S=512):
    R, _ = draw(S, S, lambda c: (src(c, NAVY), c.paint(), rays(c, S / 2, S / 2, 24))); yy, xx = np.mgrid[0:S, 0:S]; img = R * (1.15 - .55 * np.hypot(xx - S / 2, yy - S / 2) / (S / 2))[..., None]
    def f(c):
        src(c, RED); c.rectangle(0, S * .80, S, S * .07); c.rectangle(0, S * .93, S, S * .07); c.fill(); src(c, CREAM, .85); c.rectangle(0, S * .87, S, S * .06); c.fill(); star(c, S / 2, S * .46, S * .37)
    return np.clip(over(img, draw(S, S, f)), 0, 255).astype(np.uint8)


def save(name, img, q=92): cv2.imwrite(str(out / name), img, [cv2.IMWRITE_JPEG_QUALITY, q])
K = "rogers"
base, pulse = wallpaper(1.0), wallpaper(1.3)
save(f"{K}-wallpaper-3840x1080.jpg", base); save(f"{K}-wallpaper-pulse.jpg", pulse); save(f"{K}-wallpaper-single.jpg", base[:, 1920:]); save(f"{K}-wallpaper-pulse-single.jpg", pulse[:, 1920:])
save("ntp.jpg", base[:, :1920], 88); save(f"{K}-login.jpg", (base[:, 1920:] * .75).astype(np.uint8), 90); cv2.imwrite(str(out / f"{K}-avatar.png"), avatar()); print("ok")
