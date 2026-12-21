#!/usr/bin/env bash
# Applies the desktop part and the apps part. Safe to run again.
set -euo pipefail
cd "$(dirname "$0")"
bash ./apply-doom.sh
bash ./apply-doom-apps.sh
