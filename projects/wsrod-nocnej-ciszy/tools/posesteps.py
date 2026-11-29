"""posesteps.py CLIP ... — the reviewer's pose step between consecutive cells: premultiplied RGBA |Δ| averaged over the
union of the two silhouettes (alpha > .1), and each step against the median of the clip's other steps."""
import glob, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for n in sys.argv[1:]:
    c = [np.array(Image.open(f).convert("RGBA")).astype(np.float32) / 255 for f in sorted(glob.glob(os.path.join(HERE, "frames", n, "frame_*.png")))]
    pm = lambda a: np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
    st = []
    for a, b in zip(c, c[1:]):
        m = (a[..., 3] > .1) | (b[..., 3] > .1); st.append(float(np.abs(pm(a) - pm(b))[m].mean()))
    print(n, " ".join("%.3f" % s for s in st))
    for i, s in enumerate(st):
        o = np.median([x for j, x in enumerate(st) if j != i]); print("   %d→%d %.3f  ×%.2f of the others' median" % (i, i + 1, s, s / o)) if s / o > 1.5 else None
