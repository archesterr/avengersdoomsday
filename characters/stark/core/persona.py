"""Tony Stark: names, voice, colors and scenes for toolkit.py."""
import math
from toolkit import Px, mix, pace, rnd, still

ID, THEME, FULL, CMD, CMDS, MARK, TITLE = "stark", "Stark", "Tony Stark", "jarvis", ("jarvis", "stark"), "◆", "T O N Y   S T A R K"
MAIN, PALE, TEXT, ACC, DEEP, HOT = (240, 188, 70), (240, 222, 178), (210, 205, 195), (112, 206, 240), (178, 24, 36), (236, 250, 255)
GOOD, WARN, BAD, DIM, LINE, SPACE = (112, 206, 240), (240, 188, 70), (240, 78, 72), (118, 124, 134), (42, 46, 54), (9, 11, 14)
RED, GUN = (190, 28, 40), (30, 34, 40)
DUST = "▪·+╱◇"
NAMES = {"status": "reactor", "top": "workshop", "disk": "garage", "logs": "blackbox", "services": "systems", "net": "uplink", "ports": "perimeter", "check": "repulsor", "ping": "radar", "dns": "locate", "web": "analyze",
         "listen": "intercom", "serve": "share", "kill": "unibeam", "clean": "overhaul", "updates": "upgrade", "containers": "armory", "k8s": "fleet"}
VOICE = {"logs": ("Flight recorder is clean, sir.", "I've read the recorder, sir."), "services": ("All systems nominal, sir.", "We have a malfunction, sir."), "ports": ("Perimeter secure, sir.", "The perimeter has openings, sir."), "check": ("Target responds, sir.", "No way in, sir."),
         "ping": ("A clean signal, sir.", "The signal is dropping, sir."), "dns": ("Located, sir.", "It isn't on any map, sir."), "web": ("Analysis complete, sir.", "Something is wrong with that one, sir."), "listen": ("Intercom off, sir.", ""), "serve": ("Sharing is off, sir.", ""),
         "kill": ("Neutralised, sir.", "It is still moving, sir."), "clean": ("Workshop tidied, sir.", ""), "updates": ("We're on the latest version, sir.", "I would not wait with these, sir."), "containers": ("Every suit accounted for, sir.", "One of the suits is damaged, sir."), "k8s": ("The fleet is healthy, sir.", "The fleet needs you, sir.")}
QUIPS = ["I've taken the liberty of reading the logs, sir.", "Shall I render the dashboards in gold, sir?", "All systems are ready. Are you, sir?", "Might I suggest a test before the launch, sir?", "The build passed, sir. I checked twice.",
         "A wise man keeps backups, sir. A genius tests them.", "I do believe that is a feature, sir.", "Power is at full. Your coffee is not.", "Sir, the last person who deployed on a Friday was you.", "Some assembly required, sir. As always."]
NOTFOUND = ["I'm afraid I don't know '{}', sir.", "'{}' isn't in my database, sir.", "Did you mean something other than '{}', sir?"]
FAILED = ["That did not go to plan, sir.", "We appear to have a malfunction, sir.", "A setback, sir. I've noted the exit code.", "Perhaps mark two will hold, sir."]
DONE = ["Done, sir.", "Finished, sir. As requested.", "Complete, sir. Flawless, I might add."]
PRE = [(("git push",), "Uploading to the cloud, sir."), (("ssh ",), "Opening a secure line, sir."), (("kubectl delete", "rm -rf", "rm -fr"), "Sir, there is no undo for this.")]
GREET = ["Working late, sir?", "Good morning, sir.", "Good afternoon, sir.", "Good evening, sir."]
GOODBYE = ["Powering down, sir.", "I'll keep the lights on, sir.", "Good night, sir."]
HELLO, TIMEUP, WIN, LOSS, QUIET = "At your service, sir.", "Time is up, sir.", "Task complete, sir", "Task failed, sir", ("Going quiet, sir.", "Back online, sir.")


def reveal(x, y, w, h): return .1 + .8 * abs(x / max(1, w) - .5) * 1.3 + .10 * ((x // 4 + y) % 3) / 3        # plates lock in from the middle


def emblem(p):
    """A power core: segmented coil, bright middle."""
    p.ring(10.5, 10.5, 10, RED, 1, 0, 1, 1, 1)
    for i in range(8): p.ring(10.5, 10.5, 7.6, ACC, 1, i / 8 + .02, i / 8 + .10, 1, 2)
    p.ring(10.5, 10.5, 4.6, MAIN); p.disc(10.5, 10.5, 2.6, ACC); p.disc(10.5, 10.5, 1.4, HOT)


@still
def bay(p, w, h, k):
    for y in range(h):
        for x in range(w): p.dot(x, y, mix(SPACE, GUN, .25 + .2 * (1 - abs(y / h - .5) * 2)))
    r = 6                                                                                  # armor plates
    for row in range(-1, h // 9 + 2):
        for col in range(-1, w // 10 + 2):
            cx, cy = col * r * 1.75 + (r * .87 if row % 2 else 0), row * r * 1.5; v = [(cx + r * .96 * math.sin(a * math.tau / 6), cy + r * .96 * math.cos(a * math.tau / 6)) for a in range(6)]
            for a, b in zip(v, v[1:] + v[:1]): p.line(*a, *b, (44, 49, 58), .45)


def hud(p, x, y, r, t, c, k=.8):
    p.ring(x, y, r, c, k, t * .1, t * .1 + .28); p.ring(x, y, r, c, k, t * .1 + .5, t * .1 + .78); p.ring(x, y, r * .72, c, k * .6, -t * .16, -t * .16 + .4)


def status(w, h, t, d):
    """The reactor's coil has one segment per core. Memory is the outer ring, the past minute runs along the bottom."""
    p = bay(w, h, 0); cx, cy, r = w / 2, h / 2, h * .44; c = d["cores"][:24] or [0]; n = len(c); p.glow(cx, cy, r * 2.6, ACC, .16 + .5 * d["cpu"]); p.ring(cx, cy, r, RED, .5); p.ring(cx, cy, r, MAIN if d["mem"] < .85 else BAD, 1, -.25, -.25 + d["mem"], 1, 2)
    for i, v in enumerate(c): a = i / n + t * .02; p.ring(cx, cy, r * .74, mix((38, 66, 82), HOT if v > .8 else ACC, .12 + .88 * v), 1, a + .012, a + 1 / n - .012, 1, max(2, r * .26))
    p.disc(cx, cy, r * .3, mix(ACC, HOT, .5 + .3 * math.sin(t * 3)), .55 + .45 * d["cpu"]); p.ring(cx, cy, r * .36, HOT, .6); H = d["hist"][-(w // 2 - int(r) - 8):]
    for s in (-1, 1):
        for i, v in enumerate(reversed(H)): x = cx + s * (r + 5 + i); y = h - 3 - v * (h - 7); p.dot(x, y, MAIN, 1 - .6 * i / max(1, len(H))); p.dot(x, h - 2, RED, .6)
        hud(p, cx + s * (w * .36), h * .4, h * .26, t * s, RED, .55)
    return p


def flow(w, h, t, d):
    """The globe and its satellites: blue beams come down, gold ones go up."""
    p = bay(w, h, 1); cx, cy, r = w / 2, h * .56, h * .42; a, b = pace(d["rx"]), pace(d["tx"]); p.disc(cx, cy, r, (10, 20, 28))
    for i in range(9):
        q = (i / 9 + t * .05) % 1 * math.pi
        for j in range(26): z = -math.pi / 2 + j / 25 * math.pi; p.dot(cx + math.cos(q) * math.cos(z) * r, cy + math.sin(z) * r, ACC, .42)
    for j in (-.6, -.2, .2, .6): p.line(cx - r * math.cos(j * 1.3), cy + r * math.sin(j), cx + r * math.cos(j * 1.3), cy + r * math.sin(j), ACC, .28)
    p.ring(cx, cy, r, ACC, .9)
    for i in range(6):
        s = -1 if i % 2 else 1; sx = cx + s * (r + 10 + (i // 2) * w * .11); sy = 4 + (i // 2) * 3 + math.sin(t + i) * 1.2; p.rect(sx - 1, sy, 3, 2, PALE); p.line(sx - 5, sy + .5, sx - 2, sy + .5, ACC); p.line(sx + 3, sy + .5, sx + 6, sy + .5, ACC); ex, ey = cx + s * r * .8, cy - r * .5 + (i // 2) * 3
        for q in range(int(3 + 14 * a)): g = (t * (.5 + a) + q / 9 + i * .3) % 1; p.soft(sx + (ex - sx) * g, sy + 2 + (ey - sy) * g, ACC, .9)
        for q in range(int(2 + 12 * b)): g = 1 - (t * (.5 + b) + q / 7 + i * .5) % 1; p.soft(sx + (ex - sx) * g, sy + 3 + (ey - sy) * g, MAIN, .9)
    return p


def probe(w, h, t, d):
    """Radar: every answer is a blip as far out as its delay."""
    p = bay(w, h, 2); cx, cy, r = w / 2, h / 2, h * .48; v = [x for x in d["hist"][-60:]]; m = max([x for x in v if x] or [1]) * 1.2; s = t * .45 % 1
    for sx in (1, 2.1, 3.3): p.ring(cx, cy, r * .95 * sx, ACC, .30 / sx + .1)
    p.line(0, cy, w, cy, ACC, .16); L = w * .5
    for q in range(34): a = (s - q * .004) * math.tau; p.line(cx, cy, cx + math.cos(a) * L, cy + math.sin(a) * L, ACC, .20 * (1 - q / 34))
    for i, x in enumerate(v):
        a = (i * .381966) % 1; e = (x or m) / m * L * .92; age = (s - a) % 1; X, Y = cx + math.cos(a * math.tau) * e, cy + math.sin(a * math.tau) * e * .9; p.disc(X, Y, .9 if i < len(v) - 1 else 1.7, BAD if x is None else HOT if i == len(v) - 1 else MAIN, .30 + .7 * (1 - age))
    p.disc(cx, cy, 1.6, MAIN); hud(p, 8, h / 2, h * .3, t, RED, .6); hud(p, w - 9, h / 2, h * .3, -t, RED, .6); return p


def disk(w, h, t, d):
    """The garage: a bay for every folder, filled with gold to its share. The lift on the right is the whole disk."""
    p = bay(w, h, 3); it = d["items"][:max(3, w // 12)]; m = max([s for _, s in it] or [1]) or 1; g = (w - 12) / max(1, len(it))
    for i, (_, s) in enumerate(it):
        x, n = 3 + i * g, (s / m) ** .6 * (h - 8); k = int(g) - 3; p.rect(x, 3, k, h - 6, (16, 19, 24)); p.line(x, 2, x + k - 1, 2, RED); p.rect(x, h - 3 - n, k, n, RED); p.rect(x + 1, h - 3 - n, k - 2, max(1, n * .55), MAIN); y = h - 3 - (t * 5 + i * 4) % max(2, n); p.line(x, y, x + k - 1, y, HOT, .6); p.dot(x + k / 2, 4, ACC, .6 + .4 * math.sin(t * 3 + i))
    n = d["used"] * (h - 6); p.rect(w - 7, 3, 4, h - 6, (16, 19, 24)); p.rect(w - 7, h - 3 - n, 4, n, BAD if d["used"] > .9 else ACC); return p


def strike(w, h, t, d):
    """Repulsor fire at a row of targets. A target that lights up is an open port."""
    n = max(1, min(d["total"], (w - 22) // 6)); p = bay(w, h, 4); sc = d["total"] / n; g = (w - 22) / n; y0 = h / 2; hits = d["hits"]; aim = int(t * 7) % n if not d.get("done") else -1
    p.disc(5, y0, 4, RED); p.disc(5, y0, 2.6, ACC); p.disc(5, y0, 1.4, HOT); p.glow(5, y0, 9, ACC, .5 + .4 * math.sin(t * 20))
    for i in range(n):
        got = hits[int(i * sc):max(int(i * sc) + 1, int((i + 1) * sc))]; x = 18 + (i + .5) * g; y = y0 + math.sin(i * 2.4) * (h * .30); o = any(got); c = ACC if o else (74, 52, 56) if got else (90, 96, 106); r = min(2.6, g * .4)
        if i == aim: p.line(8, y0, x, y, ACC, .9); p.line(8, y0 + 1, x, y + 1, HOT, .6); p.glow(x, y, 6, HOT, .9)
        p.ring(x, y, r, c); o and (p.disc(x, y, r * .5, HOT), p.glow(x, y, 6, ACC, .5))
    return p


SCENES = {"status": status, "flow": flow, "probe": probe, "disk": disk, "strike": strike}
