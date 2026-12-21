# doom-ubuntu

An emerald-and-iron, Doctor Doom themed desktop for **Ubuntu 24.04 / GNOME 46**: one command themes the shell, apps, terminal, icons, cursor, sounds, window effects and login screen, and one command puts everything back.

Palette: emerald, jade, steel and dark iron. No red, no yellow, no white.

> Fan project. Not affiliated with or endorsed by Marvel or Disney. "Doctor Doom" and "Latveria" belong to their owners. This repo ships **no Marvel artwork**: the wallpaper, avatar and login background are generated (`tools/make_art.py`), and you can use your own pictures (see below).

![Default wallpaper: emerald fog and rune sigils](docs/wallpaper.jpg)
![Doom-Icons and Doom-Cursor](docs/icons-cursor.png)

## What you get

| Area | What changes |
|---|---|
| Desktop | GTK3/GTK4/libadwaita theme, GNOME Shell (top bar, menus, dock), dark mode, wallpaper + lock screen |
| Login screen | GDM theme (asks for `sudo` once; skippable) |
| Icons and cursor | `Doom-Icons` (about 4,600 recolored icons) and `Doom-Cursor` |
| Terminal | GNOME Terminal / Ptyxis palette, Powerlevel10k colors, tmux, fastfetch banner |
| Terminal magic | A summoning animation on a new terminal, Doom's reactions to failed commands and typos, `doom` command (`doom decree`, `doom say <text>`, `doom spell`, `doom off`) |
| Apps | btop, vim, bat, k9s, VS Code, Firefox, Chrome (manual step), GNOME Text Editor, Telegram and Obsidian theme files |
| Extras | Breathing wallpaper (emerald mist, no extension needed), emerald window-open/close effects (installs [Burn My Windows](https://extensions.gnome.org/extension/4679/burn-my-windows/)), a Doom sound theme |
| Safety | A restore point before every run, per-module rollback, a full rollback and a `--dry-run` (see `ROLLBACK.md`) |

## Install

```bash
git clone https://github.com/archesterr/doom-ubuntu.git
cd doom-ubuntu
./apply-everything.sh        # run as yourself, NOT with sudo
```

- It asks for your password once, for the login screen. Skip that with `DOOM_SKIP_GDM=1 ./apply-everything.sh`.
- Log out and back in once so the top bar, dock, cursor, window effects and login screen switch over.
- The window effects download the extension from extensions.gnome.org, so they need internet.
- Chrome can't be themed by script: the installer prints the one manual step (Developer mode, Load unpacked).
- Apps are themed only if they are installed. The terminal parts expect zsh (and Powerlevel10k if you use it).

## Use your own pictures

The default wallpaper, avatar and login screen are generated. To use your own wallpaper, avatar or terminal portrait, put them in `art/` before installing. See [`art/README.md`](art/README.md).

## Rollback

```bash
~/.local/share/doom/rollback/doom-rollback.sh status
~/.local/share/doom/rollback/doom-rollback.sh all --dry-run   # preview
~/.local/share/doom/rollback/doom-rollback.sh all             # undo everything
~/.local/share/doom/rollback/doom-rollback.sh icons-cursor    # or one module
```

Modules: `magic sounds windows wallpaper-anim apps icons-cursor extras ubuntu-theme terminal gdm`. If the desktop or login screen ever looks wrong, [`ROLLBACK.md`](ROLLBACK.md) has recovery steps from a text console.

`doom off` quiets the terminal reactions without removing anything; `doom anim off` turns off only the animation.

## Status and limits

- Developed for Ubuntu 24.04.x with GNOME 46. Other versions may need tweaks.
- If you use Powerlevel10k's instant prompt, the summoning animation may be skipped; `doom summon` plays it on demand.
- The profile picture can't be rolled back by script (set it again in Settings > System > Users).
- Not included: Discord and Spotify themes (they need client mods that break those apps' terms), a boot-screen theme.
- Issues and screenshots welcome.

## Credits and licenses

- Scripts, sounds, CSS and generated art: [MIT](LICENSE).
- Icons, cursor, GTK/Shell theme assets and the login-screen resource are modified from [Yaru](https://github.com/ubuntu/yaru) and stay under their original terms (CC-BY-SA-4.0 for artwork, GPL-3.0+ for code). Details in [`NOTICE.md`](NOTICE.md).
- [Burn My Windows](https://github.com/Schneegans/Burn-My-Windows) (GPL-3.0) is downloaded at install time, not bundled.
