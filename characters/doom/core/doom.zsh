# Doom for zsh. ~/.zshrc sources this at the very top (above Powerlevel10k's instant prompt).
# Off: `doom off` (reactions) / `doom anim off` (opening animation) / DOOM_BANNER=0 (no banner).
[[ -o interactive ]] || return 0
source ~/.local/share/doom/doom-env.sh
fpath=(~/.local/share/doom/completion $fpath)               # Tab completion: your own compinit finds it, or the first prompt hooks it in
zmodload zsh/datetime 2>/dev/null
typeset -g _DOOM_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/doom/off
_doom_on() { [[ -z $DOOM_OFF && ! -e $_DOOM_OFF_FILE ]] }

# unknown command: Doom's line, then Ubuntu's own handler (apt suggestions)
if (( $+functions[command_not_found_handler] )) && (( ! $+functions[_doom_orig_cnf] )); then
  functions -c command_not_found_handler _doom_orig_cnf
fi
command_not_found_handler() {
  _doom_on && [[ -t 2 ]] && doom react notfound "$1"
  (( $+functions[_doom_orig_cnf] )) && _doom_orig_cnf "$@"
  return 127
}
typeset -g _doom_t0= _doom_ran= _doom_cmd=
_doom_preexec() {
  _doom_on || return 0
  _doom_cmd=$1 _doom_t0=$EPOCHSECONDS _doom_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) doom react pre "$1" ;; esac
}
_doom_precmd() {
  local rc=$?                                 # first statement: keeps the exit status for prompts that show it
  if [[ -n $_doom_ran && -t 1 ]] && _doom_on; then
    local dt=$(( EPOCHSECONDS - ${_doom_t0:-$EPOCHSECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then doom react fail $rc $dt "$_doom_cmd"
    elif (( rc == 0 && dt >= 15 )); then doom react done $dt "$_doom_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then doom react fail $rc $dt "$_doom_cmd"; fi
  fi
  _doom_ran=
  (( $+functions[compdef] )) || { autoload -Uz compinit; compinit -i -d ~/.local/share/doom/completion/.zcompdump; }      # you never set up completion: do it once here
  (( ! $+_comps[doom] )) && { autoload -Uz _doom; compdef _doom doom; }
  return $rc
}
autoload -Uz add-zsh-hook
add-zsh-hook -d preexec _doom_preexec 2>/dev/null; add-zsh-hook preexec _doom_preexec
precmd_functions=(_doom_precmd ${precmd_functions:#_doom_precmd})

_doom_bye() { _doom_on && [[ -t 1 ]] && doom farewell }      # closing motion
add-zsh-hook zshexit _doom_bye

# colors: completion lists, zsh-syntax-highlighting, autosuggestions
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES+=(
  default 'fg=#b8c9bc' unknown-token 'fg=#74968a,underline' reserved-word 'fg=#5fa37a' alias 'fg=#4ee08f'
  builtin 'fg=#4ee08f' function 'fg=#4ee08f' command 'fg=#4ee08f' precommand 'fg=#6fcf97,underline'
  commandseparator 'fg=#3f8a5c' path 'fg=#9fe0b8,underline' globbing 'fg=#9fe0b8' history-expansion 'fg=#7fc4ad'
  single-hyphen-option 'fg=#7fc4ad' double-hyphen-option 'fg=#7fc4ad' single-quoted-argument 'fg=#6fcf97'
  double-quoted-argument 'fg=#6fcf97' dollar-quoted-argument 'fg=#6fcf97' dollar-double-quoted-argument 'fg=#9fe0b8'
  back-double-quoted-argument 'fg=#9fe0b8' redirection 'fg=#7fc4ad' comment 'fg=#4f6b5f' assign 'fg=#b8c9bc'
  suffix-alias 'fg=#4ee08f' named-fd 'fg=#7fc4ad' numeric-fd 'fg=#7fc4ad'
)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#4f6b5f'

[[ ${DOOM_BANNER:-1} != 0 && -t 1 ]] && doom banner
