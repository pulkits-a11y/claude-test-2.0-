#!/bin/bash
# Renders the opening at 1920x1080, 60 fps, with assets/mix.wav (AAC 320k). The motion blur is drawn inside the canvas, so one
# pass is enough. It renders in three parts (about 4 minutes each on 4 cores), then joins them without re-encoding.
# usage: bash scripts/render.sh [out.mp4] [parts]     parts: which of "1 2 3" to render again (default: all; "" only joins)
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:-renders/kanye_open_1080p60.mp4}; PARTS=${2-1 2 3}; T=renders/parts; A=(0 4.7 9.4 14.1)
mkdir -p "$(dirname "$OUT")" "$T"
for p in $PARTS; do
  npx --yes hyperframes@0.10.15 render --fps 60 --crf 12 --page-motion-blur off --start "${A[p-1]}" --end "${A[p]}" -o "$T/$p.mp4" --quiet 2>&1 | grep -v "ReadPixels" || true
  test -s "$T/$p.mp4"
done
# the parts carry their own bit of sound, a few ms longer than the picture: joined without it, so the frames stay evenly spaced
for p in 1 2 3; do [ -s "$T/$p.mp4" ] || { echo "part $p is not rendered yet"; exit 0; }; ffmpeg -v error -y -i "$T/$p.mp4" -map 0:v -c copy "$T/v$p.mp4"; done
printf "file 'v%s.mp4'\n" 1 2 3 > "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -i assets/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt:format=duration,size -of default=nw=1 "$OUT"
