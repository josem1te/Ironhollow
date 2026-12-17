"""Painted hub rooms: copy Alonzo's room paintings into the game and cut out the props the hero can walk behind.

For each room this writes:
  game/hub_<room>.webp     the painting, unchanged (the room's backdrop)
  game/hub_<room>_fg.webp  only the occluder props, everything else transparent
and prints each occluder's crop rect and foot point (image pixels), which go into PROOM[...].occ in index.html.

An occluder is drawn as a camera-facing plane standing at its foot point on the floor, so the depth buffer decides
whether the hero (also a sprite standing at his feet) is in front of it or behind it.

v0.62 (Great Hall objects): rooms listed in IDS give every prop its own id, stored in the cut-out's alpha
(id*16), so props whose outlines overlap no longer draw each other's pixels. Where outlines overlap, the prop
nearer the camera (larger foot v) owns the pixel. The file is saved lossless so the ids survive.
Usage: hubpaint.py [room ...]   (no arguments: every room)
"""
import os, sys, shutil, json
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(ROOT, 'art', 'reference')
GAME = os.path.join(ROOT, 'game')

IDS = {'hall'}
# chairs that face the camera are split at the seat: the part below seat y (seat front and arms) becomes its own
# cut-out <name>f standing at the chair's front edge, so a seated hero is drawn between the chair's back and its arms
SPLIT = {'hall': {'chair1': (884, (505, 946)), 'chair2': (862, (581, 926)), 'chair3': (878, (752, 938))}}
ROOMS = {
    'hall': ('great-hall-concept.webp', {
        # the round war table with its candelabra and pedestal; foot = the floor under the table's middle
        'table': ([(800,1110),(808,1070),(830,1040),(870,1015),(920,1003),(922,945),(972,940),(975,1003),(1030,1008),(1075,1022),
                   (1100,1040),(1115,1065),(1123,1110),(1116,1150),(1095,1180),(1060,1200),(1010,1215),(976,1220),(976,1254),
                   (939,1254),(939,1220),(900,1215),(855,1200),(825,1180),(805,1150)], (962,1155)),
        'fire': ([(565,935),(590,905),(625,840),(670,845),(700,915),(742,955),(737,997),(680,1022),(603,1020),(565,985)], (653,968)),
        'chair1': ([(458,842),(512,838),(518,876),(552,886),(553,942),(470,940),(458,895)], (505,908)),
        'chair2': ([(540,803),(602,798),(607,868),(621,876),(619,917),(558,919),(540,860)], (581,888)),
        'chair3': ([(703,858),(738,815),(799,832),(799,912),(790,939),(738,937),(703,897)], (752,900)),
        'chair4': ([(493,968),(542,972),(592,1003),(588,1070),(560,1079),(503,1067),(490,1010)], (541,1045)),
        'chair5': ([(700,998),(740,982),(787,988),(802,1010),(802,1052),(786,1072),(718,1068),(700,1040)], (751,1040)),
        'stool1': ([(818,1210),(844,1200),(870,1210),(870,1265),(844,1272),(818,1265)], (844,1250)),
        'stool2': ([(1067,1210),(1095,1200),(1123,1210),(1123,1265),(1095,1273),(1067,1265)], (1095,1250)),
        'stool3': ([(1125,1118),(1150,1108),(1176,1118),(1176,1175),(1150,1183),(1125,1175)], (1150,1162)),
        'ashkeeper': ([(250,908),(275,905),(292,925),(300,960),(310,1010),(308,1066),(268,1072),(226,1066),(224,1010),(232,960),(240,925)], (265,1064)),
        'sidetable': ([(428,940),(458,935),(460,922),(474,922),(480,940),(482,975),(470,1000),(432,1000)], (455,988)),
    }),
    'armory': ('armory-room-concept.webp', {
        'mirror': ([(625,860),(650,800),(700,795),(760,800),(790,860),(790,1130),(745,1150),(640,1130),(625,1060)], (705,1105)),
        'rack': ([(870,1250),(890,1210),(940,1195),(975,1150),(1010,1160),(1025,1200),(1010,1390),(960,1412),(890,1408),(865,1370)], (940,1395)),
        'brazier': ([(790,1350),(830,1335),(865,1350),(865,1432),(790,1432)], (828,1420)),
    }),
}

want = set(sys.argv[1:]) or set(ROOMS)
out = {}
for room, (src, occ) in ROOMS.items():
    if room not in want:
        continue
    sp = os.path.join(REF, src)
    shutil.copyfile(sp, os.path.join(GAME, 'hub_%s.webp' % room))
    im = Image.open(sp).convert('RGBA')
    W, H = im.size
    mask = Image.new('L', (W, H), 0)
    d = ImageDraw.Draw(mask)
    rects = []
    ids = room in IDS
    items = sorted(occ.items(), key=lambda kv: kv[1][1][1]) if ids else list(occ.items())
    for i, (name, (poly, foot)) in enumerate(items):
        d.polygon(poly, fill=(i + 1) * 16 if ids else 255)
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        e = {'n': name, 'r': [min(xs), min(ys), max(xs), max(ys)], 'f': list(foot)}
        if ids:
            e['id'] = (i + 1) * 16
        rects.append(e)
    nxt = len(items) + 1
    for name, (sy, foot) in SPLIT.get(room, {}).items() if ids else []:
        cid = next(e['id'] for e in rects if e['n'] == name); r = next(e['r'] for e in rects if e['n'] == name)
        px = mask.load()
        for y in range(sy, r[3] + 1):
            for x in range(r[0], r[2] + 1):
                if px[x, y] == cid: px[x, y] = nxt * 16
        rects.append({'n': name + 'f', 'r': [r[0], sy, r[2], r[3]], 'f': list(foot), 'id': nxt * 16}); nxt += 1
    fg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fg.paste(im, (0, 0), mask.point(lambda a: 255 if a else 0))
    if ids:
        fg.putalpha(mask)
        fg.save(os.path.join(GAME, 'hub_%s_fg.webp' % room), 'WEBP', lossless=True, method=6)
    else:
        fg.save(os.path.join(GAME, 'hub_%s_fg.webp' % room), 'WEBP', quality=90, alpha_quality=100, method=6)
    out[room] = rects
print(json.dumps(out))
