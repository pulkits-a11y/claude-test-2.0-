#!/bin/bash
# Draws one scene again and splices it into the rendered film; every other frame and the sound stay bit for bit as they were.
# usage: bash scripts/patch.sh <first picture> <picture after the last> [film.mp4]
#        pictures on the 24 fps grid, both at a cut: 0 27 56 83 110 137 162 190     e.g. "83 110" is the clip with the ten lines
set -euo pipefail
cd "$(dirname "$0")/.."
A=$1; B=$2; F=${3:-renders/kanye_yeezy_1080p60.mp4}; T=renders/patch; up() { echo $(( ($1 * 5 + 1) / 2 )); }   # picture -> its first frame at 60 fps
NA=$(up "$A"); NB=$(up "$B"); mkdir -p "$T"; rm -rf "$T"/s*.mp4 "$T"/seq "$T"/list.txt; mkdir "$T/seq"
if [ ! -d "$T/draw" ]; then npx --yes hyperframes@0.10.15 render --fps 24 --format png-sequence --page-motion-blur off --start "$(python3 -c "print($A/24)")" --end "$(python3 -c "print($B/24)")" -o "$T/draw" --quiet 2>&1 | grep -v ReadPixels || true; fi
[ "$(find "$T/draw" -name '*.png' | wc -l)" = $((B - A)) ] || { echo "wrong number of pictures in $T/draw"; exit 1; }
for ((n = NA; n < NB; n++)); do ln -s "../draw/$(printf 'frame_%06d.png' $(( n * 2 / 5 - A + 1 )))" "$T/seq/$(printf '%05d.png' $((n - NA)))"; done
KEYS=$(ffprobe -v error -select_streams v -show_entries packet=pts_time,flags -of csv=p=0 "$F" | awk -F, '$2 ~ /K/ {printf "%d ", $1 * 60 + .5}')
for n in $NA $NB; do [ "$n" = 0 ] || [ "$n" = 475 ] || [[ " $KEYS" == *" $n "* ]] || { echo "frame $n is not a keyframe: use render.sh"; exit 1; }; done
ffmpeg -v error -y -framerate 60 -i "$T/seq/%05d.png" -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -preset slow -crf 12 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -video_track_timescale 15360 "$T/new.mp4"
CUT=$(echo "$NA $NB" | tr ' ' '\n' | grep -vxE '0|475' | paste -sd,); ffmpeg -v error -y -i "$F" -map 0:v -c copy -f segment -segment_frames "$CUT" -reset_timestamps 1 "$T/s%d.mp4"
i=0; [ "$NA" = 0 ] || { echo "file 's0.mp4'" >> "$T/list.txt"; i=1; }; echo "file 'new.mp4'" >> "$T/list.txt"; [ "$NB" = 475 ] || echo "file 's$((i + 1)).mp4'" >> "$T/list.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/list.txt" -i "$F" -map 0:v -map 1:a -c copy -movflags +faststart "$T/out.mp4"
[ "$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$T/out.mp4")" = 475 ] || { echo "the joined film does not have 475 frames"; exit 1; }
mv "$T/out.mp4" "$F"; rm -rf "$T"; ffprobe -v error -show_entries stream=codec_name,r_frame_rate,nb_frames:format=duration,size -of default=nw=1 "$F"
