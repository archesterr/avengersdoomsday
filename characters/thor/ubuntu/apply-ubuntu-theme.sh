#!/usr/bin/env bash
# Installs the Thor desktop theme: windows (GTK3/GTK4), new GNOME apps (libadwaita), top bar + dock (shell).
set -euo pipefail
trap 'echo "!! FAILED at line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../../../lib.sh

echo "> Installing theme files to ~/.themes/Thor"
mkdir -p "$HOME/.themes"
rm -rf "$HOME/.themes/Thor"
# build from the Yaru that is installed on THIS Ubuntu (22.04 ... 26.04); the shipped copy is only the fallback
SRC=Thor
if python3 -I ../tools/build_thor_assets.py theme "$(pwd)/.host-build/Thor" >/dev/null 2>&1; then
  SRC=.host-build/Thor; echo "  built from your Ubuntu's own Yaru ($(python3 -I ../tools/yaru_host.py | cut -d';' -f1))"
else
  echo "  (using the shipped copy, made from Ubuntu 24.04's Yaru)"
fi
cp -r "$SRC" "$HOME/.themes/Thor"
rm -rf .host-build

echo "> Windows and classic apps (GTK3/GTK4)"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark' 2>/dev/null || true   # GNOME 42+
gsettings set org.gnome.desktop.interface gtk-theme 'Thor'
python3 "$KIT_ROOT"/kit.py look theme Thor
[ -d /usr/share/icons/Yaru-viridian ] && gsettings set org.gnome.desktop.interface icon-theme 'Yaru-viridian'

echo "> New GNOME apps (Files, Settings, Text Editor...)"
CSS="$HOME/.config/gtk-4.0/gtk.css"
mkdir -p "$(dirname "$CSS")"; touch "$CSS"
sed -i '/THOR-THEME-START/,/THOR-THEME-END/d' "$CSS"   # drop an older Thor block, keep your own CSS
cat libadwaita-thor.css >> "$CSS"

echo "> Top bar, dock, menus (GNOME Shell)"
if ! gnome; then echo "  (not GNOME: skipped)"
elif has_schema org.gnome.shell.extensions.user-theme; then
  python3 "$KIT_ROOT"/kit.py ext-on user-theme@gnome-shell-extensions.gcampax.github.com   # off by default on Ubuntu
  gsettings set org.gnome.shell.extensions.user-theme name 'Thor'
else
  echo "  User Themes extension not found - install it: $(how gnome-shell-extensions)"
fi

echo
echo "Done. Close and reopen apps to see the new colors."
echo "If the top bar didn't change: log out and back in."
