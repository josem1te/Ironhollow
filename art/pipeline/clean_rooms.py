"""v0.63: remove the knight painted into Alonzo's Shrine and Forge concepts so the hero can stand there instead.

Runs art/pipeline/inpaint.py (exemplar inpainting) with the masks below and writes
art/reference/{shrine,forge}-room-clean.webp, which hubpaint.py then uses. The exclusion zones are areas the
inpainter may not copy from (crystals, books, the anvil, the barrel), so they don't get pasted into the gap.
Slow: about 80 s for the Shrine and 4 minutes for the Forge.
"""
import json, os, subprocess, sys
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
REF = os.path.join(os.path.dirname(HERE), 'reference')
rect = lambda x0, y0, x1, y1: [[x0, y0], [x1, y0], [x1, y1], [x0, y1]]

JOBS = {
    'shrine': ('shrine-room-concept.webp', 130,
               [[[576,930],[620,930],[624,970],[637,979],[637,1022],[642,1050],[641,1082],[662,1100],[714,1174],[718,1196],[700,1200],[655,1162],[642,1166],[630,1184],[588,1184],[560,1174],[555,1142],[514,1137],[503,1077],[505,1044],[538,1030],[554,1000],[559,976],[573,968]]],
               [rect(622,880,668,955), rect(628,980,666,1026), rect(430,1070,478,1120), rect(420,860,560,945), rect(940,1020,1040,1200)]),
    'forge': ('forge-room-concept.webp', 160,
              [[[768,1016],[834,1016],[840,1048],[858,1058],[863,1150],[855,1238],[872,1262],[918,1298],[988,1378],[988,1402],[962,1405],[903,1368],[858,1344],[850,1380],[800,1393],[750,1393],[733,1348],[690,1343],[640,1345],[602,1335],[605,1298],[658,1268],[700,1222],[712,1150],[724,1098],[738,1058],[764,1048]]],
              [rect(495,1000,715,1260), rect(930,1020,1125,1270), rect(440,1180,560,1310)]),
}

for name in sys.argv[1:] or JOBS:
    src, R, mask, excl = JOBS[name]
    tmp = os.path.join(REF, '_%s_clean.png' % name)
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'inpaint.py'), os.path.join(REF, src), tmp,
                    json.dumps(mask), str(R), json.dumps(excl), '6'], check=True)
    Image.open(tmp).convert('RGB').save(os.path.join(REF, '%s-room-clean.webp' % name), 'WEBP', lossless=True, method=6)
    os.remove(tmp)
    print(name, 'done')
