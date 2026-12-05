#!/usr/bin/env bash
# Revert the Turkish patch back to English.
#
# The *.win.orig backups created by install.sh are the exact original files, so
# they are restored first. Only files without a backup are reverted by
# reversing translations.json (deapply.py).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
cd "$HERE"

restored=0
missing=0
while IFS= read -r -d '' orig; do
  cp -p "$orig" "${orig%.orig}"
  restored=$((restored + 1))
done < <(find "$ROOT/ironman" -path '*/en/*.win.orig' -print0)

while IFS= read -r -d '' live; do
  if [[ ! -f "$live.orig" ]]; then
    missing=$((missing + 1))
  fi
done < <(find "$ROOT/ironman" -path '*/en/*.win' -print0)

echo "Restored $restored files from *.win.orig"
if [[ $missing -gt 0 ]]; then
  echo "No backup for $missing file(s); reversing the translation map instead."
  python3 deapply.py
fi

echo "Game text is back to English. Run ./install.sh to re-apply Turkish."
