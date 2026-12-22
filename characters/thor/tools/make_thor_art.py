#!/usr/bin/env python3
"""Generate Thor's default (original) art: wallpaper, breathing pulse, login background, avatar, new-tab picture.
No third-party art: northern lights over an old tree (left screen), a thunderstorm on the peaks (right screen).
Usage: make_thor_art.py OUTDIR   (needs numpy, opencv, cairocffi)"""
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


def bolt(rnd, x0, y0, x1, y1, rough=.22, depth=7):
    p = [(x0, y0), (x1, y1)]
    for _ in range(depth):
        q = [p[0]]
        for a, b in zip(p, p[1:]): d = math.hypot(b[0] - a[0], b[1] - a[1]); q += [((a[0] + b[0]) / 2 + rnd.uniform(-1, 1) * d * rough, (a[1] + b[1]) / 2 + rnd.uniform(-1, 1) * d * rough * .35), b]
        p = q
    return p


def bolts(ctx, rnd, x0, y0, x1, y1, width):
    ctx.set_line_join(cairo.LINE_JOIN_ROUND); ctx.set_line_cap(cairo.LINE_CAP_ROUND); main = bolt(rnd, x0, y0, x1, y1)
    def stroke(p, w0, w1, a):
        for i, (u, v) in enumerate(zip(p, p[1:])): ctx.set_line_width(w0 + (w1 - w0) * i / len(p)); ctx.set_source_rgba(1.0, .97, .93, a); ctx.move_to(*u); ctx.line_to(*v); ctx.stroke()
    stroke(main, width, width * .55, 1)
    for _ in range(9):
        i = rnd.randrange(8, len(main) - 20); a = rnd.uniform(.25, 1.0) * rnd.choice((-1, 1)); L = rnd.uniform(90, 330); s = main[i]
        b = bolt(rnd, s[0], s[1], s[0] + L * math.sin(a), s[1] + L * math.cos(a), depth=5); stroke(b, width * .42, .6, .85)
        if L > 200: j = rnd.randrange(6, 24); e = b[j]; stroke(bolt(rnd, e[0], e[1], e[0] - L * .4 * math.sin(a), e[1] + L * .45, depth=4), 1.4, .5, .7)


def ridge(seed, base, amp, rough):
    rnd = random.Random(seed); n = 4097; y = np.zeros(n); step = n - 1; y[0] = y[-1] = 0; a = 1.0
    while step > 1:
        for i in range(step // 2, n, step): y[i] = (y[i - step // 2] + y[i + step // 2]) / 2 + rnd.uniform(-1, 1) * a
        step //= 2; a *= rough
    y = np.interp(np.linspace(0, n - 1, W), np.arange(n), y); return base - (y - y.min()) / (y.max() - y.min()) * amp


def mountains(img, line, col, snow, haze):
    yy = np.arange(H, dtype=np.float32)[:, None]; d = yy - line[None]; m = np.clip(d + .5, 0, 1); tex = fbm(W, H, int(line[0]) % 97, 20, 5, 1.0); slope = cv2.GaussianBlur(np.gradient(line).astype(np.float32)[None], (0, 0), 16)
    cap = np.clip(1 - d / (70 + 150 * tex), 0, 1) * (tex > .43) * np.clip(1.1 - (line[None] - line.min()) / 260, 0, 1); lit = .55 + .45 * np.clip(-slope, -1, 1)
    c = np.array(col, np.float32)[None, None] * (.7 + .6 * tex[..., None]) + np.array(snow, np.float32)[None, None] * (cap * lit)[..., None] + np.array(haze, np.float32)[None, None] * np.clip(d / 420, 0, 1)[..., None]
    return img * (1 - m[..., None]) + c * m[..., None]


def tree(ctx, x, y, size, seed=5):
    """One old, wide tree, roots and all."""
    rnd = random.Random(seed); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.set_source_rgb(.035, .025, .018)
    def limb(x, y, a, L, w):
        if w < .7: return
        steps = 5
        for _ in range(steps):
            a += rnd.uniform(-.10, .10); nx, ny = x + L / steps * math.sin(a), y - L / steps * math.cos(a); ctx.set_line_width(w); ctx.move_to(x, y); ctx.line_to(nx, ny); ctx.stroke(); x, y = nx, ny; w *= .965
        n = 3 if w > 9 else 2
        for i in range(n): limb(x, y, a * .94 + (i - (n - 1) / 2) * rnd.uniform(.46, .78) + rnd.uniform(-.1, .1), L * rnd.uniform(.72, .86), w * (.70 if n == 2 else .62))
    limb(x, y, 0, size * .30, size * .125)
    for a in (-1, -.62, .55, 1):                                 # roots
        ctx.set_line_width(size * .05); ctx.move_to(x + 20 * a, y - 50); ctx.curve_to(x + 60 * a, y - 8, x + 120 * a, y + 4, x + 175 * a, y + 26); ctx.stroke()


def wallpaper(gain=1.0):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); v = yy / H; right = 1 / (1 + np.exp(-(xx - W * .5) / 130))
    top, low = np.array([30, 15, 9], np.float32), np.array([78, 48, 26], np.float32); img = top + (low - top) * (v ** 1.4)[..., None]
    rng = np.random.default_rng(2)                               # stars, thinning out to the right
    for _ in range(1100):
        x, y, m = rng.integers(0, W), rng.integers(0, int(H * .75)), rng.random() ** 5
        if rng.random() > right[0, x] * 1.3: cv2.circle(img, (int(x), int(y)), 1 if m < .5 else 2, tuple(float(q) for q in (90 + 165 * m, 80 + 160 * m, 70 + 150 * m)), -1, cv2.LINE_AA)
    # northern lights: a few hanging curtains
    au = np.zeros((H, W, 3), np.float32); rays = cv2.GaussianBlur(cv2.resize(np.random.default_rng(5).random((1, 420), np.float32), (W, 1), interpolation=cv2.INTER_CUBIC), (0, 0), 3)[0]
    for k, (y0, amp, h, c1, c2, s) in enumerate(((560, 90, 420, (170, 230, 70), (220, 90, 120), 1.0), (430, 70, 330, (210, 220, 60), (230, 100, 90), .7), (660, 50, 300, (150, 210, 90), (200, 120, 70), .55))):
        x = np.arange(W, dtype=np.float32); base = y0 + amp * np.sin(x / 260 + k * 1.7) + amp * .5 * np.sin(x / 97 + k) + .35 * amp * np.sin(x / 41 + 2 * k); d = (base[None] - yy) / h
        body = np.where(d > 0, np.exp(-d * 2.6) * (1 - np.exp(-d * 26)), np.exp(d * 26) * 0) * (.35 + .9 * rays[None]) * (.55 + .45 * np.sin(x / 330 + k * 2.2))[None] ** 2
        au += s * body[..., None] * (np.array(c1, np.float32) * np.clip(1 - d * 1.2, 0, 1)[..., None] + np.array(c2, np.float32) * np.clip(d * 1.2, 0, 1)[..., None])
    img += (au + glow(au, (40, .5))) * (1 - right)[..., None] * (.95 * gain)
    # the storm
    c1, c2 = fbm(W, H, 11, 3, 7, 1.7), fbm(W, H, 23, 6, 6, 1.4); cl = np.clip(c1 * 1.25 + c2 * .5 - .28 - v * .85, 0, 1); rnd = random.Random(21)
    strikes = ((2905, 150, 2790, 742, 7.5), (3420, 110, 3505, 700, 5.0), (2360, 160, 2440, 760, 3.6))
    lit = sum(k * np.exp(-(((xx - x) / 420) ** 2 + ((yy - y - 60) / 230) ** 2)) for x, y, _, _, k in strikes) / 7.5
    shade = (.30 + .95 * c2 * c1 + 1.25 * lit * (.35 + c1) * gain)[..., None]; img = img * (1 - (cl * right)[..., None]) + np.array([118, 84, 60], np.float32) * shade * (cl * right)[..., None]
    img += np.array([120, 84, 52], np.float32) * (lit * right * .45 * gain)[..., None]
    layer, _ = draw(W, H, lambda c: [bolts(c, rnd, *s) for s in strikes])
    far, near, front = ridge(3, 850, 300, .56), ridge(8, 960, 250, .55), ridge(12, 1085, 120, .5)
    img = mountains(img, far, (52, 36, 24), (120, 100, 84), (34, 24, 14)); add = layer + glow(layer, (14, 1.1), (60, 1.6), (190, 1.5)) * np.array([1.0, .72, .46], np.float32) * gain
    img += add * (yy < far[None] + 6)[..., None] + glow(layer, (170, 1.2)) * np.array([1.0, .7, .45], np.float32) * (yy >= far[None] + 6)[..., None] * .5 * gain
    img = mountains(img, near, (30, 20, 13), (74, 60, 50), (16, 11, 7)); img = mountains(img, front, (13, 9, 6), (10, 8, 6), (5, 3, 2))
    y0 = float(front[960]) + 26; img = over(img, draw(W, H, lambda c: tree(c, 960, y0, 620)))
    vig = 1 - .32 * (np.abs((xx % (W / 2)) - W / 4) / (W / 4)) ** 3; img = img * vig[..., None] + np.random.default_rng(1).normal(0, 1.6, (H, W, 1))
    return np.clip(img, 0, 255).astype(np.uint8)


def avatar(S=512):
    n = fbm(S, S, 4, 4, 6, 1.0); yy, xx = np.mgrid[0:S, 0:S].astype(np.float32); r = np.hypot(xx - S / 2, yy - S / 2) / (S / 2)
    img = np.array([58, 36, 20], np.float32) * (.45 + 1.3 * n * (1 - .5 * r))[..., None]
    P = [(.60, .10), (.30, .55), (.47, .55), (.38, .92), (.72, .42), (.53, .42), (.70, .10)]
    def shape(c): c.set_source_rgb(1, .93, .86); c.move_to(*(q * S for q in P[0])); [c.line_to(x * S, y * S) for x, y in P[1:]]; c.close_path(); c.fill()
    L, _ = draw(S, S, shape); img += L + glow(L, (16, .8), (60, .8)) * np.array([1, .72, .46], np.float32)
    ring, a = draw(S, S, lambda c: (c.set_source_rgb(.36, .75, .92), c.set_line_width(7), c.arc(S / 2, S / 2, S * .462, 0, 7), c.stroke())); img = img * (1 - a) + ring[..., ::-1][..., ::-1]
    return np.clip(img, 0, 255).astype(np.uint8)


def save(name, img, q=92): cv2.imwrite(str(out / name), img, [cv2.IMWRITE_JPEG_QUALITY, q])
K = "thor"
base, pulse = wallpaper(1.0), wallpaper(1.35)
save(f"{K}-wallpaper-3840x1080.jpg", base); save(f"{K}-wallpaper-pulse.jpg", pulse); save(f"{K}-wallpaper-single.jpg", base[:, 1920:]); save(f"{K}-wallpaper-pulse-single.jpg", pulse[:, 1920:])
save("ntp.jpg", base[:, :1920], 88); save(f"{K}-login.jpg", (base[:, 1920:] * .75).astype(np.uint8), 90); cv2.imwrite(str(out / f"{K}-avatar.png"), avatar()); print("ok")
