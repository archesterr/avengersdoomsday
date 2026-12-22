# Rogers for bash. ~/.bashrc sources this.
# Off: `rogers off` (reactions) / `rogers anim off` (opening animation) / ROGERS_BANNER=0 (no banner) / ROGERS_PROMPT=0 (keep your prompt).
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/rogers/rogers-env.sh
_ROGERS_OFF_FILE=${XDG_CONFIG_HOME:-$HOME/.config}/rogers/off
_rogers_on() { [[ -z ${ROGERS_OFF:-} && ! -e $_ROGERS_OFF_FILE ]]; }

# unknown command: Rogers's line, then Ubuntu's own handler (apt suggestions)
if declare -F command_not_found_handle >/dev/null && ! declare -F _rogers_orig_cnf >/dev/null; then
  eval "_rogers_orig_cnf()$(declare -f command_not_found_handle | tail -n +2)"
fi
command_not_found_handle() {
  _rogers_on && [[ -t 2 ]] && rogers react notfound "$1"
  if declare -F _rogers_orig_cnf >/dev/null; then _rogers_orig_cnf "$@"; else printf '%s: command not found\n' "$1" >&2; fi
  return 127
}

# before / after each command (works alongside bash-preexec, starship and friends)
_rogers_t0= _rogers_ran= _rogers_ready= _rogers_cmd=
_rogers_preexec() {
  _rogers_on || return 0
  _rogers_cmd=$1 _rogers_t0=$SECONDS _rogers_ran=1
  [[ -t 1 ]] && case $1 in "git push"*|ssh\ *|"kubectl delete"*|"rm -rf"*|"rm -fr"*) rogers react pre "$1" ;; esac
}
_rogers_precmd() {
  local rc=$?                                 # first statement: the next PROMPT_COMMAND parts still see the exit status
  if [[ -n $_rogers_ran && -t 1 ]] && _rogers_on; then
    local dt=$(( SECONDS - ${_rogers_t0:-$SECONDS} ))
    if (( rc >= 2 && rc != 127 && rc != 130 && rc != 141 && rc != 148 )); then rogers react fail $rc $dt "$_rogers_cmd"
    elif (( rc == 0 && dt >= 15 )); then rogers react done $dt "$_rogers_cmd"
    elif (( rc != 0 && rc != 130 && dt >= 60 )); then rogers react fail $rc $dt "$_rogers_cmd"; fi
  fi
  _rogers_ran=
  return $rc
}
if [[ -n ${bash_preexec_imported:-}${__bp_imported:-} ]]; then          # bash-preexec is loaded: use its hooks
  preexec_functions+=(_rogers_preexec); _rogers_ready=; precmd_functions=(_rogers_precmd "${precmd_functions[@]}")
else
  _rogers_debug() {                                                        # first command after a prompt = the user's command
    [[ -n $_rogers_ready && -z ${COMP_LINE:-} ]] || return 0
    _rogers_ready=
    [[ $BASH_COMMAND == _rogers_* ]] && return 0                             # empty Enter: only the prompt hooks ran
    _rogers_preexec "$BASH_COMMAND"
  }
  _rogers_arm() { _rogers_ready=1; }
  [[ -z $(trap -p DEBUG) ]] && trap '_rogers_debug' DEBUG                  # never replace someone else's DEBUG trap
  if [[ $(declare -p PROMPT_COMMAND 2>/dev/null) == "declare -a"* ]]; then PROMPT_COMMAND=(_rogers_precmd "${PROMPT_COMMAND[@]}" _rogers_arm)
  else PROMPT_COMMAND="_rogers_precmd${PROMPT_COMMAND:+;$PROMPT_COMMAND};_rogers_arm"; fi
fi

# brick-red prompt, only if you still have Ubuntu's default one (user@host:dir$)
if [[ ${ROGERS_PROMPT:-1} != 0 && $PS1 == *'\u@\h'* ]]; then
  _rogers_git() { local b; b=$(git symbolic-ref --short HEAD 2>/dev/null) && printf ' \001\033[38;2;220;38;53m\002 %s' "$b"; }
  PS1='\[\033[38;2;76;120;195m\]╭─\[\033[1;38;2;226;76;89m\]★ \u\[\033[0;38;2;62;92;152m\] in \[\033[38;2;220;201;163m\]\w$(_rogers_git)\n\[\033[38;2;76;120;195m\]╰─\[\033[38;2;226;76;89m\]❯\[\033[0m\] '
fi
[[ -z $(trap -p EXIT) ]] && trap '_rogers_on && [[ -t 1 ]] && rogers farewell' EXIT      # closing motion; never replaces a trap of yours
[ -r ~/.local/share/rogers/completion/rogers.bash ] && . ~/.local/share/rogers/completion/rogers.bash              # Tab completion
bind 'set colored-stats on' 2>/dev/null; bind 'set colored-completion-prefix on' 2>/dev/null

[[ ${ROGERS_BANNER:-1} != 0 && -t 1 ]] && rogers banner
