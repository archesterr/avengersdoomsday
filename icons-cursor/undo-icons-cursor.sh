#!/usr/bin/env bash
# Restores the icon/cursor theme you had before Doom and removes the Doom copies.
set -euo pipefail
STATE="$HOME/.local/share/doom/icons-cursor.prev"
icon="'Yaru-viridian'"; cursor="'Yaru'"
if [ -f "$STATE" ]; then icon=$(sed -n 's/^icon=//p' "$STATE"); cursor=$(sed -n 's/^cursor=//p' "$STATE"); fi
gsettings set org.gnome.desktop.interface icon-theme   "${icon//\'/}"
gsettings set org.gnome.desktop.interface cursor-theme "${cursor//\'/}"
ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
rm -rf "$ICONS/Doom-Icons" "$ICONS/Doom-Cursor"
if [ -f "$HOME/.icons/default/index.theme.pre-doom" ]; then mv "$HOME/.icons/default/index.theme.pre-doom" "$HOME/.icons/default/index.theme"
else rm -f "$HOME/.icons/default/index.theme"; fi
rm -f "$STATE"; echo "  ✓ icons/cursor restored"
