#!/usr/bin/env bash
# Final render of AshtonDistribution with clean motion blur on every frame:
#  every frame is the average of exact sub-frames (8, or 16 on fast moves) across a centred 216-degree shutter,
#  averaged in 16-bit by ffmpeg (stacking samples in the browser tints flat paper), then encoded with the VO.
# Usage (from remotion-video/): bash scripts/render_distribution.sh [out.mp4]   (env REMOTION_BROWSER optional)
set -euo pipefail
OUT="${1:-out/ashton_distribution_1920x1080.mp4}"
WORK="$(mktemp -d)"
SERVE="$(node scripts/bundle.mjs | tail -1)"
JOBS="$(node -e '
const fast=[[56,72],[106,134],[157,168],[204,222],[296,345]];
const o=[];for(let f=0;f<353;f++){o.push(f+":"+(fast.some(([a,b])=>f>=a&&f<b)?16:8));}console.log(o.join(","));')"
IFS=',' read -ra J <<< "$JOBS"
N=${#J[@]}; W=${WORKERS:-4}; PIDS=()
for ((w = 0; w < W; w++)); do
  L=""; for ((i = w; i < N; i += W)); do L="$L${J[$i]},"; done
  node scripts/subframes.mjs "$WORK/sub" "$L" "$SERVE" 0.6 > "$WORK/worker$w.log" 2>&1 &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p"; done
mkdir -p "$WORK/seq"
for item in "${J[@]}"; do
  f=${item%%:*}; n=${item##*:}; ff=$(printf "%03d" "$f")
  ffmpeg -v error -y -framerate "$n" -i "$WORK/sub/f${ff}_s%02d.png" -vf "format=rgb48le,tmix=frames=$n,select='eq(n\,$((n - 1)))',format=rgb24" -frames:v 1 -update 1 "$WORK/seq/f${ff}.png"
done
mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -framerate 30 -i "$WORK/seq/f%03d.png" -i public/dist/vo.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$OUT"
rm -rf "$WORK"
echo "wrote $OUT"
