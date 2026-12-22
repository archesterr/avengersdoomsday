# doom-ubuntu

An emerald-and-iron, Doctor Doom themed desktop for **Ubuntu 22.04 – 26.04 (GNOME 42 – 50)**: one command themes the shell, apps, terminal, icons, cursor, sounds, window effects and login screen, and one command puts everything back.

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
| Shells | **bash, zsh and fish**: the banner, the `doom` command, reactions and emerald colors for `ls`, `grep`, `man`, `fzf`, `sudo` and syntax highlighting. An emerald prompt for bash if you still have Ubuntu's default. The `doom` command also works from any other shell |
| Terminal | GNOME Terminal / Ptyxis palette, Powerlevel10k colors, tmux, fastfetch config |
| Terminal magic | A summoning animation on a new terminal, Doom's reactions to failed commands and typos, and visuals: `doom fire`, `doom vortex`, `doom storm`, `doom spell`, `doom ritual` |
| Apps | btop, vim, bat, k9s, VS Code, Firefox, Chrome (manual step), GNOME Text Editor, Telegram and Obsidian theme files |
| Wallpapers | Reads your monitor count and resolutions, downloads about 10 Doctor Doom wallpapers that fit them from [4kwallpapers.com](https://4kwallpapers.com/doctor-doom) (to your machine only), and changes them at random at login and every 30 minutes |
| Extras | Emerald window-open/close effects (installs [Burn My Windows](https://extensions.gnome.org/extension/4679/burn-my-windows/)), a Doom sound theme |
| Safety | A restore point before every run, per-module rollback, a full rollback and a `--dry-run` (see `ROLLBACK.md`) |

## Which Ubuntu?

Ubuntu **22.04, 24.04, 25.10 and 26.04** (GNOME 42 to 50, X11 or Wayland), and any Ubuntu flavor for the terminal and app parts. At install time the desktop theme and the login screen are **built from the Yaru that is installed on your machine**, so they match your GNOME version; if that fails, the shipped copy (made from Ubuntu 24.04) is used. Monitors are read from the session itself (Mutter on Wayland, xrandr on X11). On a desktop that is not GNOME 42+, the desktop parts are skipped and the terminal and apps still install. The installer prints what it found: `Ubuntu 26.04, GNOME 50, wayland session, Python 3.14`.

Honest limit: built and tested on 24.04 and with simulated GNOME 42, 46 and 50 environments; the real 22.04, 25.10 and 26.04 desktops are on you to confirm. If something looks off, run `doom doctor`.

## Install

```bash
git clone https://github.com/archesterr/doom-ubuntu.git
cd doom-ubuntu
./apply-everything.sh        # run as yourself, NOT with sudo
```

A menu lets you pick what Doom takes over. What fits your machine is pre-selected (a tool you don't have is unchecked), and next time your last choice is. Without the menu:

```bash
./apply-everything.sh --yes               # last choice, or what fits your machine
./apply-everything.sh --all               # everything
./apply-everything.sh --only zsh,fish,k9s # just these (adds to your choice)
./apply-everything.sh --skip gdm,vscode   # all but these
./apply-everything.sh --list              # the parts
```

- Parts: `wallpaper wallpapers avatar desktop icons cursor sounds effects dock gdm terminal bash zsh fish p10k tmux fastfetch btop vim bat k9s vscode texteditor firefox chrome appfiles`.
- Unchecking a part later doesn't remove it; use the rollback below.
- The login screen (`gdm`) asks for your password once.
- Log out and back in once so the top bar, dock, cursor, window effects and login screen switch over.
- The window effects and wallpapers download from the internet. Chrome needs one manual step, which the installer prints.

## The doom command

Works in bash, zsh, fish and (from `~/.local/bin`) any other shell.

```bash
doom fire          # emerald hellfire              (any key stops a visual)
doom vortex        # a spinning rune circle opens a portal
doom storm         # Latverian lightning storm
doom spell         # emerald rune rain
doom ritual        # fire, then the vortex
doom say Kneel     # Doom's portrait with a speech bubble
doom decree        # one of Doom's decrees
doom off | on      # reactions to your commands off / on
doom anim off      # no opening animation
doom doctor        # what works, and how to fix the rest
```

`DOOM_BANNER=0` hides the banner. `DOOM_PROMPT=0` keeps your bash prompt.

## Wallpapers

```bash
doom wallpaper            # new random wallpaper now, fitted to the monitors you have today
doom wallpaper fetch      # download more (about 10 per run)
doom wallpaper off | on   # stop / start the automatic change (default every 30 min)
doom portrait             # new terminal-banner portrait (emerald tones) from a random wallpaper
```

The installer reads your layout with `xrandr` (monitor count, sizes, positions). If the site has a picture made for your whole desktop (for example 3840x1080 for two 1080p screens) it downloads that; otherwise it picks the smallest size that covers a monitor and gives each screen its own picture. Pictures are saved in `~/.local/share/doom/wallpapers` on your machine, not in this repo. They belong to their artists and the site and are for personal use; the downloader makes about 12 gentle requests per run. If the site blocks scripts, put your own pictures in that folder. Needs `python3-pil` (`sudo apt install python3-pil`) to fit pictures to any layout.

## Use your own pictures

The default avatar and login screen are generated. To use your own wallpaper, avatar or terminal portrait, put them in `art/` before installing. See [`art/README.md`](art/README.md).

## Something not working?

Run `doom doctor` (or `bash ~/.local/share/doom/doom-doctor.sh`): it checks the terminal banner, the `doom` command, the cursor and the wallpaper, and prints the fix for each problem. The cursor changes in most apps at once, but some only after you log out and back in once.

## Rollback

```bash
~/.local/share/doom/rollback/doom-rollback.sh status
~/.local/share/doom/rollback/doom-rollback.sh all --dry-run   # preview
~/.local/share/doom/rollback/doom-rollback.sh all             # undo everything
~/.local/share/doom/rollback/doom-rollback.sh icons-cursor    # or one module
```

Modules: `magic` (doom command + bash/zsh/fish), `sounds windows wallpapers wallpaper-anim apps icons-cursor extras ubuntu-theme terminal gdm`. If the desktop or login screen ever looks wrong, [`ROLLBACK.md`](ROLLBACK.md) has recovery steps from a text console.

`doom off` quiets the terminal reactions without removing anything; `doom anim off` turns off only the animation.

## Status and limits

- Developed on Ubuntu 24.04 (GNOME 46); see *Which Ubuntu?* above for the other releases.
- The installer moves the banner line above Powerlevel10k's instant-prompt block in `~/.zshrc`, which keeps the banner and animation working; `doom summon` plays the animation on demand.
- The profile picture can't be rolled back by script (set it again in Settings > System > Users).
- Not included: Discord and Spotify themes (they need client mods that break those apps' terms), a boot-screen theme.
- Issues and screenshots welcome.

## Credits and licenses

- Scripts, sounds, CSS and generated art: [MIT](LICENSE).
- Icons, cursor, GTK/Shell theme assets and the login-screen resource are modified from [Yaru](https://github.com/ubuntu/yaru) and stay under their original terms (CC-BY-SA-4.0 for artwork, GPL-3.0+ for code). Details in [`NOTICE.md`](NOTICE.md).
- [Burn My Windows](https://github.com/Schneegans/Burn-My-Windows) (GPL-3.0) is downloaded at install time, not bundled.
