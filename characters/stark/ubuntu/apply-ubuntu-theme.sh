#!/usr/bin/env bash
# Installs the Stark desktop theme: windows (GTK3/GTK4), new GNOME apps (libadwaita), top bar + dock (shell).
set -euo pipefail
trap 'echo "!! FAILED at line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../../../lib.sh

echo "> Installing theme files to ~/.themes/Stark"
mkdir -p "$HOME/.themes"
rm -rf "$HOME/.themes/Stark"
# build from the Yaru that is installed on THIS Ubuntu (22.04 ... 26.04); without Yaru: GTK's own dark theme in the character's colors
SRC=
if python3 -I ../tools/build_stark_assets.py theme "$(pwd)/.host-build/Stark" >/dev/null 2>&1; then
  SRC=.host-build/Stark; echo "  built from your Ubuntu's own Yaru ($(python3 -I ../tools/yaru_host.py | cut -d';' -f1))"
  for v in 3.0 4.0; do [ ! -f "$SRC/gtk-$v/gtk.css" ] || cat gtk-accent.css >> "$SRC/gtk-$v/gtk.css"; done
else
  mkdir -p .host-build/Stark/gtk-3.0 .host-build/Stark/gtk-4.0; SRC=.host-build/Stark; printf '[Desktop Entry]\nType=X-GNOME-Metatheme\nName=Stark\n' > "$SRC/index.theme"
  { echo '@import url("resource:///org/gtk/libgtk/theme/Adwaita/gtk-contained-dark.css");'; cat gtk3-colors.css; } > "$SRC/gtk-3.0/gtk.css"; echo '@import url("resource:///org/gtk/libgtk/theme/Default/Default-dark.css");' | cat - libadwaita-stark.css > "$SRC/gtk-4.0/gtk.css"
  echo "  no Yaru here: using GTK's own dark theme in Stark's colors"
fi
cp -r "$SRC" "$HOME/.themes/Stark"
rm -rf .host-build

echo "> Windows and classic apps (GTK3/GTK4)"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark' 2>/dev/null || true   # GNOME 42+
gsettings set org.gnome.desktop.interface gtk-theme 'Stark'
python3 "$KIT_ROOT"/kit.py look theme Stark

echo "> New GNOME apps (Files, Settings, Text Editor...)"
CSS="$HOME/.config/gtk-4.0/gtk.css"
mkdir -p "$(dirname "$CSS")"; touch "$CSS"
sed -i '/STARK-THEME-START/,/STARK-THEME-END/d' "$CSS"   # drop an older Stark block, keep your own CSS
cat libadwaita-stark.css >> "$CSS"

echo "> Top bar, dock, menus (GNOME Shell)"
if ! gnome; then echo "  (not GNOME: skipped)"
elif has_schema org.gnome.shell.extensions.user-theme; then
  python3 "$KIT_ROOT"/kit.py ext-on user-theme@gnome-shell-extensions.gcampax.github.com   # off by default on Ubuntu
  gsettings set org.gnome.shell.extensions.user-theme name 'Stark'
else
  echo "  User Themes extension not found - install it: $(how gnome-shell-extensions)"
fi

echo
echo "Done. Close and reopen apps to see the new colors."
echo "If the top bar didn't change: log out and back in."
