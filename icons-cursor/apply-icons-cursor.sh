#!/usr/bin/env bash
# Installs the Doom icon theme (emerald/dark-iron Yaru) and Doom cursor (glowing emerald outline). Run without sudo.
set -euo pipefail
cd "$(dirname "$0")"
ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
STATE="$HOME/.local/share/doom/icons-cursor.prev"
mkdir -p "$ICONS" "$(dirname "$STATE")"

# remember what was set before (only the first time) so undo can restore it
if [ ! -f "$STATE" ]; then
  { echo "icon=$(gsettings get org.gnome.desktop.interface icon-theme)"
    echo "cursor=$(gsettings get org.gnome.desktop.interface cursor-theme)"; } > "$STATE"
fi

for t in Doom-Icons Doom-Cursor; do
  rm -rf "$ICONS/$t"; cp -a "$t" "$ICONS/$t"
  find "$ICONS/$t" -type d -exec chmod 755 {} +; find "$ICONS/$t" -type f -exec chmod 644 {} +
done
gtk-update-icon-cache -f -t "$ICONS/Doom-Icons" >/dev/null 2>&1 || true

# legacy / Xwayland apps read the default cursor from ~/.icons/default
mkdir -p "$HOME/.icons/default"
[ -f "$HOME/.icons/default/index.theme" ] && [ ! -f "$HOME/.icons/default/index.theme.pre-doom" ] \
  && cp "$HOME/.icons/default/index.theme" "$HOME/.icons/default/index.theme.pre-doom"
printf '[Icon Theme]\nName=Default\nInherits=Doom-Cursor\n' > "$HOME/.icons/default/index.theme"

gsettings set org.gnome.desktop.interface icon-theme   'Doom-Icons'
gsettings set org.gnome.desktop.interface cursor-theme 'Doom-Cursor'
echo "  ✓ icons: Doom-Icons   ✓ cursor: Doom-Cursor   (log out/in so every app picks up the cursor)"
