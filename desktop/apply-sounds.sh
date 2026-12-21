#!/usr/bin/env bash
# Doom sound theme: tolling bells and dark drones for notifications, login, errors, USB, battery...
set -euo pipefail
cd "$(dirname "$0")"
ST="$HOME/.local/share/doom/state"; mkdir -p "$ST" "$HOME/.local/share/sounds"
cur=$(gsettings get org.gnome.desktop.sound theme-name)
[ -f "$ST/sound.prev" ] || [ "$cur" = "'Doom'" ] || echo "$cur" > "$ST/sound.prev"
rm -rf "$HOME/.local/share/sounds/Doom"; cp -r sounds/Doom "$HOME/.local/share/sounds/Doom"
gsettings set org.gnome.desktop.sound theme-name 'Doom'
echo "  ✓ sounds: Doom theme (play one: canberra-gtk-play -i message-new-instant   or   paplay ~/.local/share/sounds/Doom/stereo/bell.oga)"
