#!/usr/bin/env bash
# Rogers sound theme: tolling bells and dark drones for notifications, login, errors, USB, battery...
set -euo pipefail
cd "$(dirname "$0")"
. ../../../lib.sh
mkdir -p "$HOME/.local/share/sounds"
rm -rf "$HOME/.local/share/sounds/Rogers"; cp -r sounds/Rogers "$HOME/.local/share/sounds/Rogers"
gsettings set org.gnome.desktop.sound theme-name 'Rogers'
python3 "$KIT_ROOT"/kit.py look sounds Rogers
echo "  ✓ sounds: Rogers theme (play one: canberra-gtk-play -i message-new-instant   or   paplay ~/.local/share/sounds/Rogers/stereo/bell.oga)"
