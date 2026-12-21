#!/usr/bin/env bash
# Checks every Doom customization and reports what is / isn't applied. Changes nothing.
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
DOOM="$HOME/.local/share/doom"
ok=0; bad=0
. "$(dirname "$0")/lib.sh" 2>/dev/null || . "$DOOM/rollback/lib.sh"
[ -n "${DOOM_SELECTED+x}" ] || { [ -s "$CFG/doom/components" ] && DOOM_SELECTED=$(cat "$CFG/doom/components"); }
any() { for x in "$@"; do want "$x" && return 0; done; return 1; }
G=$'\e[38;2;78;224;143m'; D=$'\e[38;2;74;99;86m'; R=$'\e[0m'
pass() { printf '  %s✓%s %s\n' "$G" "$R" "$1"; ok=$((ok+1)); }
fail() { printf '  %s✗ %s%s  -> %s\n' "$D" "$1" "$R" "$2"; bad=$((bad+1)); }
check() { if eval "$2" >/dev/null 2>&1; then pass "$1"; else fail "$1" "$3"; fi; }
gs() { gsettings get "$@" 2>/dev/null; }

echo "${G}━━ DESKTOP ━━${R}"
any wallpaper wallpapers && check "Wallpaper"                 "gs org.gnome.desktop.background picture-uri | grep -qE \"doom-wallpaper|doom-breathe|/doom/current/\""      "run core/apply-doom.sh"
any wallpaper wallpapers && check "Wallpaper (dark mode)"     "gs org.gnome.desktop.background picture-uri-dark | grep -qE \"doom-wallpaper|doom-breathe|/doom/current/\"" "run core/apply-doom.sh"
any wallpaper wallpapers && check "Lock screen"               "gs org.gnome.desktop.screensaver picture-uri | grep -qE \"doom-wallpaper|/doom/current/\""     "run core/apply-doom.sh"
want desktop && check "Dark mode"                 "gs org.gnome.desktop.interface color-scheme | grep -q prefer-dark"          "run ubuntu/apply-ubuntu-theme.sh"
want desktop && check "Window theme = Doom"       "gs org.gnome.desktop.interface gtk-theme | grep -qx \"'Doom'\""            "run ubuntu/apply-ubuntu-theme.sh"
want desktop && check "Doom theme files"          "[ -f $HOME/.themes/Doom/gtk-3.0/gtk.css ]"                                  "run ubuntu/apply-ubuntu-theme.sh"
want desktop && check "Top bar / menus = Doom"    "gs org.gnome.shell.extensions.user-theme name | grep -qx \"'Doom'\""       "run ubuntu/apply-ubuntu-theme.sh"
want desktop && check "User Themes extension on"  "gnome-extensions list --enabled | grep -q user-theme"                       "gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com"
want desktop && check "GNOME apps (libadwaita)"   "grep -q DOOM-THEME-START $CFG/gtk-4.0/gtk.css"                              "run ubuntu/apply-ubuntu-theme.sh"
want icons && check "Icons (Doom-Icons)"        "gs org.gnome.desktop.interface icon-theme | grep -qx \"'Doom-Icons'\" && [ -f $HOME/.local/share/icons/Doom-Icons/index.theme ]" "run icons-cursor/apply-icons-cursor.sh"
want cursor && check "Mouse cursor (Doom-Cursor)" "gs org.gnome.desktop.interface cursor-theme | grep -qx \"'Doom-Cursor'\" && [ -f $HOME/.local/share/icons/Doom-Cursor/cursors/left_ptr ]" "run icons-cursor/apply-icons-cursor.sh"
want sounds && check "Sounds (Doom theme)"        "gs org.gnome.desktop.sound theme-name | grep -qx \"'Doom'\" && [ -f $HOME/.local/share/sounds/Doom/stereo/bell.oga ]" "run desktop/apply-sounds.sh"
want wallpapers && check "Animated wallpaper (rotating or breathing)" "gs org.gnome.desktop.background picture-uri | grep -qE \"doom-breathe|/doom/current/\""  "doom wallpaper fetch   (or: desktop/apply-wallpaper-anim.sh)"
want wallpapers && check "Wallpapers fitted + rotating" "[ -n \"\$(ls -A $DOOM/wallpapers 2>/dev/null)\" ] && systemctl --user is-enabled doom-wallpaper.timer" "doom wallpaper fetch && doom wallpaper on  (needs internet)"
want cursor && check "Cursor forced everywhere"    "grep -q Doom-Cursor $HOME/.config/environment.d/50-doom-cursor.conf" "run icons-cursor/apply-icons-cursor.sh"
want effects && check "Window effects profile"    "[ -f $CFG/burn-my-windows/profiles/doom.conf ] && [ -d $HOME/.local/share/gnome-shell/extensions/burn-my-windows@schneegans.github.com ]" "run desktop/apply-windows.sh (needs internet)"
check "Rollback tools installed"  "[ -x $DOOM/rollback/doom-rollback.sh ] && ls $DOOM/backup/2*/dconf.ini"   "run ./apply-everything.sh"
want dock && check "Dock colors"               "gs org.gnome.shell.extensions.dash-to-dock background-color | grep -qi 070c09" "run extras/apply-extras.sh"
want avatar && check "Profile picture"           "busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | grep -q . && cmp -s \$(busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | cut -d'\"' -f2) $DOOM/doom-avatar.png" "Settings > System > Users > pick $DOOM/doom-avatar.png"
want gdm && check "Login screen (GDM)"        "readlink -f /usr/share/gnome-shell/gdm-theme.gresource | grep -q /Doom/"    "sudo gdm/apply-gdm.sh"

echo "${G}━━ TERMINAL ━━${R}"
if want terminal && command -v gnome-terminal >/dev/null; then
  for u in $(gs org.gnome.Terminal.ProfilesList list | tr -d "[]',"); do
    n=$(gs "org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/" visible-name)
    check "Terminal profile $n palette" "gs org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/ palette | grep -qE \"'#070c09', ?'#2f6b48'\"" "run core/apply-doom.sh"
  done
fi
any bash zsh fish && check "doom command"     "[ -x $DOOM/doom ] && $DOOM/doom decree"           "run core/apply-shells.sh"
want zsh && has zsh && check "zsh: Doom (first line of .zshrc)" "head -1 $HOME/.zshrc | grep -q doom/doom.zsh" "run core/apply-shells.sh"
want bash && check "bash: Doom in .bashrc"  "grep -q doom/doom.bash $HOME/.bashrc"            "run core/apply-shells.sh"
want fish && has fish && check "fish: Doom in conf.d" "[ -f $CFG/fish/conf.d/doom.fish ]"     "run core/apply-shells.sh"
any bash zsh fish && check "Banner portrait / crest"    "[ ! -f $DOOM/doom-portrait.png ] || command -v chafa"                         "sudo apt install -y chafa"
want p10k && check "Prompt colors (p10k)"      "grep -q p10k-doom.zsh $HOME/.zshrc"                                         "run core/apply-doom.sh"
want tmux && check "tmux"                      "grep -q doom.tmux $HOME/.tmux.conf"                                         "run core/apply-doom.sh"
want fastfetch && check "fastfetch config"          "[ -f $CFG/fastfetch/doom.jsonc ]"                                           "run core/apply-doom-apps.sh"

echo "${G}━━ APPS ━━${R}"
want btop && command -v btop >/dev/null && check "btop"  "grep -q '^color_theme = \"doom\"' $CFG/btop/btop.conf"            "run core/apply-doom-apps.sh"
want vim && command -v vim  >/dev/null && check "vim"   "grep -q '^\s*colorscheme doom' $HOME/.vimrc"                       "run core/apply-doom-apps.sh"
want bat && command -v bat  >/dev/null && check "bat"   "grep -q -- '--theme=ansi' \$(bat --config-file)"                  "run core/apply-doom-apps.sh"
want k9s && command -v k9s  >/dev/null && check "k9s"   "grep -q 'skin: doom' $CFG/k9s/config.yaml"                         "run core/apply-doom-apps.sh"
if want vscode && command -v code >/dev/null; then
  check "VS Code theme installed" "code --list-extensions | grep -qi doom-theme"                               "run core/apply-doom-apps.sh"
  check "VS Code theme active"    "grep -q '\"workbench.colorTheme\": *\"Doom\"' $CFG/Code/User/settings.json" "run core/apply-doom-apps.sh"
fi
want texteditor && command -v gnome-text-editor >/dev/null && check "Text Editor code colors" "gs org.gnome.TextEditor style-scheme | grep -q doom" "run extras/apply-extras.sh"
ff=$(ls -d $HOME/snap/firefox/common/.mozilla/firefox/*/chrome/userChrome.css $HOME/.mozilla/firefox/*/chrome/userChrome.css 2>/dev/null | head -1)
want firefox && command -v firefox >/dev/null && check "Firefox" "[ -n '$ff' ] && grep -q DOOM-THEME '$ff'" "run extras/apply-extras.sh"
if want chrome && command -v google-chrome >/dev/null; then
  for p in "$CFG"/google-chrome/Default "$CFG"/google-chrome/Profile*; do
    [ -f "$p/Preferences" ] || continue
    check "Chrome $(basename "$p")" "grep -qs 'doom/chrome-theme' '$p/Preferences' '$p/Secure Preferences'" "chrome://extensions > Developer mode > Load unpacked > $DOOM/chrome-theme"
  done
fi

echo
printf '%s%d Doom%s, %d not yet\n' "$G" "$ok" "$R" "$bad"
