"""place_refs.py OUT_PREFIX SIZE CLIP[:FRAME][@DX] ... — round-3 generalisation of pair_refs.py: each clip's GIF frame
(default 0) placed where the game draws it (process-results: static px = scale·gif px + offset), shifted DX static px
(the dog's lunge lands nearer the fox), all on ONE shared SIZE px square, so a one-shot's first and last frames are
asked for at the right size, on the same ground line and the right distance apart. Writes OUT_PREFIX-<i>.png. No network."""
import json, os, sys
from PIL import Image, ImageSequence
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(HERE, "process-results.json")))
prefix, size = sys.argv[1], int(sys.argv[2])
items = []
for spec in sys.argv[3:]:
    dx_extra = 0.0
    if "@" in spec: spec, d = spec.split("@"); dx_extra = float(d)
    name, fr = (spec.split(":") + ["0"])[:2]
    g = list(ImageSequence.Iterator(Image.open(os.path.join(HERE, "gifs", name + ".gif"))))[int(fr)].convert("RGBA")
    s = R[name]["scale"]; s = s if not isinstance(s, list) else s[int(fr)]
    dx, dy = R[name]["offset"]; dx = dx if not isinstance(dx, list) else dx[int(fr)]; dy = dy if not isinstance(dy, list) else dy[int(fr)]
    big = g.resize((round(g.width * s), round(g.height * s)), Image.LANCZOS)
    items.append((big, dx + dx_extra, dy))
boxes = []
for big, dx, dy in items:
    x0, y0, x1, y1 = big.getchannel("A").getbbox(); boxes.append((x0 + dx, y0 + dy, x1 + dx, y1 + dy))
X0 = min(b[0] for b in boxes); Y0 = min(b[1] for b in boxes); X1 = max(b[2] for b in boxes); Y1 = max(b[3] for b in boxes)
m = size * 40 // 960; side = max(X1 - X0, Y1 - Y0); k = (size - 2 * m) / side
ox = (size - (X1 - X0) * k) / 2 - X0 * k; oy = size - m - Y1 * k
for i, (big, dx, dy) in enumerate(items):
    sm = big.resize((round(big.width * k), round(big.height * k)), Image.LANCZOS)
    cv = Image.new("RGBA", (size, size), (0, 0, 0, 0)); cv.alpha_composite(sm, (int(round(dx * k + ox)), int(round(dy * k + oy))))
    out = "%s-%d.png" % (prefix, i); cv.save(out); print(out, cv.getchannel("A").getbbox(), "k=%.4f" % k)
