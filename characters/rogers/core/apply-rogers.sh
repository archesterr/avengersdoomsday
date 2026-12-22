#!/usr/bin/env bash
# Rogers theme for Ubuntu (GNOME): wallpaper, lock screen, system theme, avatar, terminal, tmux, prompt.
set -euo pipefail
trap 'echo "!! FAILED at apply-rogers.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../../../lib.sh

DEST="$HOME/.local/share/rogers"
mkdir -p "$DEST"
cp -f rogers-wallpaper-3840x1080.jpg rogers-avatar.png "$DEST/"
[ "$(python3 ../desktop/rogers-wallpaper shape)" = wide ] || cp -f rogers-wallpaper-single.jpg "$DEST/rogers-wallpaper-3840x1080.jpg"      # one screen
# Your own art (see art/README.md) replaces the generated defaults
ART="$(cd .. && pwd)/art"
for pair in wallpaper:rogers-wallpaper-3840x1080.jpg avatar:rogers-avatar.png portrait:rogers-portrait.png; do
  src=$(ls "$ART/${pair%%:*}".{jpg,jpeg,png} 2>/dev/null | head -1 || true)
  if [ -n "$src" ]; then cp -f "$src" "$DEST/${pair#*:}"; echo "  using your ${pair%%:*}: $src"; fi
done
chmod 644 "$DEST"/rogers-*
WALL="file://$DEST/rogers-wallpaper-3840x1080.jpg"

# --- Palette: brick red, cream and navy ---
BG='#0a1122'; FG='#e4dccb'; GLOW='#e06a6f'
PALETTE=(
  '#0f182c' '#b8404a' '#7f9a6a' '#cfa25a' '#4a72b4' '#9a7a94' '#7fa6c8' '#d8cfbc'
  '#33456a' '#e06a6f' '#a5bf8c' '#e8c684' '#7da3e0' '#c2a3bd' '#aecbe4' '#f5efe0'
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
echo "> Dark mode + brick-red system theme"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
gsettings set org.gnome.desktop.interface accent-color 'red' 2>/dev/null || true  # GNOME 47+ only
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
  org.freedesktop.Accounts.User SetIconFile s "$DEST/rogers-avatar.png" \
  || echo "  (couldn't set avatar - set it in Settings > System > Users instead)"
fi

if want terminal; then
echo "> Terminal"
PAL_GVARIANT="[$(printf "'%s'," "${PALETTE[@]}" | sed 's/,$//')]"
if command -v gnome-terminal >/dev/null; then
  # every profile, not just the default one - whichever one your terminal opens with gets Rogers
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
    gsettings set "$P" highlight-background-color '#b8404a'
    gsettings set "$P" highlight-foreground-color "$BG"
    gsettings set "$P" palette "$PAL_GVARIANT"
    echo "  profile $UUID done"
  done
fi
if command -v ptyxis >/dev/null; then
  PDIR="$HOME/.local/share/org.gnome.Ptyxis/palettes"
  mkdir -p "$PDIR"
  {
    printf '[Palette]\nName=Rogers\n'
    for mode in Light Dark; do
      printf '\n[%s]\nForeground=%s\nBackground=%s\nCursor=%s\n' "$mode" "$FG" "$BG" "$GLOW"
      for i in "${!PALETTE[@]}"; do printf 'Color%d=%s\n' "$i" "${PALETTE[$i]}"; done
    done
  } > "$PDIR/rogers.palette"
  UUID=$(gsettings get org.gnome.Ptyxis default-profile-uuid | tr -d "'")
  gsettings set "org.gnome.Ptyxis.Profile:/org/gnome/Ptyxis/Profiles/$UUID/" palette 'rogers' \
    || echo "  Palette installed - pick 'Rogers' in Ptyxis > Preferences > Profile > Palette"
fi
fi

KIT_PARTS=${KIT_PARTS:-$(kit_ids | paste -sd, -)} python3 "$KIT_ROOT"/kit.py terminals rogers "$BG" "$FG" "$GLOW" "${PALETTE[*]}"

if want tmux && has tmux; then
echo "> tmux status bar"
TMUX_LINE='source-file ~/.local/share/rogers/rogers.tmux'
cp rogers.tmux "$DEST/"
touch "$HOME/.tmux.conf"
grep -qxF "$TMUX_LINE" "$HOME/.tmux.conf" || echo "$TMUX_LINE" >> "$HOME/.tmux.conf"
tmux source-file "$HOME/.tmux.conf" 2>/dev/null || true
fi

if want p10k; then
echo "> Powerlevel10k colors"
cp p10k-rogers.zsh "$DEST/"
ZSH_LINE='[[ -f ~/.local/share/rogers/p10k-rogers.zsh ]] && source ~/.local/share/rogers/p10k-rogers.zsh'
grep -qxF "$ZSH_LINE" "$HOME/.zshrc" 2>/dev/null || echo "$ZSH_LINE" >> "$HOME/.zshrc"
fi
