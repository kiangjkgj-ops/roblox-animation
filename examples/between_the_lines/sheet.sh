#!/bin/bash
# sheet.sh OUT "SHOT:frames SHOT:frames ..." : quick small pictures side by side
S=/tmp/claude-0/s/317569253960/scratchpad/sh/$1; rm -rf $S; mkdir -p $S; shift
for q in "$@"; do timeout 110 python -W ignore render.py ${q%%:*} --frames ${q##*:} --res 306x544 --spp 3 --threads 2 --out $S 2>&1 | grep -E "Error|error|line [0-9]" | grep -v CUEW; done
python - $S <<'P'
import sys,glob
from PIL import Image,ImageDraw
f=sorted(glob.glob(sys.argv[1]+"/*/????.png"),key=lambda p:p); W=Image.new("RGB",(306*max(1,len(f)),544))
for i,p in enumerate(f): W.paste(Image.open(p).convert("RGB"),(i*306,0)); ImageDraw.Draw(W).text((i*306+4,4),p[-21:-4],fill=(255,255,0))
W.save(sys.argv[1]+".png")
P
