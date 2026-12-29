#!/bin/bash
# chk.sh OUT RES SPP NAMES... (NAME or NAME:f1,f2): two moments of each shot
O=$1; R=$2; S=$3; shift 3; A=$(python3 - "$@" <<'P'
import sys,story as s
L=[]
for q in sys.argv[1:]:
    for n in ([q] if ":" in q or q in s.DRAW else [m for m in s.DRAW if m.startswith(q)]):
        if ":" in n: L.append(n)
        else: d=round((s.SHOTS[n][1]-s.SHOTS[n][0])*30); L.append("%s:%d,%d"%(n,d*.22,d*.82))
print(" ".join(L))
P
); STORY=story bash sheet.sh $O $R $S $A
