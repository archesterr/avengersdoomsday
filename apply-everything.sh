#!/usr/bin/env bash
# Applies every Doom customization, then audits the result.  Run WITHOUT sudo: ./apply-everything.sh
# Undo anything, any time:  ~/.local/share/doom/rollback/doom-rollback.sh help
set -euo pipefail
cd "$(dirname "$0")"
if [ "$(id -u)" = 0 ]; then
  echo "Don't run this with sudo - your theme settings would go to root's account instead of yours."
  echo "Run: ./apply-everything.sh   (it asks for your password only for the login screen)"
  exit 1
fi
chmod 644 core/doom-wallpaper-3840x1080.jpg 2>/dev/null || true
chmod u+w "$HOME/.local/share/doom/"* 2>/dev/null || true
DOOM="$HOME/.local/share/doom"; mkdir -p "$DOOM/rollback"

echo "════ 0/8 Restore point + rollback tools ════"
bash rollback/doom-snapshot.sh || echo "  (no restore point taken - continuing)"
cp -f rollback/doom-rollback.sh rollback/doom-snapshot.sh rollback/ROLLBACK.md ubuntu/undo-ubuntu-theme.sh gdm/undo-gdm.sh icons-cursor/undo-icons-cursor.sh "$DOOM/rollback/"
echo "  ✓ rollback tools: $DOOM/rollback/doom-rollback.sh"

echo; echo "════ 1/8 Desktop, terminal, prompt, terminal magic ════"; bash core/apply-all.sh
echo; echo "════ 2/8 Ubuntu theme (windows, top bar, GNOME apps) ════"; bash ubuntu/apply-ubuntu-theme.sh
echo; echo "════ 3/8 Dock, Text Editor, Firefox ════"; bash extras/apply-extras.sh
echo; echo "════ 4/8 Icons and mouse cursor ════"; bash icons-cursor/apply-icons-cursor.sh
echo; echo "════ 5/8 Sounds, wallpapers, window effects ════"
bash desktop/apply-sounds.sh || echo "  sounds skipped"
# random Doom wallpapers fitted to your screens; if none can be downloaded, the breathing emerald wallpaper instead
bash desktop/apply-wallpapers.sh || bash desktop/apply-wallpaper-anim.sh || echo "  wallpaper step skipped"
bash desktop/apply-windows.sh || echo "  window effects skipped"
echo; echo "════ 6/8 Telegram / Obsidian theme files ════"; bash apps/apply-apps.sh || true
echo; echo "════ 7/8 Login screen (asks for your password) ════"
if [ "${DOOM_SKIP_GDM:-0}" = 1 ]; then echo "  skipped (DOOM_SKIP_GDM=1)"
else sudo bash gdm/apply-gdm.sh || echo "  login screen not changed"; fi

echo; echo "════ 8/8 AUDIT ════"; bash doom-audit.sh
echo; echo "Log out and back in once so the top bar, dock, cursor, window effects and login screen all switch over."
echo "Something wrong?  ~/.local/share/doom/rollback/doom-rollback.sh status   (or: help)"
