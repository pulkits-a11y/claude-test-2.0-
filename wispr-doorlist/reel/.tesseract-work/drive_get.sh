#!/usr/bin/env bash
# usage: drive_get.sh <fileId> <dest>  (public "anyone with link" Drive files)
id="$1"; dest="$2"
[ -s "$dest" ] && { echo "skip $dest"; exit 0; }
for i in 1 2 3 4; do
  curl -fsSL --retry 3 -o "$dest.part" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && mv "$dest.part" "$dest" && { echo "ok $dest"; exit 0; }
  sleep $((i*3))
done
echo "FAIL $dest"; exit 1
