# avengersdoomsday

Four characters for your Linux desktop: **Doctor Doom**, **Tony Stark**, **Thor** and **Steve Rogers**. Each has its own colors, icons, mouse pointer, window effect, wallpapers and terminal commands that do real work. For Ubuntu 22.04 to 26.04; [most of it runs elsewhere too](#what-works-where).

> Fan project, not affiliated with or endorsed by Marvel or Disney; the names belong to their owners. No Marvel artwork is shipped: everything here is drawn for this project.

| | |
|---|---|
| ![Doctor Doom](docs/doom.webp) | ![Tony Stark](docs/stark.webp) |
| ![Thor](docs/thor.webp) | ![Steve Rogers](docs/rogers.webp) |

## Install

```bash
git clone --depth 1 https://github.com/archesterr/avengersdoomsday.git
cd avengersdoomsday
./apply-everything.sh        # as yourself, not with sudo
```

Pick a character, then the parts. Only apps and tools found on your machine are listed. Log out and back in once afterwards.

```bash
avengers                 # switch character, change parts, or remove
avengers stark --yes     # no questions
avengers --status        # which one is on, and any leftovers
avengers --remove        # everything off, your own desktop back
```

Every run takes the installed character off completely first ([details and emergency steps](ROLLBACK.md)). Keep this folder where it is: `avengers` runs from it.

## What changes

- **Desktop**: windows, top bar, menus, dock, icons, mouse pointer, sounds, lock screen and login screen.
- **Windows** open and close with an effect made for the character, a few KB in size.
- **Wallpapers**: downloaded to your machine from a hand-picked list, fitted to each monitor. Every picture is shown once before any comes back.
- **Terminal**: colors, a slim colored cursor, a short start screen with the state of your machine, and 18 useful commands.
- **Apps**: btop, vim, bat, k9s, tmux, fastfetch, VS Code, Firefox, Chrome (one manual step), GNOME Text Editor, Telegram, Obsidian.

## Commands

| What you get | `doom` | `jarvis` | `thor` | `rogers` |
|---|---|---|---|---|
| CPU cores, memory, disks, heat, battery, busiest programs | `latveria` | `reactor` | `asgard` | `report` |
| all programs live; sort, filter, stop one | `throne` | `workshop` | `valhalla` | `rollcall` |
| what fills a folder; walk in and out | `vault` | `garage` | `yggdrasil` | `supplies` |
| errors since the last start, grouped and counted | `grimoire` | `blackbox` | `runes` | `debrief` |
| failed services and why; look at one, restart it | `doombots` | `systems` | `guards` | `squad` |
| speed now, your addresses, who you're connected to | `vortex` | `uplink` | `ravens` | `convoy` |
| what is listening here, and who can reach it | `gates` | `perimeter` | `heimdall` | `outposts` |
| are these ports open on that host | `siege` | `repulsor` | `lightning` | `ricochet` |
| delay, jitter and loss, as a live graph | `spell` | `radar` | `bifrost` | `radio` |
| every DNS record of a name | `summon` | `locate` | `mimir` | `map` |
| where a page's time goes, headers, certificate expiry | `scry` | `analyze` | `odin` | `inspect` |
| wait on a port, show who connects and what they send | `parley` | `intercom` | `horn` | `post` |
| share a folder on your network over HTTP | `tribute` | `share` | `feast` | `mailbag` |
| stop a program by port, name or number (asks first) | `execute` | `unibeam` | `hammer` | `discharge` |
| what can be freed, and how much (asks for each) | `purge` | `overhaul` | `ragnarok` | `tidy` |
| waiting updates, security ones first, restart needed? | `edict` | `upgrade` | `forge` | `resupply` |
| Docker / Podman containers with their load | `dungeon` | `armory` | `barrels` | `tents` |
| cluster health: nodes, broken pods, warnings (read-only) | `empire` | `fleet` | `realms` | `platoon` |

So `doom gates` and `thor heimdall` both list your open ports. Tab completes everything, and `doom help gates` shows examples. All of it on one page: [MANUAL.md](MANUAL.md).

`stark` and `steve` work as names too. If you use Ruby's `thor` program: while Thor is on, `thor` means the character, and `command thor` runs Ruby's.

## What works where

| | Theme, icons, pointer | Wallpaper | Window effect | Login screen | Terminal, commands, apps |
|---|---|---|---|---|---|
| GNOME 42 to 51 | yes | yes | yes | Ubuntu only | yes |
| KDE Plasma 5, 6 | colors, icons, pointer | yes | yes | no | yes |
| Xfce, Cinnamon, MATE | yes | yes | no | no | yes |
| Others (Sway, Hyprland, i3...) | GTK apps | no | no | no | yes |

Tested: Ubuntu 24.04 with a real GNOME 46 session. Not tested on real hardware: other Ubuntu releases, other distributions, the window effect on KDE, Nushell.

## No effect when windows open or close?

Run `thor doctor`; it names the cause and the fix. Usually it is one of these:

- You haven't logged out and in since the first install. GNOME loads new extensions only at login.
- All extensions are off, or "reduce animation" is on in Settings > Accessibility.
- Ubuntu was upgraded. Install again.

## Your own pictures

Put `wallpaper.jpg`, `avatar.png` or `portrait.png` in `characters/<name>/art/` before installing ([how](characters/doom/art/README.md)). `python3-pil` is needed to fit pictures to your monitors.

## Licenses

[MIT](LICENSE), except the window effects in `motion/`, which follow [Burn My Windows](https://github.com/Schneegans/Burn-My-Windows) and are [GPL-3.0](motion/README.md). The window theme is built on your machine from [Yaru](https://github.com/ubuntu/yaru). Details are in each character's `NOTICE.md`.
