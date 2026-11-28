"""walk_steps.py CLIP [--write] — where the fox's feet touch the snow in every cell of a walk strip, and how far he must
move along the path between two cells so that the foot standing on the ground stays on the same spot of the snow.
A contact = a run of opaque columns in the cell's lowest DEPTH rows (the toes on the ground line). Between cell i and i+1
the planted foot is the contact that slides BACK under him (a treadmill cycle: it moves against the walk, by at most
MAXSLIDE px) — the largest such slide, since the foot carrying his weight is the one being pushed back; the walk then
advances by exactly that slide. No backward slide (a cell where the new foot lands, or a hop on the spot) → no advance.
--write puts `steps` (cell px per cell, advance from cell i to i+1, wrapping) and `contacts` into process-results.json,
and manifest.py carries them to anim/manifest.json (`stepsU` in layout units). No network."""
import glob, json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEPTH, MAXSLIDE = 6, 75
n = sys.argv[1]
cells = [np.array(Image.open(f))[..., 3] > 127 for f in sorted(glob.glob(os.path.join(HERE, "frames", n, "frame_*.png")))]
contacts = []
for A in cells:
    b = np.nonzero(A.any(1))[0].max(); cols = np.nonzero(A[b - DEPTH:b + 1].any(0))[0]
    runs = np.split(cols, np.nonzero(np.diff(cols) > 2)[0] + 1)
    contacts.append([float((r.min() + r.max()) / 2) for r in runs if len(r) >= 6])
steps = []
for i in range(len(cells)):
    a, b = contacts[i], contacts[(i + 1) % len(cells)]
    slides = [x - y for x in a for y in b if 0 < x - y <= MAXSLIDE]   # a contact moved back by x − y px
    steps.append(round(max(slides), 1) if slides else 0.0)
print(n, "contacts", [[round(x) for x in c] for c in contacts])
print(n, "steps", steps, "per loop %.1f px" % sum(steps))
if "--write" in sys.argv:
    p = os.path.join(HERE, "process-results.json"); R = json.load(open(p))
    R[n]["steps"] = steps; R[n]["contacts"] = contacts; json.dump(R, open(p, "w"), indent=1, default=float); print("written")
