#!/usr/bin/env bash
# Rogers in bash, zsh and fish: the `rogers` command, banner, reactions and colors. Each rc file is checked
# after the edit; anything that breaks is put back.
set -euo pipefail
trap 'echo "!! FAILED at apply-shells.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
. ../../../lib.sh
ROGERS="$HOME/.local/share/rogers"; CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
mkdir -p "$ROGERS" "$HOME/.local/bin"

# the command itself: one program for every shell (also usable from ksh, dash, nushell ... via ~/.local/bin)
cp -f rogers-env.sh rogers.bash rogers.zsh rogers.ksh rogers-doctor.sh persona.py "$KIT_ROOT/common/toolkit.py" "$ROGERS/"; cp -f "$KIT_ROOT/common/launcher" "$ROGERS/rogers"
chmod +x "$ROGERS/rogers" "$ROGERS/rogers-doctor.sh"; mkdir -p "$ROGERS/completion"
for x in bash zsh fish; do f=rogers.$x; [ $x != zsh ] || f=_rogers; "$ROGERS/rogers" completions $x > "$ROGERS/completion/$f"; done
link() {   # a program of your own with the same name in ~/.local/bin is left alone
  local l="$HOME/.local/bin/$1"
  if [ -e "$l" ] && [ "$(readlink "$l")" != "$ROGERS/rogers" ]; then echo "  ! ~/.local/bin/$1 is yours - kept, not replaced"; else ln -sf "$ROGERS/rogers" "$l"; fi
}
link "rogers"
link "steve"
mkdir -p "$CFG/fastfetch"; cp -f fastfetch/rogers-logo.txt "$CFG/fastfetch/"   # the crest shown when there's no portrait
has chafa || echo "  for the portrait next to the banner: $(how chafa)"
echo "  ✓ rogers and steve: $HOME/.local/bin/rogers"

# edit an rc file safely: $1 file, $2 checker (bash -n / zsh -n / fish -n), then the edit runs as "$@"
safe_edit() {
  local f=$1 chk=$2; shift 2
  local snap; snap=$(mktemp); cp -f "$f" "$snap"
  "$@"
  if ! $chk "$f" 2>/dev/null; then cp -f "$snap" "$f"; echo "  !! $f failed its syntax check after the edit - put back as it was"; fi
  rm -f "$snap"
}

if want zsh && has zsh; then
  Z="$HOME/.zshrc"; LINE='[[ -r ~/.local/share/rogers/rogers.zsh ]] && source ~/.local/share/rogers/rogers.zsh'
  touch "$Z"
  zedit() {
    # drop older Rogers banner lines, then put ours FIRST: above Powerlevel10k's instant prompt, which would swallow it
    sed -i -e '\|rogers-banner.zsh|d' -e '\|rogers-magic.zsh|d' -e '\|^[^#].*\.local/share/rogers/rogers\.zsh|d' "$Z"
    if [ -s "$Z" ]; then sed -i "1i $LINE" "$Z"; else echo "$LINE" > "$Z"; fi
  }
  safe_edit "$Z" "zsh -n" zedit
  echo "  ✓ zsh   (~/.zshrc, first line)"
fi

if want bash && has bash; then
  RC="$HOME/.bashrc"; LINE='[ -r ~/.local/share/rogers/rogers.bash ] && . ~/.local/share/rogers/rogers.bash'
  touch "$RC"
  bedit() { grep -qxF "$LINE" "$RC" || printf '\n%s\n' "$LINE" >> "$RC"; }
  safe_edit "$RC" "bash -n" bedit
  echo "  ✓ bash  (~/.bashrc, last line; your own prompt is kept unless it's Ubuntu's default)"
fi

if want fish && has fish; then
  mkdir -p "$CFG/fish/conf.d"; cp -f fish/rogers.fish "$CFG/fish/conf.d/rogers.fish"
  fish -n "$CFG/fish/conf.d/rogers.fish" || { rm -f "$CFG/fish/conf.d/rogers.fish"; echo "  !! fish file failed its check - not installed"; }
  echo "  ✓ fish  (~/.config/fish/conf.d/rogers.fish)"
fi

if want ksh; then
  LINE='[ -r ~/.local/share/rogers/rogers.ksh ] && . ~/.local/share/rogers/rogers.ksh'
  for x in ksh mksh; do
    has $x || continue; RC="$HOME/.${x}rc"; touch "$RC"
    grep -qxF "$LINE" "$RC" || printf '%s\n' "$LINE" >> "$RC"; echo "  ✓ $x   (~/.${x}rc)"
  done
fi

if want nushell && has nu; then
  D="$HOME/.local/share/nushell/vendor/autoload"; mkdir -p "$D"; cp -f rogers.nu "$D/rogers.nu"; echo "  ✓ nushell  ($D/rogers.nu)"
fi

echo "  Open a new terminal and type rogers. Tab completes; rogers help outposts explains one command."
