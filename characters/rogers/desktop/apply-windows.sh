#!/usr/bin/env bash
# Windows open and close with Rogers' effects (motion.conf for GNOME, motion.kwin for KDE).
cd "$(dirname "$0")"; . ../../../lib.sh
exec bash "$KIT_ROOT/motion.sh" rogers "$PWD"
