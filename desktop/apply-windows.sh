#!/usr/bin/env bash
# Window open/close effects: windows open and vanish through an emerald portal or a burst of energy.
# Uses the "Burn My Windows" GNOME extension (downloaded from extensions.gnome.org, needs internet).
set -euo pipefail
UUID='burn-my-windows@schneegans.github.com'
EXT="$HOME/.local/share/gnome-shell/extensions/$UUID"
ST="$HOME/.local/share/doom/state"; mkdir -p "$ST"
PROF="${XDG_CONFIG_HOME:-$HOME/.config}/burn-my-windows/profiles"

# the emerald profile (any existing profiles are moved aside, rollback puts them back)
for f in "$PROF"/*.conf; do                  # any other profile (yours, or the other character kit's) is moved aside
  [ -f "$f" ] && [ "$(basename "$f")" != doom.conf ] && { mkdir -p "$PROF.pre-doom"; mv -f "$f" "$PROF.pre-doom/"; }
done
mkdir -p "$PROF"
cat > "$PROF/doom.conf" <<'CONF'
[burn-my-windows-profile]
portal-enable-effect=true
portal-animation-time=1000
portal-color='rgb(78,224,143)'
energize-a-enable-effect=true
energize-a-animation-time=1300
energize-a-color='rgb(78,224,143)'
CONF

if [ ! -d "$EXT" ]; then
  echo "  downloading Burn My Windows..."
  V=$(gnome-shell --version 2>/dev/null | grep -oE '[0-9]+' | head -1 || true); V=${V:-46}
  TMP=$(mktemp -d); trap 'rm -rf "$TMP"' EXIT
  if info=$(curl -fsSL --max-time 30 "https://extensions.gnome.org/extension-info/?uuid=$UUID&shell_version=$V") \
     && url=$(python3 -c 'import json,sys; print(json.load(sys.stdin)["download_url"])' <<<"$info") \
     && curl -fsSL --max-time 120 -o "$TMP/bmw.zip" "https://extensions.gnome.org$url" \
     && gnome-extensions install --force "$TMP/bmw.zip"; then
    touch "$ST/windows.installed-by-doom"
  else
    echo "  ✗ couldn't download it. Install it yourself (Extension Manager app, or https://extensions.gnome.org/extension/4679/burn-my-windows/)"
    echo "    The Doom effect profile is already in place and will be used as soon as it is installed."; exit 0
  fi
fi

# enable it (takes effect after the next log out/in if the shell hasn't seen the new extension yet)
gnome-extensions enable "$UUID" 2>/dev/null || {
  list=$(gsettings get org.gnome.shell enabled-extensions)
  new=$(python3 - "$UUID" "$list" <<'PY'
import ast, sys
u, l = sys.argv[1], ast.literal_eval(sys.argv[2].replace("@as ", ""))
if not isinstance(l, list): l = []
print(l if u in l else l + [u])
PY
)
  gsettings set org.gnome.shell enabled-extensions "$new"; touch "$ST/windows.enabled-by-doom"
}
echo "  ✓ window effects: emerald portal / energy burst (log out and back in once)"
