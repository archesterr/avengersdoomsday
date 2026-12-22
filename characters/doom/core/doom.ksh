# Doom for ksh93 and mksh. ~/.kshrc / ~/.mkshrc source this.
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/doom/doom-env.sh
trap '[ -t 1 ] && doom farewell' EXIT
[ "${DOOM_BANNER:-1}" != 0 ] && [ -t 1 ] && doom banner
