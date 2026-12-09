#!/usr/bin/env bash
# Porti Destek simgelerini SVG'den uretir (Ubuntu: librsvg2-bin + imagemagick)
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out tmp
for s in 16 20 24 32; do rsvg-convert -w $s -h $s logo-small.svg -o tmp/$s.png; done
for s in 40 48 64 128 256; do rsvg-convert -w $s -h $s logo.svg -o tmp/$s.png; done
convert tmp/16.png tmp/20.png tmp/24.png tmp/32.png tmp/40.png tmp/48.png tmp/64.png tmp/128.png tmp/256.png out/icon.ico
convert tmp/16.png tmp/20.png tmp/24.png tmp/32.png out/tray-icon.ico
cp tmp/256.png out/icon-256.png
cp tmp/128.png out/icon-128.png
cp tmp/64.png out/icon-64.png
rsvg-convert -w 32 -h 32 logo-small.svg -o out/icon-32.png
ls -l out
