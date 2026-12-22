#!/usr/bin/env bash
# Stark sound theme: tolling bells and dark drones for notifications, login, errors, USB, battery...
set -euo pipefail
cd "$(dirname "$0")"
. ../../../lib.sh
mkdir -p "$HOME/.local/share/sounds"
rm -rf "$HOME/.local/share/sounds/Stark"; cp -r sounds/Stark "$HOME/.local/share/sounds/Stark"
gsettings set org.gnome.desktop.sound theme-name 'Stark'
python3 "$KIT_ROOT"/kit.py look sounds Stark
echo "  ✓ sounds: Stark theme (play one: canberra-gtk-play -i message-new-instant   or   paplay ~/.local/share/sounds/Stark/stereo/bell.oga)"
