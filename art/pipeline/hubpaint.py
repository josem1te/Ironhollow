"""Painted hub rooms (v0.59): copy Alonzo's room paintings into the game and cut out the props the hero can walk behind.

For each room this writes:
  game/hub_<room>.webp     the painting, unchanged (the room's backdrop)
  game/hub_<room>_fg.webp  only the occluder props, everything else transparent
and prints each occluder's crop rect and foot point (image pixels), which go into PROOM[...].occ in index.html.

An occluder is drawn as a camera-facing sprite standing at its foot point on the floor, so the depth buffer decides
whether the hero (also a sprite standing at his feet) is in front of it or behind it.
"""
import os, shutil, json
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(ROOT, 'art', 'reference')
GAME = os.path.join(ROOT, 'game')

ROOMS = {
    'hall': ('great-hall-concept.webp', {
        'table': ([(795,1030),(860,985),(915,965),(925,925),(975,925),(990,965),(1050,985),(1095,1000),(1135,1040),(1140,1160),
                   (1110,1220),(1120,1265),(1065,1272),(1000,1262),(930,1270),(870,1262),(810,1252),(800,1180),(795,1100)], (962,1150)),
        'fire': ([(455,870),(470,840),(545,800),(560,790),(600,785),(630,760),(660,770),(700,800),(710,815),(790,820),(805,880),
                  (800,1000),(800,1065),(740,1072),(600,1078),(520,1078),(490,1040),(455,960)], (632,958)),
    }),
    'armory': ('armory-room-concept.webp', {
        'mirror': ([(625,860),(650,800),(700,795),(760,800),(790,860),(790,1130),(745,1150),(640,1130),(625,1060)], (705,1105)),
        'rack': ([(870,1250),(890,1210),(940,1195),(975,1150),(1010,1160),(1025,1200),(1010,1390),(960,1412),(890,1408),(865,1370)], (940,1395)),
        'brazier': ([(790,1350),(830,1335),(865,1350),(865,1432),(790,1432)], (828,1420)),
    }),
}

out = {}
for room, (src, occ) in ROOMS.items():
    sp = os.path.join(REF, src)
    shutil.copyfile(sp, os.path.join(GAME, 'hub_%s.webp' % room))
    im = Image.open(sp).convert('RGBA')
    W, H = im.size
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    rects = []
    for name, (poly, foot) in occ.items():
        d.polygon(poly, fill=255)
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        rects.append({'n': name, 'r': [min(xs), min(ys), max(xs), max(ys)], 'f': list(foot)})
    fg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fg.paste(im, (0, 0), mask)
    fg.save(os.path.join(GAME, 'hub_%s_fg.webp' % room), 'WEBP', quality=90, alpha_quality=100, method=6)
    out[room] = rects
print(json.dumps(out))
