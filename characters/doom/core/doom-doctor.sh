#!/usr/bin/env bash
# doom doctor: checks the terminal banner, the doom command, the cursor and the wallpaper, and says how to fix what's wrong.
DOOM="$HOME/.local/share/doom"; Z="$HOME/.zshrc"; ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
ok()  { printf '  \e[38;2;78;224;143m✓\e[0m %s\n' "$1"; }
bad() { printf '  \e[38;2;74;99;86m✗ %s\e[0m\n      -> %s\n' "$1" "$2"; }
t()   { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1" "$3"; fi; }

echo "━━ THIS MACHINE ━━"
. "$HOME/.local/share/character-kit/lib.sh" 2>/dev/null
command -v sys_info >/dev/null && echo "  $(sys_info)"

echo "━━ TERMINAL ━━"
sh=$(basename "$(getent passwd "$USER" | cut -d: -f7)")
echo "  your login shell: $sh"
t "doom command installed"           "[ -x $DOOM/doom ] && $DOOM/doom decree"            "./apply-everything.sh doom"
t "doom on your PATH (for other shells)" "command -v doom || [ -x $HOME/.local/bin/doom ]" "log out and in once (Ubuntu adds ~/.local/bin to PATH at login)"
if command -v zsh >/dev/null; then
  t "zsh: Doom loads first in ~/.zshrc" "head -1 $Z 2>/dev/null | grep -q doom/doom.zsh"   "./apply-everything.sh doom --only zsh"
fi
t "bash: Doom in ~/.bashrc"          "grep -q doom/doom.bash $HOME/.bashrc"              "./apply-everything.sh doom --only bash"
if command -v fish >/dev/null; then
  t "fish: Doom in conf.d"           "[ -f \${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/doom.fish ]" "./apply-everything.sh doom --only fish"
fi
t "chafa (for the portrait)"         "command -v chafa"                                  "$(how chafa)"
t "portrait picture"                 "[ -f $DOOM/doom-portrait.png ]"                    "doom wallpaper fetch && doom portrait   (or put your own at $DOOM/doom-portrait.png)"
t "doom not turned off"              "[ ! -f \${XDG_CONFIG_HOME:-$HOME/.config}/doom/off ]" "doom on"

echo "━━ CURSOR ━━"
cur=$(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null | tr -d "'")
t "cursor theme set to Doom-Cursor (is: ${cur:-?})" "[ \"$cur\" = Doom-Cursor ]"            "gsettings set org.gnome.desktop.interface cursor-theme Doom-Cursor"
t "cursor files installed"           "[ -f $ICONS/Doom-Cursor/cursors/left_ptr ]"      "./apply-everything.sh doom"
t "no other cursor forced by the environment" "[ -z \"\${XCURSOR_THEME:-}\" ] || [ \"\${XCURSOR_THEME:-}\" = Doom-Cursor ]" "XCURSOR_THEME=\$XCURSOR_THEME is set in this session: log out and in (the installer wrote ~/.config/environment.d/50-doom-cursor.conf)"
t "GTK settings.ini agree"           "! grep -hs '^gtk-cursor-theme-name=' ~/.config/gtk-3.0/settings.ini ~/.config/gtk-4.0/settings.ini | grep -qv Doom-Cursor" "./apply-everything.sh doom"
echo "  session: ${XDG_SESSION_TYPE:-unknown}. Some apps only pick up a new cursor after you log out and back in."

echo "━━ WINDOW MOTION ━━"
motion_doctor "./apply-everything.sh doom"

echo "━━ WALLPAPER ━━"
t "wallpapers downloaded"            "[ -n \"\$(ls -A $DOOM/wallpapers 2>/dev/null)\" ]" "doom wallpaper fetch"
t "rotation timer"                   "systemctl --user is-enabled doom-wallpaper.timer" "doom wallpaper on"
[ -x "$DOOM/doom-wallpaper" ] && "$DOOM/doom-wallpaper" status | sed 's/^/  /'

echo "━━ OTHER CHARACTERS ━━"
python3 "$HOME/.local/share/character-kit/kit.py" status | sed "s/^/  /"
