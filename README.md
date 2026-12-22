# avengersdoomsday

Four characters for your Linux desktop, in one repo. Made for **Ubuntu 22.04 – 26.04 (GNOME 42 – 50)**; most of it also works on other distributions and desktops ([what works where](#what-works-where)). Pick **Doctor Doom** (emerald, jade and dark iron), **Tony Stark** (hot-rod red, gold and arc blue, with J.A.R.V.I.S. in your terminal), **Thor** (lightning blue, silver and storm grey) or **Steve Rogers** (brick red, cream and navy), and switch whenever you like.

> Fan project. Not affiliated with or endorsed by Marvel or Disney; the character and film names belong to their owners. This repo ships **no Marvel artwork**: the wallpapers, avatars and login backgrounds are generated.

| Doctor Doom | Tony Stark |
|---|---|
| ![Doom wallpaper](docs/doom/wallpaper.jpg) | ![Stark wallpaper](docs/stark/wallpaper.jpg) |
| **Thor** | **Steve Rogers** |
| ![Thor wallpaper](docs/thor/wallpaper.jpg) | ![Rogers wallpaper](docs/rogers/wallpaper.jpg) |

| Terminal: Thor | Terminal: Steve Rogers |
|---|---|
| ![Thor terminal visuals](docs/thor/visuals.gif) | ![Rogers terminal visuals](docs/rogers/visuals.gif) |

![Stark terminal visuals](docs/stark/visuals.gif)

## Install

```bash
git clone https://github.com/archesterr/avengersdoomsday.git
cd avengersdoomsday
./apply-everything.sh        # run as yourself, NOT with sudo
```

1. It asks which character you want.
2. It looks at what your machine has, and lists **only the apps and tools it found**. No k9s? It isn't offered.
3. It installs what you ticked.

Log out and back in once so the top bar, dock, cursor, window effects and login screen switch over.

## Switch, change, remove

After the first install there is an `avengers` command (it needs this folder to stay where it is):

```bash
avengers                 # the menus: switch character, change parts, or remove
avengers stark           # go straight to Stark's parts
avengers steve-rogers    # Steve's parts (rogers and steve work too)
avengers doom --yes      # no questions: everything found on this machine, or your last choice
avengers doom --skip gdm,vscode
avengers doom --only zsh,fish,k9s
avengers --detect        # what was found on this machine
avengers --status        # which character is on, and any leftovers of another one
avengers --remove        # everything off, back to your own desktop
```

Only one character is on at a time. **Every run first takes the installed one off completely**: settings, theme files, icons, wallpapers, background timers and shell lines. What you untick is removed too. This also covers characters installed from the older `doom-ubuntu` and `stark-ubuntu` repos, and from [interstellar](https://github.com/archesterr/interstellar). Details and emergency steps: [`ROLLBACK.md`](ROLLBACK.md).

## What changes

| Area | What you get |
|---|---|
| Desktop | GTK3/GTK4/libadwaita theme, top bar, menus, dock, dark mode, icons, cursor, sounds, lock screen, login screen (asks for your password) |
| Wallpapers | Reads your monitors, downloads about 10 pictures of **that character** from 4kwallpapers.com ([Doom](https://4kwallpapers.com/doctor-doom), [Iron Man](https://4kwallpapers.com/iron-man), [Thor](https://4kwallpapers.com/thor), [Captain America](https://4kwallpapers.com/captain-america)) to your machine only, and changes them at login and every 30 minutes |
| Window motion | Windows open and close through the character's effect. [Burn My Windows](https://github.com/Schneegans/Burn-My-Windows) is bundled, so nothing is downloaded |
| Terminal motion | The terminal's content animates when a shell opens **and when it closes**, in any terminal on any desktop |
| Shells | bash, zsh, fish, ksh, mksh and Nushell: banner, the character's command, colors; reactions to typos and failures in bash, zsh and fish |
| Terminals | GNOME Terminal, Ptyxis, kitty, Alacritty, foot, Ghostty, Konsole, Xfce Terminal, plus Powerlevel10k, tmux, fastfetch |
| Apps | btop, vim, bat, k9s, VS Code, Firefox, Chrome (one manual step), GNOME Text Editor, Telegram and Obsidian theme files |

## In the terminal

| | Command | Visuals | Live network map |
|---|---|---|---|
| Doom | `doom` | `fire` `vortex` `storm` `spell` `castle` `ritual` | |
| Stark | `jarvis` (or `stark`) | `reactor` `hud` `repulsor` `globe` `flight` `armor` | `radar` |
| Thor | `thor` | `lightning` `bifrost` `hammer` `asgard` `runes` `saga` | `heimdall` |
| Steve Rogers | `rogers` (or `steve`) | `flag` `ricochet` `ice` `jump` `radio` `mission` | `recon` |

The rest is the same for all four (shown with `thor`):

| | |
|---|---|
| Real data | `thor status`, `thor k8s`, `thor scan HOST`, `thor timer 25m` |
| Clock, screensaver | `thor clock`, `thor show` |
| Speech | `thor say Hello` |
| Quieter | `thor off`, `thor anim off` |
| Wallpaper | `thor wallpaper`, `thor wallpaper fetch`, `thor wallpaper off` |
| Problems | `thor doctor` |

Do you use Ruby's `thor` program? While Thor is on, `thor` in your shell means the character; `command thor` runs Ruby's. A program of your own in `~/.local/bin` is never replaced.

To use your own wallpaper, avatar or portrait, put them in `characters/<name>/art/` before installing ([how](characters/doom/art/README.md)). `python3-pil` is needed to fit pictures to any monitor layout, and `chafa` shows the portrait in the terminal.

## What works where

| | Window theme, icons, cursor | Wallpaper | Window motion | Login screen | Terminal, shells, apps |
|---|---|---|---|---|---|
| GNOME 42 to 51 | yes | yes | yes | Ubuntu only | yes |
| KDE Plasma 5, 6 | color scheme, icons, cursor | yes | yes | no | yes |
| Xfce, Cinnamon, MATE | yes | yes | no | no | yes |
| Others (Sway, Hyprland, i3...) | GTK apps | no | no | no | yes |

The installer looks at the machine first and offers only what applies. On Ubuntu the theme and login screen are built from the Yaru theme you have, so they match your GNOME version; elsewhere the shipped copy is used. Hints name your own package manager.

Tested: Ubuntu 24.04 with a real GNOME 46 session (install, switch, remove, window motion), and the settings part for Xfce and KDE. Not tested on real hardware: other Ubuntu releases, other distributions, motion on KDE, Nushell.

## No motion when windows open or close?

Run `doom doctor`. It checks the usual causes and prints the fix:

- You haven't logged out and in since the first install. GNOME loads new extensions only at login.
- The effect was switched off once. GNOME then keeps it on a "disabled" list, where it stays off. Installing again now clears that.
- All extensions are switched off, or the effect's version doesn't fit your GNOME after an upgrade. Installing again fixes both.

## Layout

```
apply-everything.sh   menus and installer
kit.py                remembers your own settings, takes a character off
lib.sh                the parts, and how each app is detected
motion.sh, vendor/    window motion, bundled
characters/doom       everything of one character
characters/stark
characters/thor
characters/rogers
test_kit.py           python3 test_kit.py
```

## Credits and licenses

- Scripts, sounds, CSS and generated art: [MIT](LICENSE).
- Icons, cursor, GTK/Shell theme assets and the login-screen resource are modified from [Yaru](https://github.com/ubuntu/yaru) and stay under their original terms (CC-BY-SA-4.0 for artwork, GPL-3.0+ for code). Details: [Doom](characters/doom/NOTICE.md), [Stark](characters/stark/NOTICE.md), [Thor](characters/thor/NOTICE.md), [Rogers](characters/rogers/NOTICE.md).
- [Burn My Windows](https://github.com/Schneegans/Burn-My-Windows) (GPL-3.0) is bundled unmodified in [`vendor/`](vendor/README.md).
