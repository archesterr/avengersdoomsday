# Rogers for zsh. ~/.zshrc sources this at the very top (above Powerlevel10k's instant prompt).
# Off: `rogers off` (reactions) / `rogers anim off` (opening animation) / ROGERS_BANNER=0 (no banner).
[[ -o interactive ]] || return 0
source ~/.local/share/rogers/rogers-env.sh
fpath=(~/.local/share/rogers/completion $fpath)               # Tab completion: your own compinit finds it, or the first prompt hooks it in
zmodload zsh/datetime 2>/dev/null
typeset -g _ROGERS_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/rogers/off
_rogers_on() { [[ -z $ROGERS_OFF && ! -e $_ROGERS_OFF_FILE ]] }

# unknown command: Rogers's line, then Ubuntu's own handler (apt suggestions)
if (( $+functions[command_not_found_handler] )) && (( ! $+functions[_rogers_orig_cnf] )); then
  functions -c command_not_found_handler _rogers_orig_cnf
fi
command_not_found_handler() {
  _rogers_on && [[ -t 2 ]] && rogers react notfound "$1"
  (( $+functions[_rogers_orig_cnf] )) && _rogers_orig_cnf "$@"
  return 127
}
typeset -g _rogers_t0= _rogers_ran= _rogers_cmd=
_rogers_preexec() {
  _rogers_on || return 0
  _rogers_cmd=$1 _rogers_t0=$EPOCHSECONDS _rogers_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) rogers react pre "$1" ;; esac
}
_rogers_precmd() {
  local rc=$?                                 # first statement: keeps the exit status for prompts that show it
  if [[ -n $_rogers_ran && -t 1 ]] && _rogers_on; then
    local dt=$(( EPOCHSECONDS - ${_rogers_t0:-$EPOCHSECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then rogers react fail $rc $dt "$_rogers_cmd"
    elif (( rc == 0 && dt >= 15 )); then rogers react done $dt "$_rogers_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then rogers react fail $rc $dt "$_rogers_cmd"; fi
  fi
  _rogers_ran=
  (( $+functions[compdef] )) || { autoload -Uz compinit; compinit -i -d ~/.local/share/rogers/completion/.zcompdump; }      # you never set up completion: do it once here
  (( ! $+_comps[rogers] )) && { autoload -Uz _rogers; compdef _rogers rogers steve; }
  return $rc
}
autoload -Uz add-zsh-hook
add-zsh-hook -d preexec _rogers_preexec 2>/dev/null; add-zsh-hook preexec _rogers_preexec
precmd_functions=(_rogers_precmd ${precmd_functions:#_rogers_precmd})

_rogers_bye() { _rogers_on && [[ -t 1 ]] && rogers farewell }      # closing motion
add-zsh-hook zshexit _rogers_bye

# colors: completion lists, zsh-syntax-highlighting, autosuggestions
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES+=(
  default 'fg=#d6cfbf' unknown-token 'fg=#a0906a,underline' reserved-word 'fg=#dc2635' alias 'fg=#e24c59'
  builtin 'fg=#e24c59' function 'fg=#e24c59' command 'fg=#e24c59' precommand 'fg=#e45a65,underline'
  commandseparator 'fg=#4c78c3' path 'fg=#dcc9a3,underline' globbing 'fg=#dcc9a3' history-expansion 'fg=#e55e69'
  single-hyphen-option 'fg=#e55e69' double-hyphen-option 'fg=#e55e69' single-quoted-argument 'fg=#e45a65'
  double-quoted-argument 'fg=#e45a65' dollar-quoted-argument 'fg=#e45a65' dollar-double-quoted-argument 'fg=#dcc9a3'
  back-double-quoted-argument 'fg=#dcc9a3' redirection 'fg=#e55e69' comment 'fg=#4262a1' assign 'fg=#d6cfbf'
  suffix-alias 'fg=#e24c59' named-fd 'fg=#e55e69' numeric-fd 'fg=#e55e69'
)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#4262a1'

[[ ${ROGERS_BANNER:-1} != 0 && -t 1 ]] && rogers banner
