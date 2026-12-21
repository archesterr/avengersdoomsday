#!/usr/bin/env bash
# Doom theme for Ubuntu (GNOME): wallpaper, lock screen, system theme, avatar, terminal, tmux, prompt.
set -euo pipefail
trap 'echo "!! FAILED at apply-doom.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../lib.sh

DEST="$HOME/.local/share/doom"
mkdir -p "$DEST"
cp -f doom-wallpaper-3840x1080.jpg doom-avatar.png "$DEST/"
# Your own art (see art/README.md) replaces the generated defaults
ART="$(cd .. && pwd)/art"
for pair in wallpaper:doom-wallpaper-3840x1080.jpg avatar:doom-avatar.png portrait:doom-portrait.png; do
  src=$(ls "$ART/${pair%%:*}".{jpg,jpeg,png} 2>/dev/null | head -1 || true)
  if [ -n "$src" ]; then cp -f "$src" "$DEST/${pair#*:}"; echo "  using your ${pair%%:*}: $src"; fi
done
chmod 644 "$DEST"/doom-*
WALL="file://$DEST/doom-wallpaper-3840x1080.jpg"

# --- Palette: emerald sorcery, jade, dark iron and steel only ---
BG='#070c09'; FG='#b8c9bc'; GLOW='#4ee08f'
PALETTE=(
  '#070c09' '#2f6b48' '#3f8a5c' '#5fa37a' '#3d6359' '#4f6b5f' '#4f8a7a' '#a8bcae'
  '#2a3a30' '#4ee08f' '#6fcf97' '#9fe0b8' '#5f8a80' '#74968a' '#7fc4ad' '#bce1cb'
)

if want wallpaper; then
echo "> Wallpaper + lock screen"
# dark mode reads picture-uri-dark, so set both
gsettings set org.gnome.desktop.background picture-uri "$WALL"
gsettings set org.gnome.desktop.background picture-uri-dark "$WALL"
gsettings set org.gnome.desktop.background picture-options 'spanned'
gsettings set org.gnome.desktop.screensaver picture-uri "$WALL"
gsettings set org.gnome.desktop.screensaver picture-options 'spanned' 2>/dev/null || true
fi

if want desktop; then
echo "> Dark mode + emerald system theme"
gsettings set org.gnome.desktop.interface color-scheme 'prefer-dark'
gsettings set org.gnome.desktop.interface accent-color 'green' 2>/dev/null || true  # GNOME 47+ only
for accent in viridian prussiangreen sage olive; do   # first emerald-ish Yaru variant that exists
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
  org.freedesktop.Accounts.User SetIconFile s "$DEST/doom-avatar.png" \
  || echo "  (couldn't set avatar - set it in Settings > System > Users instead)"
fi

if want terminal; then
echo "> Terminal"
PAL_GVARIANT="[$(printf "'%s'," "${PALETTE[@]}" | sed 's/,$//')]"
if command -v gnome-terminal >/dev/null; then
  # every profile, not just the default one - whichever one your terminal opens with gets Doom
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
    gsettings set "$P" highlight-background-color '#3f8a5c'
    gsettings set "$P" highlight-foreground-color "$BG"
    gsettings set "$P" palette "$PAL_GVARIANT"
    echo "  profile $UUID done"
  done
fi
if command -v ptyxis >/dev/null; then
  PDIR="$HOME/.local/share/org.gnome.Ptyxis/palettes"
  mkdir -p "$PDIR"
  {
    printf '[Palette]\nName=Doom\n'
    for mode in Light Dark; do
      printf '\n[%s]\nForeground=%s\nBackground=%s\nCursor=%s\n' "$mode" "$FG" "$BG" "$GLOW"
      for i in "${!PALETTE[@]}"; do printf 'Color%d=%s\n' "$i" "${PALETTE[$i]}"; done
    done
  } > "$PDIR/doom.palette"
  UUID=$(gsettings get org.gnome.Ptyxis default-profile-uuid | tr -d "'")
  gsettings set "org.gnome.Ptyxis.Profile:/org/gnome/Ptyxis/Profiles/$UUID/" palette 'doom' \
    || echo "  Palette installed - pick 'Doom' in Ptyxis > Preferences > Profile > Palette"
fi
fi

if want tmux && has tmux; then
echo "> tmux status bar"
TMUX_LINE='source-file ~/.local/share/doom/doom.tmux'
cp doom.tmux "$DEST/"
touch "$HOME/.tmux.conf"
grep -qxF "$TMUX_LINE" "$HOME/.tmux.conf" || echo "$TMUX_LINE" >> "$HOME/.tmux.conf"
tmux source-file "$HOME/.tmux.conf" 2>/dev/null || true
fi

if want p10k; then
echo "> Powerlevel10k colors"
cp p10k-doom.zsh "$DEST/"
ZSH_LINE='[[ -f ~/.local/share/doom/p10k-doom.zsh ]] && source ~/.local/share/doom/p10k-doom.zsh'
[ -f "$HOME/.zshrc" ] && [ ! -f "$HOME/.zshrc.pre-doom" ] && cp "$HOME/.zshrc" "$HOME/.zshrc.pre-doom" || true   # true original, before any Doom line
grep -qxF "$ZSH_LINE" "$HOME/.zshrc" 2>/dev/null || echo "$ZSH_LINE" >> "$HOME/.zshrc"
fi
