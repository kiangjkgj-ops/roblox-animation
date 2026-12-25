"""The framed 1987 photograph: engine still -> faded print -> assets/pledges/photo87.png"""
import os, subprocess, sys
os.environ["RES"] = "1088x800"; subprocess.run([sys.executable, "still.py", "photo87"], check=True)
from PIL import Image, ImageOps
import numpy as np
im=Image.open('prev/still_photo87/0001.png').convert('RGB'); g=np.asarray(ImageOps.autocontrast(im.convert('L'),cutoff=1),float)/255
a=np.asarray(im,float)/255; se=np.stack([g*1.02+.05,g*.86+.05,g*.64+.05],-1); o=se*.72+a*.28; h,w=g.shape; y,x=np.mgrid[0:h,0:w]; v=1-.4*(((x/w-.5)**2+(y/h-.5)**2)*2)**1.2
o=np.clip(o*1.18,0,1)*v[...,None]+np.random.RandomState(1).normal(0,.018,g.shape)[...,None]; im=Image.fromarray((np.clip(o,0,1)*255).astype('uint8'))
f=Image.new('RGB',(w+60,h+60),(236,226,200)); f.paste(im,(30,30)); f.save('../../assets/pledges/photo87.png')
