#!/bin/bash
# Draws the new pictures (scripts/frames.mjs, renders/frames/NNN.png: 0-890 the opening, 60 a second; 891-1275 "Back in 2002", 30 a second) and puts the film
# together (scripts/assemble.py). About 15 minutes on 4 cores.      renders/v5.mp4 must be the film's version 5.
# usage: bash scripts/render.sh                    everything
#        bash scripts/render.sh 210-293 [...]      draws pictures 210 to 292 again and encodes only the part they are in
#        bash scripts/render.sh sound              new sound under the finished pictures (python3 -I scripts/mix.py first)
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p renders/frames; A=("$@"); P=(opening album)
if [ "${1:-}" = sound ]; then P=(); elif [ $# = 0 ]; then A=(600-660 660-740 350-440 0-90 90-180 180-265 265-350 440-520 520-600 740-815 815-891 891-966 966-1031 1031-1101 1101-1171 1171-1241 1241-1276); fi
if [ ${#P[@]} -gt 0 ]; then
  if [ $# -gt 0 ]; then P=(); for r in "$@"; do [ "${r%-*}" -lt 891 ] && P+=(opening); [ "${r#*-}" -gt 891 ] && P+=(album); done; fi
  node scripts/frames.mjs "${A[@]}"
fi
python3 -I -c "import glob,sys; L=glob.glob('renders/frames/*.png'); k={open(f,'rb').read(26)[24:] for f in L}; sys.exit((len(L)!=1276 and f'{len(L)} of 1276 pictures so far') or (len(k)>1 and 'pictures of different PNG kinds: draw them all again') or 0)"
python3 -I scripts/assemble.py "${P[@]}"
