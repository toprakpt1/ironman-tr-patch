#!/usr/bin/env bash
# Revert the Turkish patch: restore every *.win.orig backup and remove leftovers.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(dirname "$HERE")"
cd "$HERE"

count=0
while IFS= read -r -d '' orig; do
  mv -f "$orig" "${orig%.orig}"
  count=$((count + 1))
done < <(find "$ROOT/ironman" -type f -name '*.win.orig' -print0)

# Remove any generated tr/ language folders from the earlier TR experiment.
find "$ROOT/ironman" -mindepth 2 -maxdepth 2 -type d -name tr -exec rm -rf {} + 2>/dev/null || true

echo "Restored $count original .win files."
echo "Turkish patch removed."