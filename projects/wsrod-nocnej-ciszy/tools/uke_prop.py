"""uke_prop.py — the ukulele the fox leaves on the stump, cut from fox-putdown's LAST cell (so the hand-over from the
strip to the prop is the same pixels): the mustard body, the olive neck and the brown head (by colour), their own ink
outline (grown OUTLINE px from them through dark pixels only, so it stops at the fox's shin), then one cream paper rim
around it as on every still (the cell scale's rim width, the same torn wobble). Written as a one-cell strip of the same
size and anchors as fox-putdown, so the page draws it on the same seat anchor: frames/uke-on-stump/frame_000.png and
its process-results entry. No network."""
import json, os
import numpy as np, scipy.ndimage as nd
from PIL import Image
import importlib.util
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("process", os.path.join(HERE, "tools", "process.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
R = json.load(open(os.path.join(HERE, "process-results.json")))
src = sorted(f for f in os.listdir(os.path.join(HERE, "frames", "fox-putdown")) if f.startswith("frame_"))[-1]
a = np.array(Image.open(os.path.join(HERE, "frames", "fox-putdown", src)).convert("RGBA")); H, W = a.shape[:2]
rgb = a[..., :3].astype(float) / 255; A = a[..., 3] > 127; r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
mx = rgb.max(-1); mn = rgb.min(-1); sat = (mx - mn) / (mx + 1e-6)
mustard = A & (r > .6) & (g > .45) & (b < .4) & (g < .9 * r)
olive = A & (g >= r - .02) & (g > b + .08) & (mx > .25) & (sat > .2)
brown = A & (r > .3) & (r < .65) & (g > .2) & (g < .5) & (b < .3) & (r > g)
yy, xx = np.mgrid[0:H, 0:W]
core = (mustard | olive | brown) & (xx > W * .55)       # the fox is red/cream/black: nothing of him is mustard or olive
lab, n = nd.label(nd.binary_closing(core, iterations=2)); sizes = nd.sum(core, lab, range(1, n + 1))
core = np.isin(lab, 1 + np.nonzero(sizes > 30)[0]) & A
fill = nd.binary_fill_holes(nd.binary_closing(core, iterations=4))   # the sound hole, strings, bridge
dark = A & (rgb.sum(-1) < 1.0)
OUTLINE = 6
body = fill.copy()
for _ in range(OUTLINE): body = nd.binary_dilation(body) & (dark | fill | body)
body &= A
out = np.zeros_like(a); out[body] = a[body]; out[body, 3] = 255
rim_px = P.rim_width(np.array(Image.open(os.path.join(P.ART, "fox.webp")).convert("RGBA")))[0] * R["fox-putdown"]["outScale"]
noise = P.noise_field((H, W)); d = nd.distance_transform_edt(~body)
# the cell's own paper rim round the ukulele is kept as it is (the same pixels as the strip's last cell); a new rim
# only where the ukulele touched his shin and had none
light = A & (rgb.sum(-1) > 2.0)
own = (d > 0) & (d <= rim_px + 2) & light
out[own] = a[own]
foxred = (r > .55) & (g < .42) & (b < .35)   # a sliver of his red shin the closing pulled in: not the ukulele's
out[foxred & body] = 0; body &= ~foxred
ring = (d > 0) & (d <= rim_px * (1 + .22 * noise)) & ~own
out[ring, :3] = P.CREAM; out[ring, 3] = 255
od = os.path.join(HERE, "frames", "uke-on-stump"); os.makedirs(od, exist_ok=True)
Image.fromarray(out).save(os.path.join(od, "frame_000.png"))
json.dump({"source": "frames/fox-putdown/" + src, "frames": 1, "frameWidth": W, "frameHeight": H, "durationsMs": [1000], "loop": None,
           "key": "cut from fox-putdown's last cell", "crop": "same cell as fox-putdown"}, open(os.path.join(od, "frames.json"), "w"), indent=1)
e = dict(R["fox-putdown"]); e.update(registration="cut from fox-putdown's last cell (%s): same cell, same anchors" % src, check={**R["fox-putdown"]["check"]},
         ukeBox=[int(x) for x in (xx[body].min(), yy[body].min(), xx[body].max(), yy[body].max())])
R["uke-on-stump"] = e; json.dump(R, open(os.path.join(HERE, "process-results.json"), "w"), indent=1, default=float)
print("uke box", e["ukeBox"], "px", int(body.sum()), "rim", round(rim_px, 2))
