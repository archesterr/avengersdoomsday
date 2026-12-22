# avengersdoomsday

Two characters for your **Ubuntu 22.04 – 26.04 (GNOME 42 – 50)** desktop, in one repo. Pick **Doctor Doom** (emerald, jade and dark iron) or **Tony Stark** (hot-rod red, gold and arc blue, with J.A.R.V.I.S. in your terminal), and switch whenever you like.

> Fan project. Not affiliated with or endorsed by Marvel or Disney; the character and film names belong to their owners. This repo ships **no Marvel artwork**: the wallpapers, avatars and login backgrounds are generated.

| Doctor Doom | Tony Stark |
|---|---|
| ![Doom wallpaper](docs/doom/wallpaper.jpg) | ![Stark wallpaper](docs/stark/wallpaper.jpg) |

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
| Wallpapers | Reads your monitors, downloads about 10 pictures of **that character** from 4kwallpapers.com ([Doom](https://4kwallpapers.com/doctor-doom), [Iron Man](https://4kwallpapers.com/iron-man)) to your machine only, and changes them at login and every 30 minutes |
| Terminal | bash, zsh and fish: banner, the character's command, reactions to typos and failures, colors. GNOME Terminal / Ptyxis, Powerlevel10k, tmux, fastfetch |
| Apps | btop, vim, bat, k9s, VS Code, Firefox, Chrome (one manual step), GNOME Text Editor, Telegram and Obsidian theme files |
| Effects | Windows open and close with the character's own effect ([Burn My Windows](https://extensions.gnome.org/extension/4679/burn-my-windows/), downloaded at install) |

## In the terminal

| | Doom: `doom` | Stark: `jarvis` (or `stark`) |
|---|---|---|
| Visuals | `fire` `vortex` `storm` `spell` `ritual` | `reactor` `hud` `repulsor` `globe` `radar` `flight` `armor` |
| Real data | | `jarvis status`, `k8s`, `scan HOST`, `timer 25m` |
| Speech | `doom say Kneel`, `doom decree` | `jarvis say Hello` |
| Quieter | `doom off`, `doom anim off` | `jarvis off`, `jarvis anim off` |
| Wallpaper | `doom wallpaper`, `doom wallpaper fetch`, `doom wallpaper off` | the same with `jarvis` |
| Problems | `doom doctor` | `jarvis doctor` |

To use your own wallpaper, avatar or portrait, put them in `characters/<name>/art/` before installing ([how](characters/doom/art/README.md)). `python3-pil` is needed to fit pictures to any monitor layout, and `chafa` shows the portrait in the terminal.

## Which Ubuntu?

The theme and login screen are built at install time from the Yaru theme on your machine, so they match your GNOME version. Without GNOME 42 or newer, only the terminal and app parts are offered.

Honest limit: developed on Ubuntu 24.04 and tested with simulated GNOME 42, 46 and 50. Real 22.04, 25.10 and 26.04 desktops have not been confirmed.

## Layout

```
apply-everything.sh   menus and installer
kit.py                remembers your own settings, takes a character off
lib.sh                the parts, and how each app is detected
characters/doom       everything of one character
characters/stark
test_kit.py           python3 test_kit.py
```

## Credits and licenses

- Scripts, sounds, CSS and generated art: [MIT](LICENSE).
- Icons, cursor, GTK/Shell theme assets and the login-screen resource are modified from [Yaru](https://github.com/ubuntu/yaru) and stay under their original terms (CC-BY-SA-4.0 for artwork, GPL-3.0+ for code). Details: [Doom](characters/doom/NOTICE.md), [Stark](characters/stark/NOTICE.md).
- [Burn My Windows](https://github.com/Schneegans/Burn-My-Windows) (GPL-3.0) is downloaded at install time, not bundled.
