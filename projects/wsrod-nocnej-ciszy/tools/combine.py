"""combine.py OUT A[:i-j] B[:i-j] ... — one strip from several processed strips' cells (all in the same static cell space
at the same out scale), pasted by their cellOrigin onto one union canvas; anchors from the static (feet), a
process-results entry and frames.json for build_spritesheet.py. Used for fox-hop-bare (the stand-up + the hop's flight).
No network."""
import json, os, sys
import numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = json.load(open(os.path.join(HERE, "process-results.json")))
args = [a for a in sys.argv[1:] if not a.startswith("--shift=")]
SHIFT = {}   # --shift=CELL:UNITS,... a cell moved sideways (layout units at the phone's scale): the landing cells put on the walk's front foot
for a in sys.argv[1:]:
    if a.startswith("--shift="):
        for kv in a[8:].split(","): k, v = kv.split(":"); SHIFT[int(k)] = float(v)
out = args[0]; parts = []
for spec in args[1:]:
    n, rng = (spec.split(":") + [None])[:2]
    fs = sorted(f for f in os.listdir(os.path.join(HERE, "frames", n)) if f.startswith("frame_"))
    if rng: a, b = map(int, rng.split("-")); fs = fs[a:b + 1]
    parts += [(n, f) for f in fs]
OUT = R[parts[0][0]]["outScale"]; boxes = []
for n, f in parts:
    im = Image.open(os.path.join(HERE, "frames", n, f)); o = R[n]["cellOrigin"]
    boxes.append((o[0], o[1], o[0] + im.width / OUT, o[1] + im.height / OUT))
X0 = min(b[0] for b in boxes); Y0 = min(b[1] for b in boxes); X1 = max(b[2] for b in boxes); Y1 = max(b[3] for b in boxes)
W, H = int(round((X1 - X0) * OUT)), int(round((Y1 - Y0) * OUT))
od = os.path.join(HERE, "frames", out); os.makedirs(od, exist_ok=True)
for f in os.listdir(od):
    if f.startswith("frame_"): os.remove(os.path.join(od, f))
for i, (n, f) in enumerate(parts):
    im = Image.open(os.path.join(HERE, "frames", n, f)).convert("RGBA"); o = R[n]["cellOrigin"]
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 0)); cv.paste(im, (int(round((o[0] - X0) * OUT + SHIFT.get(i, 0) * 4.0277)), int(round((o[1] - Y0) * OUT))))
    cv.save(os.path.join(od, "frame_%03d.png" % i))
json.dump({"source": "combine: " + " ".join(sys.argv[2:]), "shift": SHIFT, "frames": len(parts), "frameWidth": W, "frameHeight": H, "durationsMs": [80] * len(parts), "loop": None}, open(os.path.join(od, "frames.json"), "w"), indent=1)
aj = json.load(open("/home/user/MusicGames/fingerpick-warmup/art/wsrod-nocnej-ciszy/art.json"))["cast"]["fox"]
fx, fy = aj["anchor"]["feet"]
e = dict(R[parts[-1][0]]); e.update(cellOrigin=[X0, Y0], frameSize=[W, H], anchors={"feet": [round((fx - X0) * OUT, 1), round((fy - Y0) * OUT, 1)]},
         registration="combined: " + " ".join(sys.argv[2:]), steps=None, travelStatic=None)
R[out] = e; json.dump(R, open(os.path.join(HERE, "process-results.json"), "w"), indent=1, default=float)
print(out, len(parts), "cells", W, H, e["anchors"])
