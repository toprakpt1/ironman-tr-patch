#!/usr/bin/env bash
# Install the Turkish text patch.
#
# The retail engine rejects an unknown TR language code (it shows
# "file not found"), so the patch overwrites the English language files and
# keeps the originals next to them as *.orig.
#
#   ./install.sh           # all 191 worlds
#   ./install.sh --smoke   # only gamemenu + lvloader + mn_main
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
cd "$HERE"

if [[ "${1:-}" == "--smoke" ]]; then
  echo "== Smoke test: gamemenu + lvloader + mn_main =="
  python3 apply.py --target en --backup --worlds gamemenu,lvloader,mn_main
else
  echo "== Applying full Turkish patch =="
  python3 apply.py --target en --backup
fi

echo
echo "Done. Launch the game normally (GameLauncher.exe or IronMan.exe)."
echo "English is now Turkish. Originals are kept as *.win.orig"
echo "To revert: ./uninstall.sh"