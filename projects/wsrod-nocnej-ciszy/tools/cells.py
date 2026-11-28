"""cells.py CLIP OUT.png [H] — every processed cell of a strip side by side at full size on night blue, with the anchor
marked and the ground line drawn (for looking, not shipping)."""
import glob, json, os, sys
from PIL import Image, ImageDraw
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n, out = sys.argv[1], sys.argv[2]; R = json.load(open(os.path.join(HERE, "process-results.json")))[n]
ims = [Image.open(f).convert("RGBA") for f in sorted(glob.glob(os.path.join(HERE, "frames", n, "frame_*.png")))]
W, H = ims[0].size; c = Image.new("RGBA", ((W + 4) * len(ims), H), (38, 48, 82, 255)); d = ImageDraw.Draw(c)
a = R["anchors"].get("feet") or list(R["anchors"].values())[0]
for i, im in enumerate(ims):
    c.alpha_composite(im, (i * (W + 4), 0)); x = i * (W + 4) + a[0]; d.line([(x - 6, a[1]), (x + 6, a[1])], fill=(255, 255, 0)); d.text((i * (W + 4) + 4, 4), str(i), fill=(255, 255, 0))
d.line([(0, a[1]), (c.width, a[1])], fill=(255, 255, 0, 120))
c = c.convert("RGB")
if len(sys.argv) > 3: h = int(sys.argv[3]); c = c.resize((round(c.width * h / c.height), h))
c.save(out)
