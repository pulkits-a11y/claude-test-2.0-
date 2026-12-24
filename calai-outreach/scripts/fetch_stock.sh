#!/bin/bash
# Downloads the creators' stock clips (Mixkit Stock Video Free License, 720p) listed in stock.tsv.   usage: bash scripts/fetch_stock.sh <dir>
set -euo pipefail
D=$1; mkdir -p "$D"; tail -n +2 "$(dirname "$0")/stock.tsv" | cut -f1 | xargs -P 6 -I{} sh -c '[ -s "$1/{}.mp4" ] || curl -sfL -A "Mozilla/5.0" -o "$1/{}.mp4" "https://assets.mixkit.co/videos/{}/{}-720.mp4"' _ "$D"
echo "$(ls "$D"/*.mp4 | wc -l) clips in $D"
