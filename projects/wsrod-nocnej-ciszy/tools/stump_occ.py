"""stump_occ.py — the stump cut out of scene-night.webp as its own picture (same pixels, alpha = the stump's silhouette),
so the page can draw it OVER a figure standing behind the stump (the fox's walk, round 3). The silhouette is a polygon
traced on the plate by eye (the snow's own hatching is as dark as the bark, so a threshold glues them), its edge
feathered 1 px. Writes
MusicGames art/wsrod-nocnej-ciszy/stump-occ.webp (only the box, with its offset in art.json scene.stumpOcc). No network."""
import json, os
import numpy as np, scipy.ndimage as nd
from PIL import Image
ART = "/home/user/MusicGames/fingerpick-warmup/art/wsrod-nocnej-ciszy"
X0, Y0, X1, Y1 = 170, 1180, 540, 1350
LUM = 120
im = np.array(Image.open(os.path.join(ART, "scene-night.webp")).convert("RGB")).astype(float)
crop = im[Y0:Y1, X0:X1]; POLY = [(245, 1227), (250, 1212), (270, 1203), (300, 1197), (355, 1196), (410, 1198), (445, 1205), (468, 1215), (472, 1228),
        (475, 1260), (490, 1295), (515, 1320), (535, 1333), (520, 1340), (200, 1340), (185, 1335), (200, 1322), (225, 1300),
        (238, 1270), (242, 1245)]
from PIL import ImageDraw
pm = Image.new("L", (X1 - X0, Y1 - Y0), 0); ImageDraw.Draw(pm).polygon([(x - X0, y - Y0) for x, y in POLY], fill=255)
m = np.array(pm) > 127
alpha = nd.gaussian_filter(m.astype(float), .8)
out = np.dstack([crop, alpha * 255]).astype(np.uint8)
Image.fromarray(out, "RGBA").save(os.path.join(ART, "stump-occ.webp"), "WEBP", quality=90, method=6, exact=True)
ys, xs = np.nonzero(m)
aj_p = os.path.join(ART, "art.json"); aj = json.load(open(aj_p))
aj["scene"]["stumpOcc"] = {"file": "stump-occ.webp", "at": [X0, Y0], "size": [X1 - X0, Y1 - Y0], "frontY": int(Y0 + ys.max()),
                           "topY": int(Y0 + ys.min()), "note": "round 3: the stump cut from the plate (same pixels), drawn over a figure whose feet are behind its front"}
open(aj_p, "w").write(json.dumps(aj, indent=1, ensure_ascii=False) + "\n")
print("stump", X0 + xs.min(), Y0 + ys.min(), X0 + xs.max(), Y0 + ys.max(), "px", int(m.sum()))
