# Shared by the install scripts: which parts of Doom to install.
# DOOM_SELECTED (comma list) is set by apply-everything.sh; a script run on its own installs everything it covers.
want() { [ -z "${DOOM_SELECTED+x}" ] && return 0; case ",$DOOM_SELECTED," in *",$1,"*) return 0;; esac; return 1; }
has() { command -v "$1" >/dev/null 2>&1; }

# id | group | what it does | installed by default when ...
DOOM_COMPONENTS='
wallpaper|Desktop|Doom wallpaper + lock screen|has gnome-shell
wallpapers|Desktop|Random Doom wallpapers fitted to your monitors (downloads ~10)|has gnome-shell
avatar|Desktop|Profile picture|has gnome-shell
desktop|Desktop|Window theme, top bar, menus, dark mode|has gnome-shell
icons|Desktop|Doom icons|has gnome-shell
cursor|Desktop|Doom mouse cursor|has gnome-shell
sounds|Desktop|Doom sound theme|has gnome-shell
effects|Desktop|Window open/close effects (installs Burn My Windows)|has gnome-shell
dock|Desktop|Dock colors|has gnome-shell && gsettings list-schemas | grep -q dash-to-dock
gdm|Desktop|Login screen (asks for sudo)|has gnome-shell
terminal|Terminal|Terminal colors (GNOME Terminal / Ptyxis)|has gnome-terminal || has ptyxis
bash|Terminal|Doom in bash: banner, doom command, reactions, colors, prompt|has bash
zsh|Terminal|Doom in zsh: banner, doom command, reactions, colors|has zsh
fish|Terminal|Doom in fish: banner, doom command, reactions, colors|has fish
p10k|Terminal|Powerlevel10k prompt colors|[ -f "$HOME/.p10k.zsh" ]
tmux|Terminal|tmux status bar|has tmux
fastfetch|Terminal|fastfetch Doom config|has fastfetch
btop|Apps|btop|has btop
vim|Apps|vim colors|has vim
bat|Apps|bat|has bat
k9s|Apps|k9s skin|has k9s
vscode|Apps|VS Code theme|has code
texteditor|Apps|GNOME Text Editor / gedit colors|has gnome-text-editor || has gedit
firefox|Apps|Firefox|has firefox
chrome|Apps|Chrome theme (one manual step)|has google-chrome || has google-chrome-stable
appfiles|Apps|Telegram / Obsidian theme files|true
'
doom_ids() { printf '%s\n' "$DOOM_COMPONENTS" | awk -F'|' 'NF>3{print $1}'; }
doom_defaults() { printf '%s\n' "$DOOM_COMPONENTS" | while IFS='|' read -r id g d cond; do [ -n "$id" ] && eval "$cond" >/dev/null 2>&1 && echo "$id"; done; true; }

# What machine is this? Ubuntu 22.04 ... 26.04 and flavors; the desktop parts need GNOME 42+.
sys_info() {
  UBU=$(. /etc/os-release 2>/dev/null; echo "${VERSION_ID:-?}")
  GNV=$(gnome-shell --version 2>/dev/null | grep -oE '[0-9]+' | head -1 || true)
  SESS=${XDG_SESSION_TYPE:-unknown}
  local g="no GNOME"; [ -n "$GNV" ] && g="GNOME $GNV"
  echo "Ubuntu $UBU, $g, $SESS session, Python $(python3 -c 'import sys; print("%d.%d" % sys.version_info[:2])' 2>/dev/null || echo '?')"
}
gnome_ok() { local v; v=$(gnome-shell --version 2>/dev/null | grep -oE '[0-9]+' | head -1 || true); [ -n "$v" ] && [ "$v" -ge 42 ]; }
