#!/usr/bin/env bash
# doom doctor: checks the terminal banner, the doom command, the cursor and the wallpaper, and says how to fix what's wrong.
DOOM="$HOME/.local/share/doom"; Z="$HOME/.zshrc"; ICONS="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
ok()  { printf '  \e[38;2;78;224;143m✓\e[0m %s\n' "$1"; }
bad() { printf '  \e[38;2;74;99;86m✗ %s\e[0m\n      -> %s\n' "$1" "$2"; }
t()   { if eval "$2" >/dev/null 2>&1; then ok "$1"; else bad "$1" "$3"; fi; }

echo "━━ TERMINAL ━━"
t "zsh is installed"                 "command -v zsh"                                  "sudo apt install -y zsh"
t "your login shell is zsh"          "[ \"\$(basename \"\$(getent passwd \$USER | cut -d: -f7)\")\" = zsh ]" "chsh -s \$(command -v zsh)   (then log out and in); terminals started as bash show no Doom"
t "banner file installed"            "[ -f $DOOM/doom-banner.zsh ] && [ -f $DOOM/doom-magic.zsh ]" "run ./apply-everything.sh again"
t "banner is called from ~/.zshrc"   "grep -q 'doom-banner.zsh' $Z"                    "echo 'source ~/.local/share/doom/doom-banner.zsh && doom_banner' >> ~/.zshrc"
if grep -q 'p10k-instant-prompt' "$Z" 2>/dev/null; then
  t "banner runs above p10k instant prompt" "[ \$(grep -n doom-banner.zsh $Z | head -1 | cut -d: -f1) -lt \$(grep -n p10k-instant-prompt $Z | head -1 | cut -d: -f1) ]" "move the 'source ~/.local/share/doom/doom-banner.zsh && doom_banner' line to the very top of ~/.zshrc"
fi
t "chafa (for the portrait)"         "command -v chafa"                                "sudo apt install -y chafa"
t "portrait picture"                 "[ -f $DOOM/doom-portrait.png ]"                  "doom wallpaper fetch && doom portrait   (or put your own at $DOOM/doom-portrait.png)"
t "'doom' works in a new zsh"        "zsh -fc 'source $DOOM/doom-magic.zsh; whence -w doom | grep -q function'" "run ./apply-everything.sh again"
t "doom not turned off"              "[ ! -f \${XDG_CONFIG_HOME:-$HOME/.config}/doom/off ]" "doom on"

echo "━━ CURSOR ━━"
cur=$(gsettings get org.gnome.desktop.interface cursor-theme 2>/dev/null | tr -d "'")
t "cursor theme set to Doom-Cursor (is: ${cur:-?})" "[ \"$cur\" = Doom-Cursor ]"            "gsettings set org.gnome.desktop.interface cursor-theme Doom-Cursor"
t "cursor files installed"           "[ -f $ICONS/Doom-Cursor/cursors/left_ptr ]"      "run icons-cursor/apply-icons-cursor.sh"
t "no other cursor forced by the environment" "[ -z \"\${XCURSOR_THEME:-}\" ] || [ \"\${XCURSOR_THEME:-}\" = Doom-Cursor ]" "XCURSOR_THEME=\$XCURSOR_THEME is set in this session: log out and in (the installer wrote ~/.config/environment.d/50-doom-cursor.conf)"
t "GTK settings.ini agree"           "! grep -hs '^gtk-cursor-theme-name=' ~/.config/gtk-3.0/settings.ini ~/.config/gtk-4.0/settings.ini | grep -qv Doom-Cursor" "run icons-cursor/apply-icons-cursor.sh"
echo "  session: ${XDG_SESSION_TYPE:-unknown}. Some apps only pick up a new cursor after you log out and back in."

echo "━━ WALLPAPER ━━"
t "wallpapers downloaded"            "[ -n \"\$(ls -A $DOOM/wallpapers 2>/dev/null)\" ]" "doom wallpaper fetch"
t "rotation timer"                   "systemctl --user is-enabled doom-wallpaper.timer" "doom wallpaper on"
[ -x "$DOOM/doom-wallpaper" ] && "$DOOM/doom-wallpaper" status | sed 's/^/  /'
