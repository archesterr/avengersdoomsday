#!/usr/bin/env bash
# Reads your monitors, downloads ~10 Thor wallpapers that fit them, and changes the wallpaper at random.
# Env: THOR_WALLPAPERS=0 skips the download (default 10)   THOR_WALL_MINUTES=30 how often it changes
set -euo pipefail
cd "$(dirname "$0")"
. ../../../lib.sh
THOR="$HOME/.local/share/thor"; W="$THOR/thor-wallpaper"; ART="$(cd .. && pwd)/art"
mkdir -p "$THOR/wallpapers"
cp -f thor-wallpaper "$W"; chmod +x "$W"
python3 -c 'import PIL' 2>/dev/null || echo "  (to fit pictures to any screen layout: $(how python3-pil))"

# your own pictures from art/ join the rotation
for f in "$ART"/wallpaper.{jpg,jpeg,png}; do [ -f "$f" ] && cp -f "$f" "$THOR/wallpapers/own-wallpaper.${f##*.}"; done

[ "${THOR_WALLPAPERS:-10}" -gt 0 ] && { "$W" fetch "${THOR_WALLPAPERS:-10}" || true; }

if [ -n "$(ls -A "$THOR/wallpapers" 2>/dev/null)" ]; then
  "$W" rotate && "$W" on "${THOR_WALL_MINUTES:-30}"
  [ -f "$THOR/thor-portrait.png" ] || "$W" portrait || true     # banner portrait, only if you have none yet
  echo "  ✓ wallpapers fitted to your screens, changing at random (now: thor wallpaper | stop: thor wallpaper off)"
else
  echo "  no wallpapers downloaded (retry later: thor wallpaper fetch)"; exit 3
fi
