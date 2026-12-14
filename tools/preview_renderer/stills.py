import sys, cv2, numpy as np, time
import story
ts=[float(x) for x in sys.argv[2].split(',')]
ims=[]
for t in ts:
    t0=time.time(); im=story.frame(int(round(t*story.FPS))); print(t, round(time.time()-t0,2), flush=True)
    ims.append(cv2.resize(im,(360,640),interpolation=cv2.INTER_AREA))
rows=[np.hstack(ims[i:i+6]+[np.zeros_like(ims[0])]*(6-len(ims[i:i+6]))) for i in range(0,len(ims),6)]
cv2.imwrite(sys.argv[1], np.vstack(rows)[..., ::-1], [cv2.IMWRITE_JPEG_QUALITY, 88])
