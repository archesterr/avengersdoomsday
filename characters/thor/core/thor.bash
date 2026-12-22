# Thor for bash. ~/.bashrc sources this.
# Off: `thor off` (reactions) / `thor anim off` (opening animation) / THOR_BANNER=0 (no banner) / THOR_PROMPT=0 (keep your prompt).
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/thor/thor-env.sh
_THOR_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/thor/off
_thor_on() { [[ -z ${THOR_OFF:-} && ! -e $_THOR_OFF_FILE ]]; }

# unknown command: Thor's line, then Ubuntu's own handler (apt suggestions)
if declare -F command_not_found_handle >/dev/null && ! declare -F _thor_orig_cnf >/dev/null; then
  eval "_thor_orig_cnf()$(declare -f command_not_found_handle | tail -n +2)"
fi
command_not_found_handle() {
  _thor_on && [[ -t 2 ]] && thor react notfound "$1"
  if declare -F _thor_orig_cnf >/dev/null; then _thor_orig_cnf "$@"; else printf '%s: command not found\n' "$1" >&2; fi
  return 127
}

# before / after each command (works alongside bash-preexec, starship and friends)
_thor_t0= _thor_ran= _thor_ready= _thor_cmd=
_thor_preexec() {
  _thor_on || return 0
  _thor_cmd=$1 _thor_t0=$SECONDS _thor_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) thor react pre "$1" ;; esac
}
_thor_precmd() {
  local rc=$?                                 # first statement: the next PROMPT_COMMAND parts still see the exit status
  if [[ -n $_thor_ran && -t 1 ]] && _thor_on; then
    local dt=$(( SECONDS - ${_thor_t0:-$SECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then thor react fail $rc $dt "$_thor_cmd"
    elif (( rc == 0 && dt >= 15 )); then thor react done $dt "$_thor_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then thor react fail $rc $dt "$_thor_cmd"; fi
  fi
  _thor_ran=
  return $rc
}
if [[ -n ${bash_preexec_imported:-}${__bp_imported:-} ]]; then          # bash-preexec is loaded: use its hooks
  preexec_functions+=(_thor_preexec); _thor_ready=; precmd_functions=(_thor_precmd "${precmd_functions[@]}")
else
  _thor_debug() {                                                        # first command after a prompt = the user's command
    [[ -n $_thor_ready && -z ${COMP_LINE:-} ]] || return 0
    _thor_ready=
    [[ $BASH_COMMAND == _thor_* ]] && return 0                             # empty Enter: only the prompt hooks ran
    _thor_preexec "$BASH_COMMAND"
  }
  _thor_arm() { _thor_ready=1; }
  [[ -z $(trap -p DEBUG) ]] && trap '_thor_debug' DEBUG                  # never replace someone else's DEBUG trap
  if [[ $(declare -p PROMPT_COMMAND 2>/dev/null) == "declare -a"* ]]; then PROMPT_COMMAND=(_thor_precmd "${PROMPT_COMMAND[@]}" _thor_arm)
  else PROMPT_COMMAND="_thor_precmd${PROMPT_COMMAND:+;$PROMPT_COMMAND};_thor_arm"; fi
fi

# lightning-blue prompt, only if you still have Ubuntu's default one (user@host:dir$)
if [[ ${THOR_PROMPT:-1} != 0 && $PS1 == *'\u@\h'* ]]; then
  _thor_git() { local b; b=$(git symbolic-ref --short HEAD 2>/dev/null) && printf ' \001\033[38;2;58;154;238m\002 %s' "$b"; }
  PS1='\[\033[38;2;76;124;195m\]╭─\[\033[1;38;2;64;157;238m\]↯ \u\[\033[0;38;2;79;96;135m\] in \[\033[38;2;157;189;226m\]\w$(_thor_git)\n\[\033[38;2;76;124;195m\]╰─\[\033[38;2;64;157;238m\]❯\[\033[0m\] '
fi
[[ -z $(trap -p EXIT) ]] && trap '_thor_on && [[ -t 1 ]] && thor farewell' EXIT      # closing motion; never replaces a trap of yours
[ -r ~/.local/share/thor/completion/thor.bash ] && . ~/.local/share/thor/completion/thor.bash              # Tab completion
bind 'set colored-stats on' 2>/dev/null; bind 'set colored-completion-prefix on' 2>/dev/null

[[ ${THOR_BANNER:-1} != 0 && -t 1 ]] && thor banner
