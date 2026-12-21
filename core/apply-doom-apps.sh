#!/usr/bin/env bash
# Turns the old JARVIS/Stark app setup into Doom. Run from this folder: ./apply-doom-apps.sh
# Every file it edits is first copied to <file>.pre-doom (only once).
set -euo pipefail
trap 'echo "!! FAILED at apply-doom-apps.sh line $LINENO: $BASH_COMMAND" >&2' ERR
cd "$(dirname "$0")"
CFG="${XDG_CONFIG_HOME:-$HOME/.config}"
DOOM="$HOME/.local/share/doom"
mkdir -p "$DOOM"

bak() { [ -f "$1" ] && [ ! -f "$1.pre-doom" ] && cp "$1" "$1.pre-doom" || true; }

echo "> Doom banner (replaces the greeting + system info)"
mkdir -p "$CFG/fastfetch"
cp -f fastfetch/doom.jsonc fastfetch/doom-logo.txt "$CFG/fastfetch/"
cp -f doom-banner.zsh doom-magic.zsh doom-doctor.sh "$DOOM/"
[ -f "$DOOM/doom-portrait.png" ] && ! command -v chafa >/dev/null && echo "  for the portrait run: sudo apt install -y chafa"
Z="$HOME/.zshrc"
BANNER='source ~/.local/share/doom/doom-banner.zsh && doom_banner'
if [ -f "$Z" ]; then
  bak "$Z"
  SNAP="$Z.before-banner"; cp -f "$Z" "$SNAP"
  sed -i 's/stark\.jsonc/doom.jsonc/g' "$Z"
  perl -pi -e 'if (/^\s*#/) { s/Stark/Doom/g; s/JARVIS/DOOM/gi }' "$Z"
  # Whole-line swaps, skipping comments and lines that continue onto the next line.
  # First fastfetch call becomes the banner; any greeting line becomes a no-op (":").
  export BANNER
  perl -pi -e '
    next if /^\s*#/ || /(\\|&&|\|\||\|)\s*$/;
    if (/doom\.jsonc/ || /^\s*(command\s+)?fastfetch\b/) {
      s/^(\s*).*$/$1 . ($seen++ ? ":  # was fastfetch" : $ENV{BANNER})/e;
    } elsif (/D\.O\.O\.M|J\.A\.R\.V\.I\.S\.|sorcery of Doom|Doom acknowledges you/) {
      s/^(\s*).*$/$1:  # old greeting, replaced by doom_banner/;
    }' "$Z"
  grep -qF "$BANNER" "$Z" || echo "$BANNER" >> "$Z"
  # Powerlevel10k's instant prompt swallows console output (and the animation) unless the banner runs ABOVE its block
  if grep -q 'p10k-instant-prompt' "$Z"; then sed -i '\|doom-banner.zsh|d' "$Z"; sed -i "1i $BANNER" "$Z"; fi

  # Safety: syntax check, then compare errors of a test shell before vs after. Restore on anything new.
  zcheck() {
    local d; d=$(mktemp -d); cp "$1" "$d/.zshrc"
    ZDOTDIR=$d timeout 20 zsh -i -c exit </dev/null 2>&1 \
      | sed 's/\x1b\[[0-9;?]*[a-zA-Z]//g' \
      | grep -iE 'command not found|parse error|bad pattern|no such file' | sed 's/^[^:]*://' | sort -u
    rm -rf "$d"
  }
  if ! zsh -n "$Z"; then
    cp -f "$SNAP" "$Z"; echo "!! .zshrc syntax check failed - restored it. Paste to Claude:"
    grep -n -B3 -A3 -E 'D\.O\.O\.M|fastfetch|Doom acknowledges' "$Z"
  else
    NEW=$(comm -13 <(zcheck "$SNAP") <(zcheck "$Z"))
    if [ -n "$NEW" ]; then
      cp -f "$SNAP" "$Z"; echo "!! the edit caused new shell errors - restored .zshrc. Paste to Claude:"
      echo "$NEW"; grep -n -B3 -A3 -E 'D\.O\.O\.M|fastfetch|Doom acknowledges' "$Z"
    else
      echo "  .zshrc lines changed:"; diff "$SNAP" "$Z" | grep '^[<>]' | sed 's/^/    /' || true
    fi
  fi
fi

echo "> Powerlevel10k git colors"
if [ -f "$HOME/.p10k.zsh" ]; then
  bak "$HOME/.p10k.zsh"
  # the git formatter hard-codes green/yellow/blue/red (76/178/39/196) - swap to Doom greens
  # (also catches the colors an earlier Doom version may have written)
  perl -pi -e "s/'%(76F|F\{#86a865\})'/'%F{#6fcf97}'/g; s/'%(178F|F\{#b5c79a\})'/'%F{#9fe0b8}'/g; s/'%(39F|F\{#93b5a2\})'/'%F{#7fc4ad}'/g; s/'%(196F|F\{#9fb88a\})'/'%F{#4ee08f}'/g" "$HOME/.p10k.zsh"
fi

echo "> btop"
mkdir -p "$CFG/btop/themes"
cp btop/doom.theme "$CFG/btop/themes/"
if [ -f "$CFG/btop/btop.conf" ]; then
  bak "$CFG/btop/btop.conf"
  sed -i -E 's|^color_theme = .*|color_theme = "doom"|' "$CFG/btop/btop.conf"
else
  echo 'color_theme = "doom"' > "$CFG/btop/btop.conf"
fi

echo "> vim"
mkdir -p "$HOME/.vim/colors"
cp vim/doom.vim "$HOME/.vim/colors/"
touch "$HOME/.vimrc"; bak "$HOME/.vimrc"
if grep -qE '^\s*colorscheme' "$HOME/.vimrc"; then
  sed -i -E 's/^(\s*)colorscheme .*/\1colorscheme doom/' "$HOME/.vimrc"
else
  echo 'colorscheme doom' >> "$HOME/.vimrc"
fi

echo "> bat (follows the Doom terminal colors)"
if command -v bat >/dev/null; then
  BATCFG=$(bat --config-file)
  mkdir -p "$(dirname "$BATCFG")"; touch "$BATCFG"; bak "$BATCFG"
  sed -i '/^--theme/d' "$BATCFG"
  echo '--theme=ansi' >> "$BATCFG"
fi

echo "> k9s"
if command -v k9s >/dev/null; then
  K9S="$CFG/k9s"
  mkdir -p "$K9S/skins"
  cp k9s/doom.yaml "$K9S/skins/"
  if [ -f "$K9S/config.yaml" ]; then
    bak "$K9S/config.yaml"
    if grep -qE '^\s*skin:' "$K9S/config.yaml"; then
      sed -i -E 's/^(\s*skin:).*/\1 doom/' "$K9S/config.yaml"
    elif grep -qE '^\s*ui:\s*$' "$K9S/config.yaml"; then
      IND=$(grep -m1 -E '^\s*ui:\s*$' "$K9S/config.yaml" | sed -E 's/^(\s*).*/\1/')
      awk -v ind="$IND" '{print} !d && /^[[:space:]]*ui:[[:space:]]*$/ {print ind "  skin: doom"; d=1}' \
        "$K9S/config.yaml" > "$K9S/config.yaml.tmp" && mv "$K9S/config.yaml.tmp" "$K9S/config.yaml"
    else
      echo "  add under k9s: ui: in $K9S/config.yaml ->  skin: doom"
    fi
  else
    printf 'k9s:\n  ui:\n    skin: doom\n' > "$K9S/config.yaml"
  fi
fi

echo "> VS Code"
if command -v code >/dev/null; then
  code --install-extension doom-theme.vsix --force >/dev/null
  S="$CFG/Code/User/settings.json"
  mkdir -p "$(dirname "$S")"
  if [ ! -s "$S" ]; then
    echo '{ "workbench.colorTheme": "Doom" }' > "$S"
  else
    bak "$S"
    if grep -q '"workbench.colorTheme"' "$S"; then
      sed -i -E 's/("workbench\.colorTheme"\s*:\s*)"[^"]*"/\1"Doom"/' "$S"
    else
      sed -i '0,/{/s//{\n  "workbench.colorTheme": "Doom",/' "$S"
    fi
  fi
fi

echo "> GNOME top bar / shell theme"
for accent in viridian prussiangreen sage olive; do
  if [ -d "/usr/share/themes/Yaru-$accent-dark/gnome-shell" ]; then
    gsettings set org.gnome.shell.extensions.user-theme name "Yaru-$accent-dark" 2>/dev/null \
      || echo "  couldn't set shell theme - pick Yaru-$accent-dark in Extensions > User Themes"
    break
  fi
done

echo "> Chrome theme (one manual step)"
rm -rf "$DOOM/chrome-theme"; cp -r chrome-theme "$DOOM/"
echo "  Chrome > chrome://extensions > turn on Developer mode > Load unpacked > pick:"
echo "  $DOOM/chrome-theme"

echo
echo "================ CHECK ================"
UUID=$(gsettings get org.gnome.Terminal.ProfilesList default 2>/dev/null | tr -d "'") || true
if [ -n "${UUID:-}" ]; then
  echo "terminal palette now: $(gsettings get "org.gnome.Terminal.Legacy.Profile:/org/gnome/terminal/legacy/profiles:/:$UUID/" palette | cut -c1-60)..."
fi
echo "fastfetch keys color: $(grep -o '"keys": "[^"]*"' "$CFG/fastfetch/doom.jsonc")"
printf 'palette: '
for h in 070c09 2f6b48 3f8a5c 5fa37a 3d6359 4f6b5f 4f8a7a a8bcae 2a3a30 4ee08f 6fcf97 9fe0b8 5f8a80 74968a 7fc4ad bce1cb; do
  printf '\e[48;2;%d;%d;%dm   ' 0x${h:0:2} 0x${h:2:2} 0x${h:4:2}
done
printf '\e[0m\n'
echo "If the terminal palette line starts with ['#070c09', '#2f6b48' it worked."
echo "Open a NEW terminal window now. Backups are next to each file as *.pre-doom"
