# Stark for ksh93 and mksh. ~/.kshrc / ~/.mkshrc source this.
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/stark/stark-env.sh
trap '[ -t 1 ] && stark farewell' EXIT
[ "${STARK_BANNER:-1}" != 0 ] && [ -t 1 ] && stark banner
