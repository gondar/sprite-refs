import sys, numpy as np
from scipy import ndimage
n,i0,L=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); K=np.load(n+"/keyed.npy")[i0:i0+L]
A=K[...,3]>128; g=max(np.where(a.any(1))[0].max() for a in A); print("ground",g)
for f,k in enumerate(K):
    Lm=k[...,:3].astype(float).mean(-1); m=(k[...,3]>128)&(Lm<95); m[:g-45]=False
    lab,_=ndimage.label(m); r=[]
    for s in ndimage.find_objects(lab):
        if s[1].stop-s[1].start>8: r.append((int((s[1].start+s[1].stop)/2), g-(s[0].stop-1)))
    print(f, sorted(r))
