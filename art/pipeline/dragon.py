import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
D = math.radians
S = 240/1856
src, _ = load(REF + 'storm-wyrm.webp', S)
FW, FH, OX, OY = 300, 284, 62, 22
rig = Rig(src, FW, FH, OX, OY)
sh = src.shape
P = lambda pts: polymask(sh, pts, S)
WING = P([(30,90),(560,100),(760,240),(1090,560),(1020,650),(830,770),(720,860),(620,890),(520,860),(420,800),(250,830),(150,760),(90,500),(10,450)])
HEAD = P([(930,690),(1330,700),(1340,1170),(1000,1210),(880,1000),(900,840)])
TAIL = P([(30,1150),(460,1060),(520,1240),(380,1360),(320,1500),(720,1620),(720,1856),(80,1760),(20,1400)])
alpha = src[..., 3] > 0
BODY = alpha & ~WING & ~HEAD & ~TAIL
s = lambda x, y: (x*S, y*S)
WP, HP, TP = s(650, 840), s(930, 960), s(470, 1180)
SPINE = [(1000,850),(850,830),(700,860),(560,950),(450,1100),(300,1250),(150,1400),(120,1550),(250,1650),(450,1700)]
WBONE = [(650,840),(700,500),(560,130)]
MOUTH = s(1270, 1060)
def dk(p, k, tint=(1, 1, 1)):
    p = p.copy(); p[..., 0] *= k*tint[0]; p[..., 1] *= k*tint[1]; p[..., 2] *= k*tint[2]; return p
BACK = 0

def frame(t=0, wa=0, wsy=1, tb=0, ta=0, ha=0, hdx=0, hdy=0, dy=0, rot=0, bolts=3, pulse=1.0, breath=0, smearT=None, p2=0, fade=0, seed=0):
    rnd = random.Random(seed*97+int(t*31))
    # back to front: wing, tail, body, head
    f = np.zeros((FH, FW, 4), np.float32)
    if BACK:
        Rig.over(f, dk(rig.part(HEAD, HP, ang=D(ha-8), dx=hdx-6, dy=dy+hdy+4), .32, (.8, .85, 1.1)))
        Rig.over(f, rig.part(TAIL, TP, ang=D(ta), bend=D(tb), blen=110, dy=dy))
        Rig.over(f, dk(rig.part(BODY, (0, 0), dy=dy), .8))
        Rig.over(f, rig.part(WING, WP, ang=D(wa), sy=wsy, dy=dy))
        bolts += 3
    else:
        Rig.over(f, rig.part(WING, WP, ang=D(wa), sy=wsy, dy=dy))
        Rig.over(f, rig.part(TAIL, TP, ang=D(ta), bend=D(tb), blen=110, dy=dy))
        Rig.over(f, rig.part(BODY, (0, 0), dy=dy))
        Rig.over(f, rig.part(HEAD, HP, ang=D(ha), dx=hdx, dy=dy+hdy))
    f = pulse_blue(f, pulse*(1.25 if p2 else 1))
    im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
    nb = bolts + (5 if p2 else 0)
    for i in range(nb):
        x, y = SPINE[rnd.randrange(len(SPINE))]; x, y = x*S+OX, y*S+OY+dy
        bolt(dr, x, y, x+(rnd.random()-.5)*26, y-6-rnd.random()*16, rnd)
    if p2 or bolts > 4:
        for k in range(2):
            a, b = WBONE[k], WBONE[k+1]; bolt(dr, a[0]*S+OX, a[1]*S+OY+dy, b[0]*S+OX, b[1]*S+OY+dy, rnd)
    if breath:
        mx, my = MOUTH[0]+OX+hdx, MOUTH[1]+OY+dy+hdy
        for k in range(3): bolt(dr, mx, my, mx+30+breath*20, my+(k-1)*8+rnd.random()*6, rnd, w=2 if k == 1 else 1)
    if smearT: smear(dr, *smearT, (90, 140, 255), (225, 240, 255))
    fr = np.array(im).astype(np.float32)
    if rot or fade: fr = rot_all(fr, D(rot), 150, 150)
    if fade:
        rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
    return outline(fr)

def build(p2):
    global BK
    sh_ = Sheet(FW, FH); sp = lambda i, n: math.sin(i/n*math.pi*2)
    BK = {
        'idle': [dict(t=i, wa=-8*sp(i, 6), tb=6*sp(i, 6), ta=3*sp(i, 6), ha=2*sp(i, 6), dy=round(-2*sp(i, 6)), seed=i, p2=p2) for i in range(6)],
        'move': [dict(t=i+10, wa=-14*sp(i, 6), tb=9*sp(i, 6), ta=4*sp(i, 6), dy=round(-3*sp(i, 6)), rot=4, seed=i+10, p2=p2) for i in range(6)],
        'flap': [dict(t=30+i, wa=-30*math.cos(i/6*math.pi*2), wsy=.82+.18*abs(math.cos(i/6*math.pi*2)), tb=7*sp(i, 6), dy=round(4*math.sin(i/6*math.pi*2)), seed=30+i, p2=p2) for i in range(6)],
        'glide': [dict(t=40+i, wa=4+3*sp(i, 4), tb=4*sp(i, 4), seed=40+i, p2=p2) for i in range(4)]}
    sh_.add('idle', [frame(t=i, wa=-8*sp(i, 6), tb=6*sp(i, 6), ta=3*sp(i, 6), ha=2*sp(i, 6), dy=round(-2*sp(i, 6)), seed=i, p2=p2) for i in range(6)])
    sh_.add('move', [frame(t=i+10, wa=-14*sp(i, 6), tb=9*sp(i, 6), ta=4*sp(i, 6), dy=round(-3*sp(i, 6)), rot=4, seed=i+10, p2=p2) for i in range(6)])
    kf = lambda ks: [frame(**k, p2=p2) for k in ks]
    sh_.add('w_bite', kf([dict(t=1, ha=-4), dict(t=2, ha=-9, hdx=-1, rot=-3, seed=2), dict(t=3, ha=-14, hdx=-2, rot=-5, bolts=5, seed=3)]))
    sh_.add('a_bite', kf([dict(t=4, ha=12, hdx=3, hdy=2, rot=6, bolts=6, seed=4), dict(t=5, ha=6, hdx=2, rot=3, seed=5), dict(t=6, ha=1, seed=6)]))
    sh_.add('w_swipe', kf([dict(t=7, tb=-10), dict(t=8, tb=-22, ta=-6, rot=3, seed=8), dict(t=9, tb=-32, ta=-10, rot=5, bolts=5, seed=9)]))
    sh_.add('a_swipe', kf([dict(t=10, tb=28, ta=12, rot=-4, bolts=6, seed=10, smearT=(70, 200, 40, 70, math.pi*.55, math.pi*1.15)), dict(t=11, tb=16, ta=6, rot=-2, seed=11), dict(t=12, tb=4, seed=12)]))
    sh_.add('w_breath', kf([dict(t=13, ha=-6, wa=6), dict(t=14, ha=-12, wa=10, rot=-4, bolts=5, seed=14), dict(t=15, ha=-16, wa=14, rot=-6, bolts=7, seed=15)]))
    sh_.add('a_breath', kf([dict(t=16+i, ha=6, hdx=2, wa=-6, rot=3, breath=1+i*.3, bolts=6, seed=16+i) for i in range(3)]))
    sh_.add('w_cast', kf([dict(t=19, wa=10), dict(t=20, wa=20, rot=-4, bolts=7, seed=20), dict(t=21, wa=28, rot=-7, ha=-10, bolts=10, pulse=1.3, seed=21)]))
    sh_.add('a_cast', kf([dict(t=22, wa=-30, wsy=.85, rot=5, ha=8, bolts=12, pulse=1.4, seed=22), dict(t=23, wa=-16, rot=3, bolts=8, seed=23), dict(t=24, wa=-4, bolts=4, seed=24)]))
    sh_.add('flap', [frame(t=30+i, wa=-30*math.cos(i/6*math.pi*2), wsy=.82+.18*abs(math.cos(i/6*math.pi*2)), tb=7*sp(i, 6), dy=round(4*math.sin(i/6*math.pi*2)), seed=30+i, p2=p2) for i in range(6)])
    sh_.add('glide', [frame(t=40+i, wa=4+3*sp(i, 4), tb=4*sp(i, 4), seed=40+i, p2=p2) for i in range(4)])
    sh_.add('flare', kf([dict(t=45, wa=24, rot=-14, ha=-8, bolts=6, seed=45), dict(t=46, wa=30, rot=-18, ha=-10, bolts=8, seed=46)]))
    sh_.add('dive', [frame(t=50+i, wa=-22, wsy=.8, tb=-8, rot=26, ha=6, bolts=6, seed=50+i, p2=p2) for i in range(3)])
    sh_.add('land', kf([dict(t=55, wa=28, rot=-12, seed=55), dict(t=56, wa=14, rot=-5, seed=56), dict(t=57, wa=2, seed=57)]))
    sh_.add('stagger', kf([dict(t=60, rot=-12, ha=14, wa=-12, tb=-6, bolts=1, pulse=.7, seed=60), dict(t=61, rot=-9, ha=18, wa=-16, tb=-4, bolts=1, pulse=.6, seed=61)]))
    sh_.add('death', kf([dict(t=62, rot=-12, ha=16, wa=-18, pulse=.6, bolts=1, seed=62), dict(t=63, rot=18, dy=20, ha=24, wa=-30, pulse=.4, bolts=0, seed=63), dict(t=64, rot=40, dy=40, ha=30, wa=-36, pulse=.2, bolts=0, fade=.3, seed=64), dict(t=65, rot=55, dy=50, ha=30, wa=-40, pulse=.1, bolts=0, fade=.7, seed=65)]))
    global BACK
    BACK = 1
    for r in ('idle', 'move', 'flap', 'glide'):
        a, n = sh_.rows[r]
        sh_.add(r+'B', [frame(**k) for k in BK[r]])
    BACK = 0
    return sh_

meta = {}
for p2 in (0, 1):
    shp = build(p2); R = shp.save(f'{OUT}wyrm{"2" if p2 else ""}.png')
    meta['p2' if p2 else 'p1'] = dict(rows=shp.rows, R=R)
meta.update(FW=FW, FH=FH, C=8, ax=round(700*S+OX), ay=round(1815*S+OY))
json.dump(meta, open(OUT + 'wyrm.json', 'w'))
print(meta['ax'], meta['ay'], meta['p1']['R'])
