import sys, numpy as np
from PIL import Image
n=sys.argv[1]; K=np.load(n+"/keyed.npy")
sm=[]
for k in K:
    a=k[...,3:4]/255.; pm=np.dstack([k[...,:3]*a,a*255]).astype(np.uint8)
    sm.append(np.array(Image.fromarray(pm).resize((168,96),Image.BILINEAR)).astype(float))
sm=np.stack(sm); adj=np.median([np.abs(sm[i+1]-sm[i]).mean() for i in range(len(sm)-1)])
res=[]
for i in range(18,len(sm)):
    for L in range(12,40):
        j=i+L
        if j>=len(sm)-2: break
        res.append((np.abs(sm[j]-sm[i]).mean()/adj,i,L))
res.sort(); print(n,"adj",round(adj,2)); [print(round(s,2),i,L) for s,i,L in res[:12]]
