#!/usr/bin/env bash
# Puts Ubuntu's normal login screen back. Run with: sudo ./undo-gdm.sh
set -euo pipefail
[ "$(id -u)" = 0 ] || { echo "Run with sudo: sudo ./undo-gdm.sh"; exit 1; }
YARU=/usr/share/gnome-shell/theme/Yaru/gnome-shell-theme.gresource
DOOM=/usr/share/gnome-shell/theme/Doom/gnome-shell-theme.gresource
update-alternatives --set gdm-theme.gresource "$YARU"
update-alternatives --remove gdm-theme.gresource "$DOOM" 2>/dev/null || true
update-alternatives --auto gdm-theme.gresource
rm -f "$DOOM"; rmdir /usr/share/gnome-shell/theme/Doom 2>/dev/null || true
echo "Login screen back to Ubuntu default ($(readlink -f /usr/share/gnome-shell/gdm-theme.gresource))."
