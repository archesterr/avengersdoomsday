# Doom for fish. Installed as ~/.config/fish/conf.d/doom.fish
# Off: `doom off` (reactions) / `doom anim off` (opening animation) / set -U DOOM_BANNER 0 (no banner).
status is-interactive; or exit
function doom; test -x ~/.local/share/doom/doom; or return 0; ~/.local/share/doom/doom $argv; end
function __doom_on; test -z "$DOOM_OFF"; and not test -e (set -q XDG_CONFIG_HOME; and echo $XDG_CONFIG_HOME; or echo ~/.config)/doom/off; end

# colors: ls, grep, man/less, fzf, sudo, and fish's own syntax colors (this session only, your saved ones stay)
set -gx LS_COLORS (sh -c '. ~/.local/share/doom/doom-env.sh; printf %s "$LS_COLORS"')
set -gx GREP_COLORS 'mt=1;38;2;78;224;143:fn=38;2;95;163;122:ln=38;2;63;138;92:bn=38;2;63;138;92:se=38;2;47;107;72'
set -q SUDO_PROMPT; or set -gx SUDO_PROMPT (printf '\e[38;2;111;207;151m✦ Bow before root. Password for %%p: \e[0m')
set -gx LESS_TERMCAP_mb (printf '\e[1;38;2;78;224;143m'); set -gx LESS_TERMCAP_md (printf '\e[1;38;2;78;224;143m'); set -gx LESS_TERMCAP_me (printf '\e[0m')
set -gx LESS_TERMCAP_so (printf '\e[38;2;7;12;9;48;2;95;163;122m'); set -gx LESS_TERMCAP_se (printf '\e[0m')
set -gx LESS_TERMCAP_us (printf '\e[4;38;2;159;224;184m'); set -gx LESS_TERMCAP_ue (printf '\e[0m')
string match -q '*4ee08f*' -- "$FZF_DEFAULT_OPTS"; or set -gx FZF_DEFAULT_OPTS "$FZF_DEFAULT_OPTS --color=bg:-1,fg:#b8c9bc,hl:#4ee08f,fg+:#bce1cb,bg+:#16241c,hl+:#6fcf97,info:#5fa37a,prompt:#4ee08f,pointer:#4ee08f,marker:#7fc4ad,spinner:#3f8a5c,header:#4f8a7a,border:#2f6b48"
set -g fish_color_command 4ee08f; set -g fish_color_keyword 5fa37a; set -g fish_color_quote 6fcf97
set -g fish_color_redirection 7fc4ad; set -g fish_color_end 3f8a5c; set -g fish_color_error 74968a --underline
set -g fish_color_param b8c9bc; set -g fish_color_option 7fc4ad; set -g fish_color_comment 4f6b5f
set -g fish_color_operator 9fe0b8; set -g fish_color_escape 9fe0b8; set -g fish_color_autosuggestion 4f6b5f
set -g fish_color_valid_path --underline; set -g fish_color_cwd 9fe0b8; set -g fish_color_user 4ee08f
set -g fish_color_host 5fa37a; set -g fish_color_search_match --background=16241c; set -g fish_color_selection --background=2f6b48
set -g fish_pager_color_prefix 4ee08f; set -g fish_pager_color_completion b8c9bc; set -g fish_pager_color_description 5f8a80
set -g fish_color_status 6fcf97

# unknown command: Doom's line, then fish's / Ubuntu's own handler
functions -q __doom_orig_cnf; or functions -q fish_command_not_found; and functions -c fish_command_not_found __doom_orig_cnf
function fish_command_not_found
    __doom_on; and isatty stderr; and doom react notfound $argv[1]
    functions -q __doom_orig_cnf; and __doom_orig_cnf $argv; or printf '%s: command not found\n' $argv[1] >&2
end
function __doom_preexec --on-event fish_preexec
    __doom_on; and isatty stdout; or return
    string match -qr '^(git push|ssh |kubectl delete|rm -rf|rm -fr)' -- $argv[1]; and doom react pre $argv[1]
end
function __doom_postexec --on-event fish_postexec
    set -l rc $status
    __doom_on; and isatty stdout; or return
    if test $rc -ge 2; and not contains $rc 127 130 141 148
        doom react fail $rc (math -s0 $CMD_DURATION / 1000) $argv[1]
    else if test $rc -eq 0; and test "$CMD_DURATION" -ge 15000
        doom react done (math -s0 $CMD_DURATION / 1000) $argv[1]
    else if test $rc -ne 0; and test $rc -ne 130; and test "$CMD_DURATION" -ge 60000
        doom react fail $rc (math -s0 $CMD_DURATION / 1000) $argv[1]
    end
end

test -r ~/.local/share/doom/completion/doom.fish; and source ~/.local/share/doom/completion/doom.fish      # Tab completion

# the banner replaces fish's greeting
set -g fish_greeting
test "$DOOM_BANNER" != 0; and isatty stdout; and doom banner
# closing motion
function __doom_bye --on-event fish_exit; __doom_on; and isatty stdout; and doom farewell; end
