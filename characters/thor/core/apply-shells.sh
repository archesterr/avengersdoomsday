#!/usr/bin/env bash
# Thor in bash, zsh and fish: the `thor` command, zsh and fish: the `thor` command, banner, reactions and colors. Each rc file is checked
# after the edit; anything that breaks is put back.
set -euo pipefail
trap 'echo "!! FAILED at apply-shells.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../../../lib.sh
THOR="$HOME/.local/share/thor"; CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
mkdir -p "$THOR" "$HOME/.local/bin"

# the command itself: one program for every shell (also usable from ksh, dash, nushell ... via ~/.local/bin)
cp -f thor-env.sh thor.bash thor.zsh thor.ksh thor-doctor.sh persona.py "$KIT_ROOT/common/toolkit.py" "$THOR/"; cp -f "$KIT_ROOT/common/launcher" "$THOR/thor"
chmod +x "$THOR/thor" "$THOR/thor-doctor.sh"; mkdir -p "$THOR/completion"
for x in bash zsh fish; do f=thor.$x; [ $x != zsh ] || f=_thor; "$THOR/thor" completions $x > "$THOR/completion/$f"; done
link() {   # a program of your own with the same name in ~/.local/bin is left alone
  local l="$HOME/.local/bin/$1"
  if [ -e "$l" ] && [ "$(readlink "$l")" != "$THOR/thor" ]; then echo "  ! ~/.local/bin/$1 is yours - kept, not replaced"; else ln -sf "$THOR/thor" "$l"; fi
}
link "thor"
mkdir -p "$CFG/fastfetch"; cp -f fastfetch/thor-logo.txt "$CFG/fastfetch/"   # the crest shown when there's no portrait
has chafa || echo "  for the portrait next to the banner: $(how chafa)"
echo "  ✓ thor: $HOME/.local/bin/thor"

# edit an rc file safely: $1 file, $2 checker (bash -n / zsh -n / fish -n), then the edit runs as "$@"
safe_edit() {
  local f=$1 chk=$2; shift 2
  local snap; snap=$(mktemp); cp -f "$f" "$snap"
  "$@"
  if ! $chk "$f" 2>/dev/null; then cp -f "$snap" "$f"; echo "  !! $f failed its syntax check after the edit - put back as it was"; fi
  rm -f "$snap"
}

if want zsh && has zsh; then
  Z="$HOME/.zshrc"; LINE='[[ -r ~/.local/share/thor/thor.zsh ]] && source ~/.local/share/thor/thor.zsh'
  touch "$Z"
  zedit() {
    # drop older Thor banner lines, then put ours FIRST: above Powerlevel10k's instant prompt, which would swallow it
    sed -i -e '\|thor-banner.zsh|d' -e '\|thor-magic.zsh|d' -e '\|^[^#].*\.local/share/thor/thor\.zsh|d' "$Z"
    if [ -s "$Z" ]; then sed -i "1i $LINE" "$Z"; else echo "$LINE" > "$Z"; fi
  }
  safe_edit "$Z" "zsh -n" zedit
  echo "  ✓ zsh   (~/.zshrc, first line)"
fi

if want bash && has bash; then
  RC="$HOME/.bashrc"; LINE='[ -r ~/.local/share/thor/thor.bash ] && . ~/.local/share/thor/thor.bash'
  touch "$RC"
  bedit() { grep -qxF "$LINE" "$RC" || printf '\n%s\n' "$LINE" >> "$RC"; }
  safe_edit "$RC" "bash -n" bedit
  echo "  ✓ bash  (~/.bashrc, last line; your own prompt is kept unless it's Ubuntu's default)"
fi

if want fish && has fish; then
  mkdir -p "$CFG/fish/conf.d"; cp -f fish/thor.fish "$CFG/fish/conf.d/thor.fish"
  fish -n "$CFG/fish/conf.d/thor.fish" || { rm -f "$CFG/fish/conf.d/thor.fish"; echo "  !! fish file failed its check - not installed"; }
  echo "  ✓ fish  (~/.config/fish/conf.d/thor.fish)"
fi

if want ksh; then
  LINE='[ -r ~/.local/share/thor/thor.ksh ] && . ~/.local/share/thor/thor.ksh'
  for x in ksh mksh; do
    has $x || continue; RC="$HOME/.${x}rc"; touch "$RC"
    grep -qxF "$LINE" "$RC" || printf '%s\n' "$LINE" >> "$RC"; echo "  ✓ $x   (~/.${x}rc)"
  done
fi

if want nushell && has nu; then
  D="$HOME/.local/share/nushell/vendor/autoload"; mkdir -p "$D"; cp -f thor.nu "$D/thor.nu"; echo "  ✓ nushell  ($D/thor.nu)"
fi

echo "  Open a new terminal and type thor. Tab completes; thor help heimdall explains one command."
