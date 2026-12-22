"""Build Doom's GTK/Shell theme and login-screen resource from the Yaru installed on THIS machine.
Usage: build_doom_assets.py theme OUT | gdm OUT.gresource LOGIN.jpg"""
import colorsys, re, shutil, subprocess, sys
from functools import lru_cache
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import theme_engine as B
import yaru_host as H

HUE = 148 / 360                  # Doom emerald


def remap(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
    if s < 0.12 or l < 0.04 or l > 0.97:          # neutral
        l2, s2 = (l * 0.62, 0.26) if l < 0.5 else (0.62 + (l - 0.5) * 0.42, 0.38)
    else:                                          # any colored value (orange or green accent alike) -> emerald
        l2, s2 = min(l + 0.08, 0.80), min(max(s, 0.35), 0.55)
    nr, ng, nb = colorsys.hls_to_rgb(HUE, l2, s2)
    return round(nr * 255), round(ng * 255), round(nb * 255)


B.remap = lru_cache(maxsize=None)(remap)
B.SHELL_OVERRIDES = """
/* DOOM: lock + login screen accents */
.unlock-dialog-clock .unlock-dialog-clock-time { color: #4ee08f; }
.unlock-dialog-clock .unlock-dialog-clock-date,
.unlock-dialog-clock .unlock-dialog-clock-hint { color: #9fe0b8; }
.unlock-dialog .user-widget .user-widget-label,
.login-dialog .user-widget-label,
.login-dialog-username { color: #9fe0b8; }
"""
NAME, COMMENT, ICONS = "Doom", "Emerald sorcery and dark iron (based on Yaru)", "Yaru-viridian"


def shell_tree(ydir, out):
    """The shell theme: Yaru's own folder if it has the stylesheet, else unpacked from its gresource (newer Ubuntu)."""
    if (ydir / "gnome-shell" / "gnome-shell.css").is_file():
        B.recolor_tree(ydir / "gnome-shell", out); return
    src = H.gdm_source()
    if not src:
        raise SystemExit("no GNOME Shell theme found on this system")
    raw = out.parent / (out.name + "-raw"); shutil.rmtree(raw, ignore_errors=True); raw.mkdir(parents=True)
    H.extract_gresource(src, raw)
    B.recolor_tree(raw, out); shutil.rmtree(raw)


def theme(out):
    out = Path(out); shutil.rmtree(out, ignore_errors=True); out.mkdir(parents=True)
    ydir, _ = H.theme_dir()
    if ydir is None:
        raise SystemExit("Yaru theme not found (is this Ubuntu desktop?)")
    for v in ("gtk-3.0", "gtk-4.0", "gtk-2.0"):
        if (ydir / v).is_dir():
            B.recolor_tree(H.unpack_gtk(ydir / v, out / f".{v}"), out / v); shutil.rmtree(out / f".{v}", ignore_errors=True)
    shell_tree(ydir, out / "gnome-shell")
    css = out / "gnome-shell" / "gnome-shell.css"
    css.write_text(css.read_text().replace("resource:///org/gnome/shell/theme/", "") + B.SHELL_OVERRIDES)
    (out / "index.theme").write_text(f"[Desktop Entry]\nType=X-GNOME-Metatheme\nName={NAME}\nComment={COMMENT}\nEncoding=UTF-8\n\n"
                                     f"[X-GNOME-Metatheme]\nGtkTheme={NAME}\nIconTheme={ICONS}\nCursorTheme=Yaru\n")
    print("theme built from", ydir.name)


BG = ('#lockDialogGroup {\n  background: #070c09 url("resource:///org/gnome/shell/theme/doom-login.jpg");\n'
      '  background-repeat: no-repeat;\n  background-size: cover;\n  background-position: center; }')


def gdm(out, login_jpg):
    out = Path(out); work = out.parent / "gdm-work"; shutil.rmtree(work, ignore_errors=True); work.mkdir(parents=True)
    src = H.gdm_source(avoid=(NAME,))
    if not src:
        raise SystemExit("this Ubuntu has no Yaru login theme to build from")
    H.extract_gresource(src, work)
    n = 0
    for f in work.rglob("*"):
        if f.suffix in (".css", ".svg"):
            t = B.recolor_text(f.read_text())
            if f.suffix == ".css":
                t, k = re.subn(r"#lockDialogGroup \{\s*background-color:[^;]*; \}", BG, t); n += k; t += B.SHELL_OVERRIDES
            f.write_text(t)
    if n == 0:
        raise SystemExit("login background rule not found in this Ubuntu's theme - leaving the login screen alone")
    shutil.copy(login_jpg, work / "doom-login.jpg")
    files = sorted(str(f.relative_to(work)) for f in work.rglob("*") if f.is_file())
    xml = work.parent / "gdm.gresource.xml"
    xml.write_text('<?xml version="1.0" encoding="UTF-8"?>\n<gresources>\n  <gresource prefix="/org/gnome/shell/theme">\n'
                   + "".join(f"    <file>{f}</file>\n" for f in files) + "  </gresource>\n</gresources>\n")
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["glib-compile-resources", f"--sourcedir={work}", f"--target={out}", str(xml)], check=True)
    shutil.rmtree(work, ignore_errors=True); xml.unlink(missing_ok=True)
    print("login theme built from", src)


if __name__ == "__main__":
    {"theme": lambda: theme(sys.argv[2]), "gdm": lambda: gdm(sys.argv[2], sys.argv[3])}[sys.argv[1]]()
