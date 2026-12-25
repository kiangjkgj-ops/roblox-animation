"""python review.py <tag> <segs...>: evenly spaced finished full-size frames on one sheet, 7 per scene"""
import sys,glob
from PIL import Image,ImageDraw
W,H=286,508;tag=sys.argv[1];S=sys.argv[2:]
im=Image.new("RGB",(7*W,len(S)*H))
for r,i in enumerate(S):
    f=sorted(glob.glob("segs/%s/frames/*.png"%i));n=len(f)
    for c in range(7):
        k=round((n-1)*(c+.5)/7);q=Image.open(f[k]).convert("RGB").resize((W,H));ImageDraw.Draw(q).text((5,5),"%s:%d/%d"%(i,k+1,n),fill="yellow");im.paste(q,(c*W,r*H))
im.save("prev/rev_%s.jpg"%tag,quality=88)
