# Doom terminal banner. Sourced from ~/.zshrc, which then calls: doom_banner
# Terminal magic (animation, reactions, `doom` command) lives next to it; delete doom-magic.zsh to turn it all off.
[[ -r ${DOOM_MAGIC:-$HOME/.local/share/doom/doom-magic.zsh} ]] && source ${DOOM_MAGIC:-$HOME/.local/share/doom/doom-magic.zsh}
doom_banner() {
  emulate -L zsh
  local G=$'\e[38;2;78;224;143m' J=$'\e[38;2;63;138;92m' S=$'\e[38;2;168;188;174m'
  local T=$'\e[38;2;184;201;188m' P=$'\e[38;2;159;224;184m' B=$'\e[1m' R=$'\e[0m'

  local -a decrees=(
    "Doom does not ask the machine. Doom commands it."
    "Science and sorcery bend to a single will."
    "Every cluster in this realm answers to Doom."
    "There is no outage Doom cannot outlast."
    "Lesser engineers hope. Doom ensures."
    "The pods may crash. Doom does not."
    "Doom has already read the logs you fear to open."
    "Doubt is a luxury Doom never purchased."
    "Production trembles. Deploy with confidence."
    "This kingdom was built one commit at a time."
    "Kneel, terminal. Your sovereign has returned."
    "Mercy is for staging. Production gets perfection."
    "Every root cause reveals itself before Doom."
    "The night belongs to Doom, and so does this shell."
    "Even the kernel listens when Doom speaks."
    "Iron will. Emerald fire. Zero downtime."
  )
  local decree=${decrees[$(( RANDOM % ${#decrees} + 1 ))]}

  local -a right=(
    ""
    "${B}${G}V I C T O R   V O N   D O O M${R}"
    "${J}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${R}"
    "${S}Sovereign of Latveria${R}"
    "${S}Master of science and sorcery${R}"
    ""
    "${P}❝${R} ${T}${decree}${R} ${P}❞${R}"
    ""
    "${J}✦${R} ${S}The terminal kneels. Command it.${R}"
  )

  # Left side: Doom's portrait (from your wallpaper) via chafa; falls back to the crest.
  local -a logo; local i line plain w=0 img=0
  local portrait=${DOOM_PORTRAIT:-$HOME/.local/share/doom/doom-portrait.png}
  local cache=${XDG_CACHE_HOME:-$HOME/.cache}/doom-portrait.ans
  if (( $+commands[chafa] )) && [[ -f $portrait ]]; then
    if [[ ! -s $cache || $portrait -nt $cache ]]; then
      mkdir -p ${cache:h}
      chafa -f symbols --symbols block+border+space --colors full --work 9 --size 22x11 \
        --animate off --polite on "$portrait" > $cache 2>/dev/null
    fi
    logo=("${(@f)$(<$cache)}"); w=22; img=1
    right=("" "${right[@]}")   # center the text next to the taller portrait
  else
    logo=("${(@f)$(<${DOOM_LOGO:-$HOME/.config/fastfetch/doom-logo.txt})}")
    for line in "${logo[@]}"; do plain=${line//\$[123]/}; (( ${#plain} > w )) && w=${#plain}; done
  fi

  (( $+functions[doom_summon] )) && doom_summon
  print
  for (( i = 1; i <= ${#logo} || i <= ${#right}; i++ )); do
    line=${logo[i]}
    if (( img )); then
      [[ -n $line ]] && print -rn -- "  ${line}${R}" || printf '  %*s' $w ''
      printf '%*s' 4 ''
    else
      plain=${line//\$[123]/}
      line=${line//\$1/$S}; line=${line//\$2/$J}; line=${line//\$3/$G}
      print -rn -- "  ${line}${R}"
      printf '%*s' $(( w - ${#plain} + 4 )) ''
    fi
    print -r -- "${right[i]}"
  done
  print
}
