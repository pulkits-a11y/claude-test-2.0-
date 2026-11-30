#!/usr/bin/env bash
# Final render with true motion blur matched to the reference (180-degree shutter, 16 samples per frame).
# Renders 4 passes at 240 fps, each offset by 1/960 s (render-only `timeOffset` variable), then averages
# the 16 sub-frames inside a centred half-frame window per output frame and muxes the VO.
# Usage (from ashton-dots/):  bash scripts/render_blur.sh [out.mp4]
set -euo pipefail
OUT="${1:-renders/insider_trading_1080x1920.mp4}"
TMP="$(mktemp -d)"
mkdir -p "$(dirname "$OUT")"
for j in 0 1 2 3; do
  off=$(python3 -c "print($j/960)")
  npx --yes hyperframes@0.10.0 render --fps 240 --crf 10 --page-motion-blur off \
    --variables "{\"timeOffset\": $off}" -o "$TMP/p$j.mp4" --quiet
done
# per pass: frames 8k-2..8k+1 of the 240 fps stream (tmix of 4, picked at n = 8k+1); then mix the 4 passes
ffmpeg -v error -y -i "$TMP/p0.mp4" -i "$TMP/p1.mp4" -i "$TMP/p2.mp4" -i "$TMP/p3.mp4" -i assets/audio/vo_scene.wav -filter_complex "\
[0:v]tmix=frames=4,select='eq(mod(n\,8)\,1)',setpts=N/(30*TB)[a];\
[1:v]tmix=frames=4,select='eq(mod(n\,8)\,1)',setpts=N/(30*TB)[b];\
[2:v]tmix=frames=4,select='eq(mod(n\,8)\,1)',setpts=N/(30*TB)[c];\
[3:v]tmix=frames=4,select='eq(mod(n\,8)\,1)',setpts=N/(30*TB)[d];\
[a][b][c][d]mix=inputs=4,fps=30,format=yuv420p[v]" \
  -map "[v]" -map 4:a -c:v libx264 -preset slow -crf 14 -pix_fmt yuv420p -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 8 "$OUT"
rm -rf "$TMP"
echo "wrote $OUT"
