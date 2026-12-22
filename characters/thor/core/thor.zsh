# Thor for zsh. ~/.zshrc sources this at the very top (above Powerlevel10k's instant prompt).
# Off: `thor off` (reactions) / `thor anim off` (opening animation) / THOR_BANNER=0 (no banner).
[[ -o interactive ]] || return 0
source ~/.local/share/thor/thor-env.sh
fpath=(~/.local/share/thor/completion $fpath)               # Tab completion: your own compinit finds it, or the first prompt hooks it in
zmodload zsh/datetime 2>/dev/null
typeset -g _THOR_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/thor/off
_thor_on() { [[ -z $THOR_OFF && ! -e $_THOR_OFF_FILE ]] }

# unknown command: Thor's line, then Ubuntu's own handler (apt suggestions)
if (( $+functions[command_not_found_handler] )) && (( ! $+functions[_thor_orig_cnf] )); then
  functions -c command_not_found_handler _thor_orig_cnf
fi
command_not_found_handler() {
  _thor_on && [[ -t 2 ]] && thor react notfound "$1"
  (( $+functions[_thor_orig_cnf] )) && _thor_orig_cnf "$@"
  return 127
}
typeset -g _thor_t0= _thor_ran= _thor_cmd=
_thor_preexec() {
  _thor_on || return 0
  _thor_cmd=$1 _thor_t0=$EPOCHSECONDS _thor_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) thor react pre "$1" ;; esac
}
_thor_precmd() {
  local rc=$?                                 # first statement: keeps the exit status for prompts that show it
  if [[ -n $_thor_ran && -t 1 ]] && _thor_on; then
    local dt=$(( EPOCHSECONDS - ${_thor_t0:-$EPOCHSECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then thor react fail $rc $dt "$_thor_cmd"
    elif (( rc == 0 && dt >= 15 )); then thor react done $dt "$_thor_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then thor react fail $rc $dt "$_thor_cmd"; fi
  fi
  _thor_ran=
  (( $+functions[compdef] )) || { autoload -Uz compinit; compinit -i -d ~/.local/share/thor/completion/.zcompdump; }      # you never set up completion: do it once here
  (( ! $+_comps[thor] )) && { autoload -Uz _thor; compdef _thor thor; }
  return $rc
}
autoload -Uz add-zsh-hook
add-zsh-hook -d preexec _thor_preexec 2>/dev/null; add-zsh-hook preexec _thor_preexec
precmd_functions=(_thor_precmd ${precmd_functions:#_thor_precmd})

_thor_bye() { _thor_on && [[ -t 1 ]] && thor farewell }      # closing motion
add-zsh-hook zshexit _thor_bye

# colors: completion lists, zsh-syntax-highlighting, autosuggestions
zstyle ':completion:*' list-colors ${(s.:.)LS_COLORS}
typeset -gA ZSH_HIGHLIGHT_STYLES
ZSH_HIGHLIGHT_STYLES+=(
  default 'fg=#c1c9d4' unknown-token 'fg=#6f829b,underline' reserved-word 'fg=#3a9aee' alias 'fg=#409dee'
  builtin 'fg=#409dee' function 'fg=#409dee' command 'fg=#409dee' precommand 'fg=#4ea4f0,underline'
  commandseparator 'fg=#4c7cc3' path 'fg=#9dbde2,underline' globbing 'fg=#9dbde2' history-expansion 'fg=#53a7f0'
  single-hyphen-option 'fg=#53a7f0' double-hyphen-option 'fg=#53a7f0' single-quoted-argument 'fg=#4ea4f0'
  double-quoted-argument 'fg=#4ea4f0' dollar-quoted-argument 'fg=#4ea4f0' dollar-double-quoted-argument 'fg=#9dbde2'
  back-double-quoted-argument 'fg=#9dbde2' redirection 'fg=#53a7f0' comment 'fg=#54668f' assign 'fg=#c1c9d4'
  suffix-alias 'fg=#409dee' named-fd 'fg=#53a7f0' numeric-fd 'fg=#53a7f0'
)
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE='fg=#54668f'

[[ ${THOR_BANNER:-1} != 0 && -t 1 ]] && thor banner
