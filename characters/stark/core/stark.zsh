# Stark for zsh. ~/.zshrc sources this at the very top (above Powerlevel10k's instant prompt).
# Off: `stark off` (reactions) / `stark anim off` (opening animation) / STARK_BANNER=0 (no banner).
[[ -o interactive ]] || return 0
source ~/.local/share/stark/stark-env.sh
fpath=(~/.local/share/stark/completion $fpath)               # Tab completion: your own compinit finds it, or the first prompt hooks it in
zmodload zsh/datetime 2>/dev/null
typeset -g _STARK_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/stark/off
_stark_on() { [[ -z $STARK_OFF && ! -e $_STARK_OFF_FILE ]] }

# unknown command: Stark's line, then Ubuntu's own handler (apt suggestions)
if (( $+functions[command_not_found_handler] )) && (( ! $+functions[_stark_orig_cnf] )); then
  functions -c command_not_found_handler _stark_orig_cnf
fi
command_not_found_handler() {
  _stark_on && [[ -t 2 ]] && stark react notfound "$1"
  (( $+functions[_stark_orig_cnf] )) && _stark_orig_cnf "$@"
  return 127
}
typeset -g _stark_t0= _stark_ran= _stark_cmd=
_stark_preexec() {
  _stark_on || return 0
  _stark_cmd=$1 _stark_t0=$EPOCHSECONDS _stark_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) stark react pre "$1" ;; esac
}
_stark_precmd() {
  local rc=$?                                 # first statement: keeps the exit status for prompts that show it
  if [[ -n $_stark_ran && -t 1 ]] && _stark_on; then
    local dt=$(( EPOCHSECONDS - ${_stark_t0:-$EPOCHSECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then stark react fail $rc $dt "$_stark_cmd"
    elif (( rc == 0 && dt >= 15 )); then stark react done $dt "$_stark_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then stark react fail $rc $dt "$_stark_cmd"; fi
  fi
  _stark_ran=
  (( $+functions[compdef] )) || { autoload -Uz compinit; compinit -i -d ~/.local/share/stark/completion/.zcompdump; }      # you never set up completion: do it once here
  (( ! $+_comps[stark] )) && { autoload -Uz _stark; compdef _stark jarvis stark; }
  return $rc
}
autoload -Uz add-zsh-hook
add-zsh-hook -d preexec _stark_preexec 2>/dev/null; add-zsh-hook preexec _stark_preexec
precmd_functions=(_stark_precmd ${precmd_functions:#_stark_precmd})

_stark_bye() { _stark_on && [[ -t 1 ]] && stark farewell }      # closing motion
add-zsh-hook zshexit _stark_bye

# colors: completion lists, zsh-syntax-highlighting, autosuggestions
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES+=(
  default 'fg=#d2cdc3' unknown-token 'fg=#7a8390,underline' reserved-word 'fg=#ebab17' alias 'fg=#eeba40'
  builtin 'fg=#eeba40' function 'fg=#eeba40' command 'fg=#eeba40' precommand 'fg=#f0bf4e,underline'
  commandseparator 'fg=#ce1926' path 'fg=#e7cf98,underline' globbing 'fg=#e7cf98' history-expansion 'fg=#f0c153'
  single-hyphen-option 'fg=#f0c153' double-hyphen-option 'fg=#f0c153' single-quoted-argument 'fg=#f0bf4e'
  double-quoted-argument 'fg=#f0bf4e' dollar-quoted-argument 'fg=#f0bf4e' dollar-double-quoted-argument 'fg=#e7cf98'
  back-double-quoted-argument 'fg=#e7cf98' redirection 'fg=#f0c153' comment 'fg=#555c65' assign 'fg=#d2cdc3'
  suffix-alias 'fg=#eeba40' named-fd 'fg=#f0c153' numeric-fd 'fg=#f0c153'
)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#555c65'

[[ ${STARK_BANNER:-1} != 0 && -t 1 ]] && stark banner
