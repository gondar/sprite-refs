"""steps.py CLIP ... — mean |Δ| (RGBA, 0–255) between consecutive processed cells, and the ratio to a neighbour loop's
median step (the review's cap: no step > 2.5 × that median). No network."""
import glob, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def cells(n): return [np.array(Image.open(f).convert("RGBA")).astype(float) for f in sorted(glob.glob(os.path.join(HERE, "frames", n, "frame_*.png")))]
def steps(c, loop): s = [np.abs(c[i + 1] - c[i]).mean() for i in range(len(c) - 1)]; return s + ([np.abs(c[0] - c[-1]).mean()] if loop else [])
for spec in sys.argv[1:]:
    n, ref = spec.split("/") if "/" in spec else (spec, None)
    s = steps(cells(n), False); line = "%s steps %s" % (n, " ".join("%.1f" % x for x in s))
    if ref:
        med = float(np.median(steps(cells(ref), True))); line += "  | %s median %.1f, cap %.1f, worst %.2f×" % (ref, med, 2.5 * med, max(s) / med)
    print(line)
