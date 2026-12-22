#!/usr/bin/env python3
"""Generate the default (original) artwork: wallpaper, breathing-wallpaper pulse, login background, avatar, chrome NTP.
No third-party art: iron-dark fog + emerald light + a rune sigil. Usage: make_art.py OUTDIR"""
import sys, math, pathlib
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
W, H = 3840, 1080
RUNES = "ᚠᚢᚦᚨᚱᚲᚷᚹᚺᚾᛁᛃᛇᛈᛉᛊᛏᛒᛖᛗᛚᛜᛞᛟ"
FONT = "/usr/share/fonts/opentype/unifont/unifont_jp.otf"
EM = np.array([78, 224, 143], np.float32)      # emerald (R,G,B)
JADE = np.array([47, 107, 72], np.float32)
IRON = np.array([7, 12, 9], np.float32)


def fog(seed, w, h, octaves=6):
    """Fractal noise in 0..1 (built at low res, upscaled: cheap and smooth)."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32); amp, tot = 1.0, 0.0
    for o in range(octaves):
        gw, gh = 3 * 2 ** o + 2, max(2, (3 * 2 ** o + 2) * h // w + 1)
        acc += amp * cv2.resize(rng.random((gh, gw)).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp; amp *= 0.55
    acc /= tot
    return np.clip((acc - acc.min()) / (acc.max() - acc.min()), 0, 1)


def sigil(img, cx, cy, r, alpha=1.0, seed=3):
    """Rune ring + eight-point star, drawn on an RGBA layer and blended with additive glow."""
    L = Image.new("RGBA", img.shape[1::-1], (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    c = (78, 224, 143, int(255 * alpha)); c2 = (95, 163, 122, int(200 * alpha))
    for rr, wd in ((r, 3), (r * 0.78, 2), (r * 0.62, 1)):
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=c if wd > 1 else c2, width=wd)
    for k in range(8):                                   # star of two squares
        a = math.pi / 4 * k + math.pi / 8
        d.line((cx, cy, cx + r * 0.62 * math.cos(a), cy + r * 0.62 * math.sin(a)), fill=c2, width=1)
    for k in range(8):
        a0, a1 = math.pi / 4 * k, math.pi / 4 * (k + 1)
        p0 = (cx + r * 0.62 * math.cos(a0), cy + r * 0.62 * math.sin(a0)); p1 = (cx + r * 0.62 * math.cos(a1), cy + r * 0.62 * math.sin(a1))
        d.line((*p0, *p1), fill=c, width=2)
        d.line((cx + r * 0.62 * math.cos(a0), cy + r * 0.62 * math.sin(a0), cx + r * 0.62 * math.cos(a0 + math.pi * 0.75),
                cy + r * 0.62 * math.sin(a0 + math.pi * 0.75)), fill=c2, width=1)
    f = ImageFont.truetype(FONT, max(10, int(r * 0.11)))
    n = 24
    for k in range(n):                                   # runes around the ring, upright toward the centre
        a = 2 * math.pi * k / n; g = RUNES[k % len(RUNES)]
        t = Image.new("RGBA", (int(r * 0.2),) * 2, (0, 0, 0, 0)); td = ImageDraw.Draw(t)
        td.text((t.width / 2, t.height / 2), g, font=f, fill=c, anchor="mm")
        t = t.rotate(-math.degrees(a) - 90, resample=Image.BICUBIC)
        rr = r * 0.89
        L.alpha_composite(t, (int(cx + rr * math.cos(a) - t.width / 2), int(cy + rr * math.sin(a) - t.height / 2)))
    a = np.asarray(L).astype(np.float32) / 255
    glow = cv2.GaussianBlur(a[..., 3], (0, 0), r * 0.05)
    lay = a[..., :3] * a[..., 3:] + EM / 255 * glow[..., None] * 0.55
    return np.clip(img + lay * 255, 0, 255)


def wallpaper(gain=1.0, seed=7):
    f1 = fog(seed, W // 4, H // 4); f2 = fog(seed + 1, W // 4, H // 4)
    mist = np.clip((f1 - 0.35) * 1.8, 0, 1) ** 1.6 * (0.35 + 0.65 * f2)
    mist = cv2.resize(mist, (W, H), interpolation=cv2.INTER_CUBIC)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    low = np.clip((yy / H - 0.25) / 0.75, 0, 1) ** 1.3                   # fog rises from the bottom
    img = IRON + (JADE - IRON) * (mist * (0.35 + 0.65 * low) * gain)[..., None]
    for cx in (W * 0.25, W * 0.75):                                      # one glow per monitor, none on the seam
        g = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - H * 0.5) / 360) ** 2))
        img += EM * (g * 0.16 * gain)[..., None]
    img = sigil(img, W * 0.25, H * 0.5, 300, 0.85); img = sigil(img, W * 0.75, H * 0.5, 300, 0.85)
    vig = 1 - 0.55 * (((xx % (W / 2)) - W / 4) / (W / 4)) ** 2 * 0.8      # per-monitor vignette
    img *= vig[..., None]
    noise = np.random.default_rng(1).normal(0, 1.2, img.shape).astype(np.float32)   # kills banding
    return np.clip(img + noise, 0, 255).astype(np.uint8)


def save(rgb, path, q=92):
    Image.fromarray(rgb).save(path, quality=q) if str(path).endswith("jpg") else Image.fromarray(rgb).save(path)


base = wallpaper(1.0); pulse = wallpaper(1.55)
save(base, out / "doom-wallpaper-3840x1080.jpg"); save(pulse, out / "doom-wallpaper-pulse.jpg")
save(np.ascontiguousarray(base[:, 0:1920]), out / "ntp.jpg", 88)   # left monitor, sigil centred
login = base[:, 0:1920].astype(np.float32) * 0.8                          # same 1920x1080 crop style the login screen used
save(np.clip(login, 0, 255).astype(np.uint8), out / "doom-login.jpg", 90)

# avatar 512x512
S = 512
img = np.tile(IRON, (S, S, 1)).astype(np.float32)
yy, xx = np.mgrid[0:S, 0:S].astype(np.float32)
img += EM * (np.exp(-(((xx - S / 2) ** 2 + (yy - S / 2) ** 2) / (2 * 150 ** 2))) * 0.22)[..., None]
img = sigil(img, S / 2, S / 2, 215, 1.0)
save(np.clip(img, 0, 255).astype(np.uint8), out / "doom-avatar.png")
print("ok", sorted(p.name for p in out.iterdir()))
