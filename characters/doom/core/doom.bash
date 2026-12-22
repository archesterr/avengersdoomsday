# Doom for bash. ~/.bashrc sources this.
# Off: `doom off` (reactions) / `doom anim off` (opening animation) / DOOM_BANNER=0 (no banner) / DOOM_PROMPT=0 (keep your prompt).
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/doom/doom-env.sh
_DOOM_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/doom/off
_doom_on() { [[ -z ${DOOM_OFF:-} && ! -e $_DOOM_OFF_FILE ]]; }

# unknown command: Doom's line, then Ubuntu's own handler (apt suggestions)
if declare -F command_not_found_handle >/dev/null && ! declare -F _doom_orig_cnf >/dev/null; then
  eval "_doom_orig_cnf()$(declare -f command_not_found_handle | tail -n +2)"
fi
command_not_found_handle() {
  _doom_on && [[ -t 2 ]] && doom react notfound "$1"
  if declare -F _doom_orig_cnf >/dev/null; then _doom_orig_cnf "$@"; else printf '%s: command not found\n' "$1" >&2; fi
  return 127
}

# before / after each command (works alongside bash-preexec, starship and friends)
_doom_t0= _doom_ran= _doom_ready= _doom_cmd=
_doom_preexec() {
  _doom_on || return 0
  _doom_cmd=$1 _doom_t0=$SECONDS _doom_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) doom react pre "$1" ;; esac
}
_doom_precmd() {
  local rc=$?                                 # first statement: the next PROMPT_COMMAND parts still see the exit status
  if [[ -n $_doom_ran && -t 1 ]] && _doom_on; then
    local dt=$(( SECONDS - ${_doom_t0:-$SECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then doom react fail $rc $dt "$_doom_cmd"
    elif (( rc == 0 && dt >= 15 )); then doom react done $dt "$_doom_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then doom react fail $rc $dt "$_doom_cmd"; fi
  fi
  _doom_ran=
  return $rc
}
if [[ -n ${bash_preexec_imported:-}${__bp_imported:-} ]]; then          # bash-preexec is loaded: use its hooks
  preexec_functions+=(_doom_preexec); _doom_ready=; precmd_functions=(_doom_precmd "${precmd_functions[@]}")
else
  _doom_debug() {                                                        # first command after a prompt = the user's command
    [[ -n $_doom_ready && -z ${COMP_LINE:-} ]] || return 0
    _doom_ready=
    [[ $BASH_COMMAND == _doom_* ]] && return 0                             # empty Enter: only the prompt hooks ran
    _doom_preexec "$BASH_COMMAND"
  }
  _doom_arm() { _doom_ready=1; }
  [[ -z $(trap -p DEBUG) ]] && trap '_doom_debug' DEBUG                  # never replace someone else's DEBUG trap
  if [[ $(declare -p PROMPT_COMMAND 2>/dev/null) == "declare -a"* ]]; then PROMPT_COMMAND=(_doom_precmd "${PROMPT_COMMAND[@]}" _doom_arm)
  else PROMPT_COMMAND="_doom_precmd${PROMPT_COMMAND:+;$PROMPT_COMMAND};_doom_arm"; fi
fi

# emerald prompt, only if you still have Ubuntu's default one (user@host:dir$)
if [[ ${DOOM_PROMPT:-1} != 0 && $PS1 == *'\u@\h'* ]]; then
  _doom_git() { local b; b=$(git symbolic-ref --short HEAD 2>/dev/null) && printf ' \001\033[38;2;95;163;122m\002 %s' "$b"; }
  PS1='\[\033[38;2;63;138;92m\]╭─\[\033[1;38;2;78;224;143m\]✦ \u\[\033[0;38;2;74;99;86m\] in \[\033[38;2;159;224;184m\]\w$(_doom_git)\n\[\033[38;2;63;138;92m\]╰─\[\033[38;2;78;224;143m\]❯\[\033[0m\] '
fi
[[ -z $(trap -p EXIT) ]] && trap '_doom_on && [[ -t 1 ]] && doom farewell' EXIT      # closing motion; never replaces a trap of yours
[ -r ~/.local/share/doom/completion/doom.bash ] && . ~/.local/share/doom/completion/doom.bash              # Tab completion
bind 'set colored-stats on' 2>/dev/null; bind 'set colored-completion-prefix on' 2>/dev/null

[[ ${DOOM_BANNER:-1} != 0 && -t 1 ]] && doom banner
