#!/usr/bin/env bash
# Render PalmerTitles / PalmerStark with clean motion blur: each frame is the 16-bit average of exact sub-frames
# across a centred 216-degree shutter (16 samples on the whips, 4-8 on the montage and the transformation, 1 on holds).
# Usage (from remotion-video/): COMP=PalmerTitles bash scripts/render_palmer.sh out.mp4
# Env: COMP (PalmerTitles|PalmerStark|PalmerStarkShort|PalmerShort), WORKERS (default 3), KEEP=<dir> keep averaged frames,
#      N=<frames> (default 1025), PLAN='[[from,to,samples],...]' samples per frame range (default: the long version's plan),
#      ONLY="a-b,c" render only these frames (others from KEEP/seq), POST="<ffmpeg filter>" extra filter at encode,
#      AUDIO=<file> optional sound track.
set -euo pipefail
OUT="${1:-out/palmer.mp4}"
COMP="${COMP:-PalmerTitles}"
N="${N:-1025}"
WORK="${KEEP:-$(mktemp -d)}"
mkdir -p "$WORK/sub" "$WORK/seq"
SERVE="$(node scripts/bundle.mjs | tail -1)"
JOBS="$(ONLY="${ONLY:-}" PLAN="${PLAN:-}" N=$N node -e '
const N=+process.env.N;
// [from, to, samples]: whips (and a frame either side), the montage zoom, the transformation pull-back
const plan=process.env.PLAN?JSON.parse(process.env.PLAN):[[45,53,16],[77,85,16],[118,126,16],[185,196,16],[258,269,16],[321,329,16],[359,365,16],[381,389,16],
  [443,449,16],[505,510,16],[542,546,16],[561,571,16],[606,611,16],[627,633,16],[670,674,16],[694,746,4],
  [746,753,16],[805,813,16],[869,880,16],[880,899,8],[900,911,2]];
const only=(process.env.ONLY||"").split(",").filter(Boolean).map(r=>r.split("-").map(Number)).map(([a,b])=>[a,b===undefined?a:b]);
const o=[];
for(let f=0;f<N;f++){
  if(only.length&&!only.some(([a,b])=>f>=a&&f<=b))continue;
  const p=plan.find(([a,b])=>f>=a&&f<b);
  o.push(f+":"+(p?p[2]:1));
}
console.log(o.join(","));')"
IFS=',' read -ra J <<< "$JOBS"
for item in "${J[@]}"; do f="${item%%:*}"; rm -f "$WORK/sub/f$(printf "%03d" "$f")_s"*.png "$WORK/seq/f$(printf "%04d" "$f").png"; done
NJ=${#J[@]}; W=${WORKERS:-3}; PIDS=()
# interleave heavy and light frames across workers
for ((w = 0; w < W; w++)); do
  L=""; for ((i = w; i < NJ; i += W)); do L="$L${J[$i]},"; done
  [ -n "$L" ] || continue
  COMP="$COMP" node scripts/subframes.mjs "$WORK/sub" "$L" "$SERVE" 0.6 > "$WORK/worker$w.log" 2>&1 &
  PIDS+=($!)
done
for p in "${PIDS[@]}"; do wait "$p"; done
for item in "${J[@]}"; do
  f=${item%%:*}; n=${item##*:}; ff=$(printf "%04d" "$f"); f3=$(printf "%03d" "$f")
  src="$WORK/sub/f${f3}_s%02d.png"
  if [ "$n" -eq 1 ]; then
    mv "$WORK/sub/f${f3}_s00.png" "$WORK/seq/f${ff}.png"
  else
    ffmpeg -v error -y -framerate "$n" -i "$src" -vf "format=rgb48le,tmix=frames=$n,select='eq(n\,$((n - 1)))',format=rgb24" -frames:v 1 -update 1 "$WORK/seq/f${ff}.png"
    rm -f "$WORK/sub/f${f3}_s"*.png
  fi
done
MISSING=0; for ((f = 0; f < N; f++)); do [ -f "$WORK/seq/f$(printf "%04d" "$f").png" ] || MISSING=$((MISSING + 1)); done
if [ "$MISSING" -gt 0 ] && [ -n "${ONLY:-}" ]; then echo "partial render: $MISSING frames not in $WORK/seq"; [ -n "${KEEP:-}" ] || rm -rf "$WORK"; exit 0; fi
mkdir -p "$(dirname "$OUT")"
# POST runs on planar RGB: a blend filter run on YUV also blends the chroma planes and tints the frame purple.
# The RGB -> YUV step is BT.709 and the file is tagged so, as players assume for HD.
YUV="scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
VF="$YUV"; [ -n "${POST:-}" ] && VF="format=gbrp,$POST,$YUV"
TAGS=(-colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv)
if [ -n "${AUDIO:-}" ]; then
  ffmpeg -v error -y -framerate 30 -i "$WORK/seq/f%04d.png" -i "$AUDIO" -map 0:v -map 1:a -vf "$VF" -c:v libx264 -preset slow -crf 15 "${TAGS[@]}" -c:a aac -b:a 320k -movflags +faststart -shortest "$OUT"
else
  ffmpeg -v error -y -framerate 30 -i "$WORK/seq/f%04d.png" -vf "$VF" -c:v libx264 -preset slow -crf 15 "${TAGS[@]}" -movflags +faststart "$OUT"
fi
[ -n "${KEEP:-}" ] || rm -rf "$WORK"
echo "wrote $OUT"
