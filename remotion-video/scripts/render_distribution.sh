#!/usr/bin/env bash
# Final render of AshtonDistribution with clean motion blur:
#  1. render every frame once, no blur (crisp, no 8-bit stacking tint)
#  2. for the fast frames (whip, paper drops, zoom-cut, plunge, falling cards) render 16 exact sub-frames each
#  3. average them in full precision (ffmpeg tmix) over the single render
#  4. encode H.264 with the VO
# Usage (from remotion-video/): bash scripts/render_distribution.sh [out.mp4]
set -euo pipefail
OUT="${1:-out/ashton_distribution_1920x1080.mp4}"
WORK="$(mktemp -d)"
BROWSER_ARGS=()
if [ -n "${REMOTION_BROWSER:-}" ]; then BROWSER_ARGS=(--browser-executable="$REMOTION_BROWSER"); fi
SERVE="$(node scripts/bundle.mjs | tail -1)"
npx remotion render "$SERVE" AshtonDistribution "$WORK/seq" --sequence --image-format=png --props='{"samples":1}' --concurrency=3 "${BROWSER_ARGS[@]}" --log=error
FAST="$(node -e 'const r=[[106,134],[157,168],[296,343]];const o=[];for(const[a,b]of r)for(let f=a;f<b;f++)o.push(f);console.log(o.join(","))')"
IFS=',' read -ra FR <<< "$FAST"
N=${#FR[@]}; W=3; PARTS=()
for ((w = 0; w < W; w++)); do
  L=""; for ((i = w; i < N; i += W)); do L="$L${FR[$i]},"; done
  node scripts/subframes.mjs "$WORK/sub" "$L" "$SERVE" > "$WORK/worker$w.log" 2>&1 &
  PARTS+=($!)
done
for p in "${PARTS[@]}"; do wait "$p"; done
for f in "${FR[@]}"; do
  ff=$(printf "%03d" "$f")
  tgt=$(ls "$WORK/seq" | grep -E "(^|[^0-9])0*${f}\.png$" | head -1)
  ffmpeg -v error -y -framerate 16 -i "$WORK/sub/f${ff}_s%02d.png" -vf "format=rgb48le,tmix=frames=16,select='eq(n\,15)',format=rgb24" -frames:v 1 -update 1 "$WORK/seq/$tgt"
done
mkdir -p "$(dirname "$OUT")"
PAT=$(ls "$WORK/seq" | head -1 | sed -E 's/[0-9]+\.png$//'); DIG=$(ls "$WORK/seq" | head -1 | sed -E "s/^$PAT([0-9]+)\.png$/\1/" | wc -c); DIG=$((DIG - 1))
ffmpeg -v error -y -framerate 30 -i "$WORK/seq/${PAT}%0${DIG}d.png" -i public/dist/vo.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$OUT"
rm -rf "$WORK"
echo "wrote $OUT"
