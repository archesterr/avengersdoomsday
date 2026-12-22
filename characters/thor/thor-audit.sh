#!/usr/bin/env bash
# Checks every Thor customization and reports what is / isn't applied. Changes nothing.
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
THOR="$HOME/.local/share/thor"
ok=0; bad=0
. "$HOME/.local/share/character-kit/lib.sh"
[ -n "${KIT_PARTS+x}" ] || KIT_PARTS=$(python3 "$HOME/.local/share/character-kit/kit.py" saved thor)
any() { for x in "$@"; do want "$x" && return 0; done; return 1; }
G=$'\e[38;2;64;157;238m'; D=$'\e[38;2;79;96;135m'; R=$'\e[0m'
pass() { printf '  %s✓%s %s\n' "$G" "$R" "$1"; ok=$((ok+1)); }
fail() { printf '  %s✗ %s%s  -> %s\n' "$D" "$1" "$R" "$2"; bad=$((bad+1)); }
check() { if eval "$2" >/dev/null 2>&1; then pass "$1"; else fail "$1" "$3"; fi; }
gs() { gsettings get "$@" 2>/dev/null; }

echo "${G}━━ DESKTOP ━━${R}"
any wallpaper wallpapers && check "Wallpaper"                 "gs org.gnome.desktop.background picture-uri | grep -qE \"thor-wallpaper|thor-breathe|/thor/current/\""      "./apply-everything.sh thor"
any wallpaper wallpapers && check "Wallpaper (dark mode)"     "gs org.gnome.desktop.background picture-uri-dark | grep -qE \"thor-wallpaper|thor-breathe|/thor/current/\"" "./apply-everything.sh thor"
any wallpaper wallpapers && check "Lock screen"               "gs org.gnome.desktop.screensaver picture-uri | grep -qE \"thor-wallpaper|/thor/current/\""     "./apply-everything.sh thor"
want desktop && check "Dark mode"                 "gs org.gnome.desktop.interface color-scheme | grep -q prefer-dark"          "./apply-everything.sh thor"
want desktop && check "Window theme = Thor"       "gs org.gnome.desktop.interface gtk-theme | grep -qx \"'Thor'\""            "./apply-everything.sh thor"
want desktop && check "Thor theme files"          "[ -f $HOME/.themes/Thor/gtk-3.0/gtk.css ]"                                  "./apply-everything.sh thor"
gnome && want desktop && check "Top bar / menus = Thor"    "gs org.gnome.shell.extensions.user-theme name | grep -qx \"'Thor'\""       "./apply-everything.sh thor"
gnome && want desktop && check "User Themes extension on"  "gnome-extensions list --enabled | grep -q user-theme"                       "gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com"
want desktop && check "GNOME apps (libadwaita)"   "grep -q THOR-THEME-START $CFG/gtk-4.0/gtk.css"                              "./apply-everything.sh thor"
want icons && check "Icons (Thor-Icons)"        "gs org.gnome.desktop.interface icon-theme | grep -qx \"'Thor-Icons'\" && [ -f $HOME/.local/share/icons/Thor-Icons/index.theme ]" "./apply-everything.sh thor"
want cursor && check "Mouse cursor (Thor-Cursor)" "gs org.gnome.desktop.interface cursor-theme | grep -qx \"'Thor-Cursor'\" && [ -f $HOME/.local/share/icons/Thor-Cursor/cursors/left_ptr ]" "./apply-everything.sh thor"
want sounds && check "Sounds (Thor theme)"        "gs org.gnome.desktop.sound theme-name | grep -qx \"'Thor'\" && [ -f $HOME/.local/share/sounds/Thor/stereo/bell.oga ]" "./apply-everything.sh thor"
gnome && want wallpapers && check "Animated wallpaper (rotating or breathing)" "gs org.gnome.desktop.background picture-uri | grep -qE \"thor-breathe|/thor/current/\""  "thor wallpaper fetch"
want wallpapers && check "Wallpapers fitted + rotating" "[ -n \"\$(ls -A $THOR/wallpapers 2>/dev/null)\" ] && systemctl --user is-enabled thor-wallpaper.timer" "thor wallpaper fetch && thor wallpaper on  (needs internet)"
want cursor && check "Cursor forced everywhere"    "grep -q Thor-Cursor $HOME/.config/environment.d/50-thor-cursor.conf" "./apply-everything.sh thor"
on kde && any effects && check "Window motion (KDE)" "[ -d $HOME/.local/share/kwin/effects ] && ls $HOME/.local/share/kwin/effects | grep -q kwin" "./apply-everything.sh"
gnome && want effects && check "Window motion: installed for this GNOME" "[ -f $CFG/burn-my-windows/profiles/thor.conf ] && python3 $HOME/.local/share/character-kit/kit.py effects-fit" "./apply-everything.sh"
gnome && want effects && check "Window motion: running" "gnome-extensions info burn-my-windows@schneegans.github.com | grep -qE 'State: (ACTIVE|ENABLED)'" "log out and back in once (GNOME loads new extensions only at login)"
want dock && check "Dock colors"               "gs org.gnome.shell.extensions.dash-to-dock background-color | grep -qi 07090d" "./apply-everything.sh thor"
want avatar && check "Profile picture"           "busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | grep -q . && cmp -s \$(busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | cut -d'\"' -f2) $THOR/thor-avatar.png" "Settings > System > Users > pick $THOR/thor-avatar.png"
want gdm && check "Login screen (GDM)"        "readlink -f /usr/share/gnome-shell/gdm-theme.gresource | grep -q /Thor/"    "./apply-everything.sh thor   (needs your password)"

echo "${G}━━ TERMINAL ━━${R}"
if want terminal && command -v gnome-terminal >/dev/null; then
  for u in $(gs org.gnome.Terminal.ProfilesList list | tr -d "[]',"); do
    n=$(gs "org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/" visible-name)
    check "Terminal profile $n palette" "gs org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/ palette | grep -qE \"'#0b101b', ?'#b23a4c'\"" "./apply-everything.sh thor"
  done
fi
any bash zsh fish && check "thor command"     "[ -x $THOR/thor ] && $THOR/thor quip"           "./apply-everything.sh thor"
want zsh && has zsh && check "zsh: Thor (first line of .zshrc)" "head -1 $HOME/.zshrc | grep -q thor/thor.zsh" "./apply-everything.sh thor"
want bash && check "bash: Thor in .bashrc"  "grep -q thor/thor.bash $HOME/.bashrc"            "./apply-everything.sh thor"
want fish && has fish && check "fish: Thor in conf.d" "[ -f $CFG/fish/conf.d/thor.fish ]"     "./apply-everything.sh thor"
any bash zsh fish && check "Banner portrait / crest"    "[ ! -f $THOR/thor-portrait.png ] || command -v chafa"                         "$(how chafa)"
want p10k && check "Prompt colors (p10k)"      "grep -q p10k-thor.zsh $HOME/.zshrc"                                         "./apply-everything.sh thor"
want tmux && check "tmux"                      "grep -q thor.tmux $HOME/.tmux.conf"                                         "./apply-everything.sh thor"
want fastfetch && check "fastfetch config"          "[ -f $CFG/fastfetch/thor.jsonc ]"                                           "./apply-everything.sh thor"

echo "${G}━━ APPS ━━${R}"
want btop && command -v btop >/dev/null && check "btop"  "grep -q '^color_theme = \"thor\"' $CFG/btop/btop.conf"            "./apply-everything.sh thor"
want vim && command -v vim  >/dev/null && check "vim"   "grep -q '^\s*colorscheme thor' $HOME/.vimrc"                       "./apply-everything.sh thor"
want bat && { has bat || has batcat; } && check "bat"   "grep -q -- '--theme=ansi' \$(\$(command -v bat || command -v batcat) --config-file)"                  "./apply-everything.sh thor"
want k9s && command -v k9s  >/dev/null && check "k9s"   "grep -q 'skin: thor' $CFG/k9s/config.yaml"                         "./apply-everything.sh thor"
if want vscode && command -v code >/dev/null; then
  check "VS Code theme installed" "code --list-extensions | grep -qi thor-theme"                               "./apply-everything.sh thor"
  check "VS Code theme active"    "grep -q '\"workbench.colorTheme\": *\"Thor\"' $CFG/Code/User/settings.json" "./apply-everything.sh thor"
fi
want texteditor && command -v gnome-text-editor >/dev/null && check "Text Editor code colors" "gs org.gnome.TextEditor style-scheme | grep -q thor" "./apply-everything.sh thor"
ff=$(ls -d $HOME/snap/firefox/common/.mozilla/firefox/*/chrome/userChrome.css $HOME/.mozilla/firefox/*/chrome/userChrome.css 2>/dev/null | head -1)
want firefox && command -v firefox >/dev/null && check "Firefox" "[ -n '$ff' ] && grep -q THOR-THEME '$ff'" "./apply-everything.sh thor"
if want chrome && command -v google-chrome >/dev/null; then
  for p in "$CFG"/google-chrome/Default "$CFG"/google-chrome/Profile*; do
    [ -f "$p/Preferences" ] || continue
    check "Chrome $(basename "$p")" "grep -qs 'thor/chrome-theme' '$p/Preferences' '$p/Secure Preferences'" "chrome://extensions > Developer mode > Load unpacked > $THOR/chrome-theme"
  done
fi

echo
printf '%s%d Thor%s, %d not yet\n' "$G" "$ok" "$R" "$bad"
