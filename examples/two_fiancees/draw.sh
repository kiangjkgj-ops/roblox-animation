#!/bin/bash
# draw.sh OUT RES SPP STEP PROCS THREADS : draws every shot, STEP=2 -> every second picture. Already drawn pictures are skipped, so it can be stopped and restarted
python3 - $4 <<'P' | xargs -P$5 -L1 sh -c 'nice -n 5 python3 -W ignore render.py $0 --frames $1 --res '$2' --spp '$3' --threads '$6' --out '$1' >> '$1'.$0.log 2>&1 || echo "FAILED $0"'
import sys,story as s
k=int(sys.argv[1])
for n in s.DRAW:
    a,b=(round(t*30) for t in s.SHOTS[n]); print(n,",".join(map(str,range(0,b-a,k))))
P
echo ALLDONE
