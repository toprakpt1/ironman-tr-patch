#!/usr/bin/env bash
# Install the Turkish text patch.
#
# The retail engine rejects an unknown TR language code (it shows
# "file not found"), so the patch overwrites the English language files and
# keeps the originals next to them as *.orig.
#
#   ./install.sh           # full patch (default)
#   ./install.sh --safe    # skip strings whose Turkish text is longer than the English
#   ./install.sh --smoke   # only gamemenu + lvloader + mn_main
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
cd "$HERE"

TR="translations.json"
MODE="full"
WORLDS=""
SKIP=""
for arg in "$@"; do
  case "$arg" in
    --full)  TR="translations.json"; MODE="full" ;;
    --smoke) WORLDS="--worlds gamemenu,lvloader,mn_main" ;;
    --safe)  TR="translations_safe.json"; MODE="safe"; SKIP="--skip-longer" ;;
    *) echo "Unknown arg: $arg" >&2; exit 2 ;;
  esac
done

if [[ ! -f "$TR" ]]; then
  echo "Missing $TR, falling back to translations.json" >&2
  TR="translations.json"
fi

echo "== Applying Turkish patch ($MODE) =="
python3 apply.py --target en --backup $WORLDS $SKIP --translations "$TR"

echo
echo "Done. Launch the game normally (GameLauncher.exe or IronMan.exe)."
echo "English is now Turkish ($MODE). Originals are kept as *.win.orig"
echo "To revert: ./uninstall.sh"
