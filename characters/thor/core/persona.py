"""Thor: names, voice, colors and scenes for toolkit.py."""
import math
from toolkit import Px, mix, pace, rnd, still

ID, THEME, FULL, CMD, CMDS, MARK, TITLE = "thor", "Thor", "Thor", "thor", ("thor",), "↯", "T H O R   O D I N S O N"
MAIN, PALE, TEXT, ACC, DEEP, HOT = (111, 183, 255), (214, 226, 242), (195, 205, 219), (236, 192, 92), (74, 134, 208), (240, 248, 255)
GOOD, WARN, BAD, DIM, LINE, SPACE = (134, 214, 190), (236, 192, 92), (232, 98, 112), (104, 118, 144), (36, 46, 68), (7, 10, 18)
ROCK, RAINBOW = (40, 50, 70), [(222, 72, 86), (236, 138, 66), (242, 206, 92), (104, 204, 136), (94, 180, 250), (118, 116, 230), (182, 108, 220)]
DUST = "↯·╱╲'"
NAMES = {"status": "asgard", "top": "valhalla", "disk": "yggdrasil", "logs": "runes", "services": "guards", "net": "ravens", "ports": "heimdall", "check": "lightning", "ping": "bifrost", "dns": "mimir", "web": "odin",
         "listen": "horn", "serve": "feast", "kill": "hammer", "clean": "ragnarok", "updates": "forge", "containers": "barrels", "k8s": "realms"}
VOICE = {"logs": ("The runes tell of peace.", "The runes speak."), "services": ("Every guard stands watch.", "A guard has fallen."), "ports": ("No stranger can pass.", "The watchman sees open gates."), "check": ("The storm found a way in.", "The storm found no way in."),
         "ping": ("The bridge is steady.", "The bridge trembles."), "dns": ("The well of wisdom answers.", "The well is silent."), "web": ("The all-seeing eye is content.", "The eye sees trouble."), "listen": ("The horn is silent.", ""), "serve": ("The feast is over.", ""),
         "kill": ("One blow was enough.", "It still stands."), "clean": ("The old world ends, a lighter one begins.", ""), "updates": ("The forge is cold: nothing to make.", "New weapons wait. Take these first."), "containers": ("Every barrel is sound.", "A barrel is leaking."), "k8s": ("All realms at peace.", "War in the realms.")}
QUIPS = ["Lift with your knees. And your worthiness.", "A storm is only weather with ambition.", "Another! And this time, with tests.", "Thunder first. Questions in the retrospective.", "Even gods read the changelog.", "He who deploys on Friday feasts on Saturday. Alone.",
         "The bridge is only as strong as its health checks.", "Glory fades. Backups remain.", "Verily, the logs do not lie.", "Not every problem is a nail. Most are DNS.", "I have fought giants. YAML was worse.", "Raise your cup: production still stands."]
NOTFOUND = ["No such word is known in the nine realms: '{}'.", "'{}'? The ravens found nothing.", "'{}' is not worthy. Or not installed."]
FAILED = ["The command has fallen in battle.", "That strike missed its mark.", "The storm turned on its caller.", "Defeat. But only for now."]
DONE = ["Victory!", "It is done. Raise a cup.", "The realm is grateful."]
PRE = [(("git push",), "Your work rides the bridge to the far realm."), (("ssh ",), "Opening the bridge."), (("kubectl delete", "rm -rf", "rm -fr"), "Such power is not to be swung lightly.")]
GREET = ["You keep late watch, friend.", "Good morning, friend.", "Good day, friend.", "Good evening, friend."]
GOODBYE = ["Until the next storm.", "The bridge closes behind you.", "Rest well. The ravens keep watch."]
HELLO, TIMEUP, WIN, LOSS, QUIET = "Well met, friend.", "The hour strikes.", "Victory", "Defeat", ("The thunder rests.", "The thunder returns.")


def reveal(x, y, w, h): z = w * .5 + math.sin(y * 1.7) * 3 + (y % 3) * 2; return .08 + .85 * abs(x - z) / max(1, w) * 1.5 + .05 * rnd(x + y * 31)   # out from a bolt down the middle


def bolt(p, x, y0, x1, y1, seed, k=1.0, fork=True):
    n = max(2, int((y1 - y0) / 2)); px, py = x, y0
    for i in range(1, n + 1):
        f = i / n; nx = x + (x1 - x) * f + (rnd(seed + i * 1.7) - .5) * 5 * (f < .98); ny = y0 + (y1 - y0) * f; p.line(px - 1, py, nx - 1, ny, MAIN, .35 * k); p.line(px + 1, py, nx + 1, ny, MAIN, .35 * k); p.line(px, py, nx, ny, HOT, k)
        if fork and rnd(seed + i * 3.3) > .72: s = 1 if rnd(seed + i) > .5 else -1; p.line(nx, ny, nx + s * 5, ny + 4, MAIN, .7 * k); p.line(nx + s * 5, ny + 4, nx + s * 7, ny + 8, MAIN, .4 * k)
        px, py = nx, ny


def emblem(p):
    """A bolt in a ring."""
    p.ring(10.5, 10.5, 10, DEEP); p.glow(10.5, 10.5, 10, MAIN, .30); p.poly([(13, 1), (5, 12), (10, 12), (7, 20), (16, 9), (11.5, 9), (15, 1)], HOT); p.line(13, 1, 5, 12, MAIN); p.line(10, 12, 7, 20, MAIN)


@still
def night(p, w, h, k):
    for y in range(h):
        for x in range(w): p.dot(x, y, mix(SPACE, (20, 32, 58), y / h))
    for i in range(w // 2): p.dot(rnd(i) * w, rnd(i + .3) * h * .7, PALE, .15 + .5 * rnd(i + .7) ** 3)
    if k:                                                                                  # peaks
        for x in range(w):
            y = h * (.80 - .10 * abs(math.sin(x * .07 + k)) - .06 * abs(math.sin(x * .19 + k * 2)))
            for yy in range(int(y), h): p.dot(x, yy, mix((88, 104, 134), (12, 17, 27), min(1, (yy - y) / 3)))


def aurora(p, t, k):
    for x in range(p.w):
        b = p.h * (.42 + .10 * math.sin(x * .05 + t * .3) + .06 * math.sin(x * .13 - t * .5)); n = p.h * .36; a = (.35 + .65 * rnd(x // 2 * .37)) * k * (.55 + .45 * math.sin(x * .03 + t * .4))
        for j in range(int(n)): p.dot(x, b - j, mix((92, 232, 176), (150, 96, 220), j / n), a * (1 - j / n) * min(1, j / 2 + .3) * .6)


def status(w, h, t, d):
    """The golden city: a tower per core, as high as its load. Memory is the northern light."""
    p = night(w, h, 0); aurora(p, t, .25 + .95 * d["mem"]); c = d["cores"][:max(4, w // 5)] or [0]; n = len(c); g = max(3, min(14, w * .62 / n)); x0 = (w - g * n) / 2; b = h - 6; o = sorted(range(n), key=lambda i: abs(i - (n - 1) / 2))
    p.poly([(x0 - 6, b), (w - x0 + 6, b), (w / 2 + g * n * .28, h - 1), (w / 2 - g * n * .28, h - 1)], (48, 56, 74))
    for i, v in enumerate(c):
        x, r, tall = x0 + i * g + g / 2, max(1, min(4, g * .36)), int(3 + v * (h - 13))
        for j in range(int(tall)):
            for q in range(-int(r), int(r) + 1): p.dot(x + q, b - 1 - j, mix((255, 226, 140), (120, 76, 26), .25 + .5 * (q + r) / (2 * r + .1) + .15 * (1 - j / tall)))
        for j in range(int(r) + 3): p.line(x - max(0, r - j), b - 1 - tall - j, x + max(0, r - j), b - 1 - tall - j, ACC)
        p.dot(x, b - 4, HOT, .5 + .5 * math.sin(t * 2 + i)); v > .85 and p.glow(x, b - tall - 3, 5, HOT, .7)
    for i, col in enumerate(RAINBOW[:4]): [p.dot(x, b + i // 2 + (x - (w - x0)) * .04, RAINBOW[int(x * .3 - t * 6) % 7]) for x in range(int(w - x0 + 5), w)] if i in (0, 2) else None
    return p


WINGS = (["...##........", "...###.......", "....####.....", "#....#####...", ".############o", "....######..", "............"],
         [".............", ".............", "#.....###....", "##############o", "...#########.", "....####.....", "............."],
         [".............", ".............", "#.....###....", ".############o", "...########..", "...####......", "..###........"])
def raven(p, x, y, t, s, c):
    rows = WINGS[(0, 1, 2, 1)[int(t) % 4]]; p.art(x - 7, y - 3, rows if s > 0 else [r.ljust(14, ".")[::-1] for r in rows], {"#": c, "o": ACC})


def flow(w, h, t, d):
    """Two ravens: one brings (download), one carries away (upload). The more they carry, the harder they beat."""
    p = night(w, h, 2.2); p.disc(w / 2, h * .42, h * .34, (52, 66, 100), .55); a, b = pace(d["rx"]), pace(d["tx"]); aurora(p, t, .35)
    for (r, s, y, col) in ((a, 1, h * .24, MAIN), (b, -1, h * .58, ACC)):
        x = w / 2 + s * math.sin(t * .35) * w * .06 + s * w * .09
        for q in range(int(6 + 70 * r)): g = (t * (.5 + 1.2 * r) + rnd(q + y)) % 1; p.soft(x - s * (4 + g * w * .42), y + math.sin(g * 9 + q) * (1 + 2.5 * rnd(q)), col, (1 - g) * (.35 + .65 * r))
        raven(p, x, y + math.sin(t * 2 + s) * 1.2, t * (4 + 12 * r) + s, s, (150, 166, 200) if s > 0 else (186, 176, 158))
    return p


def probe(w, h, t, d):
    """The rainbow bridge: a rider for every answer, as quick as the answer was. A lost one falls."""
    p = night(w, h, 1); v = d["hist"][-1] if d["hist"] else 80; y = lambda x: h * .62 - math.sin(x / w * math.pi) * h * .30; ok = sum(x is not None for x in d["hist"][-20:]) / max(1, len(d["hist"][-20:]))
    for x in range(5, w - 5):
        for i, c in enumerate(RAINBOW): p.dot(x, y(x) + i * .8, c, .30 + .5 * ok * (.6 + .4 * math.sin(x * .25 - t * 7 + i)))
    p.disc(w - 5, y(w - 5) - 1, 3.4, (120, 84, 34)); p.ring(w - 5, y(w - 5) - 1, 3.4, ACC); p.disc(w - 5, y(w - 5) - 1, 1.6, HOT); k = (t * 1.1) % 1.1 / max(.2, min(.95, (v or 250) / 250)); x = 5 + min(1, k) * (w - 13)
    if v is None: f = max(0, k - .4) * 14; x = 5 + min(.4, k) * (w - 13); p.disc(x + f * .3, y(x) - 2 + f * f * .12, 1.2, BAD)
    else: [p.soft(x - q, y(x - q) - 2, HOT, 1 - q / 14) for q in range(14)]; p.disc(x, y(x) - 2, 1.3, HOT); k > 1 and p.glow(w - 5, y(w - 5) - 1, 9, MAIN, max(0, 1.3 - k * .6))
    return p


def disk(w, h, t, d):
    """The world tree: a branch for every folder, its leaves as many as its bytes. The roots glow as the disk fills."""
    p = night(w, h, 0); it = d["items"][:12]; tot = sum(s for _, s in it) or 1; cx, b = w / 2, h - 3; bark = (112, 84, 62); aurora(p, t, .3)
    for x in range(w): p.dot(x, h - 2 + (x % 7 == 0), (24, 34, 40)); p.dot(x, h - 1, (18, 26, 32))
    for q in range(-3, 4): p.line(cx + q * .7, b, cx + q * .45, h * .52, mix(bark, SPACE, abs(q) * .13)); p.line(cx + q * .7, b, cx + q * 5, h - 1, WARN if d["used"] > .85 else MAIN, .25 + .6 * d["used"])
    n = max(1, len(it))
    for i, (_, s) in enumerate(it):
        sd = 1 if i % 2 else -1; j = i // 2; a = (.25 + j * .30) * sd; L = min(w * .5, h * 1.9) * (.14 + .10 * j) + 4; x1, y1 = cx + math.sin(a) * L * 1.5 + sd * j * 2.5, h * .50 - math.cos(a) * h * .30 + j * 1.2; p.line(cx, h * .56, x1, y1, bark); p.line(cx + 1, h * .56, x1 + 1, y1, mix(bark, SPACE, .3)); f = (s / tot) ** .5
        for q in range(int(6 + 210 * f)): r = rnd(q + i * 77) ** .5 * (2 + h * .42 * f); g = rnd(q * 1.3 + i) * math.tau; z = rnd(q + i * 5); p.dot(x1 + math.cos(g) * r * 1.7 + math.sin(t * 1.3 + q) * .5, y1 + math.sin(g) * r * .75, mix((58, 122, 128), (150, 236, 214), z), .85)
    return p


def strike(w, h, t, d):
    """Lightning over the standing stones. A stone that glows is an open port."""
    n = max(1, min(d["total"], (w - 6) // 5)); p = night(w, h, 0); sc = d["total"] / n; g = (w - 6) / n; hits = d["hits"]; done = d.get("done")
    for x in range(w): [p.dot(x, y, mix((58, 68, 94), (30, 38, 58), rnd(x // 3 + y))) for y in range(int(3 + 2 * math.sin(x * .13 + t) + 1.5 * math.sin(x * .31 - t * 1.7)))]; p.dot(x, h - 1, (24, 32, 46)); p.dot(x, h - 2, (30, 40, 58))
    for i in range(n):
        got = hits[int(i * sc):max(int(i * sc) + 1, int((i + 1) * sc))]; o = any(got); x = 3 + (i + .5) * g; tall = h * (.26 + .14 * rnd(i + 3)); r = min(1.6, g * .3); p.rect(x - r, h - 2 - tall, 2 * r + 1, tall, mix(ROCK, MAIN, .75) if o else ROCK if not got else (26, 32, 45)); o and (p.glow(x, h - 2 - tall * .6, 6, MAIN, .7), p.line(x, h - 1 - tall, x, h - 4, HOT))
    for q in range(2):
        s = int(t * 5 + q * .5); f = (t * 5 + q * .5) % 1
        if f < .45 and not done: i = int(rnd(s * 3.7 + q) * n); x = 3 + (i + .5) * g; bolt(p, x + (rnd(s) - .5) * 24, 4, x, h * .66, s * 1.3 + q, 1 - f * 1.6); p.glow(x, h * .68, 8, HOT, .8 - f)
    return p


SCENES = {"status": status, "flow": flow, "probe": probe, "disk": disk, "strike": strike}
