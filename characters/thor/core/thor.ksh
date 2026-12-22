# Thor for ksh93 and mksh. ~/.kshrc / ~/.mkshrc source this.
case $- in *i*) ;; *) return 0 ;; esac
. ~/.local/share/thor/thor-env.sh
trap '[ -t 1 ] && thor farewell' EXIT
[ "${THOR_BANNER:-1}" != 0 ] && [ -t 1 ] && thor banner
