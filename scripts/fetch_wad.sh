#!/bin/sh
# Downloads the freely redistributable shareware DOOM1.WAD for local play.
set -eu
cd "$(dirname "$0")/.."
out="${1:-doom1.wad}"
if [ -s "$out" ]; then
    echo "$out already exists"
    exit 0
fi
url="https://raw.githubusercontent.com/Akbar30Bill/DOOM_wads/master/doom1.wad"
echo "Fetching shareware DOOM1.WAD -> $out"
curl -fsSL "$url" -o "$out.tmp"
mv "$out.tmp" "$out"
echo "Saved $out ($(wc -c < "$out") bytes)"
