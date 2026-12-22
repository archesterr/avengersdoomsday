#!/usr/bin/env bash
# Installs the Doom desktop theme: windows (GTK3/GTK4), new GNOME apps (libadwaita), top bar + dock (shell).
set -euo pipefail
trap 'echo "!! FAILED at line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"

echo "> Installing theme files to ~/.themes/Doom"
mkdir -p "$HOME/.themes"
rm -rf "$HOME/.themes/Doom"
# build from the Yaru that is installed on THIS Ubuntu (22.04 ... 26.04); the shipped copy is only the fallback
SRC=Doom
if python3 -I ../tools/build_doom_assets.py theme "$(pwd)/.host-build/Doom" >/dev/null 2>&1; then
  SRC=.host-build/Doom; echo "  built from your Ubuntu's own Yaru ($(python3 -I ../tools/yaru_host.py | cut -d';' -f1))"
else
  echo "  (using the shipped copy, made from Ubuntu 24.04's Yaru)"
fi
cp -r "$SRC" "$HOME/.themes/Doom"
rm -rf .host-build

echo "> Windows and classic apps (GTK3/GTK4)"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark' 2>/dev/null || true   # GNOME 42+
gsettings set org.gnome.desktop.interface gtk-theme 'Doom'
[ -d /usr/share/icons/Yaru-viridian ] && gsettings set org.gnome.desktop.interface icon-theme 'Yaru-viridian'

echo "> New GNOME apps (Files, Settings, Text Editor...)"
CSS="$HOME/.config/gtk-4.0/gtk.css"
mkdir -p "$(dirname "$CSS")"; touch "$CSS"
[ -f "$CSS.pre-doom" ] || cp "$CSS" "$CSS.pre-doom"
sed -i '/DOOM-THEME-START/,/DOOM-THEME-END/d' "$CSS"   # drop an older Doom block, keep your own CSS
cat libadwaita-doom.css >> "$CSS"

echo "> Top bar, dock, menus (GNOME Shell)"
if gsettings list-schemas | grep -qx org.gnome.shell.extensions.user-theme; then
  gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com 2>/dev/null || true   # off by default on Ubuntu
  gsettings set org.gnome.shell.extensions.user-theme name 'Doom'
else
  echo "  User Themes extension not found - install it: sudo apt install gnome-shell-extensions"
fi

echo
echo "Done. Close and reopen apps to see the new colors."
echo "If the top bar didn't change: log out and back in."
echo "To undo everything: ./undo-ubuntu-theme.sh"
