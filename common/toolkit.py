"""The commands every character shares. Pure Python, nothing to install; a character's file (persona.py) adds names, colors, voice and scenes.
Scenes are drawn from the real numbers. Piped output is plain tab-separated text:  COMMAND ports | grep 22"""
import math, os, random, re, select, shutil, signal, subprocess, sys, textwrap, threading, time

HOME = os.path.expanduser("~")
HERE = os.path.dirname(os.path.realpath(__file__))
OUT = sys.stdout
K = None                                              # the character (a module), set by main()
R, B = "\x1b[0m", "\x1b[1m"

# id: (group, what it does, "like", usage, examples)
TOOLS = {
    "status": ("see", "CPU cores, memory, disks, heat, battery, busiest programs", "htop, df, sensors", "", ["status"]),
    "top": ("see", "all programs live; sort, filter, stop one", "htop", "[NAME]", ["top", "top firefox"]),
    "disk": ("see", "what fills a folder; walk in and out", "df, du, ncdu", "[FOLDER]", ["disk", "disk /var"]),
    "logs": ("see", "errors since the last start, grouped and counted", "journalctl", "[SERVICE] [-f]", ["logs", "logs ssh", "logs -f"]),
    "services": ("see", "failed services and why; look at one, restart it", "systemctl", "[NAME] | restart NAME", ["services", "services docker", "services restart nginx"]),
    "net": ("net", "speed now, your addresses, who you're connected to", "nload, ss, ip", "", ["net"]),
    "ports": ("net", "what is listening here, and who can reach it", "ss -tulpn", "[PORT|NAME]", ["ports", "ports 8080"]),
    "check": ("net", "are these ports open on that host", "nc -zv", "HOST [PORTS]", ["check example.com", "check 10.0.0.5 22,443,8000-8010"]),
    "ping": ("net", "delay, jitter and loss, as a live graph", "ping", "HOST", ["ping 1.1.1.1"]),
    "dns": ("net", "every DNS record of a name", "dig", "NAME", ["dns example.com"]),
    "web": ("net", "where a page's time goes, headers, certificate expiry", "curl -v", "URL", ["web example.com"]),
    "listen": ("net", "wait on a port, show who connects and what they send", "nc -l", "PORT", ["listen 9000"]),
    "serve": ("net", "share a folder on your network over HTTP", "python3 -m http.server", "[FOLDER] [PORT]", ["serve", "serve ~/Downloads 8000"]),
    "kill": ("do", "stop a program by port, name or number (asks first)", "kill, fuser", ":PORT | NAME | PID", ["kill :8080", "kill firefox"]),
    "clean": ("do", "what can be freed, and how much (asks for each)", "apt clean, journalctl --vacuum", "", ["clean"]),
    "updates": ("do", "waiting updates, security ones first, restart needed?", "apt, snap, flatpak", "", ["updates"]),
    "containers": ("do", "Docker / Podman containers with their load", "docker ps, docker stats", "", ["containers"]),
    "k8s": ("do", "cluster health: nodes, broken pods, warnings (read-only)", "kubectl get", "", ["k8s"]),
}
PLAIN = {
    "timer": ("countdown, then a notification", "TIME [LABEL]"), "clock": ("time in big digits", ""), "show": ("screensaver from this machine's live numbers", ""),
    "say": ("a speech bubble", "TEXT"), "quip": ("one line in character", ""), "wallpaper": ("next one; never = not this one again", "[never|fetch|on|off|status]"),
    "portrait": ("new picture next to the banner", "[FILE]"), "banner": ("what a new terminal shows", ""), "anim": ("terminal animation on or off", "on|off"),
    "off": ("no more reactions to your commands", ""), "on": ("reactions back on", ""), "doctor": ("what works, and how to fix the rest", ""), "help": ("this page, or one command", "[COMMAND]")}
GROUPS = (("see", "Look at this machine"), ("net", "Network"), ("do", "Act"))


# ── basics ──────────────────────────────────────────────────────────────────
_esc = {}
def fg(c):
    if c not in _esc: _esc[c] = "\x1b[38;2;%d;%d;%dm" % c
    return _esc[c]
def bg(c): return "\x1b[48;2;%d;%d;%dm" % c
def mix(a, b, k): return (int(a[0] + (b[0] - a[0]) * k), int(a[1] + (b[1] - a[1]) * k), int(a[2] + (b[2] - a[2]) * k))
def cfg(n=""): return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(HOME, ".config"), K.ID, n)
def cache(n): return os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.join(HOME, ".cache"), f"{K.ID}-{n}")
def env(n, d=None): return os.environ.get(f"{K.ID.upper()}_{n}", d)
def size(): s = shutil.get_terminal_size((80, 24)); return s.columns, s.lines
def tty_ok(): return OUT.isatty() and os.environ.get("TERM", "dumb") != "dumb"
def anim_ok(): return tty_ok() and not env("NO_ANIM") and not os.path.exists(cfg("no-anim"))
def is_on(): return not env("OFF") and not os.path.exists(cfg("off"))
def read(p, d=""):
    try:
        with open(p, encoding="utf-8", errors="replace") as f: return f.read()
    except OSError: return d
def sh(*a, timeout=20):
    try: return subprocess.run(a, capture_output=True, text=True, errors="replace", timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as e: return subprocess.CompletedProcess(a, 127, "", str(e))
def has(x): return shutil.which(x) is not None
def human(n):
    for u in ("B", "K", "M", "G", "T"):
        if n < 1024 or u == "T": return f"{n:.0f}{u}" if u == "B" or n >= 100 else f"{n:.1f}{u}"
        n /= 1024
def ago(s): return f"{int(s)}s" if s < 60 else f"{int(s // 60)}m" if s < 3600 else f"{int(s // 3600)}h{int(s % 3600 // 60):02d}" if s < 86400 else f"{int(s // 86400)}d{int(s % 86400 // 3600)}h"
def heat(f): return K.BAD if f >= .9 else K.WARN if f >= .7 else K.MAIN
def clean_text(s): return re.sub(r"[\x00-\x08\x0b-\x1f\x7f-\x9f]", "·", s)      # nothing from the network or a log can control your terminal
def line(msg, err=False):
    f, msg = sys.stderr if err else OUT, msg.replace("{call}", getattr(K, "CALL", ""))
    f.write(f"{fg(K.MAIN)}{K.MARK} {fg(K.PALE)}{msg}{R}\n" if f.isatty() else msg + "\n")
def voice(tool, ok, plain):
    """A tool's last line: the plain result, with the character's words in front."""
    words = K.VOICE.get(tool, ("", "")); w = words[0 if ok else 1]; line(f"{w} {plain}".strip())
def ask(q):
    if not sys.stdin.isatty(): return False
    try: return input(f"{fg(K.MAIN)}{K.MARK} {fg(K.PALE)}{q} {fg(K.DIM)}[y/N]{R} ").strip().lower() in ("y", "yes")
    except (EOFError, KeyboardInterrupt): print(); return False
def usage(t): line(f"{K.CMD} {K.NAMES[t]} {TOOLS[t][3]}"); return 2


# ── drawing ─────────────────────────────────────────────────────────────────
class Px:
    """Pixels, two per character cell (half blocks), so they are square. None is transparent."""
    def __init__(s, w, h, back=None): s.w, s.h = w, h; s.a = [r[:] for r in back] if back else [[None] * w for _ in range(h)]
    def dot(s, x, y, c, k=1.0):
        x, y = int(x), int(y)
        if 0 <= x < s.w and 0 <= y < s.h: s.a[y][x] = c if k >= 1 else mix(s.a[y][x] or K.SPACE, c, k)
    def soft(s, x, y, c, k=1.0):                      # a point between pixels
        x0, y0 = math.floor(x), math.floor(y); fx, fy = x - x0, y - y0
        for dx, dy, q in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
            if q > .05: s.dot(x0 + dx, y0 + dy, c, q * k)
    def line(s, x0, y0, x1, y1, c, k=1.0):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for i in range(n + 1): s.dot(x0 + (x1 - x0) * i / n + .5, y0 + (y1 - y0) * i / n + .5, c, k)
    def rect(s, x, y, w, h, c, k=1.0):
        for yy in range(int(y), int(y + h)):
            for xx in range(int(x), int(x + w)): s.dot(xx, yy, c, k)
    def disc(s, cx, cy, r, c, k=1.0):
        for y in range(int(cy - r - 1), int(cy + r + 2)):
            for x in range(int(cx - r - 1), int(cx + r + 2)):
                e = r + .5 - math.hypot(x - cx, y - cy)
                if e > 0: s.dot(x, y, c, k * min(1, e))
    def ring(s, cx, cy, r, c, k=1.0, a0=0.0, a1=1.0, squash=1.0, w=1.0):
        n = max(8, int(r * 6.5 * (a1 - a0)))
        for i in range(n):
            a = (a0 + (a1 - a0) * i / n) * math.tau
            for q in range(max(1, int(w))): s.soft(cx + (r - q) * math.cos(a), cy + (r - q) * math.sin(a) * squash, c, k)
    def glow(s, cx, cy, r, c, k=1.0):
        for y in range(max(0, int(cy - r)), min(s.h, int(cy + r) + 1)):
            for x in range(max(0, int(cx - r)), min(s.w, int(cx + r) + 1)):
                e = 1 - math.hypot(x - cx, y - cy) / r
                if e > 0: s.dot(x, y, c, k * e * e)
    def poly(s, pts, c, k=1.0):
        for y in range(max(0, int(min(p[1] for p in pts))), min(s.h - 1, int(max(p[1] for p in pts)) + 1) + 1):
            xs = sorted(a[0] + (y - a[1]) * (b[0] - a[0]) / (b[1] - a[1]) for a, b in zip(pts, pts[1:] + pts[:1]) if (a[1] <= y) != (b[1] <= y))
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(round(a), round(b) + 1): s.dot(x, y, c, k)
    def art(s, x, y, rows, col):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in col: s.dot(x + i, y + j, col[ch])


def rnd(i): return (math.sin(i * 12.9898) * 43758.5453) % 1        # always the same "random" number for i
def pace(rate): return min(1, math.log10(1 + rate / 200) / 5)       # bytes per second -> 0..1, so quiet and busy both show


def still(f):
    """The part of a scene that never moves: drawn once per size."""
    memo = {}
    def g(w, h, *a):
        k = (w, h, *a)
        if k not in memo: memo.clear(); p = Px(w, h); f(p, w, h, *a); memo[k] = p.a
        return Px(w, h, memo[k])
    return g


def cells(px):                                        # two pixel rows -> one row of characters
    out = []
    for y in range(0, px.h - 1, 2):
        out.append([(b, None, "▄", 0) if a is None and b is not None else (a, b, "▀" if a is not None else " ", 0) for a, b in zip(px.a[y], px.a[y + 1])])
    return out


def ansi(row):
    o, last = [], None
    for f, b, ch, bold in row:
        if (f, b, bold) != last: o.append(R + (B if bold else "") + (fg(f) if f else "") + (bg(b) if b else "")); last = (f, b, bold)
        o.append(ch)
    return "".join(o) + R


class View:
    """Full-screen page. Only rows that changed are sent, so it stays light on the terminal too."""
    def __enter__(s):
        import termios, tty
        s.t = termios; s.fd = sys.stdin.fileno(); s.old = termios.tcgetattr(s.fd); tty.setcbreak(s.fd); s.seen = {}; s.C = s.R = 0
        OUT.write("\x1b[?1049h\x1b[?25l\x1b[2J"); OUT.flush(); signal.signal(signal.SIGTERM, lambda *a: sys.exit(143)); return s
    def __exit__(s, e, *a):
        OUT.write(R + "\x1b[?25h\x1b[?1049l"); OUT.flush(); s.t.tcsetattr(s.fd, s.t.TCSADRAIN, s.old); return e is KeyboardInterrupt
    def begin(s):
        n = size()
        if n != (s.C, s.R): s.C, s.R = n; s.seen = {}; OUT.write("\x1b[2J")
        s.g = [[(None, None, " ", 0)] * (s.C - 1) for _ in range(s.R)]
    def text(s, y, x, t, col=None, bold=0, back=None):
        if 0 <= y < s.R:
            row = s.g[y]
            for i, ch in enumerate(t[:max(0, s.C - 1 - x)]): row[x + i] = (col or K.TEXT, back or row[x + i][1], ch, bold)
    def bar(s, y, x, f, w, col=None):
        f = max(0, min(1, f)); n = f * w; s.text(y, x, "━" * int(n) + ("╸" if n % 1 >= .5 else ""), col or heat(f)); s.text(y, x + int(n) + (n % 1 >= .5), "━" * (w - int(n) - (n % 1 >= .5)), K.LINE)
    def pix(s, y, px, x=0):
        for j, row in enumerate(cells(px)):
            if 0 <= y + j < s.R: s.g[y + j][x:x + len(row)] = row[:s.C - 1 - x]
    def flush(s):
        o = []
        for y, row in enumerate(s.g):
            if s.seen.get(y) != row: o.append(f"\x1b[{y + 1};1H" + ansi(row)); s.seen[y] = row[:]
        if o: OUT.write("\x1b[?2026h" + "".join(o) + "\x1b[?2026l"); OUT.flush()
    def key(s, t):
        if not select.select([s.fd], [], [], t)[0]: return ""
        k = os.read(s.fd, 32).decode(errors="ignore")
        return {"\x1b[A": "up", "\x1b[B": "down", "\x1b[C": "right", "\x1b[D": "left", "\x1bOA": "up", "\x1bOB": "down", "\x1bOC": "right", "\x1bOD": "left",
                "\x1b[5~": "pgup", "\x1b[6~": "pgdn", "\n": "enter", "\r": "enter", "\x1b": "esc", "\x7f": "back", "\x08": "back"}.get(k, k[:1] if k[:1] != "\x1b" else "")


def scene(role, w, h, t, d):
    try: return K.SCENES[role](w, h, t, d)
    except (ZeroDivisionError, IndexError, ValueError, KeyError): return Px(w, h)               # a tiny window is no reason to stop


def live(tool, role, collect, paint, every=1.0, keys="q  close", on_key=None, fps=10):
    """A page: title, the character's scene on top, the numbers below."""
    with View() as v:
        t0, last, d, dirty, h = time.time(), 0, None, True, 0
        while True:
            now = time.time()
            if now - last >= every: d, last, dirty = collect(), now, True
            if dirty or size() != (v.C, v.R):
                v.begin(); h = 14 if v.R >= 38 else 10 if v.R >= 28 else 7 if v.R >= 22 else 0
                v.text(0, 1, f"{K.MARK} {K.NAMES.get(tool, tool).upper()}", K.MAIN, 1); v.text(0, 5 + len(K.NAMES.get(tool, tool)), TOOLS[tool][1] if tool in TOOLS else "", K.DIM)
                paint(v, 1 + h, d); v.text(v.R - 1, 1, keys, K.DIM); dirty = False
            if h and anim_ok() or h and now - t0 < .1: v.pix(1, scene(role, v.C - 1, h * 2, now - t0, d))
            v.flush(); k = v.key(1 / fps if h and anim_ok() else max(.05, every - (time.time() - last)))
            if k in ("q", "esc") and not (on_key and getattr(on_key, "typing", False)): return d
            if k and on_key: d = on_key(k, d) or d; dirty = True


def work(role, fn, d=None, rows=6, least=.55):
    """Runs fn() while the character's scene plays in place. The last frame stays above the result."""
    d = {} if d is None else d
    if not tty_ok(): return fn()
    box = {}
    def go():
        try: box["r"] = fn()
        except BaseException as e: box["e"] = e
    th = threading.Thread(target=go, daemon=True); th.start(); t0 = time.time(); w = min(size()[0] - 1, 110)
    if anim_ok() and size()[1] > rows + 6:
        OUT.write("\x1b[?25l" + "\n" * rows)
        try:
            while True:
                t = time.time() - t0; done = not th.is_alive() and t >= least; d["done"] = done
                OUT.write(f"\x1b[?2026h\x1b[{rows}A" + "".join(ansi(r) + "\x1b[K\n" for r in cells(scene(role, w, rows * 2, t, d))) + "\x1b[?2026l"); OUT.flush()
                if done: break
                time.sleep(.06)
        finally: OUT.write("\x1b[?25h"); OUT.flush()
    th.join()
    if "e" in box: raise box["e"]
    return box["r"]


def table(head, rows, cols=None, title=None):
    """rows: lists of text; cols(row) -> a color per cell. Plain tab-separated text when piped."""
    if not OUT.isatty(): return OUT.write("".join("\t".join(str(c) for c in r) + "\n" for r in rows))
    C = size()[0]; w = [max(len(str(r[i])) for r in [head, *rows]) for i in range(len(head))]
    w[-1] = max(8, min(w[-1], C - 5 - sum(w[:-1]) - 2 * (len(w) - 1)))
    if title: OUT.write(f"\n  {B}{fg(K.MAIN)}{title}{R}\n")
    OUT.write("\n  " + fg(K.DIM) + "  ".join(h.ljust(w[i]) for i, h in enumerate(head)).rstrip() + f"{R}\n  {fg(K.LINE)}{'─' * min(C - 4, sum(w) + 2 * (len(w) - 1))}{R}\n")
    for r in rows:
        cc = cols(r) if cols else [K.TEXT] * len(r)
        OUT.write("  " + "  ".join(fg(cc[i]) + str(c)[:w[i]].ljust(w[i]) for i, c in enumerate(r)) + R + "\n")
    OUT.write("\n")


def spark(px, x, y, w, h, vals, col, top=None):
    """A filled graph of the last w values, newest at the right."""
    vals = vals[-w:]; top = top or max([v for v in vals if v is not None] or [1]) or 1
    for i, v in enumerate(vals):
        xx = x + w - len(vals) + i
        if v is None: px.dot(xx, y + h - 1, K.BAD); continue
        n = min(1, v / top) * (h - 1)
        for j in range(int(n) + 1): px.dot(xx, y + h - 1 - j, col, 1 if j >= int(n) else .22 + .4 * j / max(1, h))


# ── this machine's numbers ──────────────────────────────────────────────────
HZ, PAGE = os.sysconf("SC_CLK_TCK"), os.sysconf("SC_PAGE_SIZE")
def cpu_times():
    o = {}
    for l in read("/proc/stat").split("\n"):
        if l.startswith("cpu"): p = l.split(); v = [int(x) for x in p[1:9]]; o[p[0]] = (sum(v), v[3] + v[4])
    return o


def procs():
    o = {}
    for p in os.listdir("/proc"):
        if p.isdigit():
            t = read(f"/proc/{p}/stat")
            if t: e = t.rfind(")"); f = t[e + 2:].split(); o[int(p)] = (t[t.find("(") + 1:e], int(f[11]) + int(f[12]), int(f[21]) * PAGE, f[0], int(f[17]), int(f[1]))
    return o


def cmdline(p, name=""): return clean_text(read(f"/proc/{p}/cmdline").replace("\0", " ").strip()) or f"[{name}]"
def owner(p):
    import pwd
    try: u = os.stat(f"/proc/{p}").st_uid; return pwd.getpwuid(u).pw_name
    except (OSError, KeyError): return "?"


def meminfo():
    m = {l.split(":")[0]: int(l.split()[1]) * 1024 for l in read("/proc/meminfo").strip().split("\n") if ":" in l}
    return m.get("MemTotal", 1), m.get("MemAvailable", 0), m.get("SwapTotal", 0), m.get("SwapFree", 0)


def disks():
    o, seen = [], set()
    for l in read("/proc/mounts").split("\n"):
        p = l.split()
        if len(p) > 2 and p[2] in ("ext4", "ext3", "btrfs", "xfs", "vfat", "exfat", "ntfs3", "ntfs", "fuseblk", "f2fs", "zfs", "nfs", "nfs4", "overlay") and p[0] not in seen and not p[1].startswith(("/snap", "/var/lib/docker", "/var/lib/containers", "/run")):
            seen.add(p[0]); m = p[1].replace("\\040", " ")
            try: s = os.statvfs(m)
            except OSError: continue
            if s.f_blocks: o.append((m, (s.f_blocks - s.f_bavail) * s.f_frsize, s.f_blocks * s.f_frsize))
    return sorted(o, key=lambda x: (x[0] != "/", -x[1]))


def temp():
    v = []
    for d in ("/sys/class/thermal", "/sys/class/hwmon"):
        for z in (os.listdir(d) if os.path.isdir(d) else []):
            for f in (("temp",) if "thermal" in d else [x for x in os.listdir(f"{d}/{z}") if re.match(r"temp\d+_input", x)]):
                t = read(f"{d}/{z}/{f}").strip()
                if t.lstrip("-").isdigit() and 0 < int(t) < 150000: v.append(int(t) / 1000)
    return max(v) if v else None


def battery():
    d = "/sys/class/power_supply"
    for b in (os.listdir(d) if os.path.isdir(d) else []):
        c = read(f"{d}/{b}/capacity").strip()
        if c.isdigit() and read(f"{d}/{b}/scope").strip() != "Device": return int(c), read(f"{d}/{b}/status").strip().lower()


def net_bytes():
    o = {}
    for l in read("/proc/net/dev").split("\n")[2:]:
        if ":" in l: n, v = l.split(":", 1); v = v.split(); o[n.strip()] = (int(v[0]), int(v[8]))
    return o


def _addr(h):
    import socket
    a, p = h.split(":"); raw = bytes.fromhex(a); raw = b"".join(raw[i:i + 4][::-1] for i in range(0, len(raw), 4))
    ip = socket.inet_ntop(socket.AF_INET if len(raw) == 4 else socket.AF_INET6, raw); return ip.removeprefix("::ffff:"), int(p, 16)


def sockets(want):
    """[(proto, local ip, port, remote ip, port, inode, uid)] of /proc/net, want = 'LISTEN' or 'ESTAB'"""
    o = []
    for f in ("tcp", "tcp6", "udp", "udp6"):
        for l in read(f"/proc/net/{f}").split("\n")[1:]:
            p = l.split()
            if len(p) > 9 and p[3] in ({"LISTEN": "0A" if f[0] == "t" else "07", "ESTAB": "01"}[want],): o.append((f[:3], *_addr(p[1]), *_addr(p[2]), p[9], int(p[7])))
    return o


def inode_pids():
    o = {}
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                for f in os.listdir(f"/proc/{p}/fd"):
                    try: t = os.readlink(f"/proc/{p}/fd/{f}")
                    except OSError: continue
                    if t.startswith("socket:["): o.setdefault(t[8:-1], int(p))
            except OSError: pass                      # someone else's program: needs sudo
    return o


def listeners():
    import pwd
    pids, o = inode_pids(), {}
    for pr, ip, port, _, _, ino, uid in sockets("LISTEN"):
        if pr == "udp" and port > 32767 and ino not in pids: continue
        who = pids.get(ino); name = read(f"/proc/{who}/comm").strip() if who else ""
        try: user = pwd.getpwuid(uid).pw_name
        except KeyError: user = str(uid)
        reach = "this machine" if ip.startswith("127.") or ip == "::1" else "anyone" if ip in ("0.0.0.0", "::") else ip
        k = (port, pr, who or ino if not who else who)
        if k in o and reach != "anyone": reach = o[k][3] if o[k][3] == "anyone" else reach
        o[k] = (port, pr, name or "(needs sudo)", reach, who or "", user)
    seen, out = set(), []
    for r in sorted(o.values(), key=lambda r: (r[0], r[1], r[3] != "anyone")):
        if (r[0], r[1], r[2]) not in seen: seen.add((r[0], r[1], r[2])); out.append(r)
    return out


def service(port):
    import socket
    try: return socket.getservbyport(port)
    except OSError: return {6443: "kubernetes", 9090: "prometheus", 3000: "grafana", 8080: "http-alt", 5432: "postgresql", 6379: "redis", 27017: "mongodb", 9100: "node-exporter", 2379: "etcd", 10250: "kubelet", 8443: "https-alt"}.get(port, "")


# ── look at this machine ────────────────────────────────────────────────────
class Sampler:
    """Differences between two readings: CPU per core and per program, network speed."""
    def __init__(s): s.cpu, s.pr, s.net, s.t = cpu_times(), procs(), net_bytes(), time.time(); s.hist = []; time.sleep(.12)
    def __call__(s):
        c, p, n, t = cpu_times(), procs(), net_bytes(), time.time(); dt = max(.01, t - s.t)
        use = {k: max(0, min(1, 1 - (c[k][1] - s.cpu[k][1]) / max(1, c[k][0] - s.cpu[k][0]))) for k in c if k in s.cpu}
        load = {i: (v[1] - s.pr[i][1]) / HZ / dt for i, v in p.items() if i in s.pr}
        rate = {k: ((v[0] - s.net[k][0]) / dt, (v[1] - s.net[k][1]) / dt) for k, v in n.items() if k in s.net and k != "lo"}
        s.cpu, s.pr, s.net, s.t = c, p, n, t; mt, ma, st, sf = meminfo(); s.hist = (s.hist + [use.get("cpu", 0)])[-400:]
        return {"cpu": use.get("cpu", 0), "cores": [use[k] for k in sorted((k for k in use if k != "cpu"), key=lambda k: int(k[3:]))], "mem": (mt - ma) / mt, "memt": mt, "swap": (st - sf, st), "procs": p, "load": load,
                "rate": rate, "rx": sum(v[0] for v in rate.values()), "tx": sum(v[1] for v in rate.values()), "hist": s.hist}


def status(a):
    s = Sampler()
    def lines(d): up = float(read("/proc/uptime", "0").split()[0]); return [("cpu", f"{d['cpu'] * 100:.0f}%"), ("load", " ".join(read("/proc/loadavg").split()[:3])), ("memory", f"{d['mem'] * 100:.0f}% of {human(d['memt'])}"), ("up", ago(up))]
    if not tty_ok():
        d = s(); return table(["what", "value"], lines(d) + [("disk " + m, f"{u / t * 100:.0f}% of {human(t)}") for m, u, t in disks()])
    def paint(v, y, d):
        up = float(read("/proc/uptime", "0").split()[0]); w = max(12, min(44, v.C // 2 - 26)); x2 = 24 + w + 8; y += 1
        v.text(y, 2, "processor", K.DIM); v.bar(y, 14, d["cpu"], w); v.text(y, 16 + w, f"{d['cpu'] * 100:3.0f}%  load {' '.join(read('/proc/loadavg').split()[:3])}")
        v.text(y + 1, 2, "memory", K.DIM); v.bar(y + 1, 14, d["mem"], w); v.text(y + 1, 16 + w, f"{d['mem'] * 100:3.0f}%  {human(d['mem'] * d['memt'])} of {human(d['memt'])}"); y += 2
        if d["swap"][1]: f = d["swap"][0] / d["swap"][1]; v.text(y, 2, "swap", K.DIM); v.bar(y, 14, f, w); v.text(y, 16 + w, f"{f * 100:3.0f}%  {human(d['swap'][0])} of {human(d['swap'][1])}"); y += 1
        for m, u, t in disks()[:max(1, v.R - y - 11)]: v.text(y, 2, ("disk " + m)[:11], K.DIM); v.bar(y, 14, u / t, w); v.text(y, 16 + w, f"{u / t * 100:3.0f}%  {human(t - u)} free" + (f"  {m}" if len(m) > 6 else "")); y += 1
        tc, bt = temp(), battery(); more = [("up", ago(up)), ("down", human(d["rx"]) + "/s"), ("sent", human(d["tx"]) + "/s")]
        if tc: more.append(("heat", f"{tc:.0f}°C"))
        if bt: more.append(("battery", f"{bt[0]}% {bt[1]}"))
        x = 2; y += 1
        for k, t in more: v.text(y, x, k, K.DIM); v.text(y, x + len(k) + 1, t, K.BAD if k == "heat" and tc >= 85 else K.TEXT); x += len(k) + len(t) + 4
        y += 2; v.text(y, 2, "busiest programs", K.DIM)
        for i, (p, c) in enumerate(sorted((x for x in d["load"].items() if x[1] > .001), key=lambda x: -x[1])[:max(0, v.R - y - 3)][:8]): v.text(y + 1 + i, 2, f"{c * 100:5.0f}%", heat(c)); v.text(y + 1 + i, 10, f"{human(d['procs'][p][2]):>6}", K.DIM); v.text(y + 1 + i, 18, d["procs"][p][0][:40])
    live("status", "status", s, paint, 1.0, f"q close    {K.CMD} {K.NAMES['top']}: every program")


def top(a):
    s = Sampler(); st = {"sel": 0, "sort": "cpu", "find": " ".join(a).lower(), "typing": False, "msg": "", "rows": []}; users, names = {}, {}
    def pick(d):
        rows = []
        for p, (n, _, rss, stt, th, pp) in d["procs"].items():
            if st["find"] and st["find"] not in n.lower() and st["find"] != str(p) and st["find"] not in names.setdefault(p, cmdline(p, n)).lower(): continue
            if (pp == 2 or p == 2) and not st["find"]: continue                                             # kernel threads
            rows.append((d["load"].get(p, 0), rss, p, n, stt, th))
        rows.sort(key=lambda r: (-r[0], -r[1]) if st["sort"] == "cpu" else (-r[1], -r[0]) if st["sort"] == "memory" else (r[3].lower(), r[2])); st["rows"] = rows; return rows
    if not tty_ok(): d = s(); return table(["cpu%", "memory", "pid", "user", "program"], [[f"{r[0] * 100:.1f}", human(r[1]), r[2], owner(r[2]), cmdline(r[2], r[3])] for r in pick(d)[:40]])
    def paint(v, y, d):
        rows = pick(d); n = max(1, v.R - y - 4); st["n"] = n; st["sel"] = max(0, min(st["sel"], len(rows) - 1)); off = max(0, min(st["sel"] - n // 2, len(rows) - n))
        v.text(y, 2, "processor", K.DIM); v.bar(y, 12, d["cpu"], 18); v.text(y, 31, f"{d['cpu'] * 100:3.0f}%"); v.text(y, 38, "memory", K.DIM); v.bar(y, 45, d["mem"], 18); v.text(y, 64, f"{d['mem'] * 100:3.0f}%"); v.text(y, 71, f"{len(d['procs'])} programs · by {st['sort']}" + (f" · /{st['find']}" + ("▏" if st["typing"] else "") if st["find"] or st["typing"] else ""), K.ACC)
        v.text(y + 1, 2, f"{'cpu':>5}  {'memory':>6}  {'pid':>7}  {'user':<10} {'thr':>3}  program", K.DIM)
        for i, (c, rss, p, nm, stt, th) in enumerate(rows[off:off + n]):
            sel = off + i == st["sel"]; yy = y + 2 + i; bk = K.LINE if sel else None
            if sel: v.text(yy, 1, " " * (v.C - 3), back=bk)
            v.text(yy, 2, f"{c * 100:4.0f}%", heat(c) if c > .02 else K.DIM, sel); v.text(yy, 9, f"{human(rss):>6}", heat(rss / d["memt"] * 3) if rss > d["memt"] * .02 else K.DIM); v.text(yy, 17, f"{p:>7}", K.DIM)
            v.text(yy, 26, f"{users.setdefault(p, owner(p))[:10]:<10} {th:>3}", K.DIM); v.text(yy, 42, nm, K.PALE, sel); v.text(yy, 43 + len(nm), names.setdefault(p, cmdline(p, nm)).partition(" ")[2][:200], K.DIM)
        v.text(v.R - 2, 2, st["msg"], K.WARN)
    def key(k, d):
        if st["typing"]:
            if k in ("enter", "esc"): st["typing"] = key.typing = False; st["find"] = "" if k == "esc" else st["find"]
            elif k == "back": st["find"] = st["find"][:-1]
            elif len(k) == 1 and k.isprintable(): st["find"] += k.lower(); st["sel"] = 0
            return
        st["sel"] += {"up": -1, "k": -1, "down": 1, "j": 1, "pgup": -st["n"], "pgdn": st["n"]}.get(k, 0)
        if k == "/": st["typing"] = key.typing = True; st["find"] = ""
        elif k == "s": st["sort"] = {"cpu": "memory", "memory": "name", "name": "cpu"}[st["sort"]]
        elif k in ("x", "X") and st["rows"]:
            r = st["rows"][st["sel"]]
            if st.get("sure") == (r[2], k):
                try: os.kill(r[2], signal.SIGKILL if k == "X" else signal.SIGTERM); st["msg"] = f"{r[3]} ({r[2]}) was {'killed' if k == 'X' else 'asked to stop'}"
                except PermissionError: st["msg"] = f"{r[3]} belongs to {owner(r[2])}: sudo kill {r[2]}"
                except ProcessLookupError: st["msg"] = "already gone"
                st["sure"] = None
            else: st["sure"] = (r[2], k); st["msg"] = f"press {k} again to {'KILL' if k == 'X' else 'stop'} {r[3]} ({r[2]})"; return
        if k not in ("x", "X"): st["sure"] = None; st["msg"] = ""
    key.typing = False
    live("top", "status", s, paint, 1.5, "↑↓ choose   s sort   / filter   x stop   X kill   q close", key)


def disk(a):
    root = os.path.abspath(os.path.expanduser(a[0] if a else "~")); memo = {}
    if not os.path.isdir(root): line(f"no such folder: {root}"); return 1
    def walk(d, dev, big, box):
        tot, st = 0, [d]
        while st:
            try: it = list(os.scandir(st.pop()))
            except OSError: continue
            for e in it:
                try: s = e.stat(follow_symlinks=False)
                except OSError: continue
                if s.st_dev != dev: continue
                tot += s.st_blocks * 512; box["n"] = box.get("n", 0) + 1
                if e.is_dir(follow_symlinks=False): st.append(e.path)
                elif s.st_blocks > 20000: big.append((s.st_blocks * 512, e.path))
        return tot
    def measure(d, box):
        if d in memo: return memo[d]
        rows, big = [], []
        try: it = list(os.scandir(d)); dev = os.stat(d).st_dev
        except OSError: it, dev = [], 0
        for e in it:
            try:
                s = e.stat(follow_symlinks=False); dr = e.is_dir(follow_symlinks=False)
                rows.append((s.st_blocks * 512 + (walk(e.path, dev, big, box) if dr and s.st_dev == dev else 0), e.name, dr))
                if not dr and s.st_blocks > 20000: big.append((s.st_blocks * 512, e.path))
            except OSError: pass
            box["items"] = sorted(((x[1], x[0]) for x in rows), key=lambda x: -x[1])[:12]
        memo[d] = (sorted(rows, reverse=True), sorted(big, reverse=True)[:8]); return memo[d]
    if not tty_ok(): return table(["size", "name"], [[human(s), n + ("/" if dr else "")] for s, n, dr in measure(root, {})[0]])
    st = {"dir": root, "sel": 0, "n": 9}; box = {"items": [], "used": 0}
    def go(d): st.update(dir=d, sel=0, busy=True); box.update(items=[], n=0); threading.Thread(target=lambda: (measure(d, box), st.update(busy=False)), daemon=True).start()
    def collect():
        try: s = os.statvfs(st["dir"]); box["used"] = 1 - s.f_bavail / max(1, s.f_blocks); box["free"] = s.f_bavail * s.f_frsize
        except OSError: pass
        if st["dir"] in memo: r = memo[st["dir"]][0]; box["items"] = [(n, s) for s, n, _ in r[:12]]
        return box
    def paint(v, y, d):
        rows, big = memo.get(st["dir"], ([], [])); tot = sum(r[0] for r in rows) or 1; v.text(y, 2, st["dir"], K.PALE, 1)
        v.text(y, 4 + len(st["dir"]), f"{human(tot)} here · {human(d.get('free', 0))} free on this disk" if st["dir"] in memo else f"measuring… {d.get('n', 0):,} files", K.ACC)
        nb = min(len(big), 5) if v.R - y > 18 else 0; n = max(1, v.R - y - 4 - (nb + 2 if nb else 0)); st["n"], st["rows"] = n, rows; st["sel"] = max(0, min(st["sel"], len(rows) - 1)); off = max(0, min(st["sel"] - n // 2, len(rows) - n))
        for i, (s, nm, dr) in enumerate(rows[off:off + n]):
            sel = off + i == st["sel"]; yy = y + 2 + i
            if sel: v.text(yy, 1, " " * (v.C - 3), back=K.LINE)
            v.text(yy, 2, f"{human(s):>7}", heat(s / tot * 1.5)); v.bar(yy, 11, s / tot, 20, K.MAIN); v.text(yy, 33, clean_text(nm) + ("/" if dr else ""), K.PALE if dr else K.TEXT, sel)
        if nb:
            yy = v.R - nb - 2; v.text(yy, 2, "biggest files", K.DIM)
            for i, (s, p) in enumerate(big[:nb]): v.text(yy + 1 + i, 2, f"{human(s):>7}", K.WARN); v.text(yy + 1 + i, 11, clean_text(os.path.relpath(p, st["dir"])), K.DIM)
    def key(k, d):
        st["sel"] += {"up": -1, "k": -1, "down": 1, "j": 1, "pgup": -st["n"], "pgdn": st["n"]}.get(k, 0)
        if k in ("enter", "right", "l") and st.get("rows"):
            r = st["rows"][st["sel"]]
            if r[2]: go(os.path.join(st["dir"], r[1]))
        elif k in ("back", "left", "h") and st["dir"] != "/": go(os.path.dirname(st["dir"]))
        elif k == "r": memo.pop(st["dir"], None); go(st["dir"])
    go(root); live("disk", "disk", collect, paint, .5, "↑↓ choose   → open   ← up   r measure again   q close", key)


def logs(a):
    follow = "-f" in a; unit = next((x for x in a if not x.startswith("-")), None)
    if not has("journalctl"): line("journalctl isn't here: look in /var/log"); return 1
    if follow:
        cmd = ["journalctl", "-f", "-n", "30", "-o", "short-iso", *(["-u", unit] if unit else ["-p", "4"])]; p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, errors="replace")
        line(f"live{' ' + unit if unit else ', warnings and errors'} · Ctrl+C stops")
        try:
            for l in p.stdout:
                m = re.match(r"(\S+T)?(\S{8})\S* \S+ ([^\s\[:]+)\S*:? (.*)", l); bad = re.search(r"error|fail|denied|fatal|panic|segfault", l, re.I)
                OUT.write(f"{fg(K.DIM)}{m[2]} {fg(K.ACC)}{m[3][:18]:<18} {fg(K.BAD if bad else K.TEXT)}{clean_text(m[4])}{R}\n" if m else clean_text(l) + "\n"); OUT.flush()
        except KeyboardInterrupt: print()
        finally: p.terminate()
        return
    def fetch():
        import json
        r = sh("journalctl", "-b", "--no-pager", "-o", "json", "-p", "6" if unit else "3", "-n", "4000", *(["-u", unit] if unit else [])); g = {}
        for l in r.stdout.split("\n"):
            try: j = json.loads(l)
            except ValueError: continue
            m = j.get("MESSAGE") or ""; m = m if isinstance(m, str) else "(binary)"; w = j.get("SYSLOG_IDENTIFIER") or j.get("_COMM") or "kernel"; w = w if isinstance(w, str) else "?"; k = (w, re.sub(r"0x[0-9a-f]+|\d+", "#", m))
            c = g.get(k, (0, 0, ""))[0]; g[k] = (c + 1, int(j.get("__REALTIME_TIMESTAMP", 0)) / 1e6, clean_text(m.split("\n")[0]))
        return g
    g = work("probe", fetch, {"hist": [30, 45, 25, 60, 30], "target": unit or "logs"}, rows=5)
    rows = [[c, time.strftime("%H:%M" if time.time() - t < 86400 else "%d %b", time.localtime(t)), k[0], m] for k, (c, t, m) in sorted(g.items(), key=lambda x: -x[1][1] if unit else (-x[1][0], -x[1][1]))[:25 if tty_ok() else 500]]
    if not rows: return voice("logs", True, f"nothing from {unit} since the last start (is that the service's name?)" if unit else "no errors since the last start")
    table(["times", "last", "from", "message"], rows, lambda r: [K.BAD if r[0] >= 20 else K.WARN if r[0] > 1 else K.DIM, K.DIM, K.ACC, K.TEXT])
    if tty_ok(): voice("logs", False, f"{sum(v[0] for v in g.values())} lines, {len(g)} different · live: {K.CMD} {K.NAMES['logs']}{' ' + unit if unit else ''} -f")


def services(a):
    if not has("systemctl"): line("systemd isn't running here"); return 1
    if a and a[0] in ("restart", "start", "stop") and len(a) > 1:
        u = a[1]; sysu = sh("systemctl", "cat", u).returncode == 0; cmd = ["sudo", "systemctl", a[0], u] if sysu else ["systemctl", "--user", a[0], u]
        if not ask(f"{' '.join(cmd)} ?"): return
        rc = subprocess.run(cmd).returncode; s = sh(*cmd[1 if sysu else 0:-2], "is-active", u).stdout.strip(); return voice("services", rc == 0, f"{u} is {s}")
    if a:
        for scope in ([], ["--user"]):
            r = sh("systemctl", *scope, "show", a[0], "-p", "Id,LoadState,ActiveState,SubState,ActiveEnterTimestamp,MainPID,MemoryCurrent,NRestarts,UnitFileState,Description,Result"); p = dict(x.split("=", 1) for x in r.stdout.strip().split("\n") if "=" in x)
            if p.get("LoadState") == "loaded": break
        else: line(f"no service called {a[0]}"); return 1
        mem = p.get("MemoryCurrent", ""); ok = p["ActiveState"] in ("active", "activating")
        table(["what", "value"], [["service", p["Id"]], ["does", p.get("Description", "")], ["state", f"{p['ActiveState']} ({p['SubState']})"], ["since", p.get("ActiveEnterTimestamp", "") or "-"], ["at login/boot", p.get("UnitFileState", "")], ["memory", human(int(mem)) if mem.isdigit() and int(mem) < 1 << 60 else "-"], ["restarts", p.get("NRestarts", "0")], ["result", p.get("Result", "")]], lambda r: [K.DIM, (K.GOOD if ok else K.BAD) if r[0] in ("state",) else K.TEXT])
        if tty_ok(): l = sh("journalctl", *scope, "-u", a[0], "-n", "8", "--no-pager", "-o", "cat").stdout.strip(); OUT.write("".join(f"  {fg(K.DIM)}{clean_text(x)[:size()[0] - 4]}{R}\n" for x in l.split("\n") if x) + "\n"); voice("services", ok, f"{p['Id']} is {p['ActiveState']}")
        return 0 if ok else 3
    def fetch():
        bad, run = [], 0
        for scope in ([], ["--user"]):
            run += len(sh("systemctl", *scope, "list-units", "--type=service", "--state=running", "--no-legend", "--plain").stdout.strip().split("\n"))
            for l in sh("systemctl", *scope, "list-units", "--state=failed", "--no-legend", "--plain").stdout.strip().split("\n"):
                if l.split(): u = l.split()[0]; why = sh("journalctl", *scope, "-u", u, "-n", "1", "--no-pager", "-o", "cat").stdout.strip(); bad.append([u, "yours" if scope else "system", clean_text(why) or " ".join(l.split()[4:])])
        return bad, run
    bad, run = work("status", fetch, {"cores": [.3, .5, .2, .6, .4, .3, .5, .2], "cpu": .4, "mem": .4, "hist": []}, rows=5)
    if bad: table(["failed", "of", "last words"], bad, lambda r: [K.BAD, K.DIM, K.TEXT])
    voice("services", not bad, f"{run} running, {len(bad)} failed" + (f" · look: {K.CMD} {K.NAMES['services']} {bad[0][0]}" if bad and tty_ok() else ""))
    return 3 if bad else 0


# ── network ─────────────────────────────────────────────────────────────────
def addresses():
    import json
    try: j = json.loads(sh("ip", "-j", "addr").stdout or "[]")
    except ValueError: j = []
    ips = [(i["ifname"], x["local"]) for i in j if i.get("operstate") != "DOWN" for x in i.get("addr_info", []) if x.get("scope") == "global" and x["family"] == "inet" and not i["ifname"].startswith(("veth", "br-", "docker", "cni", "flannel"))]
    gw = next((".".join(str(int(p[2][i:i + 2], 16)) for i in (6, 4, 2, 0)) for p in (l.split() for l in read("/proc/net/route").split("\n")[1:]) if len(p) > 2 and p[1] == "00000000"), "-")
    ns = re.findall(r"^nameserver (\S+)", read("/run/systemd/resolve/resolv.conf") or read("/etc/resolv.conf"), re.M); return ips, gw, ns


def peers():
    pids, o = inode_pids(), {}
    for _, _, _, ip, port, ino, _ in sockets("ESTAB"):
        if ip.startswith("127.") or ip == "::1": continue
        n = read(f"/proc/{pids[ino]}/comm").strip() if ino in pids else "?"; k = (n, ip, port); o[k] = o.get(k, 0) + 1
    return sorted(((c, *k) for k, c in o.items()), reverse=True)


def net(a):
    s = Sampler(); h = {"rx": [], "tx": []}; info = addresses()
    if not tty_ok(): return table(["count", "program", "address", "port"], peers())
    def collect(): d = s(); h["rx"] = (h["rx"] + [d["rx"]])[-300:]; h["tx"] = (h["tx"] + [d["tx"]])[-300:]; d.update(rxh=h["rx"], txh=h["tx"], peers=peers()); return d
    def paint(v, y, d):
        w = max(16, min(60, v.C // 2 - 14)); g = 4 if v.R - y > 16 else 3; top_ = max(d["rxh"] + d["txh"] + [10240])
        for i, (n, k, c) in enumerate((("down", "rx", K.MAIN), ("up", "tx", K.ACC))):
            x = 2 + i * (w + 4); p = Px(w, g * 2); spark(p, 0, 0, w, g * 2, d[k + "h"], c, top_); v.pix(y + 2, p, x); v.text(y + 1, x, f"{n}  {human(d[k])}/s", c, 1)
        ips, gw, ns = info; y += g + 3; v.text(y, 2, "you", K.DIM); v.text(y, 11, "   ".join(f"{b} ({n})" for n, b in ips[:4]) or "no network address"); v.text(y + 1, 2, "gateway", K.DIM); v.text(y + 1, 11, gw); v.text(y + 1, 30, "names by", K.DIM); v.text(y + 1, 39, ", ".join(ns[:3]) or "-")
        y += 3; v.text(y, 2, f"{'open':>4}  {'program':<18} connected to", K.DIM)
        for i, (c, n, ip, port) in enumerate(d["peers"][:max(0, v.R - y - 3)]): v.text(y + 1 + i, 2, f"{c:>4}", K.DIM); v.text(y + 1 + i, 8, n[:18], K.PALE); v.text(y + 1 + i, 27, f"{ip} : {port}"); v.text(y + 1 + i, 32 + len(ip) + len(str(port)), service(port), K.DIM)
        if not d["peers"]: v.text(y + 1, 8, "nobody right now", K.DIM)
    live("net", "flow", collect, paint, 1.0, f"q close    {K.CMD} {K.NAMES['ports']}: who can connect to you")


def ports(a):
    q = " ".join(a).lower().lstrip(":"); rows = [list(r) for r in work("flow", listeners, {"rx": 4e4, "tx": 2e4, "rxh": [], "txh": [], "peers": []}, rows=5) if not q or q == str(r[0]) or (not q.isdigit() and q in f"{r[2]} {r[5]}".lower())]
    if not rows: voice("ports", True, f"nothing is listening{' on ' + q if q else ''}"); return 1
    table(["port", "", "program", "reachable by", "pid", "user", "usually"], [r + [service(r[0])] for r in rows], lambda r: [K.PALE, K.DIM, K.TEXT if r[4] else K.DIM, K.WARN if r[3] == "anyone" else K.GOOD if r[3] == "this machine" else K.TEXT, K.DIM, K.DIM, K.DIM])
    if tty_ok(): n = sum(r[3] == "anyone" for r in rows); voice("ports", not n, f"{len(rows)} open, {n} reachable from outside unless a firewall says no" + (" · all names: sudo ss -tulpn" if any(not r[4] for r in rows) else ""))


def parse_ports(spec):
    o = []
    for p in re.split(r"[,\s]+", spec.strip()):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", p)
        if not m or not 0 < int(m[1]) <= int(m[2] or m[1]) <= 65535: raise ValueError(p)
        o += range(int(m[1]), int(m[2] or m[1]) + 1)
    return list(dict.fromkeys(o))[:2000]


def tcp(host, port, timeout=2.0):
    """-> (state, ms)"""
    import socket
    t = time.time()
    try: socket.create_connection((host, port), timeout=timeout).close(); return "open", (time.time() - t) * 1000
    except ConnectionRefusedError: return "closed", (time.time() - t) * 1000
    except socket.gaierror: raise
    except OSError: return "no answer", None


def check(a):
    import socket
    from concurrent.futures import ThreadPoolExecutor
    if not a: return usage("check")
    host = re.sub(r"^\w+://", "", a[0]).split("/")[0]; spec = " ".join(a[1:])
    if re.fullmatch(r"[^:]+:\d+", host): host, p = host.split(":"); spec = p + " " + spec
    try: want = parse_ports(spec) if spec.strip() else [22, 53, 80, 443, 2379, 3000, 3306, 5432, 6379, 6443, 8080, 8443, 9090, 10250]
    except ValueError as e: line(f"'{e}' isn't a port. Like this: 22,443,8000-8010"); return 2
    d = {"total": len(want), "hits": [], "hist": [], "target": host}
    def go():
        try: ip = socket.getaddrinfo(host, None, type=socket.SOCK_STREAM)[0][4][0]
        except socket.gaierror: return None, []
        def one(p): r = tcp(ip, p); d["hits"].append(r[0] == "open"); d["hist"].append(r[1]); return p, *r
        with ThreadPoolExecutor(64) as ex: return ip, list(ex.map(one, want))
    ip, res = work("strike", go, d)
    if ip is None: voice("check", False, f"{host}: no such name"); return 1
    show = res if len(res) <= 20 or not tty_ok() else [r for r in res if r[1] == "open"]
    if show: table(["port", "state", "delay", "usually"], [[p, s, f"{ms:.0f} ms" if ms is not None and ms >= 10 else f"{ms:.1f} ms" if ms is not None else "-", service(p)] for p, s, ms in show], lambda r: [K.PALE, {"open": K.GOOD, "closed": K.DIM}.get(r[1], K.WARN), K.TEXT, K.DIM], f"{host}" + (f" ({ip})" if ip != host else "") if tty_ok() else None)
    n = sum(r[1] == "open" for r in res); quiet = sum(r[1] == "no answer" for r in res)
    if tty_ok(): voice("check", n > 0, f"{n} of {len(res)} open" + (f", {quiet} silent (a firewall, or the host is down)" if quiet else ""))
    return 0 if n else 1


def ping(a):
    if not a: return usage("ping")
    host = re.sub(r"^\w+://", "", a[0]).split("/")[0].split(":")[0]
    if host.startswith("-"): return usage("ping")
    st = {"hist": [], "sent": 0, "lost": 0, "ip": "", "err": "", "target": host, "born": time.time()}; stop = threading.Event()
    def by_ping():
        p = subprocess.Popen(["ping", "-n", "-O", "-i", "0.5", *(["-c", "5"] if not tty_ok() else []), host], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, "LC_ALL": "C"}); st["p"] = p
        for l in p.stdout:
            m = re.search(r"time[=<]([\d.]+)", l); st["ip"] = st["ip"] or (re.search(r"\(([\da-f.:]+)\)", l) or [0, ""])[1]
            if m: st["hist"].append(float(m[1])); st["sent"] += 1
            elif "no answer yet" in l or "Unreachable" in l: st["hist"].append(None); st["sent"] += 1; st["lost"] += 1
            elif re.search(r"not known|failure|permitted|unknown", l): st["err"] = l.strip().removeprefix("ping: ")
            st["hist"] = st["hist"][-600:]; st["beat"] = time.time()
            if stop.is_set(): break
        p.poll(); st["end"] = True
    def by_tcp():                                     # no ping program: the time a connection to port 443 takes
        st["how"] = "no ping here: timing port 443 instead"
        while not stop.is_set() and (tty_ok() or st["sent"] < 5):
            try: s, ms = tcp(host, 443)
            except OSError as e: st["err"] = str(e); break
            st["hist"].append(ms); st["sent"] += 1; st["lost"] += ms is None; st["beat"] = time.time(); time.sleep(.5)
        st["end"] = True
    th = threading.Thread(target=by_ping if has("ping") else by_tcp, daemon=True); th.start()
    def nums(): v = [x for x in st["hist"] if x is not None]; return (min(v), sum(v) / len(v), max(v), sum(abs(x - y) for x, y in zip(v, v[1:])) / max(1, len(v) - 1)) if v else None
    if tty_ok():
        def paint(v, y, d):
            n = nums(); v.text(y, 2, host, K.PALE, 1); v.text(y, 3 + len(host), st["ip"] if st["ip"] != host else "", K.DIM); v.text(y + 1, 2, st["err"] or st.get("how", ""), K.BAD if st["err"] else K.DIM)
            if n:
                last = st["hist"][-1]; x = 2; loss = st["lost"] / max(1, st["sent"])
                for k, t, c in (("now", f"{last:.1f} ms" if last is not None else "lost", K.MAIN if last is not None else K.BAD), ("average", f"{n[1]:.1f} ms", K.TEXT), ("best", f"{n[0]:.1f}", K.TEXT), ("worst", f"{n[2]:.1f}", K.TEXT), ("jitter", f"{n[3]:.1f}", K.WARN if n[3] > max(10, n[1] * .3) else K.TEXT), ("lost", f"{st['lost']} of {st['sent']} ({loss * 100:.0f}%)", K.BAD if loss > .01 else K.GOOD)): v.text(y + 2, x, k, K.DIM); v.text(y + 2, x + len(k) + 1, t, c); x += len(k) + len(t) + 4
                h = max(2, v.R - y - 6); p = Px(v.C - 14, h * 2); top_ = max(n[2] * 1.15, 1); spark(p, 0, 0, p.w, p.h, st["hist"], K.MAIN, top_); v.pix(y + 4, p, 2); v.text(y + 4, v.C - 11, f"{top_:.0f} ms", K.DIM); v.text(y + 3 + h, v.C - 11, "0", K.DIM)
        live("ping", "probe", lambda: st, paint, .5); stop.set(); st.get("p") and st["p"].terminate()
    else: th.join(20)
    n = nums(); lost = f"{st['lost']} of {st['sent']} lost"
    if not n: voice("ping", False, f"{host}: {st['err'] or 'no answer'}"); return 1
    if not tty_ok(): table(["host", "min", "avg", "max", "jitter", "lost"], [[host, *(f"{x:.2f}" for x in n), f"{st['lost']}/{st['sent']}"]])
    else: voice("ping", st["lost"] == 0, f"{host}: {n[1]:.1f} ms on average, {lost}")


def dns(a):
    import socket
    from concurrent.futures import ThreadPoolExecutor
    if not a: return usage("dns")
    name = re.sub(r"^\w+://", "", a[0]).split("/")[0]; d = {"hist": [20, 25, 18], "target": name}
    if name.startswith("-"): return usage("dns")
    def q(t):
        if has("dig"):
            r = sh("dig", "+noall", "+answer", "+time=3", "+tries=1", *(["-x", name] if t == "PTR" else [name, t]), timeout=10); return [(p[3], int(p[1]), " ".join(p[4:])) for p in (l.split() for l in r.stdout.split("\n")) if len(p) > 4 and p[1].isdigit()]
        if t in ("A", "AAAA"):
            try: return [(t, "", x) for x in sorted({r[4][0] for r in socket.getaddrinfo(name, None, socket.AF_INET if t == "A" else socket.AF_INET6)})]
            except OSError: return []
        if has("resolvectl"): return [(t, "", l.split(f" IN {t} ")[1].split(" -- ")[0].strip()) for l in sh("resolvectl", "query", f"--type={t}", "--legend=no", name, timeout=8).stdout.split("\n") if f" IN {t} " in l]
        return []
    ip = re.fullmatch(r"[\d.]+|[\da-fA-F:]+:[\da-fA-F:]*", name); kinds = ["PTR"] if ip else ["A", "AAAA", "CNAME", "MX", "NS", "TXT", "CAA"]
    def go():
        t = time.time()
        with ThreadPoolExecutor(7) as ex: r = [x for l in ex.map(q, kinds) for x in l]
        return list(dict.fromkeys(r)), (time.time() - t) * 1000
    rows, ms = work("probe", go, d, rows=5)
    if not rows: voice("dns", False, f"{name} has no records (or no DNS server answers)"); return 1
    table(["type", "keeps", "answer"], [[t, ago(l) if l != "" else "-", clean_text(v)] for t, l, v in rows], lambda r: [K.ACC, K.DIM, K.PALE])
    if tty_ok(): voice("dns", True, f"{len(rows)} records in {ms:.0f} ms, asked {', '.join(addresses()[2][:2]) or 'your resolver'}")


def web(a):
    import socket, ssl
    if not a: return usage("web")
    url = a[0] if re.match(r"https?://", a[0]) else "https://" + a[0]; hops, d = [], {"hist": [], "target": url}
    def one(u):
        m = re.match(r"(https?)://([^/:?#]+)(?::(\d+))?([^#]*)", u); tls = m[1] == "https"; host, port, path = m[2], int(m[3] or (443 if tls else 80)), m[4] or "/"; path = path if path[0] == "/" else "/" + path
        r = {"url": u, "t": []}; t = time.time(); add = lambda n: (r["t"].append((n, (time.time() - r["last"]) * 1000)), r.update(last=time.time())); r["last"] = t
        fam, _, _, _, ad = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)[0]; add("name lookup"); s = socket.socket(fam); s.settimeout(10); s.connect(ad); add("connect"); r["ip"] = ad[0]
        if tls:
            try: s = ssl.create_default_context().wrap_socket(s, server_hostname=host)
            except ssl.SSLCertVerificationError as e:
                r["badcert"] = e.verify_message; s = socket.create_connection((host, port), 10); c = ssl._create_unverified_context(); s = c.wrap_socket(s, server_hostname=host)      # only to show the rest; nothing private is sent
            add("encryption"); r["tls"] = s.version(); ce = s.getpeercert()
            if ce: r["days"] = int((ssl.cert_time_to_seconds(ce["notAfter"]) - time.time()) // 86400); r["by"] = dict(x[0] for x in ce.get("issuer", ())).get("organizationName", "?")
        s.sendall(f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUser-Agent: Mozilla/5.0 (X11; Linux) {K.CMD}\r\nAccept: */*\r\nConnection: close\r\n\r\n".encode()); buf = s.recv(65536); add("server thinks"); n = 0
        while b"\r\n\r\n" not in buf and len(buf) < 1 << 18 and (x := s.recv(65536)): buf += x
        head, _, body = buf.partition(b"\r\n\r\n"); n = len(body)
        try:
            while n < 8 << 20 and (x := s.recv(65536)): n += len(x)
        except OSError: pass
        add("download"); s.close(); hl = head.decode("latin-1").split("\r\n"); r["status"] = hl[0]; r["h"] = {k.lower(): v.strip() for k, _, v in (x.partition(":") for x in hl[1:])}; r["bytes"] = n; return r
    def go():
        u = url
        for _ in range(6):
            r = one(u); hops.append(r); loc = r["h"].get("location")
            if not loc or not re.search(r" 30[12378]", r["status"]): break
            u = loc if "://" in loc else re.match(r"https?://[^/]+", u)[0] + (loc if loc[0] == "/" else "/" + loc)
        return hops
    try: work("probe", go, d)
    except (OSError, IndexError, TypeError) as e:
        if not hops: voice("web", False, f"{url}: {getattr(e, 'strerror', None) or e}"); return 1
    r = hops[-1]; tot = sum(x for _, x in r["t"]); ok = re.search(r" [23]\d\d", r["status"]); w = 34
    if not tty_ok(): return table(["what", "value"], [["status", r["status"]], *[[n, f"{x:.0f}"] for n, x in r["t"]], ["total_ms", f"{tot:.0f}"], ["cert_days", r.get("days", "")]])
    OUT.write("\n")
    for h in hops[:-1]: OUT.write(f"  {fg(K.DIM)}{h['status'].split(' ', 1)[-1]:<24} {h['url']} →{R}\n")
    OUT.write(f"  {B}{fg(K.GOOD if ok else K.BAD)}{clean_text(r['status'].split(' ', 1)[-1])}{R}  {fg(K.PALE)}{r['url']}{fg(K.DIM)}  {r['ip']}{R}\n\n"); x0 = 0.0
    for n, x in r["t"]:
        p, q = int(x0 / tot * w), max(1, round(x / tot * w)); OUT.write(f"  {fg(K.DIM)}{n:<14}{fg(K.LINE)}{'·' * p}{fg(K.WARN if x / tot > .5 and tot > 400 else K.MAIN)}{'━' * min(q, w - p)}{fg(K.LINE)}{'·' * max(0, w - p - q)} {fg(K.TEXT)}{x:6.0f} ms{R}\n"); x0 += x
    OUT.write(f"  {fg(K.DIM)}{'all':<14}{' ' * w} {B}{fg(K.PALE)}{tot:6.0f} ms{R}   {fg(K.DIM)}{human(r['bytes'])}{R}\n\n")
    if "badcert" in r: OUT.write(f"  {fg(K.BAD)}certificate NOT trusted: {clean_text(r['badcert'])}{R}\n")
    elif "days" in r: OUT.write(f"  {fg(K.DIM)}certificate   {fg(K.BAD if r['days'] < 14 else K.WARN if r['days'] < 30 else K.GOOD)}{r['days']} days left{fg(K.DIM)} · {clean_text(r['by'])} · {r['tls']}{R}\n")
    for k in ("server", "content-type", "cache-control", "content-encoding", "strict-transport-security"):
        if k in r["h"]: OUT.write(f"  {fg(K.DIM)}{k[:12]:<13} {fg(K.TEXT)}{clean_text(r['h'][k])[:size()[0] - 20]}{R}\n")
    OUT.write("\n"); slow = max(r["t"], key=lambda x: x[1]); voice("web", bool(ok) and "badcert" not in r, f"{tot:.0f} ms, most of it: {slow[0]}"); return 0 if ok else 1


def lan(): return [ip for _, ip in addresses()[0]] or ["127.0.0.1"]
def listen(a):
    import socket
    if not a or not a[0].isdigit(): return usage("listen")
    port = int(a[0]); s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    try: s.bind(("0.0.0.0", port))
    except PermissionError: line(f"ports under 1024 need root. Try {port + 8000}"); return 1
    except (OSError, OverflowError) as e:
        w = [r for r in listeners() if r[0] == port]; line(f"port {port} is taken" + (f" by {w[0][2]} · free it: {K.CMD} {K.NAMES['kill']} :{port}" if w else f": {e}")); return 1
    s.listen(8); line(f"waiting on port {port}. From another machine:  nc {lan()[0]} {port}     Ctrl+C stops"); n = 0
    def serve_one(c, ip):
        with c:
            c.settimeout(300)
            try:
                while x := c.recv(4096):
                    for l in x.decode(errors="replace").rstrip("\r\n").split("\n"): OUT.write(f"  {fg(K.ACC)}{ip:<16}{fg(K.TEXT)}{clean_text(l)}{R}\n"); OUT.flush()
            except OSError: pass
        OUT.write(f"  {fg(K.DIM)}{ip:<16}left{R}\n"); OUT.flush()
    try:
        while True: c, ad = s.accept(); n += 1; OUT.write(f"  {fg(K.GOOD)}{ad[0]:<16}connected {time.strftime('%H:%M:%S')}{R}\n"); OUT.flush(); threading.Thread(target=serve_one, args=(c, ad[0]), daemon=True).start()
    except KeyboardInterrupt: print(); voice("listen", True, f"closed. {n} connection{'s' * (n != 1)}")
    finally: s.close()


def serve(a):
    from functools import partial
    from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
    port = int(next((x for x in a if x.isdigit()), 8000)); d = os.path.abspath(os.path.expanduser(next((x for x in a if not x.isdigit()), ".")))
    if not os.path.isdir(d): line(f"no such folder: {d}"); return 1
    class H(SimpleHTTPRequestHandler):
        def log_message(s, f, *x): OUT.write(f"  {fg(K.DIM)}{time.strftime('%H:%M:%S')} {fg(K.ACC)}{s.client_address[0]:<16}{fg(K.TEXT)}{clean_text(f % x)}{R}\n"); OUT.flush()
    if d in ("/", HOME) and not ask(f"this shares ALL of {d} with everyone on your network, hidden files too. Really?"): return
    for p in range(port, port + 20):
        try: s = ThreadingHTTPServer(("0.0.0.0", p), partial(H, directory=d)); break
        except OSError: continue
    else: line("no free port found"); return 1
    line(f"sharing {d} with everyone on your network. Ctrl+C stops"); [OUT.write(f"    {B}{fg(K.PALE)}http://{ip}:{p}{R}\n") for ip in lan()]; OUT.flush()
    try: s.serve_forever()
    except KeyboardInterrupt: print(); voice("serve", True, "no longer shared")


# ── act ─────────────────────────────────────────────────────────────────────
def kill(a):
    yes = "-y" in a; a = [x for x in a if x != "-y"]
    if not a: return usage("kill")
    q = a[0]; me, p = set(), os.getpid(); pr = procs()
    while p in pr: me.add(p); p = pr[p][5]                                                # never this shell or its terminal
    if q.startswith(":") and q[1:].isdigit():
        ls = [r for r in listeners() if r[0] == int(q[1:])]; t = {r[4] for r in ls if r[4]}
        if ls and not t: line(f"port {q[1:]} is used by {ls[0][5]}'s program: sudo fuser -k {q[1:]}/tcp"); return 1
    elif q.isdigit(): t = {int(q)} if int(q) in pr else set()
    else: t = {i for i, v in pr.items() if q.lower() == v[0].lower()} or {i for i, v in pr.items() if q.lower() in v[0].lower()}
    t -= me | {1}
    if not t: line(f"nothing to stop for '{q}'"); return 1
    table(["pid", "user", "memory", "program"], [[i, owner(i), human(pr[i][2]), cmdline(i, pr[i][0])] for i in sorted(t)], lambda r: [K.PALE, K.DIM, K.DIM, K.TEXT])
    if not yes and not ask(f"stop {'these ' + str(len(t)) if len(t) > 1 else 'it'}?"): line("left alone"); return 1
    no = []
    def go():
        for i in t:
            try: os.kill(i, signal.SIGTERM)
            except PermissionError: no.append(i)
            except ProcessLookupError: pass
        e = time.time() + 3
        while time.time() < e and any(os.path.exists(f"/proc/{i}") and procs_state(i) != "Z" for i in t if i not in no): time.sleep(.05)
        return [i for i in t if i not in no and os.path.exists(f"/proc/{i}") and procs_state(i) != "Z"]
    left = work("strike", go, {"total": len(t), "hits": [True], "hist": [], "target": q}, rows=5)
    if left and (yes or ask(f"{len(left)} still running. Force?")): [os.kill(i, signal.SIGKILL) for i in left if os.path.exists(f"/proc/{i}")]; left = []
    if no: line(f"not yours: sudo kill {' '.join(map(str, no))}"); return 1
    voice("kill", not left, f"{len(t) - len(left)} stopped" + (f", port {q[1:]} is free" if q[0] == ":" and not left else "")); return 1 if left else 0
def procs_state(i): t = read(f"/proc/{i}/stat"); return t[t.rfind(")") + 2:][:1]


def folder_size(p):
    n = 0
    for d, ds, fs in os.walk(p, onerror=None):
        for f in fs:
            try: n += os.lstat(os.path.join(d, f)).st_blocks * 512
            except OSError: pass
    return n


def clean(a):
    H = lambda p: os.path.join(HOME, p)
    def look():
        o = [("downloaded packages", folder_size("/var/cache/apt/archives"), "sudo apt-get clean")] if has("apt-get") else []
        if has("dnf"): o.append(("downloaded packages", folder_size("/var/cache/dnf"), "sudo dnf clean packages"))
        if has("pacman"): o.append(("old packages", folder_size("/var/cache/pacman/pkg"), "sudo pacman -Sc"))
        m = re.search(r"([\d.]+)([KMGT])", sh("journalctl", "--disk-usage").stdout) if has("journalctl") else None
        if m: s = float(m[1]) * 1024 ** ("KMGT".index(m[2]) + 1); o.append(("system logs over 200M", max(0, s - 200 * 2 ** 20), "sudo journalctl --vacuum-size=200M"))
        if has("apt-get"):
            t = sh("apt-get", "-s", "autoremove", timeout=60).stdout; n = re.findall(r"^Remv (\S+)", t, re.M)
            if n: kb = sum(int(x) for x in sh("dpkg-query", "-W", "-f=${Installed-Size}\n", *n).stdout.split() if x.isdigit()); o.append((f"{len(n)} packages nothing needs", kb * 1024, "sudo apt-get autoremove"))
        if has("snap"):
            old = [l.split() for l in sh("snap", "list", "--all").stdout.split("\n") if l.endswith("disabled")]; s = sum(os.path.getsize(f"/var/lib/snapd/snaps/{x[0]}_{x[2]}.snap") for x in old if os.path.exists(f"/var/lib/snapd/snaps/{x[0]}_{x[2]}.snap"))
            if old: o.append((f"{len(old)} old snap versions", s, " && ".join(f"sudo snap remove {x[0]} --revision={x[2]}" for x in old)))
        for n, p, c in (("picture previews", ".cache/thumbnails", 'rm -rf "$HOME/.cache/thumbnails"'), ("pip downloads", ".cache/pip", "python3 -m pip cache purge"), ("Go build cache", ".cache/go-build", "go clean -cache"), ("npm downloads", ".npm/_cacache", "npm cache clean --force")):
            if os.path.isdir(H(p)) and (n[0] in "pP" and "pic" in n or has(c.split()[0])): o.append((n, folder_size(H(p)), c))
        if os.path.isdir(H(".local/share/Trash/files")): o.append(("trash (gone for good)", folder_size(H(".local/share/Trash")), "gio trash --empty" if has("gio") else 'rm -rf "$HOME/.local/share/Trash/files" "$HOME/.local/share/Trash/info"'))
        if has("docker"):
            for l in sh("docker", "system", "df", "--format", "{{.Type}}\t{{.Reclaimable}}").stdout.split("\n"):
                m = re.match(r"(Images|Build Cache)\t([\d.]+)([kMGT]?)B", l)
                if m and float(m[2]): o.append((f"docker: unused {m[1].lower()}", float(m[2]) * 1000 ** (" kMGT".index(m[3] or " ")), "docker image prune" if m[1] == "Images" else "docker builder prune"))
        return sorted((x for x in o if x[1] > 2 ** 20), key=lambda x: -x[1])
    rows = work("disk", look, {"items": [(str(i), 9 - i) for i in range(8)], "used": .6}); tot = sum(r[1] for r in rows)
    if not rows: return voice("clean", True, "nothing worth cleaning")
    table(["size", "what", "command"], [[human(s), n, c] for n, s, c in rows], lambda r: [K.WARN, K.PALE, K.DIM])
    if not tty_ok(): return
    line(f"up to {human(tot)} can go. Nothing happens unless you say y:"); before = os.statvfs(HOME)
    for n, s, c in rows:
        if ask(f"{n}, {human(s)}?"): subprocess.run(["sh", "-c", c])
    b = os.statvfs(HOME); voice("clean", True, f"{human(max(0, (b.f_bavail - before.f_bavail) * b.f_frsize))} freed, {human(b.f_bavail * b.f_frsize)} free now")


def updates(a):
    def look():
        o = []
        if has("apt"): o += [["apt", l.split("/")[0], l.split()[1], "security" if "-security" in l.split()[0] else ""] for l in sh("apt", "list", "--upgradable", timeout=60).stdout.split("\n") if "/" in l and len(l.split()) > 2]
        elif has("dnf"): o += [["dnf", *l.split()[:2], ""] for l in sh("dnf", "-q", "check-update", timeout=120).stdout.split("\n") if len(l.split()) == 3]
        elif has("checkupdates"): o += [["pacman", l.split()[0], l.split()[-1], ""] for l in sh("checkupdates", timeout=120).stdout.split("\n") if l]
        if has("snap"): o += [["snap", *l.split()[:2], ""] for l in sh("snap", "refresh", "--list", timeout=30).stdout.split("\n")[1:] if l.split()]
        if has("flatpak"): o += [["flatpak", *(l.split("\t") + [""])[:2], ""] for l in sh("flatpak", "remote-ls", "--updates", "--columns=application,version", timeout=60).stdout.split("\n") if l]
        return sorted(o, key=lambda r: (r[3] != "security", r[0], r[1]))
    rows = work("probe", look, {"hist": [30, 40, 35, 50, 30], "target": "updates"}, rows=5); boot = os.path.exists("/var/run/reboot-required"); sec = sum(r[3] == "security" for r in rows)
    if not tty_ok(): return table(["from", "name", "version", "kind"], rows)
    if rows: table(["from", "name", "version", "kind"], rows[:18], lambda r: [K.DIM, K.PALE, K.TEXT, K.BAD]); len(rows) > 18 and OUT.write(f"  {fg(K.DIM)}and {len(rows) - 18} more{R}\n\n")
    if boot: line("a restart is waiting" + (": " + ", ".join(sorted(set(read("/var/run/reboot-required.pkgs").split()))[:4]) if read("/var/run/reboot-required.pkgs") else ""))
    pk = "/var/lib/apt/periodic/update-success-stamp"; old = time.time() - os.path.getmtime(pk) if os.path.exists(pk) else 0
    voice("updates", not sec, (f"{len(rows)} waiting, {sec} for security" if rows else "everything is up to date") + (f" (list is {ago(old)} old: sudo apt update)" if old > 2 * 86400 else ""))
    how = {"apt": "sudo apt upgrade", "dnf": "sudo dnf upgrade", "pacman": "sudo pacman -Syu", "snap": "sudo snap refresh", "flatpak": "flatpak update"}
    for k in dict.fromkeys(r[0] for r in rows):
        if ask(f"run: {how[k]} ?"): subprocess.run(how[k].split())


def containers(a):
    import json
    e = next((x for x in ("docker", "podman") if has(x)), None)
    if not e: line("no Docker or Podman here"); return 1
    def look():
        r = sh(e, "ps", "-a", "--format", "{{.ID}}\t{{.Names}}\t{{.Image}}\t{{.Status}}\t{{.Ports}}")
        if r.returncode: return r.stderr.strip().split("\n")[-1], {}
        use = {l.split("\t")[0][:12]: l.split("\t")[1:] for l in sh(e, "stats", "--no-stream", "--format", "{{.ID}}\t{{.CPUPerc}}\t{{.MemUsage}}").stdout.split("\n") if l}; return [l.split("\t") for l in r.stdout.split("\n") if l], use
    ps, use = work("status", look, {"cores": [.4] * 8, "cpu": .4, "mem": .5, "hist": []}, rows=5)
    if isinstance(ps, str): line(clean_text(ps)); return 1
    if not ps: return voice("containers", True, "no containers")
    rows = [[n, s, *(lambda u: (u[0], u[1].split("/")[0].strip()))(use.get(i[:12], ("-", "-"))), ", ".join(dict.fromkeys(re.sub(r"^(0\.0\.0\.0|\[?::\]?):|/tcp$", "", x) for x in p.split(", ") if x)), im] for i, n, im, s, p in (x + [""] * (5 - len(x)) for x in ps)]
    bad = [r for r in rows if re.search(r"unhealthy|Restarting|Exited \([1-9]", r[1])]; table(["name", "state", "cpu", "memory", "ports", "image"], rows, lambda r: [K.PALE, K.BAD if r in bad else K.GOOD if r[1].startswith("Up") else K.DIM, K.TEXT, K.TEXT, K.ACC, K.DIM])
    if tty_ok(): voice("containers", not bad, f"{sum(r[1].startswith('Up') for r in rows)} running of {len(rows)}" + (f", {len(bad)} in trouble · {e} logs {bad[0][0]}" if bad else ""))


def k8s(a):
    import json
    if not has("kubectl"): line("no kubectl here"); return 1
    def kc(*x):
        r = sh("kubectl", *x, "--request-timeout=8s", timeout=25)
        if r.returncode: raise RuntimeError(r.stderr.strip().split("\n")[-1][:200])
        return json.loads(r.stdout)["items"]
    def look():
        n, p = kc("get", "nodes", "-o", "json"), kc("get", "pods", "-A", "-o", "json")
        try: ev = kc("get", "events", "-A", "--field-selector", "type=Warning", "-o", "json")
        except RuntimeError: ev = []
        return n, p, ev
    ctx = sh("kubectl", "config", "current-context").stdout.strip() or "?"
    try: nodes, pods, ev = work("status", look, {"cores": [.5, .3, .6, .4, .5, .3], "cpu": .4, "mem": .5, "hist": []})
    except RuntimeError as e: voice("k8s", False, f"{ctx}: {clean_text(str(e))}"); return 1
    nr, down = [], 0
    for n in nodes:
        st = {c["type"]: c["status"] for c in n["status"].get("conditions", [])}; ok = st.get("Ready") == "True"; cord = n["spec"].get("unschedulable"); down += not ok
        nr.append([n["metadata"]["name"], ("ready" if ok else "NOT READY") + (", cordoned" if cord else ""), ",".join(k.split("/")[1] for k in n["metadata"].get("labels", {}) if k.startswith("node-role.kubernetes.io/")) or "worker", n["status"]["nodeInfo"]["kubeletVersion"], " ".join(k for k in ("MemoryPressure", "DiskPressure", "PIDPressure") if st.get(k) == "True")])
    if tty_ok(): table(["node", "state", "role", "version", ""], nr, lambda r: [K.PALE, K.GOOD if r[1] == "ready" else K.WARN if r[1][0] == "r" else K.BAD, K.DIM, K.DIM, K.BAD], ctx)
    bad, phases = [], {}
    for p in pods:
        ph = p["status"].get("phase", "?"); phases[ph] = phases.get(ph, 0) + 1; cs = p["status"].get("containerStatuses", []); rs = sum(c.get("restartCount", 0) for c in cs)
        wait = next((c["state"]["waiting"].get("reason", "") for c in cs if "waiting" in c.get("state", {})), ""); nrdy = ph == "Running" and any(not c.get("ready") for c in cs)
        if ph not in ("Running", "Succeeded") or wait or nrdy or rs >= 10: bad.append([p["metadata"]["namespace"], p["metadata"]["name"], wait or ("not ready" if nrdy else ph if ph != "Running" else "restarts a lot"), rs])
    if bad or not tty_ok(): table(["namespace", "pod", "problem", "restarts"], sorted(bad, key=lambda r: -r[3])[:20 if tty_ok() else 9999], lambda r: [K.DIM, K.PALE, K.BAD, K.WARN if r[3] else K.DIM])
    if tty_ok(): voice("k8s", not bad and not down, f"{len(nodes) - down} of {len(nodes)} nodes ready · {sum(phases.values())} pods, {len(bad)} in trouble · {len(ev)} warnings")
    return 1 if bad or down else 0


# ── time, speech, terminal ──────────────────────────────────────────────────
FONT = {"0": "###|# #|# #|# #|###", "1": " # |## | # | # |###", "2": "###|  #|###|#  |###", "3": "###|  #|###|  #|###", "4": "# #|# #|###|  #|  #", "5": "###|#  |###|  #|###", "6": "###|#  |###|# #|###", "7": "###|  #|  #|  #|  #", "8": "###|# #|###|# #|###", "9": "###|# #|###|  #|###", ":": "   | # |   | # |   "}
def big(px, txt, y, col):
    k = max(1, min((px.w - 4) // (len(txt) * 4), px.h // 9)); x = (px.w - len(txt) * 4 * k + k) // 2
    for ch in txt:
        for j, row in enumerate(FONT[ch].split("|")):
            for i, c in enumerate(row):
                if c == "#": px.rect(x + i * k, y + j * k, k, k, col)
        x += 4 * k
    return y + 5 * k


def paged(role, frame, every=.25):
    """A full-screen scene with something drawn over it, until a key is pressed (or frame returns False)."""
    s = Sampler()
    with View() as v:
        t0, d, last = time.time(), s(), time.time()
        while True:
            now = time.time(); v.begin()
            if now - last > 1: d, last = s(), now; d.update(rxh=[], txh=[], peers=[])
            p = scene(role(now - t0) if callable(role) else role, v.C - 1, v.R * 2, now - t0, {**d, "items": [(m, u) for m, u, _ in disks()], "used": disks()[0][1] / disks()[0][2] if disks() else .5, "target": "", "rxh": [], "txh": [], "peers": []}) if anim_ok() else Px(v.C - 1, v.R * 2)
            if frame(v, p, now - t0) is False: return True
            v.flush()
            if v.key(every): return False


def clock(a):
    if not tty_ok(): return print(time.strftime("%H:%M:%S"))
    def f(v, p, t):
        for r in p.a: r[:] = [c and mix(c, K.SPACE, .72) for c in r]
        y = big(p, time.strftime("%H:%M:%S"), p.h // 2 - 8, K.MAIN); v.pix(0, p); n = time.localtime(); s = time.strftime(f"%A %d %B · week %V · day {n.tm_yday}"); v.text(min(v.R - 1, y // 2 + 2), max(0, (v.C - len(s)) // 2), s, K.PALE)
    paged("status", f)


def show(a):
    """Screensaver: the scenes, fed by this machine's numbers."""
    if not tty_ok(): return
    roles = ["status", "flow", "disk"]; paged(lambda t: roles[int(t // 12) % 3], lambda v, p, t: v.pix(0, p), .1)


def duration(s):
    if s.isdigit(): return int(s) * 60
    p = re.findall(r"(\d+)([hms])", s.lower())
    if not p or "".join(n + u for n, u in p) != s.lower(): raise ValueError(s)
    return sum(int(n) * {"h": 3600, "m": 60, "s": 1}[u] for n, u in p)


def notify(title, body, sound="complete"):
    if not (os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY")): return
    q = dict(stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); f = os.path.join(HOME, f".local/share/sounds/{K.THEME}/stereo/{sound}.oga")
    if has("notify-send"): subprocess.Popen(["notify-send", "-a", K.THEME, "-i", "dialog-information", title, body], **q)
    if os.path.exists(f) and has("paplay"): subprocess.Popen(["paplay", f], **q)


def timer(a):
    try: total = duration(a[0]) if a else 25 * 60
    except ValueError: line("a time looks like 25m, 90s or 1h30m"); return 2
    label = " ".join(a[1:]) or "Timer"; end = time.time() + total
    def f(v, p, t):
        left = max(0, math.ceil(end - time.time())); k = left / max(1, total)
        for y, r in enumerate(p.a): r[:] = [c and mix(c, K.SPACE, .72) for c in r]
        y = big(p, (f"{left // 3600}:" if left >= 3600 else "") + f"{left % 3600 // 60:02d}:{left % 60:02d}", p.h // 2 - 8, K.BAD if left <= 10 else K.MAIN); v.pix(0, p); w = min(60, v.C - 10); v.bar(min(v.R - 2, y // 2 + 2), (v.C - w) // 2, 1 - k, w, K.ACC); v.text(1, 2, label, K.PALE, 1); v.text(v.R - 1, 2, "any key: cancel", K.DIM)
        if left <= 0: return False
    done = paged("status", f) if tty_ok() else (time.sleep(total) or True)
    if done: notify(label, K.TIMEUP); line(f"{label}: {K.TIMEUP}")
    else: line(f"{label} cancelled"); return 1


def portrait_rows():
    p = env("PORTRAIT") or os.path.join(HERE, f"{K.ID}-portrait.png"); c = cache("portrait.ans")
    if not (os.path.isfile(p) and has("chafa")): return None
    try:
        if not os.path.getsize(c) or os.path.getmtime(p) > os.path.getmtime(c): raise OSError
    except OSError:
        os.makedirs(os.path.dirname(c), exist_ok=True); r = subprocess.run(["chafa", "-f", "symbols", "--symbols", "block+border+space", "--colors", "full", "--work", "9", "--size", "22x11", "--animate", "off", "--polite", "on", p], capture_output=True)
        if r.returncode: return None
        with open(c, "wb") as f: f.write(r.stdout)
    return read(c).rstrip("\n").split("\n")


def crest():
    """The character's emblem as pixels, 22 cells wide."""
    p = Px(22, 22); K.emblem(p); return [ansi(r) for r in cells(p)]


def glance():
    """What a new terminal should tell you: only from files, so it costs nothing."""
    mt, ma, _, _ = meminfo(); m = (mt - ma) / mt; o = [f"up {ago(float(read('/proc/uptime', '0').split()[0]))}", f"load {read('/proc/loadavg', '0').split()[0]}", (f"memory {m * 100:.0f}%", heat(m) if m >= .7 else None)]; w = []
    for mnt, u, t in disks()[:3]:
        if mnt == "/" or u / t >= .85: o.append((f"disk {mnt} {u / t * 100:.0f}%", heat(u / t) if u / t >= .7 else None))
        if u / t >= .9: w.append(f"{mnt} is almost full: {K.CMD} {K.NAMES['clean']}")
    if os.path.exists("/var/run/reboot-required"): w.append("a restart is waiting for updates")
    m = re.search(r"(\d+) updates? can be applied", read("/var/lib/update-notifier/updates-available")); s = re.search(r"(\d+) of these updates (?:are|is a) (?:standard )?security", read("/var/lib/update-notifier/updates-available"))
    if m and int(m[1]): w.append(f"{m[1]} updates waiting" + (f", {s[1]} for security" if s else "") + f": {K.CMD} {K.NAMES['updates']}")
    return o, w


def banner(a=()):
    h = time.localtime().tm_hour; hi = K.GREET[0 if h < 5 else 1 if h < 12 else 2 if h < 18 else 3]; o, w = glance(); t = random.choice(list(TOOLS)); D, T = fg(K.DIM), fg(K.TEXT)
    right = ["", f"{B}{fg(K.MAIN)}{K.TITLE}{R}", f"{fg(K.DEEP)}{'━' * len(K.TITLE)}{R}", " ".join((f"{fg(x[1])}{x[0]}" if isinstance(x, tuple) and x[1] else f"{T}{x[0] if isinstance(x, tuple) else x}") + f" {D}·" for x in o).removesuffix(f" {D}·") + R, "",
             f"{fg(K.PALE)}{random.choice(K.QUIPS)}{R}", "", *[f"{fg(K.WARN)}{K.MARK} {x}{R}" for x in w[:2]], f"{fg(K.ACC)}{K.MARK}{R} {T}{hi}  {D}Try {fg(K.MAIN)}{K.CMD} {K.NAMES[t]}{D}: {TOOLS[t][1]}{R}"]
    if not OUT.isatty(): return OUT.write("\n".join(x for x in right if x) + "\n") and None
    img = portrait_rows(); left = [r + R for r in img] if img else crest(); n = max(len(left), len(right)); C, Rr = size()
    rows = [f"  {left[i] if i < len(left) and left[i].strip() else ' ' * 22}   {right[i] if i < len(right) else ''}" for i in range(n)]
    if C < 74: rows = ["  " + x for x in right[1:]]
    rows = [clip(x, C - 1) for x in rows]
    if anim_ok() and Rr > n + 3 and C >= 74: reveal(rows, .32)
    else: OUT.write("\n" + "\n".join(rows) + "\n\n")
    if os.environ.get("TERM") not in ("linux", "dumb"): OUT.write("\x1b[5 q\x1b]12;#%02x%02x%02x\x07" % tuple(K.MAIN))          # a slim line in the character's color instead of the block


def clip(s, n):
    """At most n visible characters of a colored line."""
    o = []
    for p in SEQ.split(s):
        if not p.startswith("\x1b"): p = p[:n]; n -= len(p)
        o.append(p)
    return "".join(o) + R


SEQ = re.compile(r"(\x1b\[[0-9;]*m)")
def reveal(rows, secs, back=False):
    """The text appears in the character's own way: K.reveal(x, y, w, h) says when (0 early .. 1 late)."""
    grid, h = [], len(rows)
    for r in rows:
        st, l = "", []
        for p in SEQ.split(r):
            if p.startswith("\x1b"): st = p if p == R else st + p
            else: l += [(st, c) for c in p]
        grid.append(l)
    w = max(len(l) for l in grid); when = [[K.reveal(x, y, w, h) for x in range(len(l))] for y, l in enumerate(grid)]; hot, N = B + fg(K.HOT), max(4, int(secs / .028)); OUT.write("\x1b[?25l\n" + "\n" * h)
    try:
        for f in range(N + 1):
            k = f / N * 1.25; o = [f"\x1b[?2026h\x1b[{h}A"]
            for l, wh in zip(grid, when):
                last = None
                for (s, c), t in zip(l, wh):
                    s, c = (s, c) if t < k - .18 or f == N else (hot, random.choice(K.DUST) if c == " " and random.random() < .10 else c) if t < k else ("", " ")
                    if s != last: o.append(R + s); last = s
                    o.append(c)
                o.append(R + "\x1b[K\n")
            OUT.write("".join(o) + "\x1b[?2026l"); OUT.flush(); time.sleep(.024)
    finally: OUT.write("\x1b[?25h\n"); OUT.flush()


def farewell(a=()):
    """When a shell closes: the screen leaves in the character's own way."""
    if not anim_ok(): return
    C, Rr = size(); N = 9; w = C - 1; when = [[K.reveal(x, y, w, Rr) for x in range(w)] for y in range(Rr)]
    try:
        OUT.write("\x1b[?25l")
        for f in range(1, N + 1):
            k = f / N * 1.2; o = ["\x1b[?2026h"]
            for y, l in enumerate(when):
                on = False
                for x, t in enumerate(l):
                    if k - .16 <= t < k + (f == N) * 9:
                        if not on: o.append(f"\x1b[{y + 1};{x + 1}H"); on = True
                        o.append(fg(K.HOT) + random.choice(K.DUST) if random.random() < .22 and f < N else R + " ")
                    else: on = False
            OUT.write("".join(o) + "\x1b[?2026l"); OUT.flush(); time.sleep(.03)
        OUT.write(f"{R}\x1b[2J\x1b[H\x1b[?25h"); line(random.choice(K.GOODBYE)); OUT.flush()
    except OSError: pass                                                             # the window is already gone


def say(a):
    if not OUT.isatty(): return line(" ".join(a) or K.HELLO)
    body = textwrap.wrap(" ".join(a) or K.HELLO, 42) or [""]; w = max(map(len, body)); bub = [f"╭{'─' * (w + 2)}╮", *(f"│ {fg(K.PALE)}{b.ljust(w)}{fg(K.MAIN)} │" for b in body), f"╰{'─' * (w + 2)}╯"]
    img = portrait_rows() or crest(); off = max(0, (len(img) - len(bub)) // 2); OUT.write("\n")
    for i in range(max(len(img), len(bub))): OUT.write(f"  {img[i] + R if i < len(img) else ' ' * 22}  " + (fg(K.MAIN) + bub[i - off] + R if 0 <= i - off < len(bub) else "") + "\n")
    OUT.write("\n")


def react(a):
    if not is_on() or not a: return
    kind, arg = a[0], " ".join(a[1:])
    if kind == "notfound": line(random.choice(K.NOTFOUND).format(arg), err=True)
    elif kind == "pre":
        for p, m in K.PRE:
            if arg.lstrip().startswith(p): return line(m)
    elif kind in ("fail", "done"):
        p = arg.split(" ", 2 if kind == "fail" else 1); secs = int((p[1:2] if kind == "fail" else p[:1] or ["0"])[0] or 0) if (p[1:2] if kind == "fail" else p[:1]) else 0; cmd = p[-1] if len(p) > (2 if kind == "fail" else 1) else ""
        line(f"{random.choice(K.FAILED if kind == 'fail' else K.DONE)} {fg(K.DIM)}({'exit ' + p[0] if kind == 'fail' else ago(secs)})")
        if secs >= int(env("NOTIFY_AFTER", 60)) and cmd and cmd.split()[0] not in ("vim", "nvim", "nano", "less", "man", "ssh", "top", "htop", "btop", "k9s", "tmux", "watch", *K.CMDS, "python3", "python", "node", "zsh", "bash", "fish"): notify(K.WIN if kind == "done" else K.LOSS, f"{cmd[:80]} · {ago(secs)}", "complete" if kind == "done" else "dialog-error")


def switch(n, on, msg):
    os.makedirs(cfg(), exist_ok=True)
    if on: open(cfg(n), "w").close()
    elif os.path.exists(cfg(n)): os.remove(cfg(n))
    line(msg)


# ── help and completion ─────────────────────────────────────────────────────
def help_(a):
    by = {v: k for k, v in K.NAMES.items()}
    if a:
        t = by.get(a[0], a[0])
        if t in TOOLS:
            _, what, like, use, ex = TOOLS[t]; OUT.write(f"\n  {B}{fg(K.MAIN)}{K.CMD} {K.NAMES[t]}{R} {fg(K.PALE)}{use}{R}\n  {fg(K.TEXT)}{what}{R}\n  {fg(K.DIM)}like: {like}   also: {K.CMD} {t}{R}\n\n")
            for e in ex: n, _, r = e.partition(" "); OUT.write(f"    {fg(K.ACC)}{K.CMD} {K.NAMES[t]}{' ' + r if r else ''}{R}\n")
            return OUT.write("\n") and None
        if t in PLAIN: return OUT.write(f"\n  {B}{fg(K.MAIN)}{K.CMD} {t}{R} {PLAIN[t][1]}\n  {PLAIN[t][0]}\n\n") and None
        line(f"no command called {a[0]}"); return 2
    n = max(len(x) for x in K.NAMES.values()); C = size()[0] if OUT.isatty() else 200; OUT.write(f"\n  {B}{fg(K.MAIN)}{K.MARK} {K.CMD}{R} {fg(K.DIM)}COMMAND{'   (also: ' + ', '.join(c for c in K.CMDS if c != K.CMD) + ')' if len(K.CMDS) > 1 else ''}{R}\n")
    for g, title in GROUPS:
        OUT.write(f"\n  {fg(K.ACC)}{title}{R}\n")
        for t, (gg, what, like, use, _) in TOOLS.items():
            if gg == g: OUT.write(f"    {fg(K.MAIN)}{K.NAMES[t]:<{n}}{R}  {fg(K.TEXT)}{what[:max(20, C - n - 32)]:<59}{fg(K.DIM)}{('like ' + like.split(',')[0]) if C >= 100 else ''}{R}\n")
    OUT.write(f"\n  {fg(K.ACC)}Extras{R}\n    " + f"{fg(K.DIM)} · ".join(f"{fg(K.TEXT)}{x}" for x in [*PLAIN, *getattr(K, 'EXTRA', {})]) + f"{R}\n\n  {fg(K.DIM)}{K.CMD} help {K.NAMES['ports']}: examples for one command · Tab completes · piped output is plain text{R}\n\n")


def words():
    """(name, description) of everything that can follow the command"""
    return [(K.NAMES[t], TOOLS[t][1]) for t in TOOLS] + [(n, d[0]) for n, d in PLAIN.items()] + [(n, d) for n, d in getattr(K, "EXTRA", {}).items()]


def complete(a):
    """Values for one command's argument, one per line. Used by the shells' completion."""
    t = {v: k for k, v in K.NAMES.items()}.get(a[0] if a else "", a[0] if a else ""); o = []
    if t in ("check", "ping", "dns", "web"): o = re.findall(r"^\s*Host(?:Name)?\s+([^\s*?]+)\s*$", read(os.path.join(HOME, ".ssh/config")), re.M | re.I) + [w for l in read("/etc/hosts").split("\n") if l and l[0] not in "#f:" for w in l.split()[1:]] + ["1.1.1.1", "8.8.8.8"]
    elif t in ("services", "logs"): o = (["restart", "start", "stop"] if t == "services" and len(a) < 3 else []) + [l.split()[0].removesuffix(".service") for l in sh("systemctl", "list-units", "--type=service", "--no-legend", "--plain", timeout=3).stdout.split("\n") if l.split()] + (["-f"] if t == "logs" else [])
    elif t in ("kill", "top"): o = sorted({v[0] for v in procs().values() if v[2] and " " not in v[0]}) + ([f":{r[0]}" for r in listeners() if r[4]] if t == "kill" else [])
    elif t == "ports": o = [str(r[0]) for r in listeners()]
    elif t == "help": o = [w for w, _ in words()]
    elif t == "wallpaper": o = ["next", "never", "fetch", "on", "off", "status"]
    elif t == "anim": o = ["on", "off"]
    elif t == "timer": o = ["5m", "10m", "25m", "1h"]
    print("\n".join(dict.fromkeys(o)))


def completions(a):
    """The completion file for one shell: bash, zsh or fish."""
    q = lambda s: s.replace("'", "").replace(":", " -"); files = f"{K.NAMES['disk']}|disk|{K.NAMES['serve']}|serve"; prog = "~/.local/share/%s/%s" % (K.ID, K.ID)
    if a[:1] == ["fish"]:
        for c in K.CMDS:
            print(f"complete -c {c} -f"); [print(f"complete -c {c} -n __fish_use_subcommand -a {w} -d '{q(d)}'") for w, d in words()]
            print(f"complete -c {c} -n '__fish_seen_subcommand_from {files.replace('|', ' ')}' -a '(__fish_complete_directories)'\ncomplete -c {c} -n '__fish_seen_subcommand_from portrait' -F\ncomplete -c {c} -n 'not __fish_use_subcommand' -a '({prog} __complete (commandline -opc)[2..] 2>/dev/null)'")
    elif a[:1] == ["zsh"]:
        print(f"#compdef {' '.join(K.CMDS)}\nlocal -a c; c=(" + " ".join(f"'{w}:{q(d)}'" for w, d in words()) + f")\nif (( CURRENT == 2 )); then _describe -t commands command c; return; fi\ncase $words[2] in\n  {files}) _files -/ ;;\n  portrait) _files ;;\n  *) local -a v; v=(${{(f)\"$({prog} __complete ${{words[2,-1]}} 2>/dev/null)\"}}); compadd -a v ;;\nesac")
    else:
        print(f"_{K.ID}_complete() {{\n  local cur=${{COMP_WORDS[COMP_CWORD]}} IFS=$'\\n'; COMPREPLY=()\n  if [ \"$COMP_CWORD\" = 1 ]; then COMPREPLY=($(compgen -W \"$(printf '%s\\n' {' '.join(w for w, _ in words())})\" -- \"$cur\")); return; fi\n  case ${{COMP_WORDS[1]}} in\n    {files}) COMPREPLY=($(compgen -d -- \"$cur\")) ;;\n    portrait) COMPREPLY=($(compgen -f -- \"$cur\")) ;;\n    *) case ${{COMP_WORDS[COMP_CWORD-1]}} in :) cur=:$cur ;; esac; COMPREPLY=($(compgen -W \"$({prog} __complete \"${{COMP_WORDS[@]:1}}\" 2>/dev/null)\" -- \"$cur\")); [[ $cur == :* && $COMP_WORDBREAKS == *:* ]] && COMPREPLY=(\"${{COMPREPLY[@]#:}}\") ;;\n  esac\n}}\ncomplete -o filenames -o nospace -F _{K.ID}_complete {' '.join(K.CMDS)}".replace("-o filenames -o nospace ", ""))


def manual(a=()):
    """MANUAL.md, one table per character."""
    o = [f"## {K.FULL}: `{K.CMD}`" + (f" (or `{'`, `'.join(c for c in K.CMDS if c != K.CMD)}`)" if len(K.CMDS) > 1 else ""), "", "| Command | What it does | Instead of |", "|---|---|---|"]
    o += [f"| `{K.CMD} {K.NAMES[t]}{' ' + u.replace('|', chr(92) + '|') if u else ''}` | {w} | `{l}` |" for t, (_, w, l, u, _) in TOOLS.items()]; print("\n".join(o) + "\n")


def main(persona, a):
    global K, R, B
    if not OUT.isatty(): R = B = ""; globals()["fg"] = lambda c: ""                    # no colors in files and pipes
    K = persona; c, rest = (a[0] if a else "help"), a[1:]; t = {v: k for k, v in K.NAMES.items()}.get(c, c); g = globals(); run = lambda *x: os.execvp(x[0], list(x)) if os.path.exists(x[0]) or "/" not in x[0] else line("that part is not installed. Run the installer again and tick it") or 1; wall = os.path.join(HERE, f"{K.ID}-wallpaper")
    try:
        if rest[:1] in (["-h"], ["--help"]) and (t in TOOLS or t in PLAIN): rc = help_([c])
        elif t in TOOLS or t in ("timer", "clock", "show", "say", "react", "banner", "farewell"): rc = g[t](rest)
        elif c in ("help", "-h", "--help"): rc = help_(rest)
        elif c in ("quip", "decree"): rc = line(random.choice(K.QUIPS))
        elif c == "off": rc = switch("off", True, f"{K.QUIET[0]} ('{K.CMD} on' brings me back)")
        elif c == "on": rc = switch("off", False, K.QUIET[1])
        elif c == "anim": off = rest[:1] == ["off"]; rc = switch("no-anim", off, f"animation {'off' if off else 'on'}")
        elif c == "wallpaper": rc = run(wall, *(rest or ["next"]))
        elif c == "portrait": os.path.exists(cache("portrait.ans")) and os.remove(cache("portrait.ans")); rc = run(wall, "portrait", *rest)
        elif c == "doctor": rc = run("bash", os.path.join(HERE, f"{K.ID}-doctor.sh"))
        elif c == "__complete": rc = complete(rest)
        elif c == "completions": rc = completions(rest)
        elif c == "manual": rc = manual()
        elif c in getattr(K, "EXTRA", {}): rc = K.extra(sys.modules[__name__], c, rest)
        else:
            import difflib
            near = difflib.get_close_matches(c, [w for w, _ in words()] + list(TOOLS), 3, .5); line(f"no command called {c}." + (f" Did you mean {', '.join(near)}?" if near else "") + f" All of them: {K.CMD} help"); rc = 2
        sys.exit(rc if isinstance(rc, int) and not isinstance(rc, bool) else 0)
    except KeyboardInterrupt: OUT.write(R + "\x1b[?25h\n"); sys.exit(130)
    except BrokenPipeError: os._exit(0)
