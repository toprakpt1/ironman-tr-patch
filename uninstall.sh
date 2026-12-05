#!/usr/bin/env bash
# Revert the Turkish patch back to English.
#
# restore.py puts the exact original *.win.orig files back (and only falls back
# to reversing the translation map for files without a backup).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
python3 restore.py
echo "To re-apply Turkish: ./install.sh"
