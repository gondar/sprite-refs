"""Key H3 clips on flat blue: frames -> keyed RGBA npy + crops. usage: bluekey.py RAW.mp4 OUTDIR"""
import sys, os, subprocess, glob, numpy as np
from PIL import Image
raw, out = sys.argv[1], sys.argv[2]; os.makedirs(out+"/src", exist_ok=True)
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",raw,"-an","-vf","fps=24",out+"/src/f_%04d.png"],check=True)
fs=sorted(glob.glob(out+"/src/f_*.png")); K=[]
for f in fs:
    a=np.array(Image.open(f).convert("RGB")).astype(float); R,G,B=a[...,0],a[...,1],a[...,2]
    d=B-np.maximum(R,G); al=np.clip((75-d)/(75-25),0,1)
    o=a.copy(); edge=al<0.98; o[...,2]=np.where(edge,np.minimum(B,np.maximum(R,G)+10),B)
    K.append(np.dstack([o,al*255]).astype(np.uint8))
K=np.stack(K); np.save(out+"/keyed.npy",K); print(K.shape)
