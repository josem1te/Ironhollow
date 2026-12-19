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

IDS = {'hall', 'shrine', 'forge', 'cast'}



def pew(n, tl, tr, br, bl, k=3):
    """a long diagonal pew cut into k pieces along its length, each with its own foot on the pew's front edge, so a hero
    beside one end sorts against that end and not the far one (v0.63)"""
    L = lambda a, b, s: (round(a[0] + (b[0] - a[0]) * s), round(a[1] + (b[1] - a[1]) * s))
    out = {}
    for i in range(k):
        s0, s1 = i / k, (i + 1) / k
        poly = [L(tl, tr, s0), L(tl, tr, s1), L(bl, br, s1), L(bl, br, s0)]
        fx, fy = L(bl, br, (s0 + s1) / 2)
        out['%s%d' % (n, i)] = (poly, (fx, fy - 8))
    return out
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
    # v0.63: the Shrine and Forge paintings with their knight removed (art/pipeline/inpaint.py; masks in clean_rooms.py)
    'shrine': ('shrine-room-clean.webp', dict(
        **pew('pewL1', (313, 1273), (560, 1175), (562, 1305), (315, 1398)),
        **pew('pewL2', (420, 1345), (670, 1245), (670, 1372), (422, 1478)),
        **pew('pewL3', (530, 1455), (773, 1330), (775, 1452), (532, 1562)),
        **pew('pewR1', (777, 1050), (1013, 950), (1013, 1075), (777, 1155)),
        **pew('pewR2', (877, 1125), (1125, 1027), (1125, 1150), (877, 1255)),
        **pew('pewR3', (993, 1205), (1240, 1100), (1240, 1230), (993, 1315)),
        brazier=([(1086, 1290), (1120, 1280), (1156, 1292), (1156, 1352), (1120, 1362), (1086, 1352)], (1120, 1352)),
        ctable=([(732, 1440), (760, 1428), (795, 1440), (795, 1498), (760, 1505), (732, 1498)], (762, 1500)),
        rail=([(625, 1595), (930, 1488), (960, 1490), (990, 1532), (990, 1600), (660, 1712), (615, 1672)], (820, 1615)),
        post=([(1212, 1395), (1260, 1385), (1292, 1405), (1292, 1510), (1240, 1520), (1212, 1500)], (1252, 1510)),
    )),
    'forge': ('forge-room-clean.webp', {
        'anvil': ([(502,1090),(540,1040),(600,1008),(690,1018),(714,1080),(714,1228),(650,1256),(560,1252),(500,1226),(498,1150)], (606,1240)),
        'barrel': ([(936,1075),(950,1035),(1000,1022),(1072,1028),(1116,1048),(1124,1100),(1124,1226),(1080,1264),(1000,1268),(944,1242),(934,1170)], (1030,1252)),
        'grind': ([(98,1272),(140,1228),(242,1232),(302,1280),(306,1392),(252,1412),(108,1402)], (205,1398)),
        'crate': ([(298,1430),(372,1398),(447,1430),(447,1502),(376,1534),(298,1506)], (372,1524)),
        'barrel2': ([(406,1480),(455,1462),(502,1480),(502,1562),(455,1578),(408,1562)], (455,1572)),
        'barrel3': ([(503,1460),(540,1448),(580,1462),(580,1522),(540,1532),(503,1522)], (541,1530)),
        'ingots': ([(518,1540),(580,1512),(648,1545),(642,1602),(580,1618),(520,1592)], (582,1608)),
        'bucket': ([(398,995),(440,978),(484,995),(484,1062),(440,1078),(398,1062)], (441,1072)),
        'bench': ([(1018,880),(1060,818),(1376,846),(1376,1162),(1298,1166),(1036,1104)], (1190,1150)),
    }),
    # v1.04: Alonzo's Cast gallery painting. The statues stand against the walls, so the hero only passes behind the
    # empty plinth in the middle and the two candle stands at the front left.
    # v1.05: from the cleaned painting (clean_rooms.py cast), with the four dust-sheeted figures painted out
    'cast': ('cast-gallery-room-clean.webp', {
        'plinth': ([(808,1205),(880,1168),(952,1203),(952,1262),(880,1298),(808,1265)], (880,1255)),
        'stand1': ([(38,1150),(55,1128),(85,1128),(98,1150),(98,1188),(68,1200),(38,1188)], (68,1192)),
        'stand2': ([(115,1195),(140,1170),(175,1172),(186,1200),(186,1245),(150,1262),(115,1245)], (150,1255)),
    }),    'armory': ('armory-room-concept.webp', {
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
    # ids are steps of 16, smaller when a room has more than 15 cut-outs so every id still fits in the 8-bit alpha
    stp = min(16, 250 // (len(items) + len(SPLIT.get(room, {})))) if ids else 16
    for i, (name, (poly, foot)) in enumerate(items):
        d.polygon(poly, fill=(i + 1) * stp if ids else 255)
        xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
        e = {'n': name, 'r': [min(xs), min(ys), max(xs), max(ys)], 'f': list(foot)}
        if ids:
            e['id'] = (i + 1) * stp
        rects.append(e)
    nxt = len(items) + 1
    for name, (sy, foot) in SPLIT.get(room, {}).items() if ids else []:
        cid = next(e['id'] for e in rects if e['n'] == name); r = next(e['r'] for e in rects if e['n'] == name)
        px = mask.load()
        for y in range(sy, r[3] + 1):
            for x in range(r[0], r[2] + 1):
                if px[x, y] == cid: px[x, y] = nxt * stp
        rects.append({'n': name + 'f', 'r': [r[0], sy, r[2], r[3]], 'f': list(foot), 'id': nxt * stp}); nxt += 1
    fg = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fg.paste(im, (0, 0), mask.point(lambda a: 255 if a else 0))
    if ids:
        fg.putalpha(mask)
        fg.save(os.path.join(GAME, 'hub_%s_fg.webp' % room), 'WEBP', lossless=True, method=6)
    else:
        fg.save(os.path.join(GAME, 'hub_%s_fg.webp' % room), 'WEBP', quality=90, alpha_quality=100, method=6)
    out[room] = rects
# v1.04: the dust sheet that covers a statue until its boss is beaten, cut from the sheet on the left wall
if 'cast' in want:
    im = Image.open(os.path.join(REF, 'cast-gallery-room-concept.webp')).convert('RGBA')
    poly = [(296,740),(306,745),(314,762),(322,785),(330,830),(337,880),(345,920),(352,942),(300,948),(250,942),(253,915),(258,870),(262,820),(268,785),(277,760),(287,744)]
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(poly, fill=255)
    from PIL import ImageFilter
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.paste(im, (0, 0), m)
    sh.crop((246, 736, 356, 952)).save(os.path.join(GAME, 'hub_cast_sheet.webp'), 'WEBP', quality=92, alpha_quality=100, method=6)
    # v1.05: the four painted sheets themselves, in place, drawn over the cleaned painting until each knight is beaten
    KS = [[(296,736),(308,742),(316,762),(324,785),(332,830),(339,880),(347,920),(355,944),(300,951),(247,944),(250,915),(255,870),(259,820),(265,785),(275,760),(285,740)],
          [(560,572),(576,574),(590,600),(602,640),(614,700),(627,750),(632,792),(575,802),(518,794),(520,750),(528,700),(536,640),(546,600)],
          [(700,498),(713,500),(726,514),(734,545),(740,600),(746,650),(750,700),(752,740),(700,748),(678,743),(678,690),(664,650),(666,600),(672,545),(684,510)],
          [(1045,733),(1060,735),(1070,760),(1080,800),(1090,850),(1100,900),(1110,946),(1060,957),(1010,950),(1018,900),(1026,850),(1031,800),(1036,760)]]
    m = Image.new('L', im.size, 0); dk = ImageDraw.Draw(m)
    for p in KS: dk.polygon(p, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(1.2))
    ks = Image.new('RGBA', im.size, (0, 0, 0, 0)); ks.paste(im, (0, 0), m)
    ks.crop((240, 525, 1120, 965)).save(os.path.join(GAME, 'hub_cast_ks.webp'), 'WEBP', quality=92, alpha_quality=100, method=6)
print(json.dumps(out))
