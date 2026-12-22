# Commands

Every command shows real data from your machine. Only the names differ between the characters.

## Doctor Doom: `doom`

| Command | What it does | Instead of |
|---|---|---|
| `doom latveria` | CPU cores, memory, disks, heat, battery, busiest programs | `htop, df, sensors` |
| `doom throne [NAME]` | all programs live; sort, filter, stop one | `htop` |
| `doom vault [FOLDER]` | what fills a folder; walk in and out | `df, du, ncdu` |
| `doom grimoire [SERVICE] [-f]` | errors since the last start, grouped and counted | `journalctl` |
| `doom doombots [NAME] \| restart NAME` | failed services and why; look at one, restart it | `systemctl` |
| `doom vortex` | speed now, your addresses, who you're connected to | `nload, ss, ip` |
| `doom gates [PORT\|NAME]` | what is listening here, and who can reach it | `ss -tulpn` |
| `doom siege HOST [PORTS]` | are these ports open on that host | `nc -zv` |
| `doom spell HOST` | delay, jitter and loss, as a live graph | `ping` |
| `doom summon NAME` | every DNS record of a name | `dig` |
| `doom scry URL` | where a page's time goes, headers, certificate expiry | `curl -v` |
| `doom parley PORT` | wait on a port, show who connects and what they send | `nc -l` |
| `doom tribute [FOLDER] [PORT]` | share a folder on your network over HTTP | `python3 -m http.server` |
| `doom execute :PORT \| NAME \| PID` | stop a program by port, name or number (asks first) | `kill, fuser` |
| `doom purge` | what can be freed, and how much (asks for each) | `apt clean, journalctl --vacuum` |
| `doom edict` | waiting updates, security ones first, restart needed? | `apt, snap, flatpak` |
| `doom dungeon` | Docker / Podman containers with their load | `docker ps, docker stats` |
| `doom empire` | cluster health: nodes, broken pods, warnings (read-only) | `kubectl get` |

## Tony Stark: `jarvis` (or `stark`)

| Command | What it does | Instead of |
|---|---|---|
| `jarvis reactor` | CPU cores, memory, disks, heat, battery, busiest programs | `htop, df, sensors` |
| `jarvis workshop [NAME]` | all programs live; sort, filter, stop one | `htop` |
| `jarvis garage [FOLDER]` | what fills a folder; walk in and out | `df, du, ncdu` |
| `jarvis blackbox [SERVICE] [-f]` | errors since the last start, grouped and counted | `journalctl` |
| `jarvis systems [NAME] \| restart NAME` | failed services and why; look at one, restart it | `systemctl` |
| `jarvis uplink` | speed now, your addresses, who you're connected to | `nload, ss, ip` |
| `jarvis perimeter [PORT\|NAME]` | what is listening here, and who can reach it | `ss -tulpn` |
| `jarvis repulsor HOST [PORTS]` | are these ports open on that host | `nc -zv` |
| `jarvis radar HOST` | delay, jitter and loss, as a live graph | `ping` |
| `jarvis locate NAME` | every DNS record of a name | `dig` |
| `jarvis analyze URL` | where a page's time goes, headers, certificate expiry | `curl -v` |
| `jarvis intercom PORT` | wait on a port, show who connects and what they send | `nc -l` |
| `jarvis share [FOLDER] [PORT]` | share a folder on your network over HTTP | `python3 -m http.server` |
| `jarvis unibeam :PORT \| NAME \| PID` | stop a program by port, name or number (asks first) | `kill, fuser` |
| `jarvis overhaul` | what can be freed, and how much (asks for each) | `apt clean, journalctl --vacuum` |
| `jarvis upgrade` | waiting updates, security ones first, restart needed? | `apt, snap, flatpak` |
| `jarvis armory` | Docker / Podman containers with their load | `docker ps, docker stats` |
| `jarvis fleet` | cluster health: nodes, broken pods, warnings (read-only) | `kubectl get` |

## Thor: `thor`

| Command | What it does | Instead of |
|---|---|---|
| `thor asgard` | CPU cores, memory, disks, heat, battery, busiest programs | `htop, df, sensors` |
| `thor valhalla [NAME]` | all programs live; sort, filter, stop one | `htop` |
| `thor yggdrasil [FOLDER]` | what fills a folder; walk in and out | `df, du, ncdu` |
| `thor runes [SERVICE] [-f]` | errors since the last start, grouped and counted | `journalctl` |
| `thor guards [NAME] \| restart NAME` | failed services and why; look at one, restart it | `systemctl` |
| `thor ravens` | speed now, your addresses, who you're connected to | `nload, ss, ip` |
| `thor heimdall [PORT\|NAME]` | what is listening here, and who can reach it | `ss -tulpn` |
| `thor lightning HOST [PORTS]` | are these ports open on that host | `nc -zv` |
| `thor bifrost HOST` | delay, jitter and loss, as a live graph | `ping` |
| `thor mimir NAME` | every DNS record of a name | `dig` |
| `thor odin URL` | where a page's time goes, headers, certificate expiry | `curl -v` |
| `thor horn PORT` | wait on a port, show who connects and what they send | `nc -l` |
| `thor feast [FOLDER] [PORT]` | share a folder on your network over HTTP | `python3 -m http.server` |
| `thor hammer :PORT \| NAME \| PID` | stop a program by port, name or number (asks first) | `kill, fuser` |
| `thor ragnarok` | what can be freed, and how much (asks for each) | `apt clean, journalctl --vacuum` |
| `thor forge` | waiting updates, security ones first, restart needed? | `apt, snap, flatpak` |
| `thor barrels` | Docker / Podman containers with their load | `docker ps, docker stats` |
| `thor realms` | cluster health: nodes, broken pods, warnings (read-only) | `kubectl get` |

## Steve Rogers: `rogers` (or `steve`)

| Command | What it does | Instead of |
|---|---|---|
| `rogers report` | CPU cores, memory, disks, heat, battery, busiest programs | `htop, df, sensors` |
| `rogers rollcall [NAME]` | all programs live; sort, filter, stop one | `htop` |
| `rogers supplies [FOLDER]` | what fills a folder; walk in and out | `df, du, ncdu` |
| `rogers debrief [SERVICE] [-f]` | errors since the last start, grouped and counted | `journalctl` |
| `rogers squad [NAME] \| restart NAME` | failed services and why; look at one, restart it | `systemctl` |
| `rogers convoy` | speed now, your addresses, who you're connected to | `nload, ss, ip` |
| `rogers outposts [PORT\|NAME]` | what is listening here, and who can reach it | `ss -tulpn` |
| `rogers ricochet HOST [PORTS]` | are these ports open on that host | `nc -zv` |
| `rogers radio HOST` | delay, jitter and loss, as a live graph | `ping` |
| `rogers map NAME` | every DNS record of a name | `dig` |
| `rogers inspect URL` | where a page's time goes, headers, certificate expiry | `curl -v` |
| `rogers post PORT` | wait on a port, show who connects and what they send | `nc -l` |
| `rogers mailbag [FOLDER] [PORT]` | share a folder on your network over HTTP | `python3 -m http.server` |
| `rogers discharge :PORT \| NAME \| PID` | stop a program by port, name or number (asks first) | `kill, fuser` |
| `rogers tidy` | what can be freed, and how much (asks for each) | `apt clean, journalctl --vacuum` |
| `rogers resupply` | waiting updates, security ones first, restart needed? | `apt, snap, flatpak` |
| `rogers tents` | Docker / Podman containers with their load | `docker ps, docker stats` |
| `rogers platoon` | cluster health: nodes, broken pods, warnings (read-only) | `kubectl get` |

## The same for all four, shown with `thor`

| Command | What it does |
|---|---|
| `thor timer 25m "deploy"` | countdown, then a notification and a sound |
| `thor clock`, `thor show` | big clock, screensaver |
| `thor wallpaper` | the next picture. `never`: not this one again · `fetch`: download · `on 30`, `off`: change by itself or not |
| `thor off`, `thor on` | no reactions to your commands, or again |
| `thor anim off` | no opening animation |
| `thor doctor` | what works here, and the fix for what doesn't |
| `thor help NAME` | examples for one command |

- **Tab** completes commands, ports, programs, services, containers and your SSH hosts (bash, zsh, fish).
- The plain names work too: `thor ports`, `thor disk`, `thor logs`, `thor kill`...
- Output into a pipe is plain text: `thor ports | grep 22`.
- Nothing is stopped, restarted or deleted without asking. Kubernetes is read-only.
