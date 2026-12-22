#!/usr/bin/env bash
# Reads your monitors, downloads the pictures of Rogers's checked list (wallpapers.txt) that fit them, and shows each once before any repeats.
# Env: ROGERS_WALLPAPERS=0 skips the download (default 15)   ROGERS_WALL_MINUTES=30 how often it changes
set -euo pipefail
cd "$(dirname "$0")"
. ../../../lib.sh
ROGERS="$HOME/.local/share/rogers"; W="$ROGERS/rogers-wallpaper"; ART="$(cd .. && pwd)/art"
mkdir -p "$ROGERS/wallpapers"
cp -f wallpapers.txt "$(dirname "$W")/"; cp -f "$KIT_ROOT/common/wallpaper.py" "$W"; chmod +x "$W"
python3 -c 'import PIL' 2>/dev/null || echo "  (to fit pictures to any screen layout: $(how python3-pil))"

# your own pictures from art/ join the rotation
for f in "$ART"/wallpaper.{jpg,jpeg,png}; do [ -f "$f" ] && cp -f "$f" "$ROGERS/wallpapers/own-wallpaper.${f##*.}"; done

[ "${ROGERS_WALLPAPERS:-15}" -gt 0 ] && { "$W" fetch "${ROGERS_WALLPAPERS:-15}" || true; }

if [ -n "$(ls -A "$ROGERS/wallpapers" 2>/dev/null)" ]; then
  "$W" next && "$W" on "${ROGERS_WALL_MINUTES:-30}"
  [ -f "$ROGERS/rogers-portrait.png" ] || "$W" portrait || true     # banner portrait, only if you have none yet
  echo "  ✓ wallpapers fitted to your screens, no repeats until all were shown (now: rogers wallpaper | stop: rogers wallpaper off)"
else
  echo "  no wallpapers downloaded (retry later: rogers wallpaper fetch)"; exit 3
fi
