#!/usr/bin/env bash
# Render the combined film (Palmer version, then the Tony Stark / Iron Man version) with HyperFrames,
# then add the reference's softness (14% glow + 1 px blur) in one ffmpeg pass.
# Motion blur is authored inside each scene (whips average up to 8 sub-frame copies), so one render pass is enough.
# Usage (from palmer-titles/): bash scripts/render.sh [out.mp4]
set -euo pipefail
OUT="${1:-renders/palmer_titles_combined.mp4}"
RAW="$(mktemp -d)/raw.mp4"
mkdir -p "$(dirname "$OUT")"
npx --yes hyperframes@0.10.4 render --quality delivery -o "$RAW"
# The glow blends on planar RGB (gbrp): blending YUV planes would also blend chroma and tint the frame purple.
ffmpeg -v error -y -i "$RAW" -vf "format=gbrp,split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.14,gblur=sigma=1.0,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset slow -crf 15 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv -movflags +faststart -an "$OUT"
echo "wrote $OUT"
