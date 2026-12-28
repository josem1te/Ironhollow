"""Shrink a boss's stand-in sheet to 63 colours plus transparent. Usage: python3 art/pipeline/demon_stills_pack.py <repo> [beast_still.png | colossus_still.png]"""
import os, sys
import numpy as np
from PIL import Image
f = os.path.join(sys.argv[1], 'game', sys.argv[2] if len(sys.argv) > 2 else 'beast_still.png')
i = Image.open(f).convert('RGBA')
q = i.convert('RGB').quantize(63, dither=0)
pal = q.getpalette()[:189]
Q = np.array(q)
Q[np.array(i.getchannel('A')) == 0] = 63
o = Image.fromarray(Q.astype('uint8'), 'P')
o.putpalette(pal + [0] * (768 - len(pal)))
o.save(f, transparency=63, optimize=True)
print(os.path.getsize(f), 'bytes')
