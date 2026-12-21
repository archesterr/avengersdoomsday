#!/usr/bin/env bash
# Installs the Doom desktop theme: windows (GTK3/GTK4), new GNOME apps (libadwaita), top bar + dock (shell).
set -euo pipefail
trap 'echo "!! FAILED at line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"

echo "> Installing theme files to ~/.themes/Doom"
mkdir -p "$HOME/.themes"
rm -rf "$HOME/.themes/Doom"
cp -r Doom "$HOME/.themes/"

echo "> Windows and classic apps (GTK3/GTK4)"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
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
  gsettings set org.gnome.shell.extensions.user-theme name 'Doom'
else
  echo "  User Themes extension not found - install it: sudo apt install gnome-shell-extensions"
fi

echo
echo "Done. Close and reopen apps to see the new colors."
echo "If the top bar didn't change: log out and back in."
echo "To undo everything: ./undo-ubuntu-theme.sh"
