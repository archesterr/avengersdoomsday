#!/usr/bin/env bash
# Window open/close motion for one character, on GNOME 42-51 and KDE Plasma 5/6.   motion.sh CHARACTER DIR   (DIR holds effect.frag)
set -euo pipefail
cd "$(dirname "$0")"; . ./lib.sh
K=$1 FX=$2/effect.frag; MS=$(grep -oE 'duration: *[0-9]+' "$FX" | grep -oE '[0-9]+')

if [ "$(desktop)" = kde ]; then
  V=$( (plasmashell --version || kwin_wayland --version || kwin_x11 --version) 2>/dev/null | grep -oE '[0-9]+' | head -1 || true); V=${V:-$(has kwriteconfig6 && echo 6 || echo 5)}
  has "kwriteconfig$V" || { echo "  ✗ kwriteconfig$V not found - KDE motion skipped"; exit 1; }
  ID="kwin${V}_effect_character"; E="$HOME/.local/share/kwin/effects/$ID"; rm -rf "$E"; mkdir -p "$E/contents/code" "$E/contents/shaders"
  sed "s/@ID@/$ID/g" motion/kde/metadata.json > "$E/metadata.json"; sed "s/@MS@/$MS/g" motion/kde/main.js > "$E/contents/code/main.js"
  P6=; [ "$V" != 6 ] || P6='#define PLASMA6'
  { printf '#version 140\n#define KWIN\n#define texture2D texture\n%s\n' "$P6"; cat motion/common.glsl "$FX"; } > "$E/contents/shaders/effect_core.frag"
  { printf '#define KWIN_LEGACY\n%s\n' "$P6"; cat motion/common.glsl "$FX"; } > "$E/contents/shaders/effect.frag"
  # only one open/close effect can run at a time
  for x in scale fade glide; do python3 kit.py put kde:kwinrc:Plugins "kwin4_effect_${x}Enabled" false; python3 kit.py put kde:kwinrc:Plugins "${x}Enabled" false; done
  python3 kit.py put kde:kwinrc:Plugins "${ID}Enabled" true
  for q in qdbus6 qdbus qdbus-qt5; do has $q && { $q org.kde.KWin /Effects unloadEffect "$ID" >/dev/null 2>&1 || true; $q org.kde.KWin /KWin reconfigure >/dev/null 2>&1 || true; $q org.kde.KWin /Effects loadEffect "$ID" >/dev/null 2>&1 || true; break; }; done
  echo "  ✓ window motion (KDE): System Settings > Desktop Effects > Character Motion"; exit 0
fi

V=$(gnome-shell --version | grep -oE '[0-9]+' | head -1); EXT="$HOME/.local/share/gnome-shell/extensions/$MOTION"; mkdir -p "$EXT"
if [ "$V" -ge 45 ]; then H=45 L='"45", "46", "47", "48", "49", "50", "51"'; else H=42 L='"42", "43", "44"'; fi
cat "motion/gnome/head-$H.js" motion/gnome/body.js > "$EXT/extension.js"; sed "s/@VERSIONS@/$L/" motion/gnome/metadata.json > "$EXT/metadata.json"; cp -f motion/common.glsl "$FX" "$EXT/"
python3 kit.py effects-fit || echo "  ! this GNOME ($V) is newer than the motion extension knows, so it may not start. Everything else works."
[ "$(gsettings get org.gnome.shell disable-user-extensions)" != true ] || gsettings set org.gnome.shell disable-user-extensions false   # comes back when you remove the character
python3 kit.py ext-off burn-my-windows@schneegans.github.com      # two of these at once would fight; yours comes back when you remove the character
python3 kit.py ext-on "$MOTION"
if gnome-extensions info "$MOTION" >/dev/null 2>&1; then echo "  ✓ window motion: on, with the new effect (it reads effect.frag again by itself)"
else echo "  ✓ window motion installed. It starts after you log out and back in once (GNOME loads new extensions only at login)"; fi
