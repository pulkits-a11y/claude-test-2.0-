#!/usr/bin/env bash
# download Drive files (id name) listed on stdin into $1
OUT="$1"; mkdir -p "$OUT"
while read -r id name; do
  [ -z "$id" ] && continue
  f="$OUT/$name.mp4"
  if [ -s "$f" ]; then echo "skip $name"; continue; fi
  for i in 1 2 3; do
    curl -sSL --retry 3 -o "$f.part" "https://drive.usercontent.google.com/download?id=$id&export=download&confirm=t" && mv "$f.part" "$f" && break
    sleep 5
  done
  echo "$(date +%T) $name $(stat -c %s "$f" 2>/dev/null)"
done
