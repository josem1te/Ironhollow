"""Exemplar-based inpainting (Criminisi-style) for removing the knight from room paintings.
usage: inpaint.py <src.webp> <out.png> <polyjson> [R]"""
import sys, json
import numpy as np
from PIL import Image, ImageDraw
from numpy.lib.stride_tricks import sliding_window_view as swv
from scipy.ndimage import binary_dilation, sobel, uniform_filter

src, out, polys = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
R = int(sys.argv[4]) if len(sys.argv) > 4 else 110
excl = json.loads(sys.argv[5]) if len(sys.argv) > 5 else []
h = int(sys.argv[6]) if len(sys.argv) > 6 else 4; P = 2 * h + 1
img = Image.open(src).convert('RGB')
W, H = img.size
im = np.array(img).astype(np.float32)
m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
for p in polys: d.polygon([tuple(q) for q in p], fill=255)
mask = np.array(m) > 0
xm = Image.new('L', (W, H), 0); xd = ImageDraw.Draw(xm)
for p in excl: xd.polygon([tuple(q) for q in p], fill=255)
nosrc = (np.array(xm) > 0) | mask
orig_mask = mask.copy()
C = (~mask).astype(np.float32)
lab = im.copy()
gy = sobel(im.mean(2), 0); gx = sobel(im.mean(2), 1)
it = 0
while mask.any():
    it += 1
    front = mask & binary_dilation(~mask)
    ys, xs = np.nonzero(front)
    # confidence term
    Cs = uniform_filter(C, P)
    conf = Cs[ys, xs]
    # data term: isophote strength from known neighbours, against the front normal
    nm = uniform_filter(mask.astype(np.float32), 3)
    ny = sobel(nm, 0)[ys, xs]; nx = sobel(nm, 1)[ys, xs]
    nn = np.hypot(nx, ny) + 1e-6
    kgx = np.where(mask, 0, gx); kgy = np.where(mask, 0, gy)
    ix = uniform_filter(kgx, 5)[ys, xs]; iy = uniform_filter(kgy, 5)[ys, xs]
    data = np.abs(-iy * nx / nn + ix * ny / nn) / 255 + .001
    k = np.argmax(conf * data)
    py, px = ys[k], xs[k]
    y0, y1 = max(h, py - R), min(H - h - 1, py + R)
    x0, x1 = max(h, px - R), min(W - h - 1, px + R)
    reg = im[y0 - h:y1 + h + 1, x0 - h:x1 + h + 1]
    regm = (mask | nosrc)[y0 - h:y1 + h + 1, x0 - h:x1 + h + 1]
    tp = im[py - h:py + h + 1, px - h:px + h + 1]
    tk = ~mask[py - h:py + h + 1, px - h:px + h + 1]
    if py - h < 0 or px - h < 0:
        mask[py, px] = False; continue
    cand = swv(reg, (P, P), axis=(0, 1))  # ny,nx,3,P,P
    bad = swv(regm, (P, P)).any(axis=(2, 3))
    diff = cand - tp.transpose(2, 0, 1)[None, None]
    ssd = (diff * diff * tk[None, None, None]).sum(axis=(2, 3, 4))
    cyy, cxx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    ssd = ssd + ((cyy - py) ** 2 + (cxx - px) ** 2) * .02
    ssd[bad] = np.inf
    b = np.unravel_index(np.argmin(ssd), ssd.shape)
    by, bx = b[0] + y0, b[1] + x0
    fill = mask[py - h:py + h + 1, px - h:px + h + 1].copy()
    sp = im[by - h:by + h + 1, bx - h:bx + h + 1]
    im[py - h:py + h + 1, px - h:px + h + 1][fill] = sp[fill]
    gx[py - h:py + h + 1, px - h:px + h + 1][fill] = gx[by - h:by + h + 1, bx - h:bx + h + 1][fill]
    gy[py - h:py + h + 1, px - h:px + h + 1][fill] = gy[by - h:by + h + 1, bx - h:bx + h + 1][fill]
    C[py - h:py + h + 1, px - h:px + h + 1][fill] = conf[k]
    mask[py - h:py + h + 1, px - h:px + h + 1][fill] = False
Image.fromarray(np.uint8(np.clip(im, 0, 255))).save(out)
print('iterations', it)
