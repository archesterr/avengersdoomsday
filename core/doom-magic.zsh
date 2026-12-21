# Doom terminal magic. Sourced by doom-banner.zsh (which ~/.zshrc already sources).
# Kill switch: `doom off` (or DOOM_OFF=1, or touch ~/.config/doom/off). Back on: `doom on`.
# Full removal: ~/.local/share/doom/rollback/doom-rollback.sh magic
zmodload zsh/datetime zsh/zselect 2>/dev/null

typeset -g _DOOM_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/doom/off
typeset -g _DOOM_ANIM_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/doom/no-anim
_doom_on() { [[ -z $DOOM_OFF && ! -e $_DOOM_OFF_FILE ]] }

# ── palette ────────────────────────────────────────────────────────────────
typeset -g _dG=$'\e[38;2;78;224;143m' _dM=$'\e[38;2;111;207;151m' _dF=$'\e[38;2;159;224;184m'
typeset -g _dJ=$'\e[38;2;63;138;92m' _dS=$'\e[38;2;168;188;174m' _dR=$'\e[0m'
_doom_line() { print -r -- "${_dM}✦ $*${_dR}"; }                 # one emerald line
_doom_pick() { local -a a=("$@"); print -r -- "${a[$(( RANDOM % $# + 1 ))]}"; }

typeset -ga _doom_decrees=(
  "Doom does not ask the machine. Doom commands it."
  "Science and sorcery bend to a single will."
  "Every cluster in this realm answers to Doom."
  "There is no outage Doom cannot outlast."
  "Lesser engineers hope. Doom ensures."
  "The pods may crash. Doom does not."
  "Doom has already read the logs you fear to open."
  "Doubt is a luxury Doom never purchased."
  "Mercy is for staging. Production gets perfection."
  "Even the kernel listens when Doom speaks."
  "Iron will. Emerald fire. Zero downtime."
  "Doom was debugging before your language had a compiler."
)

# ── summoning animation: runes swirl up, then dissolve into the banner ─────
doom_summon() {
  emulate -L zsh
  _doom_on || return 0
  [[ -t 1 && -z $DOOM_NO_ANIM && ! -e $_DOOM_ANIM_FILE && $TERM != dumb ]] || return 0
  local cols=${COLUMNS:-80}; (( cols >= 70 )) || return 0
  local -a glyphs=(ᚠ ᚢ ᚦ ᚨ ᚱ ᚲ ᚷ ᚹ ᚺ ᚾ ᛁ ᛃ ᛇ ᛈ ᛉ ᛊ ᛏ ᛒ ᛖ ᛗ ᛚ ᛜ ᛞ ᛟ ✦ ✧ ◈ ◇ ∙)
  local -a shades=($'\e[38;2;47;107;72m' $'\e[38;2;63;138;92m' $'\e[38;2;95;163;122m' $'\e[38;2;78;224;143m' $'\e[38;2;159;224;184m')
  local -a pool=(); local H=12 W=58 N=${DOOM_ANIM_FRAMES:-14} k i j t dens frame r
  for (( k = 1; k <= 300; k++ )); do pool+=("${shades[$(( RANDOM % 5 + 1 ))]}${glyphs[$(( RANDOM % ${#glyphs} + 1 ))]}"); done
  printf '\e[?25l'
  {
    for (( i = 0; i < H; i++ )); do print; done
    for (( k = 1; k <= N; k++ )); do
      t=$(( k * 1.0 / N )); dens=$(( 4 * t * (1 - t) * 1000 ))       # 0 -> 1000 -> 0
      frame=$'\e['$H'A'
      for (( i = 0; i < H; i++ )); do
        frame+="  "
        for (( j = 0; j < W; j++ )); do
          r=$RANDOM
          if (( r % 1000 < dens )); then frame+=${pool[r / 110 + 1]}; else frame+=" "; fi
        done
        frame+=$'\e[0m\n'
      done
      printf '%s' "$frame"
      zselect -t 3 2>/dev/null || sleep 0.03
    done
    printf '\e['$H'A\e[J'
  } always { printf '\e[?25h'; }
}

# ── `doom` command ─────────────────────────────────────────────────────────
doom() {
  emulate -L zsh
  case ${1:-help} in
    decree) _doom_line "$(_doom_pick "${_doom_decrees[@]}")" ;;
    say)    shift; _doom_say "${*:-Doom has spoken.}" ;;
    spell)  _doom_spell ;;
    off)    mkdir -p ${_DOOM_OFF_FILE:h}; : > $_DOOM_OFF_FILE; _doom_line "Doom withdraws. (reactions off; 'doom on' to return)" ;;
    on)     rm -f $_DOOM_OFF_FILE; _doom_line "Doom returns." ;;
    anim)   if [[ $2 == off ]]; then mkdir -p ${_DOOM_ANIM_FILE:h}; : > $_DOOM_ANIM_FILE; _doom_line "Summoning animation off."
            else rm -f $_DOOM_ANIM_FILE; _doom_line "Summoning animation on."; fi ;;
    summon) DOOM_NO_ANIM= doom_summon ;;
    wallpaper) shift; "$HOME/.local/share/doom/doom-wallpaper" "${@:-rotate}" ;;
    portrait)  shift; "$HOME/.local/share/doom/doom-wallpaper" portrait "$@" ;;
    doctor)    bash "$HOME/.local/share/doom/doom-doctor.sh" ;;
    *)      print -r -- "${_dG}doom${_dR} ${_dS}decree${_dR} · ${_dS}say <text>${_dR} · ${_dS}spell${_dR} · ${_dS}summon${_dR} · ${_dS}wallpaper [fetch|off|on]${_dR} · ${_dS}portrait${_dR} · ${_dS}anim on|off${_dR} · ${_dS}off|on${_dR} · ${_dS}doctor${_dR}" ;;
  esac
}

_doom_say() {            # Doom's portrait with a speech bubble
  emulate -L zsh
  local text=$1 cache=${XDG_CACHE_HOME:-$HOME/.cache}/doom-portrait.ans
  local -a body img; local n=0 w=0 line pad i top bot
  body=("${(@f)$(print -r -- "$text" | fold -s -w 40)}")
  for line in "${body[@]}"; do (( ${#line} > w )) && w=${#line}; done
  [[ -s $cache ]] && img=("${(@f)$(<$cache)}")
  top="╭${(l:$((w+2))::─:)}╮"; bot="╰${(l:$((w+2))::─:)}╯"
  local -a bub=("$top"); for line in "${body[@]}"; do bub+=("│ ${line}${(l:$((w-${#line})):: :)} │"); done; bub+=("$bot")
  local rows=$(( ${#img} > ${#bub} ? ${#img} : ${#bub} )) off=$(( (${#img} - ${#bub}) / 2 )); (( off < 0 )) && off=0
  print
  for (( i = 1; i <= rows; i++ )); do
    if (( ${#img} )); then [[ -n ${img[i]} ]] && print -rn -- "  ${img[i]}${_dR}" || printf '  %*s' 22 ''; else printf '  '; fi
    if (( i > off && i - off <= ${#bub} )); then print -r -- "  ${_dG}${bub[i-off]}${_dR}"; else print; fi
  done
  print
}

_doom_spell() {          # emerald sorcery rain on the alternate screen, ~3 s, any key stops it
  emulate -L zsh
  [[ -t 1 ]] || return 0
  local -a glyphs=(ᚠ ᚢ ᚦ ᚨ ᚱ ᚲ ᚷ ᚹ ᚺ ᚾ ᛁ ᛃ ᛇ ᛈ ᛉ ᛊ ᛏ ᛒ ᛖ ᛗ ᛚ ᛜ ᛞ ᛟ ✦ ◈)
  local R=${LINES:-24} C=${COLUMNS:-80} f c y out key
  local -a head; for (( c = 1; c <= C; c += 2 )); do head[c]=$(( RANDOM % R - R )); done
  printf '\e[?1049h\e[?25l\e[2J'
  {
    for (( f = 0; f < 70; f++ )); do
      out=
      for (( c = 1; c <= C; c += 2 )); do
        y=${head[c]}
        (( y >= 1 && y <= R )) && out+="\e[$y;${c}H${_dF}${glyphs[$(( RANDOM % ${#glyphs} + 1 ))]}"
        (( y - 1 >= 1 && y - 1 <= R )) && out+="\e[$((y-1));${c}H${_dG}${glyphs[$(( RANDOM % ${#glyphs} + 1 ))]}"
        (( y - 4 >= 1 && y - 4 <= R )) && out+="\e[$((y-4));${c}H${_dJ}${glyphs[$(( RANDOM % ${#glyphs} + 1 ))]}"
        (( y - 9 >= 1 && y - 9 <= R )) && out+="\e[$((y-9));${c}H "
        head[c]=$(( y + 1 )); (( y > R + 10 )) && head[c]=$(( -(RANDOM % R) ))
      done
      printf '%b' "$out"
      read -rs -t 0.04 -k 1 key 2>/dev/null && break
    done
  } always { printf '\e[0m\e[?25h\e[?1049l'; }
  _doom_line "$(_doom_pick "${_doom_decrees[@]}")"
}

# ── reactions ──────────────────────────────────────────────────────────────
# Unknown command: Doom's line, then whatever handler Ubuntu already had (apt suggestions).
if (( $+functions[command_not_found_handler] )) && (( ! $+functions[_doom_orig_cnf] )); then
  functions -c command_not_found_handler _doom_orig_cnf
fi
command_not_found_handler() {
  if _doom_on && [[ -t 2 ]]; then
    local -a m=("Doom knows no '%s'. Speak properly." "'%s'? Such a word does not exist in Latveria."
                "Even Doom cannot summon what does not exist: %s" "Doom does not recognize '%s'. The machine trembles.")
    printf "${_dM}✦ $(_doom_pick "${m[@]}")${_dR}\n" "$1" >&2
  fi
  if (( $+functions[_doom_orig_cnf] )); then _doom_orig_cnf "$@"; fi
  return 127
}

typeset -g _doom_t0= _doom_ran=
_doom_preexec() {
  _doom_on || return 0
  _doom_t0=$EPOCHSECONDS _doom_ran=1
  [[ -t 1 ]] || return 0
  case $1 in
    "git push"*)            _doom_line "Your will travels to the remote realm." ;;
    ssh\ *)                 _doom_line "Doom extends his reach across the network." ;;
    "kubectl delete"*|"rm -rf"*|"rm -fr"*) _doom_line "Destruction is also a form of order." ;;
  esac
}
_doom_precmd() {
  local rc=$?                                 # must stay the first statement: keeps the exit status intact
  if _doom_on && [[ -n $_doom_ran && -t 1 ]]; then
    local dt=$(( EPOCHSECONDS - ${_doom_t0:-$EPOCHSECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then
      _doom_line "$(_doom_pick "Insolent code. Doom will not forgive it." "That command has failed Doom." \
        "Incompetence. Even the kernel winced." "Doom is displeased. Read your logs, mortal." \
        "A failure. Doom has seen worse. Barely.") ${_dS}(exit $rc)"
    elif (( rc == 0 && dt >= 15 )); then
      _doom_line "$(_doom_pick "The deed is done." "Doom's patience is rewarded." "Complete, as Doom foresaw.") ${_dS}(${dt}s)"
    fi
  fi
  _doom_ran=
  return $rc
}
autoload -Uz add-zsh-hook
add-zsh-hook -d preexec _doom_preexec 2>/dev/null; add-zsh-hook preexec _doom_preexec
precmd_functions=(_doom_precmd ${precmd_functions:#_doom_precmd})     # first, so $? is still the user's command

# ── colors everywhere: only emerald, jade, mint and steel ──────────────────
export SUDO_PROMPT=${SUDO_PROMPT:-$'\e[38;2;111;207;151m✦ Bow before root. Password for %p: \e[0m'}
_doom_ls() {
  local g='38;2;78;224;143' m='38;2;111;207;151' f='38;2;159;224;184' j='38;2;95;163;122' s='38;2;127;196;173' d='38;2;111;129;122' t='38;2;74;99;86' x o
  o="rs=0:di=1;${g}:ln=${s}:mh=00:pi=${t}:so=${t}:do=${t}:bd=${t}:cd=${t}:or=${d}:mi=${d}:su=1;${f}:sg=1;${f}:ca=${f}:tw=1;${g}:ow=1;${g}:st=1;${g}:ex=1;${f}"
  for x in tar tgz gz zip xz bz2 7z rar zst deb rpm; do o+=":*.${x}=${j}"; done
  for x in png jpg jpeg gif svg webp bmp mp4 mkv mov mp3 flac ogg wav; do o+=":*.${x}=${s}"; done
  for x in md txt pdf log json yaml yml toml conf; do o+=":*.${x}=${m}"; done
  print -r -- "$o"
}
export LS_COLORS=$(_doom_ls)
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
export GREP_COLORS='mt=1;38;2;78;224;143:fn=38;2;95;163;122:ln=38;2;63;138;92:bn=38;2;63;138;92:se=38;2;47;107;72'
export LESS_TERMCAP_mb=$'\e[1;38;2;78;224;143m' LESS_TERMCAP_md=$'\e[1;38;2;78;224;143m' LESS_TERMCAP_me=$'\e[0m'
export LESS_TERMCAP_so=$'\e[38;2;7;12;9;48;2;95;163;122m' LESS_TERMCAP_se=$'\e[0m'
export LESS_TERMCAP_us=$'\e[4;38;2;159;224;184m' LESS_TERMCAP_ue=$'\e[0m'
export FZF_DEFAULT_OPTS="${FZF_DEFAULT_OPTS} --color=bg:-1,fg:#b8c9bc,hl:#4ee08f,fg+:#bce1cb,bg+:#16241c,hl+:#6fcf97,info:#5fa37a,prompt:#4ee08f,pointer:#4ee08f,marker:#7fc4ad,spinner:#3f8a5c,header:#4f8a7a,border:#2f6b48"
typeset -gA ZSH_HIGHLIGHT_STYLES
local -a _ds=(
  default 'fg=#b8c9bc'
  unknown-token 'fg=#74968a,underline'
  reserved-word 'fg=#5fa37a'
  alias 'fg=#4ee08f'
  builtin 'fg=#4ee08f'
  function 'fg=#4ee08f'
  command 'fg=#4ee08f'
  precommand 'fg=#6fcf97,underline'
  commandseparator 'fg=#3f8a5c'
  path 'fg=#9fe0b8,underline'
  globbing 'fg=#9fe0b8'
  history-expansion 'fg=#7fc4ad'
  single-hyphen-option 'fg=#7fc4ad'
  double-hyphen-option 'fg=#7fc4ad'
  single-quoted-argument 'fg=#6fcf97'
  double-quoted-argument 'fg=#6fcf97'
  dollar-quoted-argument 'fg=#6fcf97'
  dollar-double-quoted-argument 'fg=#9fe0b8'
  back-double-quoted-argument 'fg=#9fe0b8'
  redirection 'fg=#7fc4ad'
  comment 'fg=#4f6b5f'
  assign 'fg=#b8c9bc'
  suffix-alias 'fg=#4ee08f'
  named-fd 'fg=#7fc4ad'
  numeric-fd 'fg=#7fc4ad'
)
ZSH_HIGHLIGHT_STYLES+=("${_ds[@]}")
unset _ds
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#4f6b5f'
