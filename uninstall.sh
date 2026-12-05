#!/usr/bin/env bash
# Revert the Turkish patch back to English by reversing translations.json.
# Works regardless of the state of the *.win.orig backups.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"
python3 deapply.py
echo "Game text is back to English. Run ./install.sh to re-apply Turkish."
