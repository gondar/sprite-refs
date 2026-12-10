"""keyed.npy frames -> <name>.webp strip + .sheet.json.  sheet.py DIR NAME OUTDIR figH homeH homeCx stride idx,idx,... [--repeat 2] [--box x0,y0,x1,y1] [--ground g]"""
import sys, json, numpy as np
from PIL import Image
d,name,out=sys.argv[1:4]; figH,homeH,cx,stride=map(float,sys.argv[4:8]); idx=[int(x) for x in sys.argv[8].split(",")]
rep=int(sys.argv[sys.argv.index("--repeat")+1]) if "--repeat" in sys.argv else 1
K=np.load(d+"/keyed.npy")[idx]; A=K[...,3]>40
if "--box" in sys.argv: x0,y0,x1,y1=map(int,sys.argv[sys.argv.index("--box")+1].split(","))
else:
    ys,xs=np.where(A.any(0)); x0,y0,x1,y1=xs.min()-6,ys.min()-6,xs.max()+7,ys.max()+3
g=int(sys.argv[sys.argv.index("--ground")+1]) if "--ground" in sys.argv else max(np.where(a.any(1))[0].max() for a in A)
k=figH/homeH; cw,ch=round((x1-x0)*k),round((y1-y0)*k)
cells=[Image.fromarray(f[y0:y1,x0:x1]).resize((cw,ch),Image.LANCZOS) for f in K]*rep
N=len(cells); s=Image.new("RGBA",(cw*N,ch))
for i,c in enumerate(cells): s.paste(c,(i*cw,0))
s.save(f"{out}/{name}.webp","WEBP",quality=88,method=6)
m={"name":name,"image":name+".webp","frames":N,"frameWidth":cw,"frameHeight":ch,"cols":N,"rows":1,"gap":0,"frameDurationMs":42,"loop":True,
   "anchor":[round((cx-x0)*k,1),round((g+1-y0)*k,1)],"figH":int(figH),"stride":stride,"pxPerFrame":round(stride/N,2),
   "box":[int(x0),int(y0),int(x1),int(y1)],"ground":int(g),"sourceFrames":idx,"repeat":rep,"sourceScale":round(k,4)}
json.dump(m,open(f"{out}/{name}.sheet.json","w"),indent=1); print(json.dumps({q:m[q] for q in ["frames","frameWidth","frameHeight","anchor","stride","box","ground"]}))
