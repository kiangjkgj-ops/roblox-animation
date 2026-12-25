import json,os,re,subprocess,sys,time
sys.path.insert(0,'.'); import story; from kit import *
sys.path.insert(0, os.path.join(B, "..")); from settings import blender_exe
i,f0,n,res,q,smp,label,code=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],sys.argv[5],sys.argv[6],sys.argv[7],sys.argv[8]
d=story.build(i).bake(FPS); d["frames"]=d["frames"][f0:f0+n]; o='/tmp/claude-0/s/204256577549/scratchpad/prof_'+label; os.makedirs(o,exist_ok=True); anim.save(d,o+'/bake.json')
r=subprocess.Popen([blender_exe(),"-b","--python",os.path.join(B,"render","blender_render.py"),"--",o+"/bake.json",o+"/f","--res",res,"--samples",smp,"--blur","0","--dof","0","--quality",q],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,env=dict(os.environ,CAM_COLLIDE="0",XM_EXEC=code))
t0=time.time(); T=[]
for l in r.stdout:
    if 'BACKEND' in l: print(l.strip())
    if 'Saved:' in l: T.append(time.time()-t0)
print(label,i,'start %.1f'%(T[0] if T else -1),'per frame',['%.1f'%(b-a) for a,b in zip(T,T[1:])])
