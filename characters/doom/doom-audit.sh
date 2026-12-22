#!/usr/bin/env bash
# Checks every Doom customization and reports what is / isn't applied. Changes nothing.
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
DOOM="$HOME/.local/share/doom"
ok=0; bad=0
. "$HOME/.local/share/character-kit/lib.sh"
[ -n "${KIT_PARTS+x}" ] || KIT_PARTS=$(python3 "$HOME/.local/share/character-kit/kit.py" saved doom)
any() { for x in "$@"; do want "$x" && return 0; done; return 1; }
G=$'\e[38;2;78;224;143m'; D=$'\e[38;2;74;99;86m'; R=$'\e[0m'
pass() { printf '  %s✓%s %s\n' "$G" "$R" "$1"; ok=$((ok+1)); }
fail() { printf '  %s✗ %s%s  -> %s\n' "$D" "$1" "$R" "$2"; bad=$((bad+1)); }
check() { if eval "$2" >/dev/null 2>&1; then pass "$1"; else fail "$1" "$3"; fi; }
gs() { gsettings get "$@" 2>/dev/null; }

echo "${G}━━ DESKTOP ━━${R}"
any wallpaper wallpapers && check "Wallpaper"                 "gs org.gnome.desktop.background picture-uri | grep -qE \"doom-wallpaper|/doom/current/\""      "./apply-everything.sh doom"
any wallpaper wallpapers && check "Wallpaper (dark mode)"     "gs org.gnome.desktop.background picture-uri-dark | grep -qE \"doom-wallpaper|/doom/current/\"" "./apply-everything.sh doom"
any wallpaper wallpapers && check "Lock screen"               "gs org.gnome.desktop.screensaver picture-uri | grep -qE \"doom-wallpaper|/doom/current/\""     "./apply-everything.sh doom"
want desktop && check "Dark mode"                 "gs org.gnome.desktop.interface color-scheme | grep -q prefer-dark"          "./apply-everything.sh doom"
want desktop && check "Window theme = Doom"       "gs org.gnome.desktop.interface gtk-theme | grep -qx \"'Doom'\""            "./apply-everything.sh doom"
want desktop && check "Doom theme files"          "[ -f $HOME/.themes/Doom/gtk-3.0/gtk.css ]"                                  "./apply-everything.sh doom"
gnome && want desktop && check "Top bar / menus = Doom"    "gs org.gnome.shell.extensions.user-theme name | grep -qx \"'Doom'\""       "./apply-everything.sh doom"
gnome && want desktop && check "User Themes extension on"  "gnome-extensions list --enabled | grep -q user-theme"                       "gnome-extensions enable user-theme@gnome-shell-extensions.gcampax.github.com"
want desktop && check "GNOME apps (libadwaita)"   "grep -q DOOM-THEME-START $CFG/gtk-4.0/gtk.css"                              "./apply-everything.sh doom"
want icons && check "Icons (Doom-Icons)"        "gs org.gnome.desktop.interface icon-theme | grep -qx \"'Doom-Icons'\" && [ -f $HOME/.local/share/icons/Doom-Icons/index.theme ]" "./apply-everything.sh doom"
want cursor && check "Mouse cursor (Doom-Cursor)" "gs org.gnome.desktop.interface cursor-theme | grep -qx \"'Doom-Cursor'\" && [ -f $HOME/.local/share/icons/Doom-Cursor/cursors/left_ptr ]" "./apply-everything.sh doom"
want sounds && check "Sounds (Doom theme)"        "gs org.gnome.desktop.sound theme-name | grep -qx \"'Doom'\" && [ -f $HOME/.local/share/sounds/Doom/stereo/bell.oga ]" "./apply-everything.sh doom"
want wallpapers && check "Wallpapers fitted + rotating" "[ -n \"\$(ls -A $DOOM/wallpapers 2>/dev/null)\" ] && systemctl --user is-enabled doom-wallpaper.timer" "doom wallpaper fetch && doom wallpaper on  (needs internet)"
want cursor && check "Cursor forced everywhere"    "grep -q Doom-Cursor $HOME/.config/environment.d/50-doom-cursor.conf" "./apply-everything.sh doom"
on kde && any effects && check "Window motion (KDE)" "[ -d $HOME/.local/share/kwin/effects ] && ls $HOME/.local/share/kwin/effects | grep -q kwin" "./apply-everything.sh"
gnome && want effects && check "Window motion: installed for this GNOME" "python3 $HOME/.local/share/character-kit/kit.py effects-fit" "./apply-everything.sh"
gnome && want effects && check "Window motion: running" "gnome-extensions info character-motion@archesterr.github.io | grep -qE 'State: (ACTIVE|ENABLED)'" "log out and back in once (GNOME loads new extensions only at login)"
want dock && check "Dock colors"               "gs org.gnome.shell.extensions.dash-to-dock background-color | grep -qi 070c09" "./apply-everything.sh doom"
want avatar && check "Profile picture"           "busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | grep -q . && cmp -s \$(busctl get-property org.freedesktop.Accounts /org/freedesktop/Accounts/User$(id -u) org.freedesktop.Accounts.User IconFile | cut -d'\"' -f2) $DOOM/doom-avatar.png" "Settings > System > Users > pick $DOOM/doom-avatar.png"
want gdm && check "Login screen (GDM)"        "readlink -f /usr/share/gnome-shell/gdm-theme.gresource | grep -q /Doom/"    "./apply-everything.sh doom   (needs your password)"

echo "${G}━━ TERMINAL ━━${R}"
if want terminal && command -v gnome-terminal >/dev/null; then
  for u in $(gs org.gnome.Terminal.ProfilesList list | tr -d "[]',"); do
    n=$(gs "org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/" visible-name)
    check "Terminal profile $n palette" "gs org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$u/ palette | grep -qE \"'#101a15', ?'#c4564c'\"" "./apply-everything.sh doom"
  done
fi
any bash zsh fish && check "doom command"     "[ -x $DOOM/doom ] && $DOOM/doom decree"           "./apply-everything.sh doom"
want zsh && has zsh && check "zsh: Doom (first line of .zshrc)" "head -1 $HOME/.zshrc | grep -q doom/doom.zsh" "./apply-everything.sh doom"
want bash && check "bash: Doom in .bashrc"  "grep -q doom/doom.bash $HOME/.bashrc"            "./apply-everything.sh doom"
want fish && has fish && check "fish: Doom in conf.d" "[ -f $CFG/fish/conf.d/doom.fish ]"     "./apply-everything.sh doom"
any bash zsh fish && check "Banner portrait / crest"    "[ ! -f $DOOM/doom-portrait.png ] || command -v chafa"                         "$(how chafa)"
want p10k && check "Prompt colors (p10k)"      "grep -q p10k-doom.zsh $HOME/.zshrc"                                         "./apply-everything.sh doom"
want tmux && check "tmux"                      "grep -q doom.tmux $HOME/.tmux.conf"                                         "./apply-everything.sh doom"
want fastfetch && check "fastfetch config"          "[ -f $CFG/fastfetch/doom.jsonc ]"                                           "./apply-everything.sh doom"

echo "${G}━━ APPS ━━${R}"
want btop && command -v btop >/dev/null && check "btop"  "grep -q '^color_theme = \"doom\"' $CFG/btop/btop.conf"            "./apply-everything.sh doom"
want vim && command -v vim  >/dev/null && check "vim"   "grep -q '^\s*colorscheme doom' $HOME/.vimrc"                       "./apply-everything.sh doom"
want bat && { has bat || has batcat; } && check "bat"   "grep -q -- '--theme=ansi' \$(\$(command -v bat || command -v batcat) --config-file)"                  "./apply-everything.sh doom"
want k9s && command -v k9s  >/dev/null && check "k9s"   "grep -q 'skin: doom' $CFG/k9s/config.yaml"                         "./apply-everything.sh doom"
if want vscode && command -v code >/dev/null; then
  check "VS Code theme installed" "code --list-extensions | grep -qi doom-theme"                               "./apply-everything.sh doom"
  check "VS Code theme active"    "grep -q '\"workbench.colorTheme\": *\"Doom\"' $CFG/Code/User/settings.json" "./apply-everything.sh doom"
fi
want texteditor && command -v gnome-text-editor >/dev/null && check "Text Editor code colors" "gs org.gnome.TextEditor style-scheme | grep -q doom" "./apply-everything.sh doom"
ff=$(ls -d $HOME/snap/firefox/common/.mozilla/firefox/*/chrome/userChrome.css $HOME/.mozilla/firefox/*/chrome/userChrome.css 2>/dev/null | head -1)
want firefox && command -v firefox >/dev/null && check "Firefox" "[ -n '$ff' ] && grep -q DOOM-THEME '$ff'" "./apply-everything.sh doom"
if want chrome && command -v google-chrome >/dev/null; then
  for p in "$CFG"/google-chrome/Default "$CFG"/google-chrome/Profile*; do
    [ -f "$p/Preferences" ] || continue
    check "Chrome $(basename "$p")" "grep -qs 'doom/chrome-theme' '$p/Preferences' '$p/Secure Preferences'" "chrome://extensions > Developer mode > Load unpacked > $DOOM/chrome-theme"
  done
fi

echo
printf '%s%d Doom%s, %d not yet\n' "$G" "$ok" "$R" "$bad"
