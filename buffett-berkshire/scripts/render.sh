#!/usr/bin/env bash
# Final render with true motion blur (from buffett-berkshire/):  bash scripts/render.sh [out.mp4]
# Four HyperFrames passes at 240 fps, each offset by j/960 s (the render-only timeOffset variable); per pass the
# 240 fps frames 4n and 4n+1 are averaged (tmix of 2, picked at 4n+1) and the four passes mixed: 8 samples across the
# first half of every 1/60 s frame (a 180-degree shutter). Cuts, words and pictures change on the 1/60 grid, so no
# sample ever straddles them. Then the sound is muxed (assets/mix.wav: the voice without the music, plus the clicks
# from scripts/mix_sfx.py): 227 frames, 35.000-38.783 of the user's video.
# WORK=<dir> keeps the passes between runs (a pass already there is not rendered again).
set -euo pipefail
OUT="${1:-renders/berkshire_60fps.mp4}"
WORK="${WORK:-$(mktemp -d)}"
mkdir -p "$(dirname "$OUT")" "$WORK"
for j in 0 1 2 3; do
  [ -s "$WORK/p$j.mp4" ] && continue
  off=$(python3 -c "print($j/960)")
  npx --yes hyperframes@0.10.15 render --fps 240 --crf 8 --page-motion-blur off \
    --variables "{\"timeOffset\": $off}" -o "$WORK/p$j.mp4" --quiet
done
ffmpeg -v error -y -i "$WORK/p0.mp4" -i "$WORK/p1.mp4" -i "$WORK/p2.mp4" -i "$WORK/p3.mp4" -i assets/mix.wav -filter_complex "\
[0:v]tmix=frames=2,select='eq(mod(n\,4)\,1)',setpts=N/(60*TB)[a];\
[1:v]tmix=frames=2,select='eq(mod(n\,4)\,1)',setpts=N/(60*TB)[b];\
[2:v]tmix=frames=2,select='eq(mod(n\,4)\,1)',setpts=N/(60*TB)[c];\
[3:v]tmix=frames=2,select='eq(mod(n\,4)\,1)',setpts=N/(60*TB)[d];\
[a][b][c][d]mix=inputs=4,fps=60,format=yuv420p[v]" \
  -map "[v]" -map 4:a -frames:v 227 -c:v libx264 -preset slow -crf 12 -pix_fmt yuv420p -r 60 \
  -c:a aac -b:a 320k -ar 48000 -movflags +faststart -t 3.78333 "$OUT"
echo "wrote $OUT"
