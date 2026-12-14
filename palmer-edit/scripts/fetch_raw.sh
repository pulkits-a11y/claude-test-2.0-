#!/usr/bin/env bash
# Download every raw clip and photo listed in sources.tsv from the shared Drive folder.
# Run from palmer-edit/: bash scripts/fetch_raw.sh   (skips files already present)
set -euo pipefail
cd "$(dirname "$0")/.."
grep -v '^#' sources.tsv | while IFS=$'\t' read -r id path; do
  [ -s "$path" ] && continue
  mkdir -p "$(dirname "$path")"
  printf '%s\t%s\n' "$id" "$path"
done | xargs -P4 -d '\n' -n1 sh -c '
  id=$(printf "%s" "$0" | cut -f1); out=$(printf "%s" "$0" | cut -f2)
  curl -sS -L --retry 3 -o "$out" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && echo "ok  $out"'
