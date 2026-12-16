import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
D = math.radians
S = .19
src, _ = load(REF + 'pale-wraith.png', S, th=6)
FW, FH = 300, 262
OX = round(FW/2 - 640*S); OY = round(250 - 1485*S)
rig = Rig(src, FW, FH, OX, OY)
sh = src.shape
P = lambda pts: polymask(sh, pts, S)
HEAD = P([(700,560),(920,560),(915,765),(700,765)])
JAW = P([(715,765),(895,765),(885,1080),(730,1080)])
ARM = P([(700,900),(830,880),(960,1010),(1060,1100),(1240,1180),(1240,1370),(1050,1350),(970,1220),(880,1135),(760,1090),(690,1005)])
LEGL = P([(470,1185),(690,1185),(690,1520),(455,1520)]) & ~ARM
LEGR = P([(690,1165),(940,1165),(940,1520),(690,1520)]) & ~ARM
MANE = P([(60,1520),(190,880),(400,500),(560,360),(760,360),(930,400),(930,560),(700,560),(690,780),(660,1100),(560,1185),(470,1185),(455,1520)]) & ~HEAD & ~JAW & ~ARM
alpha = src[..., 3] > 0
BODY = alpha & ~HEAD & ~JAW & ~ARM & ~LEGL & ~LEGR & ~MANE
s = lambda x, y: (x*S, y*S)
HP, JP, AP, MP, LLP, LRP = s(760,790), s(805,768), s(740,930), s(660,760), s(590,1185), s(800,1170)
EYE = s(852, 700)
def dk(p, k, tint=(1, 1, 1)):
    p = p.copy(); p[..., 0] *= k*tint[0]; p[..., 1] *= k*tint[1]; p[..., 2] *= k*tint[2]; return p
BACK = 0

def frame(t=0, ma=0, mw=1.0, ha=0, jaw=1.0, arm=0, ll=0, lr=0, rot=0, dx=0, dy=0, sink=0, glow=1.0, smearT=None, wisps=0, p2=0, fade=0, seed=0):
    rnd = random.Random(seed*53+int(t*29))
    wave = lambda SX, SY: (SX + np.sin(t*1.4 + SY*.09)*1.6*mw*np.clip((MP[0]-SX)/60, 0, 1.4), SY)
    f = np.zeros((FH, FW, 4), np.float32)
    if BACK:
        Rig.over(f, dk(rig.part(ARM, AP, ang=D(arm), dx=dx, dy=dy), .35))
        Rig.over(f, dk(rig.part(JAW, JP, ang=D(ha*.6), sy=jaw, dx=dx, dy=dy), .12, (1, 1.1, 1.15)))
        Rig.over(f, dk(rig.part(HEAD, HP, ang=D(ha), dx=dx, dy=dy), .12, (1, 1.1, 1.15)))
        Rig.over(f, rig.part(LEGL, LLP, ang=D(ll), dx=dx, dy=dy))
        Rig.over(f, rig.part(LEGR, LRP, ang=D(lr), dx=dx, dy=dy))
        Rig.over(f, rig.part(BODY, (0, 0), dx=dx, dy=dy))
        Rig.over(f, rig.part(MANE, MP, bend=D(ma), blen=110, dx=dx, dy=dy, wave=wave))
        Rig.over(f, rig.part(MANE, (MP[0]+14, MP[1]-6), bend=D(-ma), blen=110, dx=dx+22, dy=dy+2, wave=wave, sx=.7))
        glow = 0
    else:
        Rig.over(f, rig.part(MANE, MP, bend=D(ma), blen=110, dx=dx, dy=dy, wave=wave))
        Rig.over(f, rig.part(LEGL, LLP, ang=D(ll), dx=dx, dy=dy))
        Rig.over(f, rig.part(LEGR, LRP, ang=D(lr), dx=dx, dy=dy))
        Rig.over(f, rig.part(BODY, (0, 0), dx=dx, dy=dy))
        Rig.over(f, rig.part(JAW, JP, ang=D(ha*.6), sy=jaw, dx=dx, dy=dy))
        Rig.over(f, rig.part(HEAD, HP, ang=D(ha), dx=dx, dy=dy))
        Rig.over(f, rig.part(ARM, AP, ang=D(arm), dx=dx, dy=dy))
    im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
    ex, ey = EYE[0]+OX+dx, EYE[1]+OY+dy
    g = glow*(1.4 if p2 else 1)
    if g > 1.05:
        r = 1.5*g; dr.ellipse([ex-r, ey-r, ex+r, ey+r], fill=(235, 250, 255, 255))
        for k in range(int(4*g)): dr.point((ex+2+k, ey+(rnd.random()-.5)*2), fill=(150, 230, 255, 255))
    if p2:
        jx, jy = s(800, 900); jx += OX+dx; jy += OY+dy
        for k in range(10): dr.point((jx+(rnd.random()-.5)*20, jy+rnd.random()*40*jaw), fill=(200, 40, 50, 255))
    for i in range(wisps + (8 if p2 else 0)):
        x = OX+dx+rnd.random()*200; y = 30+rnd.random()*190
        col = (127, 240, 224) if rnd.random() < .6 else (60, 160, 150)
        dr.line([(x, y), (x+(rnd.random()-.5)*3, y-3-rnd.random()*4)], fill=col+(255,), width=1)
    if smearT: smear(dr, *smearT, (90, 210, 200), (225, 255, 250))
    fr = np.array(im).astype(np.float32)
    if rot or fade: fr = rot_all(fr, D(rot), FW*.55, 246)
    if sink:
        gy = 248; off = int(sink*200)
        sh2 = np.zeros_like(fr); sh2[off:] = fr[:FH-off]; sh2[gy:] = 0; fr = sh2
        rr = np.random.RandomState(seed+7)
        for k in range(30):
            x = int(OX+rr.rand()*210); y = gy-1-int(rr.rand()*4)
            if 0 <= x < FW: fr[y, x] = [127, 240, 224, 255] if k % 2 else [40, 80, 76, 255]
    if fade:
        rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
    return outline(fr)

def build(p2):
    sh_ = Sheet(FW, FH); sp = lambda i, n, o=0: math.sin(i/n*math.pi*2+o)
    kf = lambda ks: [frame(**k, p2=p2) for k in ks]
    sh_.add('idle', [frame(t=i, ma=3*sp(i, 6), ha=2*sp(i, 6, 1), jaw=1+.05*sp(i, 6), arm=4*sp(i, 6, 2), dy=round(sp(i, 6)), seed=i, p2=p2) for i in range(6)])
    sh_.add('move', [frame(t=i*1.6, ma=6+4*sp(i, 6), mw=1.6, ha=3*sp(i, 6), arm=10*sp(i, 6), ll=10*sp(i, 6), lr=-10*sp(i, 6), rot=4, dy=round(-2*abs(sp(i, 6))), seed=i+6, p2=p2) for i in range(6)])
    sh_.add('w_swipe', kf([dict(t=1, arm=-30, ha=-3), dict(t=2, arm=-70, ha=-6, ma=-4, rot=-3, glow=1.2, seed=2), dict(t=3, arm=-110, ha=-9, ma=-8, rot=-5, jaw=1.15, glow=1.4, seed=3)]))
    sh_.add('a_swipe', kf([dict(t=4, arm=28, ha=6, ma=8, rot=6, jaw=1.2, glow=1.4, seed=4, smearT=(205, 150, 40, 80, -math.pi*.6, math.pi*.25)), dict(t=5, arm=16, ha=3, ma=5, rot=3, seed=5), dict(t=6, arm=4, seed=6)]))
    sh_.add('w_charge', kf([dict(t=7, rot=-3, ha=-4), dict(t=8, rot=-6, ha=-8, ma=-6, arm=-10, ll=-6, lr=6, seed=8), dict(t=9, rot=-8, ha=-10, ma=-10, arm=-16, ll=-10, lr=10, glow=1.3, seed=9)]))
    sh_.add('a_charge', [frame(t=10+i*2, rot=18, ha=8, ma=14+3*sp(i, 3), mw=2, arm=-45, ll=14*sp(i, 3), lr=-14*sp(i, 3), jaw=1.25, glow=1.4, seed=10+i, p2=p2) for i in range(3)])
    sh_.add('w_cast', kf([dict(t=13, arm=-40, ha=-6, jaw=1.1, wisps=6, seed=13), dict(t=14, arm=-75, ha=-12, jaw=1.25, ma=-5, wisps=12, glow=1.4, seed=14), dict(t=15, arm=-95, ha=-16, jaw=1.4, ma=-9, wisps=18, glow=1.7, seed=15)]))
    sh_.add('a_cast', kf([dict(t=16, arm=-30, ha=8, jaw=1.45, ma=6, rot=4, wisps=22, glow=1.8, seed=16), dict(t=17, arm=-12, ha=4, jaw=1.2, wisps=12, glow=1.3, seed=17), dict(t=18, arm=0, jaw=1.05, wisps=4, seed=18)]))
    sh_.add('w_sink', kf([dict(t=19, sink=.12, ha=-4, wisps=8, seed=19), dict(t=20, sink=.5, ha=-8, ma=-6, wisps=14, seed=20)]))
    sh_.add('emerge', kf([dict(t=21, sink=.7, ha=-10, jaw=1.3, wisps=14, glow=1.6, seed=21), dict(t=22, sink=.35, ha=-12, jaw=1.4, ma=-8, wisps=12, glow=1.6, seed=22), dict(t=23, ha=-6, jaw=1.2, ma=-4, wisps=6, glow=1.3, seed=23)]))
    sh_.add('stagger', kf([dict(t=24, rot=-10, ha=12, arm=20, ma=8, glow=.7, seed=24), dict(t=25, rot=-8, ha=16, arm=26, ma=10, glow=.6, seed=25)]))
    sh_.add('death', kf([dict(t=26, rot=-10, ha=14, arm=24, glow=.6, seed=26), dict(t=27, rot=12, dy=12, ha=20, arm=40, ma=12, glow=.4, wisps=10, seed=27), dict(t=28, rot=30, dy=24, ha=26, arm=50, ma=16, glow=.2, wisps=16, fade=.4, seed=28), dict(t=29, rot=40, dy=30, ha=28, arm=55, ma=18, glow=0, wisps=20, fade=.8, seed=29)]))
    global BACK
    BACK = 1
    sh_.add('idleB', [frame(t=i, ma=3*sp(i, 6), ha=2*sp(i, 6, 1), jaw=1+.05*sp(i, 6), arm=4*sp(i, 6, 2), dy=round(sp(i, 6)), seed=i, p2=p2) for i in range(6)])
    sh_.add('moveB', [frame(t=i*1.6, ma=6+4*sp(i, 6), mw=1.6, ha=3*sp(i, 6), arm=10*sp(i, 6), ll=10*sp(i, 6), lr=-10*sp(i, 6), rot=-4, dy=round(-2*abs(sp(i, 6))), seed=i+6, p2=p2) for i in range(6)])
    BACK = 0
    return sh_

meta = {}
for p2 in (0, 1):
    shp = build(p2); R = shp.save(f'{OUT}wraith{"2" if p2 else ""}.png')
    meta['p2' if p2 else 'p1'] = dict(rows=shp.rows, R=R)
meta.update(FW=FW, FH=FH, C=8, ax=round(700*S+OX), ay=round(1485*S+OY))
json.dump(meta, open(OUT + 'wraith.json', 'w'))
print(meta['ax'], meta['ay'], meta['p1']['R'])
