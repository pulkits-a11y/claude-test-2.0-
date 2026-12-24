#!/bin/bash
# Draws the new pictures (scripts/frames.mjs, renders/frames/NNN.png: 0-289 the opening, 24 a second; 290-674 "Back in 2002", 30 a second) and puts the film
# together (scripts/assemble.py). About 15 minutes on 4 cores.      renders/v5.mp4 must be the film's version 5.
# usage: bash scripts/render.sh                    everything
#        bash scripts/render.sh 73-116 [...]       draws pictures 73 to 115 again and encodes only the part they are in
#        bash scripts/render.sh sound              new sound under the finished pictures (python3 -I scripts/mix.py first)
set -euo pipefail
cd "$(dirname "$0")/.."; mkdir -p renders/frames; A=("$@"); P=(opening album)
if [ "${1:-}" = sound ]; then P=(); elif [ $# = 0 ]; then A=(0-20 113-130 207-225 240-262 262-290 20-83 83-113 130-207 225-240 290-365 365-430 430-500 500-570 570-640 640-675); fi
if [ ${#P[@]} -gt 0 ]; then
  if [ $# -gt 0 ]; then P=(); for r in "$@"; do [ "${r%-*}" -lt 290 ] && P+=(opening); [ "${r#*-}" -gt 290 ] && P+=(album); done; fi
  node scripts/frames.mjs "${A[@]}"
fi
python3 -I -c "import glob,sys; L=glob.glob('renders/frames/*.png'); k={open(f,'rb').read(26)[24:] for f in L}; sys.exit((len(L)!=675 and f'{len(L)} of 675 pictures so far') or (len(k)>1 and 'pictures of different PNG kinds: draw them all again') or 0)"
python3 -I scripts/assemble.py "${P[@]}"
