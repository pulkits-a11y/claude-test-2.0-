#!/usr/bin/env bash
# Download the Wikimedia Commons photos PalmerVR uses (licences in public/palmer_vr/CREDITS.md) into <dir>.
#   bash scripts/palmer_vr/fetch_commons.sh <dir>
# Commons' API rate-limits; Special:FilePath with a pause between files works.
set -euo pipefail
dir=${1:?usage: fetch_commons.sh <dir>}
mkdir -p "$dir"
files=(
  Virtual-Boy-Set.png
  Nintendo-Virtual-Boy-Visor-FL.jpg
  Nintendo-Virtual-Boy-Eye-LEDs.jpg
  Virtual-Boy-wController.jpg
  Famicom-3D-System.jpg
  AC89-0437-20_a.jpeg
  VR-Helm.jpg
  Oculus_Rift_-_Developer_Version_-_Front.jpg
)
for f in "${files[@]}"; do
  [ -s "$dir/$f" ] && continue
  curl -fsSL -A "motion-graphics-asset-fetch/1.0 (one-off)" -o "$dir/$f" "https://commons.wikimedia.org/wiki/Special:FilePath/$f"
  echo "got $f"
  sleep 3
done
