#!/bin/bash
# sheet.sh OUT RES SPP "SHOT:frames ..." : quick pictures side by side (4 at a time)
O=/tmp/claude-0/s/131961190011/scratchpad/sh/$1; R=$2; S=$3; shift 3; rm -rf $O; mkdir -p $O
printf "%s\n" "$@" | xargs -P4 -I{} sh -c 'q={}; timeout 150 python3 -W ignore render.py ${q%%:*} --frames ${q##*:} --res '$R' --spp '$S' --threads 1 --out '$O' > '$O'/${q%%:*}.log 2>&1; grep -hE "Error|line [0-9]+" '$O'/${q%%:*}.log | grep -v CUEW | tail -3'
python3 - $O <<'P'
import sys,glob
from PIL import Image
f=sorted(glob.glob(sys.argv[1]+"/*/*.png"),key=lambda p:p); f=[q for q in f if not q.endswith('.tmp.png')]
if f:
    I=[Image.open(q).convert("RGB") for q in f]; w,h=I[0].size; c=min(8,len(I)); W=Image.new("RGB",(w*c,h*((len(I)+c-1)//c)))
    for i,m in enumerate(I): W.paste(m,(i%c*w,i//c*h))
    W.save(sys.argv[1]+".jpg",quality=88); print(" ".join(q.split("/")[-2]+":"+q.split("/")[-1][:4] for q in f))
P
