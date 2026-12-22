# Doom overrides for Powerlevel10k - sourced after ~/.p10k.zsh
# Force every segment color to the Doom greens first, so no stock red/yellow/blue is left.
for _p in ${(M)${(k)parameters}:#POWERLEVEL9K_*FOREGROUND}; do typeset -g $_p='#6fcf97'; done
for _p in ${(M)${(k)parameters}:#POWERLEVEL9K_*BACKGROUND}; do typeset -g $_p='#10201a'; done
unset _p

typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND='#9fe0b8'
typeset -g POWERLEVEL9K_DIR_FOREGROUND='#6fcf97'
typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND='#9fe0b8'
typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND='#3f8a5c'
typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND='#7fc4ad'
typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND='#9fe0b8'
typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND='#5fa37a'
typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#6fcf97'
typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_{VIINS,VICMD,VIVIS,VIOWR}_FOREGROUND='#4ee08f'
typeset -g POWERLEVEL9K_STATUS_ERROR_FOREGROUND='#4ee08f'
typeset -g POWERLEVEL9K_KUBECONTEXT_DEFAULT_FOREGROUND='#5f8a80'
typeset -g POWERLEVEL9K_TIME_FOREGROUND='#6f817a'
(( ${+functions[p10k]} )) && p10k reload 2>/dev/null
