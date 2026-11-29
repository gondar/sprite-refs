"""retouch_tiptoe.py — fox-tiptoe-bare cell 7: the GIF draws the rear (planted) foot ~17 cell px further forward than
in cell 6, so the foot on the snow creeps forward as the front foot lands (review 2026-11-29, fix 7). Shear the rear
leg below the crotch back, nothing at the crotch to DX at the toes, row by row (the rear leg's own pixels: the left run
of each row once the legs part), so the planted toe stays where cell 6 left it. Reads frames/.../frame_007.png as made
by process.py, writes it back. No network. Run after process.py fox-tiptoe-bare, before build_spritesheet."""
import os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DX = float(sys.argv[1]) if len(sys.argv) > 1 else 24   # 24: the toe contact lands within 1 unit of cell 6's
p = os.path.join(HERE, "frames", "fox-tiptoe-bare", "frame_007.png")
a = np.array(Image.open(p).convert("RGBA")); H, W = a.shape[:2]; out = a.copy()
A = a[..., 3] > 0
# the rows where the two legs are apart (two runs, the rear one left of the other); the shear runs over them, from
# nothing at the first such row to DX at the toes (smoothstep), and moves only the rear run
legs = []
for y in range(H):
    cols = np.nonzero(A[y])[0]
    if not len(cols): continue
    runs = np.split(cols, np.nonzero(np.diff(cols) > 4)[0] + 1)   # the paper rim's thin edge pixels belong to their run
    if y > H * .8 and len(runs) >= 2: legs.append((y, runs[0]))
    elif y > H * .8 and legs and len(runs) == 1 and runs[0].mean() < legs[-1][1].max() + 5: legs.append((y, runs[0]))   # the rear toe's last rows
y0, y1 = legs[0][0], legs[-1][0]
for y, run in legs:
    k = (y - y0) / max(1, y1 - y0); d = int(round(DX * k * k * (3 - 2 * k)))
    if d <= 0: continue
    x0, x1 = run.min(), run.max() + 1
    seg = a[y, x0:x1].copy(); out[y, x0:x1] = 0; out[y, max(0, x0 - d):x1 - d] = seg[max(0, d - x0):]
Image.fromarray(out).save(p); print("cell 7 rear leg sheared back", DX, "px over rows", y0, "-", y1)
