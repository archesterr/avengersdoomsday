# Rogers for ksh93 and mksh. ~/.kshrc / ~/.mkshrc source this.
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/rogers/rogers-env.sh
trap '[ -t 1 ] && rogers farewell' EXIT
[ "${ROGERS_BANNER:-1}" != 0 ] && [ -t 1 ] && rogers banner
