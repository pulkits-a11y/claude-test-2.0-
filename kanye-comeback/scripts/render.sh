#!/bin/bash
# Renders the piece: 1920x1080, 60 fps, 16.667 s, with assets/mix.wav (AAC 320k). The picture changes 24 times a second, so HyperFrames
# draws each of the 400 pictures once (renders/frames/NNN.png) and the encode holds them on the 60 fps grid (2 and 3 frames in turn).
# The blurs are drawn inside the canvas. About 2 minutes for each hundred pictures on 4 cores.
# usage: bash scripts/render.sh                draws everything, then encodes
#        bash scripts/render.sh 241-279        draws pictures 241 to 278 again, then encodes; every other picture stays as it is
#        bash scripts/render.sh sound          only puts assets/mix.wav under the finished picture (seconds)
#        bash scripts/render.sh none           only encodes        (ENCODE=0 in front: only draws)
set -euo pipefail
cd "$(dirname "$0")/.."; export NODE_USE_ENV_PROXY=1; OUT=renders/kanye_comeback_1080p60.mp4; F=renders/frames; mkdir -p "$F"
if [ "${1:-}" = sound ]; then   # new sound under the finished picture, which is copied as it is
  ffmpeg -v error -y -i "$OUT" -i assets/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t 16.666667 -movflags +faststart renders/tmp.mp4; mv renders/tmp.mp4 "$OUT"; exit 0
fi
[ $# = 0 ] && set -- 0-100 100-200 200-300 300-400
draw() {
  r=$1; a=${r%-*}; b=${r#*-}; T=$(mktemp -d renders/part.XXXX)
  npx --yes hyperframes@0.10.15 render --fps 24 --format png-sequence --page-motion-blur off --start "$(awk "BEGIN{printf \"%.6f\", $a/24}")" --end "$(awk "BEGIN{printf \"%.6f\", $b/24}")" -o "$T/f" --quiet > "$T/log" 2>&1 || true
  N=$(find "$T/f" -name "*.png" 2>/dev/null | wc -l); [ "$N" = $((b - a)) ] || { echo "$N pictures instead of $((b - a)) in $r"; tail -5 "$T/log"; return 1; }
  k=$a; for p in $(find "$T/f" -name "*.png" | sort); do mv "$p" "renders/frames/$(printf %03d $k).png"; k=$((k + 1)); done; rm -rf "$T"; echo "$r drawn"
}
export -f draw; printf '%s\n' "$@" | { grep -v none || true; } | xargs -r -P 2 -I{} bash -euo pipefail -c 'draw {}'   # two at a time
[ "${ENCODE:-1}" = 0 ] && exit 0
N=$(ls "$F" | wc -l); [ "$N" = 400 ] || { echo "$N of 400 pictures so far"; exit 0; }
ffmpeg -v error -y -framerate 24 -start_number 0 -i "$F/%03d.png" -i assets/mix.wav -vf "fps=60,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 14 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -t 16.666667 -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt:format=duration,size -of default=nw=1 "$OUT"
