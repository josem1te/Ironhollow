"""The Watcher: Alonzo's angel concept (art/reference/shrine-angel-concept.webp) cut out for the painted Shrine.

Writes game/angel.webp (RGBA, lossless). The concept is painted on black, so alpha comes from brightness, the
enclosed core (halo ring, the dark red void, the body) is made fully opaque, and soft edges are un-premultiplied
so they don't keep a black fringe. The crop and the eye list in index.html (ANG) use the same coordinates:
u = (x - X0) / CW, v = (y - Y0) / CH in the source painting.
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'art', 'reference', 'shrine-angel-concept.webp')
OUT = os.path.join(ROOT, 'game', 'angel.webp')
X0, Y0, X1, Y1 = 80, 140, 1340, 1660  # crop (source pixels)
SCALE = .5

im = np.array(Image.open(SRC).convert('RGB')).astype(np.float32)[Y0:Y1, X0:X1]
mx = im.max(axis=2)
a = np.clip((mx - 14) / 46, 0, 1)
core = nd.binary_fill_holes(nd.binary_closing(a > .45, iterations=6))
core = nd.binary_erosion(core, iterations=3)
a = np.maximum(a, core.astype(np.float32))
rgb = np.where(a[..., None] > .02, np.clip(im / np.maximum(a[..., None], .02), 0, 255), 0)
# keep the dark void dark: inside the core, use the painted colour as it is
rgb = np.where(core[..., None], im, rgb)
out = np.dstack([rgb, a * 255]).astype(np.uint8)
img = Image.fromarray(out, 'RGBA')
img = img.resize((int(img.width * SCALE), int(img.height * SCALE)), Image.Resampling.BOX)
img.save(OUT, 'WEBP', lossless=True, method=6)
print(OUT, img.size)
