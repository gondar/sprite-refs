"""compare.py OUT.png CLIP:FRAME ... — processed cells side by side on night blue, each placed by its feet/seat anchor on
one common baseline, plus an onion of the first two (red/cyan). For checking that sizes and ground lines match."""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(HERE, "process-results.json")))
out = sys.argv[1]; items = []
for spec in sys.argv[2:]:
    n, f = spec.split(":"); im = Image.open(os.path.join(HERE, "frames", n, "frame_%03d.png" % int(f))).convert("RGBA")
    a = R[n]["anchors"].get("feet") or list(R[n]["anchors"].values())[0]; items.append((im, a))
W = 520; H = 560; base = 520
tiles = []
for im, a in items:
    c = Image.new("RGBA", (W, H), (38, 48, 82, 255)); c.alpha_composite(im, (int(W / 2 - a[0]), int(base - a[1]))); tiles.append(c)
if len(items) >= 2:
    m = [np.array(t)[..., :3].sum(-1) != np.array(Image.new("RGBA", (W, H), (38, 48, 82, 255)))[..., :3].sum(-1) for t in tiles[:2]]
    on = np.zeros((H, W, 3), np.uint8); on[m[0]] = (200, 60, 60); on[m[1]] = (60, 200, 220); on[m[0] & m[1]] = (230, 230, 230)
    tiles.append(Image.fromarray(on).convert("RGBA"))
c = Image.new("RGB", ((W + 4) * len(tiles), H))
for i, t in enumerate(tiles): c.paste(t.convert("RGB"), (i * (W + 4), 0))
from PIL import ImageDraw; d = ImageDraw.Draw(c); d.line([(0, base), (c.width, base)], fill=(255, 255, 0))
c.save(out)
