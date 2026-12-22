#!/usr/bin/env python3
"""Wallpapers of your character, fitted to your monitors.   Use it as:  COMMAND wallpaper [...]

  next              the next picture (one per monitor). Every picture is shown once before any comes back
  never [SCREEN]    don't show this picture again (SCREEN: 1 is the leftmost monitor)
  fetch [N]         download the pictures of the character's list (default 15) from 4kwallpapers.com
  status            monitors, pictures, what comes next
  on [MINUTES]      a new one at login and every MINUTES (default 30)
  off               stop changing
  portrait [FILE]   make the picture next to the terminal banner

The list (wallpapers.txt) was picked by hand from the site's titles and tags, because its searches mix characters. Downloads stay in the wallpapers folder on
your machine; they belong to their artists and are for personal use. Your own pictures in that folder join in."""
import ast, json, os, pathlib, random, re, subprocess, sys, time, urllib.request

# pyenv, conda ... : their python3 can't see the system's Pillow package; the system's own python can
if sys.executable != "/usr/bin/python3" and os.access("/usr/bin/python3", os.X_OK) and not os.environ.get("KIT_PY"):
    try: import PIL                                          # noqa: F401
    except ImportError: os.execve("/usr/bin/python3", ["/usr/bin/python3", *sys.argv], {**os.environ, "KIT_PY": "1"})

HOME = pathlib.Path.home()
KIT = pathlib.Path(__file__).resolve().parent; K = KIT.name; T = K.capitalize(); WALLS = KIT / "wallpapers"; CUR = KIT / "current"; ST = KIT / "state"
BASE = os.environ.get(f"{K.upper()}_WALL_BASE", "https://4kwallpapers.com")
UA = "Mozilla/5.0 (X11; Linux x86_64; rv:130.0) Gecko/20100101 Firefox/130.0"
def wanted():
    """id -> page, from the hand-picked list, without the ones you said "never" to"""
    t = (KIT / "wallpapers.txt").read_text() if (KIT / "wallpapers.txt").exists() else ""
    try: no = (ST / "never").read_text().split()
    except OSError: no = []
    return {l.rsplit("-", 1)[1]: l for l in t.split() if l.rsplit("-", 1)[-1] not in no and re.fullmatch(r"[a-z0-9-]+/[a-z0-9-]+-\d+", l)}
UNITS = HOME / ".config/systemd/user"
try:
    from PIL import Image, ImageFilter, ImageOps, ImageStat
except ImportError:
    Image = None


def sh(*a):
    try: return subprocess.run(a, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as e: return subprocess.CompletedProcess(a, 1, '', str(e))


def _xrandr():
    out = sh("xrandr", "--listmonitors").stdout
    return [(n, int(w), int(h), int(x), int(y)) for n, w, h, x, y in
            re.findall(r"^\s*\d+:\s+[+*]*(\S+)\s+(\d+)/\d+x(\d+)/\d+([+-]\d+)([+-]\d+)", out, re.M)]


def parse_mutter(state):
    """GetCurrentState() -> [(name, w, h, x, y)]. Sizes are the real pixels of each screen's current mode.
    shortcut: logical x/y are multiplied by their scale, exact only when all screens share one scale."""
    _serial, mons, logical, _props = state
    cur = {}
    for spec, modes, _p in mons:
        for md in modes:
            if md[6].get("is-current"):
                cur[spec[0]] = (int(md[1]), int(md[2]))
    out = []
    for x, y, scale, _tr, _primary, specs, _p in logical:
        for s in specs[:1]:                                  # mirrored screens count once
            if s[0] in cur:
                out.append((s[0], cur[s[0]][0], cur[s[0]][1], round(x * scale), round(y * scale)))
    return out


def gvariant(text):
    """gdbus prints GVariant text: Python literals apart from type prefixes, <boxed values> and true/false."""
    out = []
    for i, p in enumerate(re.split(r"('(?:[^'\\]|\\.)*')", text)):           # odd parts are quoted strings: left alone
        if i % 2 == 0:
            p = re.sub(r"@[a-z(){}]+ |\b(?:u?int(?:16|32|64)|byte|double|handle|objectpath|signature) |[<>]", "", p)
            p = re.sub(r"\btrue\b", "True", re.sub(r"\bfalse\b", "False", p))
        out.append(p)
    return ast.literal_eval("".join(out))


def _mutter():
    r = sh("gdbus", "call", "--session", "--dest", "org.gnome.Mutter.DisplayConfig", "--object-path", "/org/gnome/Mutter/DisplayConfig",
           "--method", "org.gnome.Mutter.DisplayConfig.GetCurrentState")
    return parse_mutter(gvariant(r.stdout))


def monitors():
    """[(name, w, h, x, y)] from the session (Mutter on Wayland, xrandr otherwise, either as the fallback); remembered,
    so the background timer still works without a display."""
    order = (_mutter, _xrandr) if os.environ.get("XDG_SESSION_TYPE") == "wayland" else (_xrandr, _mutter)
    for f in order:
        try:
            m = f()
            if m:
                ST.mkdir(parents=True, exist_ok=True); (ST / "monitors.json").write_text(json.dumps(m)); return m
        except Exception:
            pass
    try:
        return [tuple(x) for x in json.loads((ST / "monitors.json").read_text())]
    except Exception:
        print("  (couldn't read your monitors - assuming one 1920x1080 screen; install x11-xserver-utils)")
        return [("default", 1920, 1080, 0, 0)]


def canvas(mons):
    x0, y0 = min(m[3] for m in mons), min(m[4] for m in mons)
    return x0, y0, max(m[3] + m[1] for m in mons) - x0, max(m[4] + m[2] for m in mons) - y0


def pool():
    """The pictures that may be shown. A downloaded one that is not on the list (an older version fetched other people too) is deleted."""
    ok = wanted(); f = []
    for p in sorted(WALLS.glob("*")):
        m = re.fullmatch(r"(\d+)-\d+x\d+", p.stem)
        if m and ok and m[1] not in ok: p.unlink()
        elif p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"): f.append(p)
    return f or [p for p in [KIT / f"{K}-wallpaper-3840x1080.jpg"] if p.exists()]


class Bag:
    """A shuffled pile: every picture comes up once, then the pile is shuffled again. It is kept on disk, so a new login goes on where it was."""
    def __init__(self, files):
        self.files = {f.name: f for f in files}
        try: d = json.loads((ST / "bag.json").read_text())
        except (OSError, ValueError): d = {}
        self.now = d.get("now", []); self.left = [n for n in d.get("left", []) if n in self.files]; self.last = [n for n in d.get("last", []) if n in self.files]; known = {*d.get("left", []), *d.get("known", [])}
        for n in self.files:
            if known and n not in known: self.left.insert(random.randint(0, len(self.left)), n)            # new pictures join the running round
    def take(self):
        if not self.left:
            self.left = random.sample(list(self.files), len(self.files)); far = max(1, min(len(self.last), len(self.files) - 1))
            recent = [n for n in self.left if n in self.last[-far:]]
            if len(self.files) > len(recent): self.left = [n for n in self.left if n not in recent] + recent if len(recent) * 2 > len(self.left) else self._apart(recent)
        n = self.left.pop(0); self.last = (self.last + [n])[-4:]; return self.files[n]
    def _apart(self, recent):                        # what was on the screens just now goes to the second half of the new round
        rest = [n for n in self.left if n not in recent]
        for n in recent: rest.insert(random.randint(len(rest) // 2 + 1, len(rest)) if len(rest) > 1 else len(rest), n)
        return rest
    def back(self, f): self.left.insert(0, f.name); self.last = self.last[:-1]
    def save(self): ST.mkdir(parents=True, exist_ok=True); (ST / "bag.json").write_text(json.dumps({"left": self.left, "last": self.last, "now": self.now, "known": list(self.files)}))


def cover(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    l, t = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((l, t, l + w, t + h))


def gset(schema, key, val):
    sh("gsettings", "set", schema, key, val)


def set_wall(path):
    uri = f"'file://{path}'"
    kit, want = str(HOME / ".local/share/character-kit/kit.py"), [("background", "picture-uri", uri), ("background", "picture-uri-dark", uri), ("background", "picture-options", "'spanned'"),
                                                                   ("screensaver", "picture-uri", uri), ("screensaver", "picture-options", "'spanned'")]
    r = sh("python3", kit, "write", *[x for s, k, v in want for x in (f"/org/gnome/desktop/{s}/{k}", v)])      # one change, not five
    if r.returncode or not pathlib.Path(kit).exists():
        for s, k, v in want: gset(f"org.gnome.desktop.{s}", k, v)
    sh("python3", str(HOME / ".local/share/character-kit/kit.py"), "look", "wallpaper", str(path))      # the other desktops


def other_character():
    """True when a different character took over since: then this program has nothing to change any more."""
    try: return json.loads((HOME / ".local/share/character-kit/state.json").read_text()).get("active") not in (None, K)
    except (OSError, ValueError): return False


def just_changed():
    """An install is running, or the picture is fresh: a new timer fires at once, and two changes in a row can freeze GNOME 46 (see kit.py)."""
    return (HOME / ".local/share/character-kit/stage").exists() or any(time.time() - f.stat().st_mtime < 120 for f in CUR.glob("wall-*.jpg"))


def rotate():
    if other_character():
        timer_off(); sys.exit("another character is on - wallpaper left alone")
    mons = sorted(monitors(), key=lambda m: (m[3], m[4]))
    if re.search("kde|xfce", os.environ.get("XDG_CURRENT_DESKTOP", ""), re.I): mons = mons[:1]      # they show one picture per screen, not one across all
    x0, y0, W, H = canvas(mons); files = pool()
    if not files:
        sys.exit(f"no wallpapers yet - run: {K} wallpaper fetch")
    bag = Bag(files)
    if Image is None:                                   # no Pillow: can't resize or combine, so one picture as it is
        path = bag.take(); bag.now = [path.name]; print(f"  {path.name} (install python3-pil to fit it to your screens)")
    else:
        picks = []
        while len(picks) < len(mons):
            f = bag.take()
            with Image.open(f) as im: spans = len(mons) > 1 and abs(im.width / im.height - W / H) < 0.1 * W / H
            if spans and picks and len(files) > len(mons): bag.back(f); picks += [picks[-1]] * (len(mons) - len(picks)); break
            if spans: picks = [f]; break
            picks.append(f)
        bag.now = [p.name for p in picks]
        if len(picks) == 1: im = cover(Image.open(picks[0]).convert("RGB"), W, H)
        else:
            im = Image.new("RGB", (W, H))
            for (n, w, h, x, y), f in zip(mons, picks): im.paste(cover(Image.open(f).convert("RGB"), w, h), (x - x0, y - y0))
        CUR.mkdir(parents=True, exist_ok=True)
        path = CUR / f"wall-{int(time.time() * 1000)}.jpg"; im.save(path, quality=90)
        for old in CUR.glob("wall-*.jpg"):
            if old != path: old.unlink()
        print(f"  {', '.join(p.stem for p in dict.fromkeys(picks))}: set. {len(bag.left)} more before any comes back")
    set_wall(path); bag.save()


def never(screen=None):
    now = [n for n in Bag(pool()).now if (WALLS / n).exists()]
    if len(set(now)) > 1 and screen is None: sys.exit("  which one? " + "   ".join(f"{i} = {n}" for i, n in enumerate(now, 1)) + "\n  for example: wallpaper never 1")
    if not now or not 1 <= (screen or 1) <= len(now): sys.exit("  no downloaded picture there")
    f = WALLS / now[(screen or 1) - 1]; wid = f.name.split("-")[0]
    if not re.fullmatch(r"\d+-\d+x\d+", f.stem): sys.exit(f"  {f.name} is your own picture: delete it from {WALLS} yourself")
    with open(ST / "never", "a") as o: o.write(wid + "\n")
    f.unlink(); print(f"  {f.stem} won't come back"); rotate()


def get(url, binary=False, ref=None):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **({"Referer": ref} if ref else {})})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = r.read()
    return d if binary else d.decode("utf-8", "replace")


def best_size(vs, W, H, mw, mh):
    """vs = [(w, h, url)]: the whole-desktop size if the site has it, else the smallest landscape one that still covers a monitor."""
    for v in vs:
        if (v[0], v[1]) == (W, H): return v
    land = [v for v in vs if v[0] >= v[1]]
    big = [v for v in land if v[0] >= mw and v[1] >= mh]
    shaped = [v for v in big if abs(v[0] / v[1] - mw / mh) < 0.08 * mw / mh]
    pick = shaped or big
    return min(pick, key=lambda v: v[0] * v[1]) if pick else max(land or vs, key=lambda v: v[0] * v[1])


def fetch(n=15):
    mons = monitors(); _, _, W, H = canvas(mons); mw, mh = max(m[1] for m in mons), max(m[2] for m in mons); WALLS.mkdir(parents=True, exist_ok=True); pool()
    have = {m[1] for f in WALLS.glob("*") if (m := re.match(r"(\d+)-", f.name))}; todo = [i for i in wanted() if i not in have]; random.shuffle(todo); got = 0
    print(f"  your desktop: {len(mons)} monitor(s), {W}x{H} total")
    for wid in todo[:max(0, n - len(have))]:
        page = f"{BASE}/{wanted()[wid]}.html"
        try:
            vs = [(int(w), int(h), u) for u, w, h in re.findall(rf'(/images/wallpapers/[a-z0-9-]+-(\d+)x(\d+)-{wid}\.(?:jpe?g|png))', get(page))]
            if not vs: print(f"  skipped {wid}: no picture on its page"); continue
            w, h, u = best_size(vs, W, H, mw, mh); data = get(BASE + u, binary=True, ref=page)
            if len(data) < 20000: continue
            out = WALLS / f"{wid}-{w}x{h}{pathlib.Path(u).suffix}"; out.write_bytes(data)
            if Image:
                try: Image.open(out).verify()
                except Exception: out.unlink(); continue
            got += 1; print(f"  ✓ {out.name}  ({len(data) // 1024} KB)")
        except Exception as e: print(f"  skipped {wid}: {e}")
        time.sleep(1)                                   # be gentle with the site
    print(f"  {got} new, {len(list(WALLS.glob('*')))} pictures in {WALLS}")
    if not got and not have: print("  nothing downloaded (the site may be blocking scripts). Put your own pictures in that folder instead.")
    return got


def sc(*a):
    return sh("systemctl", "--user", *a)


def timer_on(minutes=30):
    UNITS.mkdir(parents=True, exist_ok=True)
    (UNITS / f"{K}-wallpaper.service").write_text(
        f"[Unit]\nDescription={T} wallpaper\n\n[Service]\nType=oneshot\nExecStart={KIT}/{K}-wallpaper rotate\n")
    (UNITS / f"{K}-wallpaper.timer").write_text(
        f"[Unit]\nDescription=Change the {T} wallpaper\n\n[Timer]\nOnStartupSec=30s\nOnUnitActiveSec={minutes}min\n\n"
        "[Install]\nWantedBy=timers.target\n")
    sc("daemon-reload"); r = sc("enable", "--now", f"{K}-wallpaper.timer")
    if r.returncode and not os.path.isdir("/run/systemd/system"):                          # no systemd here: a small loop, started at login
        auto = HOME / f".config/autostart/{K}-wallpaper.desktop"; auto.parent.mkdir(parents=True, exist_ok=True)
        auto.write_text(f"[Desktop Entry]\nType=Application\nName={T} wallpaper\nExec={KIT}/{K}-wallpaper loop {minutes}\n")
        subprocess.Popen([sys.argv[0], "loop", str(minutes)], start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         env={k: v for k, v in os.environ.items() if k != "DCONF_PROFILE"})      # not the installer's private copy of the settings; r.returncode = 0
    print(f"  ✓ new wallpaper at login and every {minutes} min" if r.returncode == 0 else f"  timer not started: {r.stderr.strip()}")


def timer_off():
    sc("disable", "--now", f"{K}-wallpaper.timer")
    (HOME / f".config/autostart/{K}-wallpaper.desktop").unlink(missing_ok=True)
    for u in ("service", "timer"): (UNITS / f"{K}-wallpaper.{u}").unlink(missing_ok=True)
    sc("daemon-reload"); print("  ✓ wallpaper rotation off")


def portrait(src=None):
    if Image is None: sys.exit("needs Pillow: sudo apt install python3-pil")
    f = pathlib.Path(src).expanduser() if src else random.choice(pool())
    im = Image.open(f).convert("RGB"); im.thumbnail((960, 960))
    side = int(min(im.size) * 0.9); edges = ImageOps.autocontrast(im.convert("L")).filter(ImageFilter.FIND_EDGES)
    best, bx = -1, 0                                    # the busiest (most detailed) square: usually the face and helmet
    for i in range(13):
        x = round((im.width - side) * i / 12)
        s = ImageStat.Stat(edges.crop((x, 0, x + side, side))).sum[0]
        if s > best: best, bx = s, x
    g = ImageOps.autocontrast(im.crop((bx, 0, bx + side, side)).convert("L").resize((310, 310), Image.LANCZOS))
    im.crop((bx, 0, bx + side, side)).resize((310, 310), Image.LANCZOS).save(KIT / f"{K}-portrait.png")   # in its own colors
    print(f"  ✓ banner portrait from {f.name} (open a new terminal; run again for another one)")


def status():
    mons = monitors(); _, _, W, H = canvas(mons)
    print(f"monitors: {len(mons)}  desktop {W}x{H}  " + "  ".join(f"{m[0]} {m[1]}x{m[2]}+{m[3]}+{m[4]}" for m in mons))
    print(f"wallpapers: {len(list(WALLS.glob('*')))} in {WALLS}")
    b = Bag(pool()); print(f"this round: {len(b.left) or len(b.files)} of {len(b.files)} still to come")
    print("rotation:", sc("is-active", f"{K}-wallpaper.timer").stdout.strip() or "off")


if __name__ == "__main__":
    c = (sys.argv[1:] or ["status"])[0]; a = sys.argv[2:]
    if c == "fetch": fetch(int(a[0]) if a else 15)
    elif c == "next": rotate()
    elif c == "rotate": just_changed() or rotate()                                    # the timer
    elif c == "never": never(int(a[0]) if a else None)
    elif c == "on": timer_on(int(a[0]) if a else 30)
    elif c == "off": timer_off()
    elif c == "shape":
        _, _, W, H = canvas(monitors()); print("wide" if W > 2.6 * H else "single")
    elif c == "loop":
        while True: just_changed() or rotate(); time.sleep(60 * int(a[0]))
    elif c == "portrait": portrait(a[0] if a else None)
    elif c == "status": status()
    else: print(__doc__)
