# Rogers for fish. Installed as ~/.config/fish/conf.d/rogers.fish
# Off: `rogers off` (reactions) / `rogers anim off` (opening animation) / set -U ROGERS_BANNER 0 (no banner).
status is-interactive; or exit
function rogers; test -x ~/.local/share/rogers/rogers; or return 0; ~/.local/share/rogers/rogers $argv; end
function steve; test -x ~/.local/share/rogers/rogers; or return 0; ~/.local/share/rogers/rogers $argv; end
function __rogers_on; test -z "$ROGERS_OFF"; and not test -e (set -q XDG_CONFIG_HOME; and echo $XDG_CONFIG_HOME; or echo ~/.config)/rogers/off; end

# colors: ls, grep, man/less, fzf, sudo, and fish's own syntax colors (this session only, your saved ones stay)
set -gx LS_COLORS (sh -c '. ~/.local/share/rogers/rogers-env.sh; printf %s "$LS_COLORS"')
set -gx GREP_COLORS 'mt=1;38;2;226;76;89:fn=38;2;220;38;53:ln=38;2;76;120;195:bn=38;2;76;120;195:se=38;2;56;97;169'
set -q SUDO_PROMPT; or set -gx SUDO_PROMPT (printf '\e[38;2;228;90;101m★ Permission to proceed? Password for %%p: \e[0m')
set -gx LESS_TERMCAP_mb (printf '\e[1;38;2;226;76;89m'); set -gx LESS_TERMCAP_md (printf '\e[1;38;2;226;76;89m'); set -gx LESS_TERMCAP_me (printf '\e[0m')
set -gx LESS_TERMCAP_so (printf '\e[38;2;6;9;14;48;2;220;38;53m'); set -gx LESS_TERMCAP_se (printf '\e[0m')
set -gx LESS_TERMCAP_us (printf '\e[4;38;2;220;201;163m'); set -gx LESS_TERMCAP_ue (printf '\e[0m')
string match -q '*e24c59*' -- "$FZF_DEFAULT_OPTS"; or set -gx FZF_DEFAULT_OPTS "$FZF_DEFAULT_OPTS --color=bg:-1,fg:#d6cfbf,hl:#e24c59,fg+:#e4d6b9,bg+:#1c2d4a,hl+:#e45a65,info:#dc2635,prompt:#e24c59,pointer:#e24c59,marker:#e55e69,spinner:#4c78c3,header:#5881c7,border:#3861a9"
set -g fish_color_command e24c59; set -g fish_color_keyword dc2635; set -g fish_color_quote e45a65
set -g fish_color_redirection e55e69; set -g fish_color_end 4c78c3; set -g fish_color_error a0906a --underline
set -g fish_color_param d6cfbf; set -g fish_color_option e55e69; set -g fish_color_comment 4262a1
set -g fish_color_operator dcc9a3; set -g fish_color_escape dcc9a3; set -g fish_color_autosuggestion 4262a1
set -g fish_color_valid_path --underline; set -g fish_color_cwd dcc9a3; set -g fish_color_user e24c59
set -g fish_color_host dc2635; set -g fish_color_search_match --background=881119; set -g fish_color_selection --background=3861a9
set -g fish_pager_color_prefix e24c59; set -g fish_pager_color_completion d6cfbf; set -g fish_pager_color_description 5778bb
set -g fish_color_status e45a65

# unknown command: Rogers's line, then fish's / Ubuntu's own handler
functions -q __rogers_orig_cnf; or functions -q fish_command_not_found; and functions -c fish_command_not_found __rogers_orig_cnf
function fish_command_not_found
    __rogers_on; and isatty stderr; and rogers react notfound $argv[1]
    functions -q __rogers_orig_cnf; and __rogers_orig_cnf $argv; or printf '%s: command not found\n' $argv[1] >&2
end
function __rogers_preexec --on-event fish_preexec
    __rogers_on; and isatty stdout; or return
    string match -qr '^(git push|ssh |kubectl delete|rm -rf|rm -fr)' -- $argv[1]; and rogers react pre $argv[1]
end
function __rogers_postexec --on-event fish_postexec
    set -l rc $status
    __rogers_on; and isatty stdout; or return
    if test $rc -ge 2; and not contains $rc 127 130 141 148
        rogers react fail $rc (math -s0 $CMD_DURATION / 1000) $argv[1]
    else if test $rc -eq 0; and test "$CMD_DURATION" -ge 15000
        rogers react done (math -s0 $CMD_DURATION / 1000) $argv[1]
    else if test $rc -ne 0; and test $rc -ne 130; and test "$CMD_DURATION" -ge 60000
        rogers react fail $rc (math -s0 $CMD_DURATION / 1000) $argv[1]
    end
end

test -r ~/.local/share/rogers/completion/rogers.fish; and source ~/.local/share/rogers/completion/rogers.fish      # Tab completion

# the banner replaces fish's greeting
set -g fish_greeting
test "$ROGERS_BANNER" != 0; and isatty stdout; and rogers banner
# closing motion
function __rogers_bye --on-event fish_exit; __rogers_on; and isatty stdout; and rogers farewell; end
