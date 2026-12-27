#!/bin/bash
# draws every picture that is not on disk yet, two shots at a time; safe to stop and start again
cd "$(dirname "$0")"; while pgrep -f "[r]ender.py (G_reveal|M_write)" >/dev/null; do sleep 5; done
L=${1:-/tmp}; python -c "
import story
g=[n for n in story.NAMES if n not in ('W_flash','X_black')]; print(' '.join(g[0::2])); print(' '.join(g[1::2]))" > $L/lists
for k in 1 2; do python -W ignore render.py $(sed -n ${k}p $L/lists) --spp 4 --threads 2 > $L/rest$k.log 2>&1 & done; wait; tail -qn1 $L/rest?.log
