#!/usr/bin/env bash
# Thor sound theme: tolling bells and dark drones for notifications, login, errors, USB, battery...
set -euo pipefail
cd "$(dirname "$0")"
. ../../../lib.sh
mkdir -p "$HOME/.local/share/sounds"
rm -rf "$HOME/.local/share/sounds/Thor"; cp -r sounds/Thor "$HOME/.local/share/sounds/Thor"
gsettings set org.gnome.desktop.sound theme-name 'Thor'
python3 "$KIT_ROOT"/kit.py look sounds Thor
echo "  ✓ sounds: Thor theme (play one: canberra-gtk-play -i message-new-instant   or   paplay ~/.local/share/sounds/Thor/stereo/bell.oga)"
