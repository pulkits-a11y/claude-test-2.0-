#!/usr/bin/env bash
# Download every file listed in sources.tsv from the user's "Kanye west" Drive folder (shared by link).
# Run from kanye-edit/: bash scripts/fetch_raw.sh   (skips files already present; 4 at a time)
set -euo pipefail
cd "$(dirname "$0")/.."
grep -v '^#' sources.tsv | while IFS=$'\t' read -r id path _title; do
  [ -s "$path" ] && continue
  mkdir -p "$(dirname "$path")"
  printf '%s\t%s\n' "$id" "$path"
done | xargs -P4 -d '\n' -n1 sh -c '
  id=$(printf "%s" "$0" | cut -f1); out=$(printf "%s" "$0" | cut -f2)
  curl -sS -L --retry 3 -o "$out.part" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && mv "$out.part" "$out" && echo "ok  $out"'
