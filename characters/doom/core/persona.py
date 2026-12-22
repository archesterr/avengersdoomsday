"""Doctor Doom: names, voice, colors and scenes for toolkit.py."""
import math
from toolkit import Px, mix, pace, rnd, still

ID, THEME, FULL, CMD, CMDS, MARK, TITLE = "doom", "Doom", "Doctor Doom", "doom", ("doom",), "✦", "V I C T O R   V O N   D O O M"
MAIN, PALE, TEXT, ACC, DEEP, HOT = (78, 224, 143), (178, 234, 200), (184, 201, 188), (111, 207, 151), (47, 107, 72), (222, 255, 233)
GOOD, WARN, BAD, DIM, LINE, SPACE = (78, 224, 143), (214, 188, 104), (226, 104, 92), (92, 118, 102), (31, 48, 39), (7, 13, 10)
IRON, STONE = (74, 88, 80), (22, 32, 27)
DUST = "✦·*'᛫"
NAMES = {"status": "latveria", "top": "throne", "disk": "vault", "logs": "grimoire", "services": "doombots", "net": "vortex", "ports": "gates", "check": "siege", "ping": "spell", "dns": "summon", "web": "scry",
         "listen": "parley", "serve": "tribute", "kill": "execute", "clean": "purge", "updates": "edict", "containers": "dungeon", "k8s": "empire"}
VOICE = {"logs": ("The pages are blank.", "Doom has read it all."), "services": ("Every Doombot obeys.", "A Doombot has fallen."), "ports": ("The walls are sealed.", "Gates stand open."), "check": ("The wall is breached.", "Not one gate gave way."),
         "ping": ("The spell holds.", "The spell falters."), "dns": ("It answers when Doom calls.", "Nothing answers the summons."), "web": ("Doom sees all of it.", "The vision is troubled."), "listen": ("The audience is over.", ""), "serve": ("The tribute is withdrawn.", ""),
         "kill": ("It is done.", "It resists."), "clean": ("The realm is purged.", ""), "updates": ("The realm lacks nothing.", "Doom demands these at once."), "containers": ("The dungeon is orderly.", "A cell is in revolt."), "k8s": ("The empire kneels.", "There is unrest.")}
QUIPS = ["Doom does not ask the machine. Doom commands it.", "Every cluster in this realm answers to Doom.", "Lesser engineers hope. Doom ensures.", "The pods may crash. Doom does not.", "Doom has already read the logs you fear to open.",
         "Production trembles. Deploy with confidence.", "This kingdom was built one commit at a time.", "Mercy is for staging. Production gets perfection.", "Every root cause reveals itself before Doom.", "Iron will. Emerald fire. Zero downtime.", "Even the kernel listens when Doom speaks."]
NOTFOUND = ["Doom knows no '{}'. Speak properly.", "'{}'? No such word exists in Latveria.", "Even Doom cannot summon what does not exist: {}"]
FAILED = ["That command has failed Doom.", "Incompetence. Even the kernel winced.", "Doom is displeased. Read your logs, mortal.", "A failure. Doom has seen worse. Barely."]
DONE = ["The deed is done.", "Doom's patience is rewarded.", "Complete, as Doom foresaw."]
PRE = [(("git push",), "Your will travels to the remote realm."), (("ssh ",), "Doom extends his reach."), (("kubectl delete", "rm -rf", "rm -fr"), "Destruction is also a form of order.")]
GREET = ["Even at this hour, Doom watches.", "Rise. The realm awaits.", "Doom grants you an audience.", "The night belongs to Doom."]
GOODBYE = ["Doom permits you to leave.", "Dismissed.", "The castle gates close."]
HELLO, TIMEUP, WIN, LOSS, QUIET = "Kneel, terminal.", "The hour has come.", "The deed is done", "This displeases Doom", ("Doom withdraws.", "Doom returns.")


def reveal(x, y, w, h): return .15 + .75 * (h - 1 - y) / max(1, h) + .12 * rnd(x * 3.1 + y * 17)          # it burns upward, like the fire


def flame(p, x, base, tall, wide, t, seed):
    """Emerald hellfire. Only Doom has fire."""
    for j in range(int(tall)):
        f = j / tall; w = wide * (1 - f) ** .7 * (1 + .25 * math.sin(t * 9 + j * .8 + seed)); cx = x + math.sin(t * 6 + j * .55 + seed) * f * 1.8
        for i in range(-int(w) - 1, int(w) + 2):
            e = 1 - abs(i) / (w + .6)
            if e > 0 and rnd(seed + int(t * 11) * 7 + j * 3.3 + i) > f * .55: p.dot(cx + i, base - j, HOT if e > .7 and f < .35 else mix(MAIN, DEEP, f * .9), min(1, .35 + e))
    for q in range(3): g = (t * .9 + rnd(seed + q)) % 1; p.dot(x + math.sin(seed + q * 9 + t * 3) * 3, base - tall * .8 - g * 7, ACC, (1 - g) * .8)


def emblem(p):
    """An iron crown with an emerald, over green fire."""
    p.poly([(2, 7), (6, 13), (8, 4), (11, 11), (14, 4), (16, 13), (20, 7), (18, 18), (4, 18)], IRON); p.line(4, 17, 18, 17, ACC); p.line(4, 14, 18, 14, mix(IRON, SPACE, .4)); p.disc(11, 14, 1.6, MAIN); p.dot(10, 13, HOT)
    for x, y in ((2, 6), (8, 3), (14, 3), (20, 6)): p.disc(x, y, .8, MAIN)
    for i in range(5): p.line(5 + i * 3, 21, 5 + i * 3 + (i % 2), 19, DEEP)


@still
def hall(p, w, h, n):
    for y in range(h):
        for x in range(w): p.dot(x, y, mix(SPACE, STONE, .35 + .3 * rnd(x // 6 + (y // 3) * 57 + (y // 3 % 2) * 3) - .25 * y / h))
    for i in range(0, w, 6):
        for y in range(0, h - 3, 3): p.dot(i + (y // 3 % 2) * 3, y, SPACE, .6)
    p.rect(0, h - 3, w, 3, (12, 18, 15)); p.line(0, h - 3, w, h - 3, IRON, .5); cx = w // 2                                  # the empty throne
    p.poly([(cx - 5, h - 4), (cx - 5, h * .35), (cx - 3, h * .18), (cx, h * .3), (cx + 3, h * .18), (cx + 5, h * .35), (cx + 5, h - 4)], (12, 18, 15)); p.rect(cx - 7, h - 8, 15, 5, (16, 24, 20))


def status(w, h, t, d):
    """One brazier per core; the fire is as high as its load."""
    c = d["cores"][:max(4, w // 7)]; n = len(c) or 1; p = hall(w, h, n); half = (n + 1) // 2; gap = max(3.4, min(11, (w / 2 - 12) / max(1, half)))
    p.glow(w // 2, h * .45, h * .55, MAIN, .10 + .35 * d["mem"])
    for i, v in enumerate(c):
        s = -1 if i < half else 1; k = half - i if i < half else i - half + 1; x = w // 2 + s * (4 + k * gap); b = h - 6; p.glow(x, b - 2, 4 + v * h * .7, MAIN, .12 + .25 * v); flame(p, x, b, 2.5 + v * (h - 9), min(2.4, gap * .32), t, i * 13.7)
        p.line(x - 2, b + 1, x + 2, b + 1, IRON); p.line(x, b + 2, x, h - 4, IRON)
    return p


def flow(w, h, t, d):
    """A portal: what falls in is the download, what is thrown out the upload."""
    p = hall(w, h, 0); cx, cy, r = w / 2, h / 2, h * .42; a, b = pace(d["rx"]), pace(d["tx"]); p.disc(cx, cy, r * .8, (4, 9, 6)); p.glow(cx, cy, r * 1.9, MAIN, .25 + .4 * max(a, b))
    for q in range(3): p.ring(cx, cy, r * (.55 + q * .22), (MAIN, ACC, DEEP)[q], .9, *(lambda s: (s, s + .75))(t * (.25 - q * .4)))
    for q in range(12): s = q / 12 * math.tau + t * .6; p.dot(cx + math.cos(s) * r, cy + math.sin(s) * r, HOT)
    for q in range(int(14 + 110 * a)): g = (t * (.25 + .5 * a) + rnd(q)) % 1; s = rnd(q + .5) * math.tau + g * 5; e = (1 - g) ** 1.5 * w * .5 + 1; p.dot(cx + math.cos(s) * e, cy + math.sin(s) * e * h / w * 1.1, MAIN, .25 + g * .75)
    for q in range(int(8 + 80 * b)): g = (t * (.3 + .6 * b) + rnd(q + 99)) % 1; s = rnd(q + 7.5) * math.tau - g * 3; e = g ** 1.3 * w * .5; p.dot(cx + math.cos(s) * e, cy + math.sin(s) * e * h / w * 1.1, PALE, (1 - g) * .9)
    return p


def probe(w, h, t, d):
    """A spell crosses the hall; it takes as long as the answer. A lost one dies on the way."""
    p = hall(w, h, 1); y0 = h * .55; hist = d["hist"][-40:]; gx = w - 9; ms = hist[-1] if hist else 60; age = (t * 1.1) % 1.1; k = min(1, age / max(.18, min(.8, (ms or 300) / 300)))
    for i in range(3): p.ring(6, y0, 3 + i * 1.6, (HOT, MAIN, DEEP)[i], .8, t * (.5 - i * .35), t * (.5 - i * .35) + .8)
    p.rect(gx - 1, 2, 9, h - 5, (30, 42, 36)); p.rect(gx + 1, 4, 5, h - 7, SPACE); lost = ms is None; e = k if not lost else min(k, .55); x = 9 + e * (gx - 11)
    for q in range(26): p.soft(x - q * .9, y0 + math.sin((x - q) * .32 + t * 5) * (2.2 + q * .06), mix(HOT, MAIN, min(1, q / 8)), (1 - q / 26) * (0 if lost and k > .7 else 1))
    if k >= 1 and not lost: p.glow(gx + 3, y0, 6 + 14 * (age - k * .8), MAIN, .9 - age * .6); p.rect(gx + 1, 4, 5, h - 7, MAIN, max(0, .7 - age * .5))
    if lost: p.glow(x, y0, 6, BAD, .6)
    return p


def disk(w, h, t, d):
    """The treasury: a heap for each folder, against the vault door that shuts as the disk fills."""
    p = hall(w, h, 2); it = d["items"][:max(3, w // 14)]; m = max([s for _, s in it] or [1]) or 1; cx, cy, r = w - h * .62, h * .48, h * .4; p.disc(cx, cy, r, (18, 27, 22)); p.ring(cx, cy, r, IRON, 1); p.ring(cx, cy, r - 2, WARN if d["used"] > .85 else MAIN, 1, -.25, -.25 + d["used"], 1, 2)
    for q in range(6): s = q / 6 * math.tau + t * .15; p.line(cx, cy, cx + math.cos(s) * r * .5, cy + math.sin(s) * r * .5, IRON)
    p.disc(cx, cy, 1.5, HOT); g = (cx - r - 6) / max(1, len(it))
    for i, (_, s) in enumerate(it):
        x0, n = 3 + i * g, (s / m) ** .6 * (h - 8)
        for y in range(int(n) + 1):
            half = g * .42 * (1 - y / (n + 2)) + .5
            for x in range(-int(half), int(half) + 1): z = rnd(i * 31 + x * 7 + y * 3); p.dot(x0 + g / 2 + x, h - 4 - y, HOT if z > .97 and math.sin(t * 4 + z * 900) > .2 else mix(DEEP, MAIN, z * .9))
    return p


def strike(w, h, t, d):
    """Green fire over the wall. A gate that opens is an open port."""
    n = max(1, min(d["total"], (w - 16) // 5)); p = hall(w, h, 3); x0 = w - n * 5 - 2; hits = d["hits"]; sc = d["total"] / n
    p.rect(x0 - 2, h * .32, w, h, (26, 37, 31)); [p.rect(x, h * .32 - 2, 2, 2, (26, 37, 31)) for x in range(int(x0) - 2, w, 4)]
    for i in range(n):
        a, b = int(i * sc), max(int(i * sc) + 1, int((i + 1) * sc)); got = hits[a:b]; x = x0 + i * 5; o = any(got); p.rect(x, h * .55, 3, h * .45 - 3, MAIN if o else (12, 17, 14) if len(got) else IRON); o and p.glow(x + 1, h * .62, 5, HOT, .5)
    for q in range(5): g = (t * 1.3 + q * .2) % 1; tx = x0 + rnd(q + int(t * 1.3 + q * .2) * 5) * n * 5; x = 4 + g * (tx - 4); y = h * .8 - math.sin(g * math.pi) * h * .75; (g > .93 and p.glow(tx, h * .6, 7, MAIN, .8)); [p.soft(x - z * 1.2 * math.cos(g), y + z * .8 * (.5 - g) * 2, mix(HOT, DEEP, z / 6), 1 - z / 6) for z in range(6)]
    return p


SCENES = {"status": status, "flow": flow, "probe": probe, "disk": disk, "strike": strike}
