"""Numbers-only motion check: sudden jumps, spins, floating/sinking feet and camera jumps between frames inside a shot."""
import sys, math
from concurrent.futures import ProcessPoolExecutor
import story
from kit import FPS
def one(i):
    S=story.build(i); d=S.bake(FPS); cuts=[c[0] for c in S.cuts]; out=[]
    shown=lambda b:b.get("visible",b.get("show",True))
    for a,b in zip(d["frames"],d["frames"][1:]):
        if any(a["t"]<c-1e-6<=b["t"]+1e-6 for c in cuts[1:]) : continue
        for n in b["actors"]:
            if n not in a["actors"]: continue
            p,q=a["actors"][n],b["actors"][n]
            if not(shown(p) and shown(q)): continue
            m=math.dist(p["loc"],q["loc"])
            if m>.95: out.append("%.2fs %s jumps %.2f"%(b["t"],n,m))
        c=lambda f:(f.get("camera") or f.get("cam"))["pos"]
        m=math.dist(c(a),c(b))
        if m>4: out.append("%.2fs camera %.1f"%(b["t"],m))
    lo={}
    for f in d["frames"]:
        for n,b in f["actors"].items():
            z=b["loc"][2]; v=lo.setdefault(n,[9,-9]); v[0]=min(v[0],z); v[1]=max(v[1],z)
    fl=["%s z %.2f..%.2f"%(n,*v) for n,v in lo.items() if v[0]<-.35 or v[1]>1.2]
    return i,story.SEGMENTS[i][0],out[:6],fl
with ProcessPoolExecutor(4) as ex:
    for r in ex.map(one,range(len(story.SEGMENTS))):
        if r[2] or r[3]: print(*r)
print("checked")
