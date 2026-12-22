# Rogers overrides for Powerlevel10k - sourced after ~/.p10k.zsh
# Force every segment color to the Rogers colors first, so no stock red/yellow/blue is left.
for _p in ${(M)${(k)parameters}:#POWERLEVEL9K_*FOREGROUND}; do typeset -g $_p='#e45a65'; done
for _p in ${(M)${(k)parameters}:#POWERLEVEL9K_*BACKGROUND}; do typeset -g $_p='#1c2d4a'; done
unset _p

typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND='#dcc9a3'
typeset -g POWERLEVEL9K_DIR_FOREGROUND='#e45a65'
typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND='#dcc9a3'
typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND='#4c78c3'
typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND='#e55e69'
typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND='#dcc9a3'
typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND='#dc2635'
typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#e45a65'
typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#e24c59'
typeset -g POWERLEVEL9K_STATUS_ERROR_FOREGROUND='#e24c59'
typeset -g POWERLEVEL9K_KUBECONTEXT_DEFAULT_FOREGROUND='#5778bb'
typeset -g POWERLEVEL9K_TIME_FOREGROUND='#5c7cbd'
(( ${+functions[p10k]} )) && p10k reload 2>/dev/null
