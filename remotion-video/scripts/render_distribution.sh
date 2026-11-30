#!/usr/bin/env bash
# Final render of AshtonDistribution with clean motion blur on every frame:
#  every frame is the average of exact sub-frames (8, or 16 on fast moves) across a centred 216-degree shutter,
#  averaged in 16-bit by ffmpeg (stacking samples in the browser tints flat paper), then encoded with the VO.
# Usage (from remotion-video/): bash scripts/render_distribution.sh [out.mp4]
# Env:
#   REMOTION_BROWSER  browser binary (optional)
#   WORKERS           parallel renderers (default 4)
#   KEEP=<dir>        keep sub-frames and averaged frames in <dir> (default: a temp dir, deleted at the end)
#   ONLY="a-b,c"      re-render only these frames; every other frame comes from KEEP/seq or, if missing there,
#                     from REUSE=<a previous render.mp4>
set -euo pipefail
OUT="${1:-out/ashton_distribution_1920x1080.mp4}"
WORK="${KEEP:-$(mktemp -d)}"
mkdir -p "$WORK/sub" "$WORK/seq"
SERVE="$(node scripts/bundle.mjs | tail -1)"
JOBS="$(ONLY="${ONLY:-}" node -e '
const fast=[[56,72],[106,134],[157,168],[204,222],[296,345]];
const only=(process.env.ONLY||"").split(",").filter(Boolean).map(r=>r.split("-").map(Number)).map(([a,b])=>[a,b===undefined?a:b]);
const o=[];
for(let f=0;f<353;f++){
  if(only.length&&!only.some(([a,b])=>f>=a&&f<=b))continue;
  o.push(f+":"+(fast.some(([a,b])=>f>=a&&f<b)?16:8));
}
console.log(o.join(","));')"
IFS=',' read -ra J <<< "$JOBS"
# frames being re-rendered: drop their old sub-frames and averages (subframes.mjs skips files that exist)
for item in "${J[@]}"; do ff=$(printf "%03d" "${item%%:*}"); rm -f "$WORK/sub/f${ff}_s"*.png "$WORK/seq/f${ff}.png"; done
N=${#J[@]}; W=${WORKERS:-4}; PIDS=()
for ((w = 0; w < W; w++)); do
  L=""; for ((i = w; i < N; i += W)); do L="$L${J[$i]},"; done
  [ -n "$L" ] || continue
  node scripts/subframes.mjs "$WORK/sub" "$L" "$SERVE" 0.6 > "$WORK/worker$w.log" 2>&1 &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p"; done
for item in "${J[@]}"; do
  f=${item%%:*}; n=${item##*:}; ff=$(printf "%03d" "$f")
  ffmpeg -v error -y -framerate "$n" -i "$WORK/sub/f${ff}_s%02d.png" -vf "format=rgb48le,tmix=frames=$n,select='eq(n\,$((n - 1)))',format=rgb24" -frames:v 1 -update 1 "$WORK/seq/f${ff}.png"
  rm -f "$WORK/sub/f${ff}_s"*.png
done
# fill frames that were not re-rendered from the previous render
if [ -n "${REUSE:-}" ]; then
  mkdir -p "$WORK/reuse"
  ffmpeg -v error -y -i "$REUSE" -start_number 0 "$WORK/reuse/f%03d.png"
  for ((f = 0; f < 353; f++)); do
    ff=$(printf "%03d" "$f"); [ -f "$WORK/seq/f$ff.png" ] || cp "$WORK/reuse/f$ff.png" "$WORK/seq/f$ff.png"
  done
  rm -rf "$WORK/reuse"
fi
MISSING=0; for ((f = 0; f < 353; f++)); do [ -f "$WORK/seq/f$(printf "%03d" "$f").png" ] || MISSING=$((MISSING + 1)); done
if [ "$MISSING" -gt 0 ]; then echo "missing $MISSING frames in $WORK/seq (set REUSE or render them)" >&2; exit 1; fi
mkdir -p "$(dirname "$OUT")"
ffmpeg -v error -y -framerate 30 -i "$WORK/seq/f%03d.png" -i public/dist/vo.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 15 -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -movflags +faststart -shortest "$OUT"
[ -n "${KEEP:-}" ] || rm -rf "$WORK"
echo "wrote $OUT"
