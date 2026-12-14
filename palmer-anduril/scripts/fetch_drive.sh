#!/usr/bin/env bash
# Download the Drive files in sources.tsv into <dir> (skips files already there).
#   bash scripts/fetch_drive.sh <dir>
set -euo pipefail
cd "$(dirname "$0")/.."
out="$1"; mkdir -p "$out"
grep -v '^#' sources.tsv | while IFS=$'\t' read -r id name; do
  [ -s "$out/$name" ] && continue
  curl -sS -L --retry 3 -o "$out/$name" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && echo "ok  $name"
done
