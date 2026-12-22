# Thor overrides for Powerlevel10k - sourced after ~/.p10k.zsh
# Force every segment color to the Thor colors first, so no stock red/yellow/blue is left.
for _p in ${(M)${(k)parameters}:#POWERLEVEL9K_*FOREGROUND}; do typeset -g $_p='#4ea4f0'; done
for _p in ${(M)${(k)parameters}:#POWERLEVEL9K_*BACKGROUND}; do typeset -g $_p='#1c2e4a'; done
unset _p

typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND='#9dbde2'
typeset -g POWERLEVEL9K_DIR_FOREGROUND='#4ea4f0'
typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND='#9dbde2'
typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND='#4c7cc3'
typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND='#53a7f0'
typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND='#9dbde2'
typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND='#3a9aee'
typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#4ea4f0'
typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#409dee'
typeset -g POWERLEVEL9K_STATUS_ERROR_FOREGROUND='#409dee'
typeset -g POWERLEVEL9K_KUBECONTEXT_DEFAULT_FOREGROUND='#6a7da8'
typeset -g POWERLEVEL9K_TIME_FOREGROUND='#6f80aa'
(( ${+functions[p10k]} )) && p10k reload 2>/dev/null
