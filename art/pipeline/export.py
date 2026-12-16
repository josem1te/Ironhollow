# Packs the sheets in art/out into game/ as 255-colour PNGs with exact transparency (about 4x smaller than full colour).
# Usage: python art/pipeline/export.py wyrm wyrm2 demon demon2 ...   (names of PNGs in art/out, without .png)
# Then copy the matching JSON meta (rows, R, FW, FH, ax, ay) into the ART_BOSS object in game/index.html.
import sys, os, numpy as np
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'out'); GAME = os.path.join(HERE, '..', '..', 'game')
for n in sys.argv[1:]:
    im = np.array(Image.open(os.path.join(OUT, n+'.png')).convert('RGBA'))
    a = im[..., 3] >= 128
    q = Image.fromarray(np.where(a[..., None], im[..., :3], 0).astype(np.uint8), 'RGB').quantize(254, method=Image.MEDIANCUT)
    idx = np.array(q); idx[~a] = 254
    pal = q.getpalette()[:254*3] + [0, 0, 0]
    out = Image.fromarray(idx.astype(np.uint8), 'P'); out.putpalette(pal + [0]*(768-len(pal)))
    out.save(os.path.join(GAME, n+'.png'), transparency=254); print('exported', n)
