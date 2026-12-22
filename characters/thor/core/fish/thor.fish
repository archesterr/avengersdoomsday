# Thor for fish. Installed as ~/.config/fish/conf.d/thor.fish
# Off: `thor off` (reactions) / `thor anim off` (opening animation) / set -U THOR_BANNER 0 (no banner).
status is-interactive; or exit
function thor; test -x ~/.local/share/thor/thor; or return 0; ~/.local/share/thor/thor $argv; end
function __thor_on; test -z "$THOR_OFF"; and not test -e (set -q XDG_CONFIG_HOME; and echo $XDG_CONFIG_HOME; or echo ~/.config)/thor/off; end

# colors: ls, grep, man/less, fzf, sudo, and fish's own syntax colors (this session only, your saved ones stay)
set -gx LS_COLORS (sh -c '. ~/.local/share/thor/thor-env.sh; printf %s "$LS_COLORS"')
set -gx GREP_COLORS 'mt=1;38;2;64;157;238:fn=38;2;58;154;238:ln=38;2;76;124;195:bn=38;2;76;124;195:se=38;2;56;101;169'
set -q SUDO_PROMPT; or set -gx SUDO_PROMPT (printf '\e[38;2;78;164;240m↯ Prove yourself worthy. Password for %%p: \e[0m')
set -gx LESS_TERMCAP_mb (printf '\e[1;38;2;64;157;238m'); set -gx LESS_TERMCAP_md (printf '\e[1;38;2;64;157;238m'); set -gx LESS_TERMCAP_me (printf '\e[0m')
set -gx LESS_TERMCAP_so (printf '\e[38;2;7;9;13;48;2;58;154;238m'); set -gx LESS_TERMCAP_se (printf '\e[0m')
set -gx LESS_TERMCAP_us (printf '\e[4;38;2;157;189;226m'); set -gx LESS_TERMCAP_ue (printf '\e[0m')
string match -q '*409dee*' -- "$FZF_DEFAULT_OPTS"; or set -gx FZF_DEFAULT_OPTS "$FZF_DEFAULT_OPTS --color=bg:-1,fg:#c1c9d4,hl:#409dee,fg+:#b4cde9,bg+:#1c2e4a,hl+:#4ea4f0,info:#3a9aee,prompt:#409dee,pointer:#409dee,marker:#53a7f0,spinner:#4c7cc3,header:#5885c7,border:#3865a9"
set -g fish_color_command 409dee; set -g fish_color_keyword 3a9aee; set -g fish_color_quote 4ea4f0
set -g fish_color_redirection 53a7f0; set -g fish_color_end 4c7cc3; set -g fish_color_error 6f829b --underline
set -g fish_color_param c1c9d4; set -g fish_color_option 53a7f0; set -g fish_color_comment 54668f
set -g fish_color_operator 9dbde2; set -g fish_color_escape 9dbde2; set -g fish_color_autosuggestion 54668f
set -g fish_color_valid_path --underline; set -g fish_color_cwd 9dbde2; set -g fish_color_user 409dee
set -g fish_color_host 3a9aee; set -g fish_color_search_match --background=881119; set -g fish_color_selection --background=3865a9
set -g fish_pager_color_prefix 409dee; set -g fish_pager_color_completion c1c9d4; set -g fish_pager_color_description 6a7da8
set -g fish_color_status 4ea4f0

# unknown command: Thor's line, then fish's / Ubuntu's own handler
functions -q __thor_orig_cnf; or functions -q fish_command_not_found; and functions -c fish_command_not_found __thor_orig_cnf
function fish_command_not_found
    __thor_on; and isatty stderr; and thor react notfound $argv[1]
    functions -q __thor_orig_cnf; and __thor_orig_cnf $argv; or printf '%s: command not found\n' $argv[1] >&2
end
function __thor_preexec --on-event fish_preexec
    __thor_on; and isatty stdout; or return
    string match -qr '^(git push|ssh |kubectl delete|rm -rf|rm -fr)' -- $argv[1]; and thor react pre $argv[1]
end
function __thor_postexec --on-event fish_postexec
    set -l rc $status
    __thor_on; and isatty stdout; or return
    if test $rc -ge 2; and not contains $rc 127 130 141 148
        thor react fail $rc (math -s0 $CMD_DURATION / 1000) $argv[1]
    else if test $rc -eq 0; and test "$CMD_DURATION" -ge 15000
        thor react done (math -s0 $CMD_DURATION / 1000) $argv[1]
    else if test $rc -ne 0; and test $rc -ne 130; and test "$CMD_DURATION" -ge 60000
        thor react fail $rc (math -s0 $CMD_DURATION / 1000) $argv[1]
    end
end

test -r ~/.local/share/thor/completion/thor.fish; and source ~/.local/share/thor/completion/thor.fish      # Tab completion

# the banner replaces fish's greeting
set -g fish_greeting
test "$THOR_BANNER" != 0; and isatty stdout; and thor banner
# closing motion
function __thor_bye --on-event fish_exit; __thor_on; and isatty stdout; and thor farewell; end
