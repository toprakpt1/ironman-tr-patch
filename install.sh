#!/usr/bin/env bash
# Install the Turkish text patch.
#
# The retail engine rejects an unknown TR language code (it shows
# "file not found"), so the patch overwrites the English language files and
# keeps the originals next to them as *.orig.
#
#   ./install.sh           # safe mode (default): skips strings longer than original
#   ./install.sh --full    # apply every translation (may be unstable)
#   ./install.sh --smoke   # only gamemenu + lvloader + mn_main (safe)
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
cd "$HERE"

TR="translations_safe.json"
MODE="safe"
WORLDS=""
for arg in "$@"; do
  case "$arg" in
    --full)  TR="translations.json"; MODE="full" ;;
    --smoke) WORLDS="--worlds gamemenu,lvloader,mn_main" ;;
    --safe)  TR="translations_safe.json"; MODE="safe" ;;
    *) echo "Unknown arg: $arg" >&2; exit 2 ;;
  esac
done

if [[ ! -f "$TR" ]]; then
  echo "Missing $TR, falling back to translations.json" >&2
  TR="translations.json"
fi

echo "== Applying Turkish patch ($MODE) =="
python3 apply.py --target en --backup $WORLDS --translations "$TR"

echo
echo "Done. Launch the game normally (GameLauncher.exe or IronMan.exe)."
echo "English is now Turkish ($MODE). Originals are kept as *.win.orig"
echo "To revert: ./uninstall.sh"
