#!/usr/bin/env bash
# Doom in bash, zsh and fish: the `doom` command, banner, reactions and colors. Each rc file is backed up once
# (<file>.pre-doom) and checked after the edit; anything that breaks is put back.
set -euo pipefail
trap 'echo "!! FAILED at apply-shells.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../lib.sh
DOOM="$HOME/.local/share/doom"; CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
mkdir -p "$DOOM" "$HOME/.local/bin"
bak() { [ -f "$1" ] && [ ! -f "$1.pre-doom" ] && cp "$1" "$1.pre-doom" || true; }

# the command itself: one program for every shell (also usable from ksh, dash, nushell ... via ~/.local/bin)
cp -f doom doom-env.sh doom.bash doom.zsh doom-doctor.sh "$DOOM/"; chmod +x "$DOOM/doom" "$DOOM/doom-doctor.sh"
ln -sf "$DOOM/doom" "$HOME/.local/bin/doom"
rm -f "$DOOM/doom-magic.zsh" "$DOOM/doom-banner.zsh"        # older versions
mkdir -p "$CFG/fastfetch"; cp -f fastfetch/doom-logo.txt "$CFG/fastfetch/"   # the crest shown when there's no portrait
has chafa || echo "  for the portrait next to the banner: sudo apt install -y chafa"
echo "  ✓ doom command: $HOME/.local/bin/doom"

# edit an rc file safely: $1 file, $2 checker (bash -n / zsh -n / fish -n), then the edit runs as "$@"
safe_edit() {
  local f=$1 chk=$2; shift 2
  local snap; snap=$(mktemp); cp -f "$f" "$snap"
  "$@"
  if ! $chk "$f" 2>/dev/null; then cp -f "$snap" "$f"; echo "  !! $f failed its syntax check after the edit - put back as it was"; fi
  rm -f "$snap"
}

# One character at a time: our own lines come back if the other kit paused them, the other kit's lines are paused.
OTHERS="stark interstellar"   # the other character kits
for f in "$HOME/.zshrc" "$HOME/.bashrc"; do [ -f "$f" ] && sed -i -E "s/^# paused by [a-z]+(-ubuntu)?: //" "$f"; done
rm -f "$CFG/fish/conf.d/doom.fish.paused"

if want zsh && has zsh; then
  Z="$HOME/.zshrc"; LINE='[[ -r ~/.local/share/doom/doom.zsh ]] && source ~/.local/share/doom/doom.zsh'
  touch "$Z"; bak "$Z"
  zedit() {
    # drop older Doom banner lines, then put ours FIRST: above Powerlevel10k's instant prompt, which would swallow it
    sed -i -e '\|doom-banner.zsh|d' -e '\|doom-magic.zsh|d' -e '\|^[^#].*\.local/share/doom/doom\.zsh|d' "$Z"
    if [ -s "$Z" ]; then sed -i "1i $LINE" "$Z"; else echo "$LINE" > "$Z"; fi
  }
  safe_edit "$Z" "zsh -n" zedit
  echo "  ✓ zsh   (~/.zshrc, first line)"
fi

if want bash && has bash; then
  RC="$HOME/.bashrc"; LINE='[ -r ~/.local/share/doom/doom.bash ] && . ~/.local/share/doom/doom.bash'
  touch "$RC"; bak "$RC"
  bedit() { grep -qxF "$LINE" "$RC" || printf '\n%s\n' "$LINE" >> "$RC"; }
  safe_edit "$RC" "bash -n" bedit
  echo "  ✓ bash  (~/.bashrc, last line; your own prompt is kept unless it's Ubuntu's default)"
fi

if want fish && has fish; then
  mkdir -p "$CFG/fish/conf.d"; cp -f fish/doom.fish "$CFG/fish/conf.d/doom.fish"
  fish -n "$CFG/fish/conf.d/doom.fish" || { rm -f "$CFG/fish/conf.d/doom.fish"; echo "  !! fish file failed its check - not installed"; }
  echo "  ✓ fish  (~/.config/fish/conf.d/doom.fish)"
fi

for OTHER in $OTHERS; do
  for f in "$HOME/.zshrc" "$HOME/.bashrc"; do
    if [ -f "$f" ] && grep -q "^[^#].*\.local/share/$OTHER/" "$f"; then
      sed -i -E "s|^([^#].*\.local/share/$OTHER/.*)$|# paused by doom-ubuntu: \1|" "$f"; echo "  (paused $OTHER's lines in $f - one character per terminal)"
    fi
  done
  [ -f "$CFG/fish/conf.d/$OTHER.fish" ] && mv -f "$CFG/fish/conf.d/$OTHER.fish" "$CFG/fish/conf.d/$OTHER.fish.paused" && echo "  (paused $OTHER in fish)"
done
echo "  Open a new terminal. Try: doom fire · doom vortex · doom storm · doom spell · doom say Kneel"
