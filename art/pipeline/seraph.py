import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
D = math.radians
S = 205/1760
src, _ = load(REF + 'crimson-seraph.png', S)
mir = src[:, ::-1].copy()
FW, FH, OX, OY = 300, 252, 0, 22
OX = (FW - src.shape[1])//2
rig = Rig(src, FW, FH, OX, OY)
sh = src.shape
P = lambda pts: polymask(sh, pts, S)
SWORD = P([(340,850),(440,850),(425,1450),(360,1450)])
ARMP = P([(430,845),(560,685),(620,760),(565,995),(470,995),(440,905)])
_r,_g=src[...,0],src[...,1]
ARM0 = SWORD | ARMP
FILL = ARM0 & (mir[...,0] > mir[...,1]*1.5) & (mir[...,3]>0)
ARM = (SWORD | (ARMP & ~((_r > _g*1.7) & (_r > 110)))) & (src[...,3]>0)
RH = P([(880,850),(1115,865),(1115,965),(880,995)])
LW = (P([(0,250),(330,50),(560,280),(615,520),(570,700),(470,840),(330,860),(330,1440),(260,1690),(0,1530)]) & ~ARM0) | (ARM0 & ~ARM & (src[...,3]>0))
RW = P([(840,280),(1080,50),(1408,250),(1408,1530),(1150,1690),(1060,1420),(1010,1180),(1080,985),(1115,880),(900,760),(845,520)]) & ~RH
ROBE = P([(425,1040),(1015,1040),(1070,1720),(390,1720)]) & ~LW & ~RW & ~ARM
alpha = src[..., 3] > 0
BODY = alpha & ~LW & ~RW & ~ARM & ~ROBE
s = lambda x, y: (x*S, y*S)
LP, RP, AP = s(600, 700), s(808, 700), s(578, 722)
HALO = s(704, 465)
def dk(p, k, tint=(1, 1, 1)):
    p = p.copy(); p[..., 0] *= k*tint[0]; p[..., 1] *= k*tint[1]; p[..., 2] *= k*tint[2]; return p
BACK = 0

def gold_pulse(fr, k):
    r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
    m = (r > 170) & (g > 110) & (b < 120) & (fr[..., 3] > 0)
    fr[..., :3][m] = np.clip(fr[..., :3][m]*k, 0, 255); return fr

def frame(t=0, wl=0, wr=None, arm=0, rot=0, dx=0, dy=0, rib=1.0, glow=1.0, smearT=None, shed=0, ring=0, p2=0, fade=0, seed=0, emb=6):
    rnd = random.Random(seed*131+int(t*17))
    if wr is None: wr = -wl
    wave = lambda SX, SY: (SX + np.sin(t*1.3 + SY*.11)*2.2*rib*np.clip((SY-1040*S)/(560*S), 0, 1.2), SY)
    f = np.zeros((FH, FW, 4), np.float32)
    if BACK:
        hy = HALO[1]+OY+dy+10
        Rig.over(f, dk(rig.part(ARM, AP, ang=D(arm), dx=dx, dy=dy), .3))
        bd = rig.part(BODY, (0, 0), dx=dx, dy=dy); keep = bd[..., :3].copy(); bd = dk(bd, .28, (1.25, .8, .85)); bd[:int(hy), :, :3] = keep[:int(hy)]
        Rig.over(f, bd)
        Rig.over(f, dk(rig.part(ROBE, (0, 0), dx=dx, dy=dy, wave=wave), .42, (1.1, .85, .85)))
        Rig.over(f, rig.part(LW, LP, bend=D(wl), blen=70, vw=60, dx=dx, dy=dy))
        Rig.over(f, rig.part(RW, RP, bend=D(wr), blen=70, vw=60, dx=dx, dy=dy))
    else:
        if arm: Rig.over(f, rig.part(FILL, (0, 0), dx=dx, dy=dy, img=mir))  # fill behind the moved arm with mirrored feathers
        Rig.over(f, rig.part(LW, LP, bend=D(wl), blen=70, vw=60, dx=dx, dy=dy))
        Rig.over(f, rig.part(RW, RP, bend=D(wr), blen=70, vw=60, dx=dx, dy=dy))
        Rig.over(f, rig.part(BODY, (0, 0), dx=dx, dy=dy))
        Rig.over(f, rig.part(ROBE, (0, 0), dx=dx, dy=dy, wave=wave))
        Rig.over(f, rig.part(ARM, AP, ang=D(arm), dx=dx, dy=dy))
    f = gold_pulse(f, glow*(1.15 if p2 else 1))
    if p2:
        m = (f[..., 0] > f[..., 1]+50) & (f[..., 3] > 0); f[..., :3][m] = np.clip(f[..., :3][m]*1.15, 0, 255)
    im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
    hx, hy = HALO[0]+OX+dx, HALO[1]+OY+dy
    for i in range(emb + (10 if p2 else 0)):
        x = rnd.random()*FW; y = rnd.random()*FH*.85
        if abs(x-FW/2) > 18: dr.point((x, y), fill=((255, 210, 90) if rnd.random() < .6 else (255, 140, 60))+(255,))
    if p2:
        for i in range(14):
            a = i/14*math.pi*2; x = hx+math.cos(a)*13; y = hy+math.sin(a)*3.4
            h = 3+rnd.random()*6; dr.line([(x, y), (x+(rnd.random()-.5)*2, y-h)], fill=(255, 150, 40, 255), width=1); dr.point((x, y-h-1), fill=(255, 240, 180, 255))
    if smearT: smear(dr, *smearT, (240, 180, 60), (255, 248, 220))
    for i in range(shed):
        x = rnd.random()*FW*.45; y = 40+rnd.random()*170
        dr.line([(x, y), (x+4, y-1)], fill=((200, 40, 30) if i % 3 else (240, 230, 220))+(255,), width=2)
    if ring:
        for i in range(18):
            a = i/18*math.pi*2; x = FW/2+math.cos(a)*ring*70; y = FH-26+math.sin(a)*ring*10
            dr.line([(x, y), (x+math.cos(a)*4, y+1)], fill=((200, 40, 30) if i % 3 else (240, 230, 220))+(255,), width=2)
    fr = np.array(im).astype(np.float32)
    if rot or fade: fr = rot_all(fr, D(rot), FW/2, FH*.55)
    if fade:
        rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
    return outline(fr)

def build(p2):
    sh_ = Sheet(FW, FH); sp = lambda i, n, o=0: math.sin(i/n*math.pi*2+o)
    kf = lambda ks: [frame(**k, p2=p2) for k in ks]
    sh_.add('idle', [frame(t=i, wl=7*sp(i, 6), dy=round(-2*sp(i, 6)), seed=i, p2=p2) for i in range(6)])
    sh_.add('move', [frame(t=i*1.5, wl=11*sp(i, 6), rot=6, dy=round(-2*sp(i, 6)), rib=1.4, seed=i+6, p2=p2) for i in range(6)])
    sh_.add('w_swipe', kf([dict(t=1, arm=40, wl=4), dict(t=2, arm=95, wl=8, rot=-3, seed=2), dict(t=3, arm=145, wl=12, rot=-5, glow=1.2, seed=3)]))
    sh_.add('a_swipe', kf([dict(t=4, arm=-28, wl=-10, rot=6, glow=1.3, rib=1.4, seed=4, smearT=(FW/2-40, FH*.42, 30, 62, math.pi*1.05, math.pi*.4)), dict(t=5, arm=-12, wl=-5, rot=3, seed=5), dict(t=6, arm=0, seed=6)]))
    sh_.add('w_charge', kf([dict(t=7, wl=8), dict(t=8, wl=16, rot=-4, seed=8), dict(t=9, wl=24, rot=-7, glow=1.2, seed=9)]))
    sh_.add('a_charge', [frame(t=10+i*2, wl=26, rot=38, arm=-60, rib=1.8, glow=1.25, shed=6, seed=10+i, p2=p2) for i in range(3)])
    sh_.add('w_cast', kf([dict(t=13, wl=10, glow=1.1), dict(t=14, wl=20, rot=-2, glow=1.3, emb=12, seed=14), dict(t=15, wl=28, rot=-3, glow=1.5, emb=20, seed=15)]))
    sh_.add('a_cast', kf([dict(t=16, wl=-16, glow=1.6, emb=24, seed=16), dict(t=17, wl=-8, glow=1.3, emb=14, seed=17), dict(t=18, wl=0, glow=1.1, seed=18)]))
    sh_.add('hover', [frame(t=20+i, wl=20*sp(i, 6), dy=round(4*sp(i, 6, math.pi/2)), rib=1.2, glow=1.2, emb=10, seed=20+i, p2=p2) for i in range(6)])
    sh_.add('glide', [frame(t=30+i, wl=10+3*sp(i, 4), rot=10, rib=1.5, seed=30+i, p2=p2) for i in range(4)])
    sh_.add('dive', [frame(t=40+i*2, wl=34, rot=78, rib=1.8, glow=1.2, shed=12, seed=40+i, p2=p2) for i in range(3)])
    sh_.add('land', kf([dict(t=45, wl=26, rot=-6, ring=.5, shed=4, seed=45), dict(t=46, wl=18, ring=.85, seed=46), dict(t=47, wl=6, ring=1.1, seed=47)]))
    sh_.add('stagger', kf([dict(t=50, wl=-14, rot=-10, glow=.7, arm=-10, seed=50), dict(t=51, wl=-18, rot=-8, glow=.6, arm=-6, seed=51)]))
    sh_.add('death', kf([dict(t=52, wl=-18, rot=-10, glow=.6, seed=52), dict(t=53, wl=-26, rot=20, dy=16, glow=.4, shed=10, seed=53), dict(t=54, wl=-32, rot=60, dy=30, glow=.2, shed=14, fade=.35, seed=54), dict(t=55, wl=-36, rot=85, dy=40, glow=.1, shed=16, fade=.75, seed=55)]))
    global BACK
    BACK = 1
    sh_.add('idleB', [frame(t=i, wl=7*sp(i, 6), dy=round(-2*sp(i, 6)), seed=i, p2=p2) for i in range(6)])
    sh_.add('moveB', [frame(t=i*1.5, wl=11*sp(i, 6), rot=-6, dy=round(-2*sp(i, 6)), rib=1.4, seed=i+6, p2=p2) for i in range(6)])
    sh_.add('hoverB', [frame(t=20+i, wl=20*sp(i, 6), dy=round(4*sp(i, 6, math.pi/2)), rib=1.2, glow=1.2, emb=10, seed=20+i, p2=p2) for i in range(6)])
    sh_.add('glideB', [frame(t=30+i, wl=10+3*sp(i, 4), rot=-10, rib=1.5, seed=30+i, p2=p2) for i in range(4)])
    BACK = 0
    return sh_

meta = {}
for p2 in (0, 1):
    shp = build(p2); R = shp.save(f'{OUT}seraph{"2" if p2 else ""}.png')
    meta['p2' if p2 else 'p1'] = dict(rows=shp.rows, R=R)
meta.update(FW=FW, FH=FH, C=8, ax=FW//2, ay=round(1690*S+OY))
json.dump(meta, open(OUT + 'seraph.json', 'w'))
print(meta['ax'], meta['ay'], meta['p1']['R'])
