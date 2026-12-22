#!/usr/bin/env bash
# rogers doctor: checks the terminal banner, the rogers command, the cursor and the wallpaper, and says how to fix what's wrong.
ROGERS="$HOME/.local/share/rogers"; Z="$HOME/.zshrc"; ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
ok()  { printf '  \e[38;2;226;76;89m✓\e[0m %s\n' "$1"; }
bad() { printf '  \e[38;2;62;92;152m✗ %s\e[0m\n      -> %s\n' "$1" "$2"; }
t()   { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1" "$3"; fi; }

echo "━━ THIS MACHINE ━━"
. "$HOME/.local/share/character-kit/lib.sh" 2>/dev/null
command -v sys_info >/dev/null && echo "  $(sys_info)"

echo "━━ TERMINAL ━━"
sh=$(basename "$(getent passwd "$USER" | cut -d: -f7)")
echo "  your login shell: $sh"
t "rogers command installed"           "[ -x $ROGERS/rogers ] && $ROGERS/rogers quip"            "./apply-everything.sh rogers"
t "rogers on your PATH (for other shells)" "command -v rogers || [ -x $HOME/.local/bin/rogers ]" "log out and in once (Ubuntu adds ~/.local/bin to PATH at login)"
if command -v zsh >/dev/null; then
  t "zsh: Rogers loads first in ~/.zshrc" "head -1 $Z 2>/dev/null | grep -q rogers/rogers.zsh"   "./apply-everything.sh rogers --only zsh"
fi
t "bash: Rogers in ~/.bashrc"          "grep -q rogers/rogers.bash $HOME/.bashrc"              "./apply-everything.sh rogers --only bash"
if command -v fish >/dev/null; then
  t "fish: Rogers in conf.d"           "[ -f \${XDG_CONFIG_HOME:-$HOME/.config}/fish/conf.d/rogers.fish ]" "./apply-everything.sh rogers --only fish"
fi
t "chafa (for the portrait)"         "command -v chafa"                                  "$(how chafa)"
t "portrait picture"                 "[ -f $ROGERS/rogers-portrait.png ]"                    "rogers wallpaper fetch && rogers portrait   (or put your own at $ROGERS/rogers-portrait.png)"
t "rogers not turned off"              "[ ! -f \${XDG_CONFIG_HOME:-$HOME/.config}/rogers/off ]" "rogers on"

echo "━━ CURSOR ━━"
cur=$(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null | tr -d "'")
t "cursor theme set to Rogers-Cursor (is: ${cur:-?})" "[ \"$cur\" = Rogers-Cursor ]"            "gsettings set org.gnome.desktop.interface cursor-theme Rogers-Cursor"
t "cursor files installed"           "[ -f $ICONS/Rogers-Cursor/cursors/left_ptr ]"      "./apply-everything.sh rogers"
t "no other cursor forced by the environment" "[ -z \"\${XCURSOR_THEME:-}\" ] || [ \"\${XCURSOR_THEME:-}\" = Rogers-Cursor ]" "XCURSOR_THEME=\$XCURSOR_THEME is set in this session: log out and in (the installer wrote ~/.config/environment.d/50-rogers-cursor.conf)"
t "GTK settings.ini agree"           "! grep -hs '^gtk-cursor-theme-name=' ~/.config/gtk-3.0/settings.ini ~/.config/gtk-4.0/settings.ini | grep -qv Rogers-Cursor" "./apply-everything.sh rogers"
echo "  session: ${XDG_SESSION_TYPE:-unknown}. Some apps only pick up a new cursor after you log out and back in."

echo "━━ WINDOW MOTION ━━"
motion_doctor "./apply-everything.sh rogers"

echo "━━ WALLPAPER ━━"
t "wallpapers downloaded"            "[ -n \"\$(ls -A $ROGERS/wallpapers 2>/dev/null)\" ]" "rogers wallpaper fetch"
t "rotation timer"                   "systemctl --user is-enabled rogers-wallpaper.timer" "rogers wallpaper on"
[ -x "$ROGERS/rogers-wallpaper" ] && "$ROGERS/rogers-wallpaper" status | sed 's/^/  /'

echo "━━ OTHER CHARACTERS ━━"
python3 "$HOME/.local/share/character-kit/kit.py" status | sed "s/^/  /"
