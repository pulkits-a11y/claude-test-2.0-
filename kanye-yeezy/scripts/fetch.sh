#!/bin/bash
# Downloads the shoe pictures (StockX 360-degree product shots, 800x600) and the banknote scans (US government works, Wikimedia
# Commons) that prep.py cuts up. usage: bash scripts/fetch.sh <raw dir>
set -euo pipefail
R=$1; mkdir -p "$R/shoes" "$R/notes"
get() { # name angle (01 side .. 10 front .. 19 other side)
  local o="$R/shoes/$1_$2.jpg"; [ -s "$o" ] && return 0
  curl -fsS -m 40 -o "$o" "https://images.stockx.com/360/adidas-$1/Images/adidas-$1/Lv2/img$2.jpg?fm=jpg&q=95" || { rm -f "$o"; echo "missing $1 $2"; }
}
export -f get; export R
{
  # the row of ten, the adidas line-up and the walls' top rows: three-quarter front, standing like the reel's figures
  for s in Yeezy-Boost-350-Low-Turtledove Yeezy-Boost-350-V2-Core-Black-Red Yeezy-Boost-350-V2-Semi-Frozen-Yellow Yeezy-Boost-350-V2-Clay Yeezy-Boost-350-V2-Zebra \
           Yeezy-Wave-Runner-700-Solid-Grey Yeezy-Boost-700-Enflame-Amber Yeezy-Boost-700-Bright-Blue Yeezy-Boost-700-Inertia Yeezy-Boost-700-MNVN-Phosphor \
           Superstar-Cloud-White-Core-Black Samba-OG-Cloud-White-Core-Black Gazelle-Indoor-Collegiate-Green Forum-Low-White-Royal-Blue Handball-Spezial-Light-Blue; do echo "$s 08"; done
  # the ending's shoe, the walls' bottom rows
  echo "Yeezy-Boost-350-V2-Zebra 07"; echo "Yeezy-Boost-350-V2-Clay 06"; echo "Yeezy-Boost-350-V2-Semi-Frozen-Yellow 06"; echo "Yeezy-Boost-350-Low-Pirate-Black-2015 16"
  echo "Yeezy-Boost-700-Magnet 04"; echo "Yeezy-Boost-700-Enflame-Amber 16"; echo "Yeezy-Boost-700-Teal-Blue 16"
} | xargs -P 8 -L1 bash -c 'get "$0" "$1"'
U="https://upload.wikimedia.org/wikipedia/commons"
note() { [ -s "$R/notes/$1.jpg" ] && return 0; for i in 1 2 3 4; do curl -fsS -m 60 -A "video-prep-script/1.0 (generic client)" -o "$R/notes/$1.jpg" "$U/$2" && return 0; rm -f "$R/notes/$1.jpg"; sleep 6; done; echo "missing note $1"; }
note one_front "2/23/US_one_dollar_bill%2C_obverse%2C_series_2009.jpg"; note one_back "9/96/US_one_dollar_bill%2C_reverse%2C_series_2009.jpg"
ls "$R/shoes" | wc -l; ls "$R/notes"
