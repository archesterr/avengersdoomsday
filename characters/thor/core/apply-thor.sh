#!/usr/bin/env bash
# Thor theme for Ubuntu (GNOME): wallpaper, lock screen, system theme, avatar, terminal, tmux, prompt.
set -euo pipefail
trap 'echo "!! FAILED at apply-thor.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../../../lib.sh

DEST="$HOME/.local/share/thor"
mkdir -p "$DEST"
cp -f thor-wallpaper-3840x1080.jpg thor-avatar.png "$DEST/"
[ "$(python3 ../desktop/thor-wallpaper shape)" = wide ] || cp -f thor-wallpaper-single.jpg "$DEST/thor-wallpaper-3840x1080.jpg"      # one screen
# Your own art (see art/README.md) replaces the generated defaults
ART="$(cd .. && pwd)/art"
for pair in wallpaper:thor-wallpaper-3840x1080.jpg avatar:thor-avatar.png portrait:thor-portrait.png; do
  src=$(ls "$ART/${pair%%:*}".{jpg,jpeg,png} 2>/dev/null | head -1 || true)
  if [ -n "$src" ]; then cp -f "$src" "$DEST/${pair#*:}"; echo "  using your ${pair%%:*}: $src"; fi
done
chmod 644 "$DEST"/thor-*
WALL="file://$DEST/thor-wallpaper-3840x1080.jpg"

# --- Palette: lightning blue, silver, gold and storm grey ---
BG='#070a12'; FG='#cfd8e6'; GLOW='#6fb7ff'
PALETTE=(
  '#0b101b' '#b23a4c' '#5f9f8f' '#d9a93f' '#4a86d0' '#7d78b8' '#6fb0d8' '#c3cddb'
  '#2c3750' '#e0566a' '#86c8b4' '#f2cb6a' '#6fb7ff' '#a7a2e0' '#a6dcf5' '#eef3fa'
)

if want wallpaper; then
echo "> Wallpaper + lock screen"
# dark mode reads picture-uri-dark, so set both
gsettings set org.gnome.desktop.background picture-uri "$WALL"
gsettings set org.gnome.desktop.background picture-uri-dark "$WALL"
gsettings set org.gnome.desktop.background picture-options 'spanned'
gsettings set org.gnome.desktop.screensaver picture-uri "$WALL"
gsettings set org.gnome.desktop.screensaver picture-options 'spanned' 2>/dev/null || true
python3 "$KIT_ROOT"/kit.py look wallpaper "${WALL#file://}"
fi

if want desktop; then
echo "> Dark mode + lightning-blue system theme"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
gsettings set org.gnome.desktop.interface accent-color 'blue' 2>/dev/null || true  # GNOME 47+ only
for accent in viridian prussiangreen sage olive; do   # first green-accent Yaru variant that exists
  if [ -d "/usr/share/themes/Yaru-$accent-dark" ]; then
    gsettings set org.gnome.desktop.interface gtk-theme "Yaru-$accent-dark"
    [ -d "/usr/share/icons/Yaru-$accent" ] && gsettings set org.gnome.desktop.interface icon-theme "Yaru-$accent"
    echo "  using Yaru-$accent-dark"
    break
  fi
done
fi

if want avatar; then
echo "> Profile picture"
busctl call org.freedesktop.Accounts "/org/freedesktop/Accounts/User$(id -u)" \
  org.freedesktop.Accounts.User SetIconFile s "$DEST/thor-avatar.png" \
  || echo "  (couldn't set avatar - set it in Settings > System > Users instead)"
fi

if want terminal; then
echo "> Terminal"
PAL_GVARIANT="[$(printf "'%s'," "${PALETTE[@]}" | sed 's/,$//')]"
if command -v gnome-terminal >/dev/null; then
  # every profile, not just the default one - whichever one your terminal opens with gets Thor
  UUIDS=$(gsettings get org.gnome.Terminal.ProfilesList list | tr -d "[]',")
  [ -n "$UUIDS" ] || UUIDS=$(gsettings get org.gnome.Terminal.ProfilesList default | tr -d "'")
  for UUID in $UUIDS; do
    P="org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$UUID/"
    gsettings set "$P" use-theme-colors false
    gsettings set "$P" background-color "$BG"
    gsettings set "$P" foreground-color "$FG"
    gsettings set "$P" bold-color-same-as-fg true
    gsettings set "$P" cursor-colors-set true
    gsettings set "$P" cursor-background-color "$GLOW"
    gsettings set "$P" cursor-foreground-color "$BG"
    gsettings set "$P" highlight-colors-set true
    gsettings set "$P" highlight-background-color '#4a86d0'
    gsettings set "$P" highlight-foreground-color "$BG"
    gsettings set "$P" palette "$PAL_GVARIANT"
    echo "  profile $UUID done"
  done
fi
if command -v ptyxis >/dev/null; then
  PDIR="$HOME/.local/share/org.gnome.Ptyxis/palettes"
  mkdir -p "$PDIR"
  {
    printf '[Palette]\nName=Thor\n'
    for mode in Light Dark; do
      printf '\n[%s]\nForeground=%s\nBackground=%s\nCursor=%s\n' "$mode" "$FG" "$BG" "$GLOW"
      for i in "${!PALETTE[@]}"; do printf 'Color%d=%s\n' "$i" "${PALETTE[$i]}"; done
    done
  } > "$PDIR/thor.palette"
  UUID=$(gsettings get org.gnome.Ptyxis default-profile-uuid | tr -d "'")
  gsettings set "org.gnome.Ptyxis.Profile:/org/gnome/Ptyxis/Profiles/$UUID/" palette 'thor' \
    || echo "  Palette installed - pick 'Thor' in Ptyxis > Preferences > Profile > Palette"
fi
fi

KIT_PARTS=${KIT_PARTS:-$(kit_ids | paste -sd, -)} python3 "$KIT_ROOT"/kit.py terminals thor "$BG" "$FG" "$GLOW" "${PALETTE[*]}"

if want tmux && has tmux; then
echo "> tmux status bar"
TMUX_LINE='source-file ~/.local/share/thor/thor.tmux'
cp thor.tmux "$DEST/"
touch "$HOME/.tmux.conf"
grep -qxF "$TMUX_LINE" "$HOME/.tmux.conf" || echo "$TMUX_LINE" >> "$HOME/.tmux.conf"
tmux source-file "$HOME/.tmux.conf" 2>/dev/null || true
fi

if want p10k; then
echo "> Powerlevel10k colors"
cp p10k-thor.zsh "$DEST/"
ZSH_LINE='[[ -f ~/.local/share/thor/p10k-thor.zsh ]] && source ~/.local/share/thor/p10k-thor.zsh'
grep -qxF "$ZSH_LINE" "$HOME/.zshrc" 2>/dev/null || echo "$ZSH_LINE" >> "$HOME/.zshrc"
fi
