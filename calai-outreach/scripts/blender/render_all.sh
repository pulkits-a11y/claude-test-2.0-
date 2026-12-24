#!/bin/bash
# Every render of the piece, about 25 minutes on 4 cores without a graphics card.
# usage: bash scripts/blender/render_all.sh <python with bpy 5.3 and pillow> <texgyreheros-bold.otf> <out dir>
set -euo pipefail
P=$1; export HEROS=$2; O=$3; B=$(dirname "$0"); mkdir -p "$O"
$P $B/assistant.py $O 480 36 $(for i in $(seq 0 24); do echo as_$(printf %02d $i):$i:$((i % 6)); done)      # the wall
$P $B/assistant.py $O 1000 40 $(for i in 0 1 2 3 4 5; do echo hero_$i:6:$i; done)                             # the one who sends
$P $B/creator.py $O 1100 40 $(for i in 0 1 2 3 4 5; do echo body_$i:0:$i; done)                               # the bodybuilder on the box
$P $B/creator.py $O 640 32 $(for w in 0 1 2 3 4 5 6; do echo cr_${w}a:$w:1 cr_${w}b:$w:4; done)              # the seven influencers, two poses each
$P $B/objects.py $O 1.3 40 phone; $P $B/objects.py $O 1 48 envelope box; $P $B/objects.py $O 1 32 calendar
