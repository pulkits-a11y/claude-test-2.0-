#!/bin/bash
# Renders the piece: 1920x1080, 60 fps, 7.917 s, with assets/mix.wav (AAC 320k). The picture changes 24 times a second, like the
# reel, so HyperFrames draws each of the 190 pictures once (PNG) and the encode holds them on the 60 fps grid (2 and 3 frames in
# turn). The blurs are drawn inside the canvas. About 4 minutes on 4 cores.   usage: bash scripts/render.sh [out.mp4]
set -euo pipefail
cd "$(dirname "$0")/.."
OUT=${1:-renders/kanye_yeezy_1080p60.mp4}; T=renders/frames
mkdir -p "$(dirname "$OUT")"; rm -rf "$T"
npx --yes hyperframes@0.10.15 render --fps 24 --format png-sequence --page-motion-blur off -o "$T" --quiet 2>&1 | grep -v ReadPixels || true
N=$(find "$T" -name "*.png" | wc -l); [ "$N" = 190 ] || { echo "$N pictures instead of 190"; exit 1; }
ffmpeg -v error -y -framerate 24 -pattern_type glob -i "$T/*.png" -i assets/mix.wav -vf "fps=60,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 12 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -t 7.916667 -movflags +faststart "$OUT"
rm -rf "$T"; ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt:format=duration,size -of default=nw=1 "$OUT"
