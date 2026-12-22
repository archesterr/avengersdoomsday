"""Steve Rogers: names, voice, colors and scenes for toolkit.py."""
import math
from toolkit import Px, mix, pace, rnd, still

ID, THEME, FULL, CMD, CMDS, MARK, TITLE = "rogers", "Rogers", "Steve Rogers", "rogers", ("rogers", "steve"), "★", "S T E V E   R O G E R S"
MAIN, PALE, TEXT, ACC, DEEP, HOT = (228, 110, 114), (238, 230, 212), (208, 200, 184), (132, 170, 230), (176, 52, 62), (255, 248, 232)
GOOD, WARN, BAD, DIM, LINE, SPACE = (150, 196, 140), (228, 190, 116), (240, 84, 76), (118, 128, 152), (38, 50, 78), (10, 17, 34)
NAVY, OLIVE = (24, 38, 72), (92, 98, 66)
DUST = "★·-.'"
NAMES = {"status": "report", "top": "rollcall", "disk": "supplies", "logs": "debrief", "services": "squad", "net": "convoy", "ports": "outposts", "check": "ricochet", "ping": "radio", "dns": "map", "web": "inspect",
         "listen": "post", "serve": "mailbag", "kill": "discharge", "clean": "tidy", "updates": "resupply", "containers": "tents", "k8s": "platoon"}
VOICE = {"logs": ("Nothing to report.", "Here's what went wrong."), "services": ("Everyone present and ready.", "Man down."), "ports": ("All posts closed.", "Some posts are open."), "check": ("Found a way in.", "No way in."),
         "ping": ("Signal's clear.", "Signal's breaking up."), "dns": ("Got it on the map.", "That place isn't on the map."), "web": ("Passed inspection.", "That one doesn't pass."), "listen": ("Post closed.", ""), "serve": ("Mail's stopped.", ""),
         "kill": ("Discharged.", "It won't leave."), "clean": ("Tent's in order.", ""), "updates": ("Fully supplied.", "Take these first."), "containers": ("All tents standing.", "One tent is down."), "k8s": ("The whole platoon is on its feet.", "The platoon needs you.")}
QUIPS = ["Do the right thing. Then write it down.", "You don't leave a teammate on call alone.", "Read the plan twice. Then lead from the front.", "Small commits. Big promises.", "I've missed a few updates. Let's take them one at a time.", "A clean rollback is not a retreat.",
         "Everybody comes home. Every packet too.", "If it breaks, we fix it together.", "Courage is deploying with the tests on.", "Hold the line. Watch the dashboards.", "Nobody's too small to stop a bad release.", "Old-fashioned works: check the logs."]
NOTFOUND = ["'{}'? I don't understand that reference.", "'{}' isn't on my list. Yet.", "No '{}' in the field manual."]
FAILED = ["That one knocked us down. Get back up.", "Didn't hold. We regroup and go again.", "We took a hit. Check the logs.", "It broke. We fix it together."]
DONE = ["Mission complete.", "Good work, soldier.", "That's how it's done."]
PRE = [(("git push",), "Sending it up the line."), (("ssh ",), "Opening a channel."), (("kubectl delete", "rm -rf", "rm -fr"), "Once that's gone, it's gone. Be sure.")]
GREET = ["Up late, soldier?", "Good morning.", "Good afternoon.", "Good evening."]
GOODBYE = ["At ease.", "Dismissed. Get some rest.", "See you at first light."]
HELLO, TIMEUP, WIN, LOSS, QUIET = "Good to see you.", "Time's up.", "Mission complete", "Mission failed", ("Radio silence.", "Back on the air.")


def reveal(x, y, w, h): return .05 + .9 * (y + x / max(1, w)) / max(1, h)                                        # typed, line by line


def star(p, cx, cy, r, c, a=0.0, shade=.3):
    P = [(cx + (r if i % 2 == 0 else r * .40) * math.sin(i * math.pi / 5 + a), cy - (r if i % 2 == 0 else r * .40) * math.cos(i * math.pi / 5 + a)) for i in range(10)]; p.poly(P, c)
    for i in range(0, 10, 2): p.poly([(cx, cy), P[i], P[(i + 1) % 10]], mix(c, SPACE, shade))


def emblem(p):
    """A plain five-pointed star over two stripes."""
    star(p, 11, 9.5, 10, PALE); p.rect(0, 18, 22, 1, DEEP); p.rect(0, 20, 22, 2, DEEP)


@still
def paper(p, w, h, k):
    for y in range(h):
        for x in range(w): p.dot(x, y, mix(SPACE, NAVY, .30 + .45 * y / h + .06 * rnd(x + y * 91)))
    if k == 1:                                                                             # land with a road
        for x in range(w):
            y = h * .52 + 2 * math.sin(x * .06) + 1.4 * math.sin(x * .017)
            for yy in range(int(y), h): p.dot(x, yy, mix((40, 52, 50), (22, 30, 34), (yy - y) / h * 2))
            p.dot(x, h * .72, (110, 104, 92), .6); p.dot(x, h - 3, (110, 104, 92), .6); (x // 5) % 2 and p.dot(x, h * .86, PALE, .35)
    if k == 2:                                                                             # a map: grid, coast, roads
        for x in range(0, w, 8): p.line(x, 0, x, h, ACC, .14)
        for y in range(0, h, 6): p.line(0, y, w, y, ACC, .14)
        for x in range(w): p.dot(x, h * .28 + 3 * math.sin(x * .05) + 2 * math.sin(x * .13 + 1), PALE, .35); p.dot(x, h * .78 + 2.5 * math.sin(x * .04 + 2), PALE, .22)


def dial(p, cx, cy, r, v, c, t):
    p.disc(cx, cy, r, (16, 24, 42)); p.ring(cx, cy, r, (150, 144, 128), .9)
    for i in range(7): a = (.375 + i / 6 * .75) * math.tau; p.dot(cx + math.cos(a) * r * .78, cy + math.sin(a) * r * .78, BAD if i > 4 else PALE)
    a = (.375 + min(1, v + .01 * math.sin(t * 9 + cx)) * .75) * math.tau; p.line(cx, cy, cx + math.cos(a) * r * .74, cy + math.sin(a) * r * .74, c); p.dot(cx, cy, HOT)


def status(w, h, t, d):
    """The cockpit: a dial for every core, the fuel gauge is free memory, the horizon tilts with the load."""
    p = paper(w, h, 0); c = d["cores"] or [0]; r = h * .21; per = max(1, int((w * .5 - h * .62) // (2 * r + 2))); cx, cy, R = w / 2, h / 2, h * .44; big = sum(c) / len(c)
    for x in range(int(cx - R), int(cx + R) + 1):
        for y in range(int(cy - R), int(cy + R) + 1):
            if math.hypot(x - cx, y - cy) < R: z = (y - cy) - (x - cx) * math.sin(t * .5) * (.12 + big * .5) - math.sin(t * .8) * 1.5; p.dot(x, y, mix(ACC, PALE, .15) if z < -.6 else HOT if z < .6 else mix((120, 84, 56), SPACE, min(.6, z / R)))
    p.ring(cx, cy, R, (170, 162, 142)); p.line(cx - R * .5, cy, cx - 2, cy, WARN); p.line(cx + 2, cy, cx + R * .5, cy, WARN); p.dot(cx, cy, WARN); s = [c[i::min(len(c), per * 4)] for i in range(min(len(c), per * 4))]
    for i, g in enumerate(s): v = max(g); side = -1 if i % 2 else 1; q = i // 2; x = cx + side * (R + 3 + r + (q // 2) * (2 * r + 2)); y = h * (.27 if q % 2 == 0 else .75); dial(p, x, y, r, v, BAD if v > .85 else MAIN, t)
    f = 1 - d["mem"]; p.rect(1, 2, 3, h - 4, (16, 24, 42)); p.rect(1, h - 2 - f * (h - 4), 3, f * (h - 4), WARN if f < .15 else GOOD); p.rect(w - 4, 2, 3, h - 4, (16, 24, 42)); p.rect(w - 4, h - 2 - f * (h - 4), 3, f * (h - 4), WARN if f < .15 else GOOD); return p


TRUCK = ["..CCCCCCC.....", ".CCCCCCCCC.WW.", ".CCCCCCCCCOWWO", ".OOOOOOOOOOOOO", "..KK..KK...KK."]
def flow(w, h, t, d):
    """The supply line: trucks to the right bring (download), to the left take (upload)."""
    p = paper(w, h, 1); a, b = pace(d["rx"]), pace(d["tx"])
    for i in range(5): x = (rnd(i) * w * 1.3 - t * (1 + rnd(i + 4))) % (w + 20) - 10; p.disc(x, h * .14 + i % 3 * 2, 2.2, (60, 74, 108), .6); p.disc(x + 4, h * .14 + i % 3 * 2 + .6, 2.8, (60, 74, 108), .6)
    for r, y, s, c in ((b, h * .72 - 5, -1, WARN), (a, h - 8, 1, PALE)):
        n = 1 + int(r * w / 19); L = w + 18
        for i in range(n):
            x = ((t * (4 + 22 * r) + i * L / n) % L) - 16; rows = TRUCK if s > 0 else [q[::-1] for q in TRUCK]; x = x if s > 0 else w - x - 16; p.art(x, y, rows, {"C": OLIVE if s > 0 else (120, 112, 78), "W": ACC, "O": (66, 72, 52), "K": (18, 20, 26)}); star(p, x + (5 if s > 0 else 8), y + 1, 1.6, c, 0, 0); p.dot(x + (14 if s > 0 else -1), y + 3, HOT, .9)
            for q in range(3): p.dot(x - s * (2 + q * 2) + (0 if s > 0 else 13), y + 3 - q * .5, (150, 144, 128), .35 - q * .1)
    return p


def probe(w, h, t, d):
    """The field radio: the louder the wave, the longer the answer took. Static means it got lost."""
    p = paper(w, h, 2); v = d["hist"][-24:] or [20]; m = max([x for x in v if x] or [1]) or 1; my = h * .42
    for x in range(16, w - 2):
        i = min(len(v) - 1, int((x - 16) / max(1, w - 18) * len(v))); q = v[i]; k = .9 * h * .38 * (q / m) if q is not None else h * .3; y = my + (math.sin(x * .33 - t * 9) * math.sin(x * .05 + t) * k if q is not None else (rnd(x + int(t * 14) * 3) - .5) * k * 2); p.dot(x, y, BAD if q is None else HOT if i == len(v) - 1 else MAIN); p.dot(x, y + 1, DEEP, .6)
    p.rect(1, h * .22, 12, h * .62, (72, 76, 56)); p.rect(2, h * .22 + 1, 10, h * .62 - 2, (52, 56, 42)); p.ring(7, h * .42, 3, PALE); p.dot(7, h * .42, MAIN, .5 + .5 * math.sin(t * 9)); [p.line(3, h * (.62 + .06 * i), 10, h * (.62 + .06 * i), (24, 28, 24)) for i in range(3)]; p.line(11, h * .22, 13, 0, (170, 162, 142))
    y = h - 3; p.line(16, y, w - 3, y, PALE, .4); [p.line(x, y - 1 - (x % 20 == 16), x, y, PALE, .6) for x in range(16, w - 2, 4)]; n = 16 + (.5 + .42 * math.sin(t * .4)) * (w - 20); p.line(n, y - 4, n, y + 1, MAIN); return p


def disk(w, h, t, d):
    """The supply depot: a stack of crates for every folder, and the truck scale shows how full the disk is."""
    p = paper(w, h, 1); p.rect(0, h - 3, w, 3, (46, 44, 40)); it = d["items"][:max(3, w // 12)]; m = max([s for _, s in it] or [1]) or 1; g = (w - 20) / max(1, len(it)); k = min(6, max(3, int(g * .5)))
    for i, (_, s) in enumerate(it):
        n = max(1, round((s / m) ** .6 * (h - 4) / k)); x = 2 + i * g + (g - k) / 2
        for j in range(n):
            z = max(0, 1 - max(0, t * 3 - j * .25 - i * .08)) * h; y = h - 3 - (j + 1) * k - z; c = mix((150, 112, 72), (104, 76, 50), rnd(i * 9 + j)); p.rect(x, y, k, k, c); p.line(x, y, x + k - 1, y, mix(c, HOT, .25)); p.line(x, y + k - 1, x + k - 1, y + k - 1, mix(c, SPACE, .5)); k > 4 and p.line(x, y, x + k - 1, y + k - 1, mix(c, SPACE, .35)); j == n - 1 and star(p, x + k / 2 - .3, y + k / 2 - .3, k * .33, PALE, 0, 0)
    dial(p, w - 9, h * .42, h * .3, d["used"], BAD if d["used"] > .9 else MAIN, t); return p


def strike(w, h, t, d):
    """One throw, off every target. The ones that fall are open ports."""
    n = max(1, min(d["total"], (w - 12) // 6)); p = paper(w, h, 2); sc = d["total"] / n; g = (w - 12) / n; hits = d["hits"]; Y = lambda i: h * (.24 if i % 2 else .74); X = lambda i: 9 + (i + .5) * g
    for i in range(n):
        got = hits[int(i * sc):max(int(i * sc) + 1, int((i + 1) * sc))]; o = any(got); r = min(2.6, g * .38); x, y = X(i), Y(i)
        if o: star(p, x, y, r + 1.6, GOOD); p.glow(x, y, 6, HOT, .35)
        else: p.ring(x, y, r, DIM if got else MAIN, .55 if got else 1); p.dot(x, y, DIM if got else MAIN)
    if not d.get("done"):
        q = (t * 9) % (2 * n); q = q if q < n else 2 * n - q - .001; i = int(q); f = q - i; a, b = (X(i), Y(i)) if i < n else (4, h / 2), (X(i + 1), Y(i + 1)) if i + 1 < n else (4, h / 2); x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        for z in range(9): p.soft(x - (b[0] - a[0]) * z * .05, y - (b[1] - a[1]) * z * .05, mix(HOT, MAIN, z / 9), .7 - z * .07)
        p.disc(x, y, 1.9, PALE); p.dot(x, y, DEEP); f < .15 and p.glow(*a, 6, HOT, .8)
    return p


SCENES = {"status": status, "flow": flow, "probe": probe, "disk": disk, "strike": strike}
