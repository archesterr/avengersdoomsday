#!/usr/bin/env bash
# Checks every Rogers customization and reports what is / isn't applied. Changes nothing.
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
ROGERS="$HOME/.local/share/rogers"
ok=0; bad=0
. "$HOME/.local/share/character-kit/lib.sh"
[ -n "${KIT_PARTS+x}" ] || KIT_PARTS=$(python3 "$HOME/.local/share/character-kit/kit.py" saved rogers)
any() { for x in "$@"; do want "$x" && return 0; done; return 1; }
G=$'\e[38;2;226;76;89m'; D=$'\e[38;2;62;92;152m'; R=$'\e[0m'
pass() { printf '  %s✓%s %s\n' "$G" "$R" "$1"; ok=$((ok+1)); }
fail() { printf '  %s✗ %s%s  -> %s\n' "$D" "$1" "$R" "$2"; bad=$((bad+1)); }
check() { if eval "$2" >/dev/null 2>&1; then pass "$1"; else fail "$1" "$3"; fi; }
gs() { gsettings get "$@" 2>/dev/null; }

echo "${G}━━ DESKTOP ━━${R}"
any wallpaper wallpapers && check "Wallpaper"                 "gs org.gnome.desktop.background picture-uri | grep -qE \"rogers-wallpaper|rogers-breathe|/rogers/current/\""      "./apply-everything.sh rogers"
any wallpaper wallpapers && check "Wallpaper (dark mode)"     "gs org.gnome.desktop.background picture-uri-dark | grep -qE \"rogers-wallpaper|rogers-breathe|/rogers/current/\"" "./apply-everything.sh rogers"
any wallpaper wallpapers && check "Lock screen"               "gs org.gnome.desktop.screensaver picture-uri | grep -qE \"rogers-wallpaper|/rogers/current/\""     "./apply-everything.sh rogers"
want desktop && check "Dark mode"                 "gs org.gnome.desktop.interface color-scheme | grep -q prefer-dark"          "./apply-everything.sh rogers"
want desktop && check "Window theme = Rogers"       "gs org.gnome.desktop.interface gtk-theme | grep -qx \"'Rogers'\""            "./apply-everything.sh rogers"
want desktop && check "Rogers theme files"          "[ -f $HOME/.themes/Rogers/gtk-3.0/gtk.css ]"                                  "./apply-everything.sh rogers"
gnome && want desktop && check "Top bar / menus = Rogers"    "gs org.gnome.shell.extensions.user-theme name | grep -qx \"'Rogers'\""       "./apply-everything.sh rogers"
gnome && want desktop && check "User Themes extension on"  "gnome-extensions list --enabled | grep -q user-theme"                       "gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com"
want desktop && check "GNOME apps (libadwaita)"   "grep -q ROGERS-THEME-START $CFG/gtk-4.0/gtk.css"                              "./apply-everything.sh rogers"
want icons && check "Icons (Rogers-Icons)"        "gs org.gnome.desktop.interface icon-theme | grep -qx \"'Rogers-Icons'\" && [ -f $HOME/.local/share/icons/Rogers-Icons/index.theme ]" "./apply-everything.sh rogers"
want cursor && check "Mouse cursor (Rogers-Cursor)" "gs org.gnome.desktop.interface cursor-theme | grep -qx \"'Rogers-Cursor'\" && [ -f $HOME/.local/share/icons/Rogers-Cursor/cursors/left_ptr ]" "./apply-everything.sh rogers"
want sounds && check "Sounds (Rogers theme)"        "gs org.gnome.desktop.sound theme-name | grep -qx \"'Rogers'\" && [ -f $HOME/.local/share/sounds/Rogers/stereo/bell.oga ]" "./apply-everything.sh rogers"
gnome && want wallpapers && check "Animated wallpaper (rotating or breathing)" "gs org.gnome.desktop.background picture-uri | grep -qE \"rogers-breathe|/rogers/current/\""  "rogers wallpaper fetch"
want wallpapers && check "Wallpapers fitted + rotating" "[ -n \"\$(ls -A $ROGERS/wallpapers 2>/dev/null)\" ] && systemctl --user is-enabled rogers-wallpaper.timer" "rogers wallpaper fetch && rogers wallpaper on  (needs internet)"
want cursor && check "Cursor forced everywhere"    "grep -q Rogers-Cursor $HOME/.config/environment.d/50-rogers-cursor.conf" "./apply-everything.sh rogers"
on kde && any effects && check "Window motion (KDE)" "[ -d $HOME/.local/share/kwin/effects ] && ls $HOME/.local/share/kwin/effects | grep -q kwin" "./apply-everything.sh"
gnome && want effects && check "Window motion: installed for this GNOME" "[ -f $CFG/burn-my-windows/profiles/rogers.conf ] && python3 $HOME/.local/share/character-kit/kit.py effects-fit" "./apply-everything.sh"
gnome && want effects && check "Window motion: running" "gnome-extensions info burn-my-windows@schneegans.github.com | grep -qE 'State: (ACTIVE|ENABLED)'" "log out and back in once (GNOME loads new extensions only at login)"
want dock && check "Dock colors"               "gs org.gnome.shell.extensions.dash-to-dock background-color | grep -qi 06090e" "./apply-everything.sh rogers"
want avatar && check "Profile picture"           "busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | grep -q . && cmp -s \$(busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | cut -d'\"' -f2) $ROGERS/rogers-avatar.png" "Settings > System > Users > pick $ROGERS/rogers-avatar.png"
want gdm && check "Login screen (GDM)"        "readlink -f /usr/share/gnome-shell/gdm-theme.gresource | grep -q /Rogers/"    "./apply-everything.sh rogers   (needs your password)"

echo "${G}━━ TERMINAL ━━${R}"
if want terminal && command -v gnome-terminal >/dev/null; then
  for u in $(gs org.gnome.Terminal.ProfilesList list | tr -d "[]',"); do
    n=$(gs "org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/" visible-name)
    check "Terminal profile $n palette" "gs org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/ palette | grep -qE \"'#0f182c', ?'#b8404a'\"" "./apply-everything.sh rogers"
  done
fi
any bash zsh fish && check "rogers command"     "[ -x $ROGERS/rogers ] && $ROGERS/rogers quip"           "./apply-everything.sh rogers"
want zsh && has zsh && check "zsh: Rogers (first line of .zshrc)" "head -1 $HOME/.zshrc | grep -q rogers/rogers.zsh" "./apply-everything.sh rogers"
want bash && check "bash: Rogers in .bashrc"  "grep -q rogers/rogers.bash $HOME/.bashrc"            "./apply-everything.sh rogers"
want fish && has fish && check "fish: Rogers in conf.d" "[ -f $CFG/fish/conf.d/rogers.fish ]"     "./apply-everything.sh rogers"
any bash zsh fish && check "Banner portrait / crest"    "[ ! -f $ROGERS/rogers-portrait.png ] || command -v chafa"                         "$(how chafa)"
want p10k && check "Prompt colors (p10k)"      "grep -q p10k-rogers.zsh $HOME/.zshrc"                                         "./apply-everything.sh rogers"
want tmux && check "tmux"                      "grep -q rogers.tmux $HOME/.tmux.conf"                                         "./apply-everything.sh rogers"
want fastfetch && check "fastfetch config"          "[ -f $CFG/fastfetch/rogers.jsonc ]"                                           "./apply-everything.sh rogers"

echo "${G}━━ APPS ━━${R}"
want btop && command -v btop >/dev/null && check "btop"  "grep -q '^color_theme = \"rogers\"' $CFG/btop/btop.conf"            "./apply-everything.sh rogers"
want vim && command -v vim  >/dev/null && check "vim"   "grep -q '^\s*colorscheme rogers' $HOME/.vimrc"                       "./apply-everything.sh rogers"
want bat && { has bat || has batcat; } && check "bat"   "grep -q -- '--theme=ansi' \$(\$(command -v bat || command -v batcat) --config-file)"                  "./apply-everything.sh rogers"
want k9s && command -v k9s  >/dev/null && check "k9s"   "grep -q 'skin: rogers' $CFG/k9s/config.yaml"                         "./apply-everything.sh rogers"
if want vscode && command -v code >/dev/null; then
  check "VS Code theme installed" "code --list-extensions | grep -qi rogers-theme"                               "./apply-everything.sh rogers"
  check "VS Code theme active"    "grep -q '\"workbench.colorTheme\": *\"Rogers\"' $CFG/Code/User/settings.json" "./apply-everything.sh rogers"
fi
want texteditor && command -v gnome-text-editor >/dev/null && check "Text Editor code colors" "gs org.gnome.TextEditor style-scheme | grep -q rogers" "./apply-everything.sh rogers"
ff=$(ls -d $HOME/snap/firefox/common/.mozilla/firefox/*/chrome/userChrome.css $HOME/.mozilla/firefox/*/chrome/userChrome.css 2>/dev/null | head -1)
want firefox && command -v firefox >/dev/null && check "Firefox" "[ -n '$ff' ] && grep -q ROGERS-THEME '$ff'" "./apply-everything.sh rogers"
if want chrome && command -v google-chrome >/dev/null; then
  for p in "$CFG"/google-chrome/Default "$CFG"/google-chrome/Profile*; do
    [ -f "$p/Preferences" ] || continue
    check "Chrome $(basename "$p")" "grep -qs 'rogers/chrome-theme' '$p/Preferences' '$p/Secure Preferences'" "chrome://extensions > Developer mode > Load unpacked > $ROGERS/chrome-theme"
  done
fi

echo
printf '%s%d Rogers%s, %d not yet\n' "$G" "$ok" "$R" "$bad"
