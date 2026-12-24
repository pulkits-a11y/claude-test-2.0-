#!/bin/bash
# Renders the piece: 1920x1080, 60 fps, 16.875 s, with assets/mix.wav (AAC 320k). The picture changes 24 times a second, so each of the 405
# pictures is drawn once (scripts/frames.mjs, renders/frames/NNN.png) and the encode holds them on the 60 fps grid (2 and 3 frames in turn).
# About 5 minutes on 4 cores. "npx hyperframes render --fps 24 --format png-sequence" draws the same pictures bit for bit, four times slower.
# usage: bash scripts/render.sh                draws everything, then encodes
#        bash scripts/render.sh 224-251        draws pictures 224 to 250 again, then encodes; every other picture stays as it is
#        bash scripts/render.sh sound          only puts assets/mix.wav under the finished picture (seconds)
#        bash scripts/render.sh none           only encodes        (ENCODE=0 in front: only draws)
set -euo pipefail
cd "$(dirname "$0")/.."; OUT=renders/calai_outreach_1080p60.mp4; F=renders/frames; mkdir -p "$F"
if [ "${1:-}" = sound ]; then   # new sound under the finished picture, which is copied as it is
  ffmpeg -v error -y -i "$OUT" -i assets/mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 320k -ar 48000 -t 16.875 -movflags +faststart renders/tmp.mp4; mv renders/tmp.mp4 "$OUT"; exit 0
fi
[ $# = 0 ] && set -- 0-78 137-168 78-137 168-196 196-224 224-284 284-330 330-405
[ "$1" = none ] || node scripts/frames.mjs "$@"      # two ranges at a time
[ "${ENCODE:-1}" = 0 ] && exit 0
N=$(ls "$F" | wc -l); [ "$N" = 405 ] || { echo "$N of 405 pictures so far"; exit 0; }
# every picture must be the same kind of PNG (frames.mjs writes RGBA): ffmpeg loses its place where the kind changes
python3 -I -c "import glob,sys; k={open(f,'rb').read(26)[24:] for f in glob.glob(sys.argv[1]+'/*.png')}; sys.exit(len(k)>1 and 'pictures of different PNG kinds: draw them all again')" "$F"
ffmpeg -v error -y -framerate 24 -start_number 0 -i "$F/%03d.png" -i assets/mix.wav -vf "fps=60,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset medium -crf 14 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 320k -ar 48000 -t 16.875 -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,pix_fmt:format=duration,size -of default=nw=1 "$OUT"
