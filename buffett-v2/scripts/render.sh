#!/usr/bin/env bash
# Render buffett-v2 with motion blur and the reel's finish (from this folder):  bash scripts/render.sh renders/buffett_v2.mp4
#   1. rebuild the scene from remotion-video/src/BuffettV2 with SAMPLES renders per frame across a 180-degree shutter
#   2. render it with HyperFrames (the voiceover comes from index.html)
#   3. remotion-video/scripts/buffett2/finish_hf.py: highlight shoulder, halation and 24p grain on every frame, the same
#      finish as the Remotion render (remotion-video/scripts/buffett2/render_v2.py)
set -euo pipefail
out="${1:-renders/buffett_v2.mp4}"
here="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$(dirname "$out")"
out="$(cd "$(dirname "$out")" && pwd)/$(basename "$out")"
raw="${out%.mp4}_raw.mp4"
(cd "$here/../remotion-video" && SAMPLES="${SAMPLES:-3}" node scripts/buffett2/hf/build_hf.mjs "$here")
(cd "$here" && npx hyperframes render --quality delivery -o "$raw")
(cd "$here/../remotion-video" && python3 -I scripts/buffett2/finish_hf.py "$raw" "$out")
rm -f "$raw"
