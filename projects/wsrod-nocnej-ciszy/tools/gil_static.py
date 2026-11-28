"""gil_static.py — the bullfinch's home frame (a new character in round 3: the still the page falls back on when his
strips 404, and the picture process.py registers his strips to): gil-idle's GIF frame 0 with its paper rim rebuilt to
the stills' width, placed in a cell like every cast still (figure 967 of 1024 px tall, feet anchor at the toes'
bottom centre), written to MusicGames art/wsrod-nocnej-ciszy/gil.webp, and its art.json cast entry. No network."""
import json, os
import numpy as np
from PIL import Image, ImageSequence
import importlib.util
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("process", os.path.join(HERE, "tools", "process.py")); P = importlib.util.module_from_spec(spec); spec.loader.exec_module(P)
f0 = np.array(next(ImageSequence.Iterator(Image.open(os.path.join(HERE, "gifs", "gil-idle.gif")))).convert("RGBA"))
hen = np.array(Image.open(os.path.join(P.ART, "hen.webp")).convert("RGBA")); s_rim = P.rim_width(hen)[0]
ys, xs = np.nonzero(f0[..., 3] > 127); k = 900 / (ys.max() - ys.min() + 1)   # the rim adds ~2·rim around 900 px of bird
built, _ = P.rebuild_rim(f0, s_rim / k, P.noise_field(f0.shape[:2]), P.rim_width(f0)[1] + 3)
big = P.resize_rgba(built, (round(f0.shape[1] * k), round(f0.shape[0] * k)))
ys, xs = np.nonzero(big[..., 3] > 0); crop = big[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
h = crop.shape[0]; s2 = 967 / h; crop = P.resize_rgba(crop, (round(crop.shape[1] * s2), 967))
W = crop.shape[1] + 56; cell = np.zeros((1024, W, 4), np.uint8); cell[28:28 + 967, 28:28 + crop.shape[1]] = crop
m = cell[..., 3] > 127; bottom = np.nonzero(m.any(1))[0].max(); toes = np.nonzero(m[bottom - 25:bottom + 1].any(0))[0]
anchor = [int(round(toes.mean())), int(bottom)]
Image.fromarray(cell).save(os.path.join(P.ART, "gil.webp"), "WEBP", quality=82, method=6)
aj_p = os.path.join(P.ART, "art.json"); aj = json.load(open(aj_p))
aj["cast"]["gil"] = {"file": "gil.webp", "size": [W, 1024], "kind": "character", "anchor": {"feet": anchor}, "heightU": 22, "cellHeightU": 23.3,
                     "place": [600, 1172], "outlineCssPx": 2.6, "faces": "left",
                     "note": "round 3 (2026-11-28): the bullfinch, made from gil-idle's GIF frame 0 (generate-game-gifs, the hen as the style reference); perches on the lantern from level 6"}
open(aj_p, "w").write(json.dumps(aj, indent=1, ensure_ascii=False) + "\n")
print("gil.webp", W, "anchor", anchor)
