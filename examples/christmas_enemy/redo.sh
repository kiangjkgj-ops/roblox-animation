#!/bin/bash
# After the main run has drawn all 35 scenes: redraw only the pictures that were fixed, then join, caption and mix.
cd "$(dirname "$0")"
while [ "$(grep -c ' ok' render.log)" -lt 35 ]; do
  grep -q FAILED render.log && { echo "MAIN FAILED"; exit 1; }
  pgrep -s "$1" >/dev/null || { [ "$(grep -c ' ok' render.log)" -ge 35 ] || { echo "MAIN STOPPED"; exit 1; }; }
  sleep 10
done
pkill -s "$1"; sleep 2
del() { for k in $(seq $2 $3); do rm -f segs/$1/frames/$(printf %04d $k).png; done; }
del 7 1 45; del 8 14 42; del 9 1 29; del 13 1 39; del 15 39 121; del 20 1 78; del 21 45 60; del 23 1 36
CAM_COLLIDE=0 RESUME=1 python3 ../../tools/story_render.py . --segs 15,20,7,13,23,9,8,21 --res 1080x1920 --samples 4 --quality preview --jobs 3 > redo.log 2>&1
echo "REDO EXIT $?"
