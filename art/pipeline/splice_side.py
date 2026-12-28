# Adds the side-profile rows (idleS, moveS) from a fresh golems.py build onto the shipped game sheets,
# leaving every shipped frame byte-for-byte as it was (the script's swing streaks have drifted from the shipped ones).
# Run golems.py first, then:  python splice_side.py
import os, json
import numpy as np
from PIL import Image

def save_palette(im, path):
    # exact palette PNG like the shipped sheets (the art has well under 256 colours; index 0 is transparent)
    a = np.array(im); a[a[..., 3] == 0] = 0
    cols, inv = np.unique(a.reshape(-1, 4), axis=0, return_inverse=True)
    assert len(cols) <= 256, len(cols)
    order = np.argsort([0 if c[3] == 0 else 1 for c in cols], kind='stable'); rank = np.empty_like(order); rank[order] = np.arange(len(order)); cols = cols[order]
    p = Image.fromarray(rank[inv.reshape(-1)].reshape(a.shape[:2]).astype(np.uint8), 'P')
    p.putpalette(cols[:, :3].astype(np.uint8).flatten().tolist()); p.info['transparency'] = bytes(cols[:, 3].astype(np.uint8).tolist())
    p.save(path, optimize=True, transparency=bytes(cols[:, 3].astype(np.uint8).tolist()))
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'out'); GAME = os.path.join(HERE, '..', '..', 'game')
for kind in ('warden',):  # the Colossus's sheets were removed in v1.69
    meta = json.load(open(os.path.join(OUT, kind + '.json')))
    FW, FH, C = meta['FW'], meta['FH'], meta['C']
    for p2 in ('', '2'):
        new = Image.open(os.path.join(OUT, kind + p2 + '.png')).convert('RGBA')
        old = Image.open(os.path.join(GAME, kind + p2 + '.png')).convert('RGBA')
        rows = meta['p2' if p2 else 'p1']['rows']; R = meta['p2' if p2 else 'p1']['R']
        im = Image.new('RGBA', (FW*C, FH*R), (0, 0, 0, 0)); im.paste(old, (0, 0))
        for r in ('idleS', 'moveS'):
            s, n = rows[r]
            for i in range(s, s+n):
                box = ((i % C)*FW, (i//C)*FH, (i % C+1)*FW, (i//C+1)*FH)
                im.paste(new.crop(box), box[:2])
        save_palette(im, os.path.join(GAME, kind + p2 + '.png'))
    print(kind, 'R', R, {k: rows[k] for k in ('idleS', 'moveS')})
