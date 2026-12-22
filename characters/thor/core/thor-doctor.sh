#!/usr/bin/env bash
# thor doctor: checks the terminal banner, the thor command, the cursor and the wallpaper, and says how to fix what's wrong.
THOR="$HOME/.local/share/thor"; Z="$HOME/.zshrc"; ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
ok()  { printf '  \e[38;2;64;157;238m✓\e[0m %s\n' "$1"; }
bad() { printf '  \e[38;2;79;96;135m✗ %s\e[0m\n      -> %s\n' "$1" "$2"; }
t()   { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1" "$3"; fi; }

echo "━━ THIS MACHINE ━━"
. "$HOME/.local/share/character-kit/lib.sh" 2>/dev/null
command -v sys_info >/dev/null && echo "  $(sys_info)"

echo "━━ TERMINAL ━━"
sh=$(basename "$(getent passwd "$USER" | cut -d: -f7)")
echo "  your login shell: $sh"
t "thor command installed"           "[ -x $THOR/thor ] && $THOR/thor quip"            "./apply-everything.sh thor"
t "thor on your PATH (for other shells)" "command -v thor || [ -x $HOME/.local/bin/thor ]" "log out and in once (Ubuntu adds ~/.local/bin to PATH at login)"
if command -v zsh >/dev/null; then
  t "zsh: Thor loads first in ~/.zshrc" "head -1 $Z 2>/dev/null | grep -q thor/thor.zsh"   "./apply-everything.sh thor --only zsh"
fi
t "bash: Thor in ~/.bashrc"          "grep -q thor/thor.bash $HOME/.bashrc"              "./apply-everything.sh thor --only bash"
if command -v fish >/dev/null; then
  t "fish: Thor in conf.d"           "[ -f \${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/thor.fish ]" "./apply-everything.sh thor --only fish"
fi
t "chafa (for the portrait)"         "command -v chafa"                                  "$(how chafa)"
t "portrait picture"                 "[ -f $THOR/thor-portrait.png ]"                    "thor wallpaper fetch && thor portrait   (or put your own at $THOR/thor-portrait.png)"
t "thor not turned off"              "[ ! -f \${XDG_CONFIG_HOME:-$HOME/.config}/thor/off ]" "thor on"

echo "━━ CURSOR ━━"
cur=$(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null | tr -d "'")
t "cursor theme set to Thor-Cursor (is: ${cur:-?})" "[ \"$cur\" = Thor-Cursor ]"            "gsettings set org.gnome.desktop.interface cursor-theme Thor-Cursor"
t "cursor files installed"           "[ -f $ICONS/Thor-Cursor/cursors/left_ptr ]"      "./apply-everything.sh thor"
t "no other cursor forced by the environment" "[ -z \"\${XCURSOR_THEME:-}\" ] || [ \"\${XCURSOR_THEME:-}\" = Thor-Cursor ]" "XCURSOR_THEME=\$XCURSOR_THEME is set in this session: log out and in (the installer wrote ~/.config/environment.d/50-thor-cursor.conf)"
t "GTK settings.ini agree"           "! grep -hs '^gtk-cursor-theme-name=' ~/.config/gtk-3.0/settings.ini ~/.config/gtk-4.0/settings.ini | grep -qv Thor-Cursor" "./apply-everything.sh thor"
echo "  session: ${XDG_SESSION_TYPE:-unknown}. Some apps only pick up a new cursor after you log out and back in."

echo "━━ WINDOW MOTION ━━"
motion_doctor "./apply-everything.sh thor"

echo "━━ WALLPAPER ━━"
t "wallpapers downloaded"            "[ -n \"\$(ls -A $THOR/wallpapers 2>/dev/null)\" ]" "thor wallpaper fetch"
t "rotation timer"                   "systemctl --user is-enabled thor-wallpaper.timer" "thor wallpaper on"
[ -x "$THOR/thor-wallpaper" ] && "$THOR/thor-wallpaper" status | sed 's/^/  /'

echo "━━ OTHER CHARACTERS ━━"
python3 "$HOME/.local/share/character-kit/kit.py" status | sed "s/^/  /"
