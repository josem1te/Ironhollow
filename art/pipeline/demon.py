import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
from scipy import ndimage
D = math.radians
S = .16
# custom cut-out: the concept sits on pure black, and much of his armor is nearly black too,
# so keep everything above 0 and fill the small enclosed gaps
im = np.array(Image.open(REF + 'demon-king-PLACEHOLDER.webp').convert('RGB')).astype(np.float32)
a = im.max(2) > 2
lab, n = ndimage.label(~a)
sizes = ndimage.sum(np.ones_like(lab), lab, range(n+1))
for i in range(1, n+1):
    if sizes[i] < 2500 and not (lab[0] == i).any(): a[lab == i] = True
pre = np.dstack([im*a[..., None], a*255.0]).astype(np.uint8)
W, H = im.shape[1], im.shape[0]
sm = np.array(Image.fromarray(pre, 'RGBA').resize((round(W*S), round(H*S)), Image.BOX)).astype(np.float32)
al = sm[..., 3:4]; rgb = np.where(al > 0, sm[..., :3]*255/np.maximum(al, 1), 0)
src = np.dstack([np.clip(rgb, 0, 255), (al[..., 0] > 110)*255.0]).astype(np.float32)
mir = src[:, ::-1].copy()

FW, FH = 300, 290
OX = round(150-708*S); OY = 12
rig = Rig(src, FW, FH, OX, OY)
sh = src.shape
P = lambda pts: polymask(sh, pts, S)
HEAD = P([(540,250),(620,180),(830,200),(900,420),(860,720),(780,745),(640,745),(580,620),(540,420)])
ARML = P([(90,430),(330,420),(470,520),(560,620),(520,760),(440,900),(420,1100),(390,1300),(300,1420),(80,1420),(60,1200),(80,800)]) & ~HEAD
ARMR = P([(930,640),(1060,620),(1150,760),(1170,1000),(1220,1180),(1225,1395),(1030,1395),(1010,1200),(960,1000),(920,800)])
LEGL = P([(380,1120),(640,1120),(660,1460),(540,1630),(300,1630),(350,1400)])
LEGR = P([(780,1120),(1000,1120),(1060,1400),(1085,1630),(780,1630),(760,1400)])
alpha = src[..., 3] > 0
BODY = alpha & ~HEAD & ~ARML & ~ARMR & ~LEGL & ~LEGR
# v0.29: the torso outline. When an arm swings away it leaves a gap where it covered the body; only the part of the gap
# inside this outline gets filled, so no dark ghost of the whole arm (claws, spikes) shows behind him any more
TORSO = P([(470,400),(960,420),(1010,700),(990,1130),(430,1130),(440,700)])
s = lambda x, y: (x*S, y*S)
HP, ALP, ARP, LLP, LRP = s(720, 745), s(440, 620), s(990, 660), s(520, 1130), s(880, 1130)
CHEST = s(720, 860)
CROWN = [s(625, 190), s(805, 205), s(560, 270), s(860, 300)]

def dk(p, k, keep_red=0):
    p = p.copy(); red = (p[..., 0] > p[..., 1]*2.2) & (p[..., 0] > 90)
    q = p[..., :3]*k
    if keep_red: q[red] = p[..., :3][red]*keep_red
    p[..., :3] = q; return p

def molten(fr, k):
    r, g = fr[..., 0], fr[..., 1]
    m = (r > g*2.2) & (r > 90) & (fr[..., 3] > 0)
    fr[..., 0][m] = np.clip(r[m]*k, 0, 255); fr[..., 1][m] = np.clip(g[m]*k*(1.2 if k > 1.2 else 1), 0, 255)
    return fr

def frame(t=0, al=0, ar=0, ll=0, lr=0, ha=0, hdy=0, hsy=1.0, dx=0, dy=0, sx=1.0, sy=1.0, rot=0, glow=1.0, roar=0, smearT=None, embers=0, crack=0, p2=0, fade=0, back=0, seed=0):
    rnd = random.Random(seed*71+int(t*13))
    f = np.zeros((FH, FW, 4), np.float32)
    piv = (CHEST[0], 1630*S)
    def PT(mask, pivot, ang=0, ddx=0, ddy=0, ssy=1.0, img=None):
        return rig.part(mask, pivot, ang=D(ang), dx=dx+ddx, dy=dy+ddy, sy=ssy, img=img)
    if back:
        # from behind: mirrored so the spiked shell swaps sides, face gone, molten cracks and crown still burning
        lay = [PT(LEGL, LLP, ll), PT(LEGR, LRP, lr), PT(BODY, (0, 0)), PT(ARML, ALP, al), PT(ARMR, ARP, ar)]
        cxb, cyb = CHEST[0]+OX+dx, CHEST[1]+OY+dy; yy, xx = np.mgrid[0:FH, 0:FW]; ch = ((xx-cxb)/30)**2+((yy-cyb)/34)**2 < 1
        for L in lay:
            L = dk(L, .55, .7); L[ch, :3] *= .3; Rig.over(f, L)
        hd = PT(HEAD, HP, ha, ddy=hdy, ssy=hsy)
        top = int(HP[1]-50*1)  # keep spike tips bright, drown the visor
        hd2 = dk(hd, .22); hd2[:int(OY+dy+320*S)] = hd[:int(OY+dy+320*S)]
        Rig.over(f, hd2)
        f = f[:, ::-1].copy()
    else:
        Rig.over(f, dk(PT(ARMR & TORSO, ARP, 0), .55))  # fill the torso under a raised arm so it never leaves a hole
        Rig.over(f, dk(PT(ARML & TORSO, ALP, 0), .55))
        Rig.over(f, PT(LEGL, LLP, ll)); Rig.over(f, PT(LEGR, LRP, lr))
        Rig.over(f, PT(BODY, (0, 0)))
        Rig.over(f, PT(HEAD, HP, ha, ddy=hdy, ssy=hsy))
        Rig.over(f, PT(ARMR, ARP, ar)); Rig.over(f, PT(ARML, ALP, al))
    f = molten(f, glow*(1.25 if p2 else 1))
    im_ = Image.fromarray(np.clip(f, 0, 255).astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im_)
    cx, cy = CHEST[0]+OX+dx, CHEST[1]+OY+dy
    if not back:
        g = glow*(1.35 if p2 else 1)
        if g > 1.05 or p2:
            # the chest splits: a hot seam opens down the sternum
            w = 2+int(4*(g-1)) + (3 if p2 else 0)
            for y in range(-26, 30):
                ww = max(0, w-abs(y)//8)
                for x in range(-ww, ww+1):
                    if rnd.random() < .85: dr.point((cx+x+math.sin(y*.5)*2, cy+y), fill=(255, 120+int(80*rnd.random()), 40, 255) if abs(x) < ww-1 else (255, 60, 30, 255))
        if roar:
            mx, my = HP[0]+OX+dx, HP[1]-14+OY+dy+hdy
            for k in range(int(10*roar)):
                a_ = rnd.random()*math.pi; r_ = 6+rnd.random()*18*roar
                dr.point((mx+math.cos(a_)*r_*1.4, my+math.sin(a_)*r_*.5), fill=(255, 90, 40, 255))
    if p2:
        for (x0, y0) in CROWN:
            x0 += OX+dx; y0 += OY+dy+hdy
            if back: x0 = FW-1-x0
            for k in range(4): dr.point((x0+(rnd.random()-.5)*3, y0-1-k-rnd.random()*3), fill=((255, 200, 80) if k < 2 else (255, 90, 30))+(255,))
    for i in range(embers + (10 if p2 else 0)):
        x = OX+dx+20+rnd.random()*190; y = 20+rnd.random()*230
        dr.point((x, y), fill=((255, 90, 40) if rnd.random() < .6 else (255, 200, 90))+(255,))
    if crack:
        gy = FH-16
        for k in range(int(14*crack)):
            x0 = FW/2+(rnd.random()-.5)*40; x1 = x0+(rnd.random()-.5)*120*crack
            dr.line([(x0, gy), (x1, gy+(rnd.random()-.5)*6)], fill=(255, 70, 30, 255), width=1)
    if smearT: smear(dr, *smearT, (230, 50, 40), (255, 200, 160))
    fr = np.array(im_).astype(np.float32)
    if sx != 1 or sy != 1:
        H_, W_ = FH, FW; yy, xx = np.mgrid[0:H_, 0:W_].astype(np.float32)
        SXg = (xx-piv[0]-OX)/sx+piv[0]+OX; SYg = (yy-piv[1]-OY)/sy+piv[1]+OY
        ix = np.clip(np.round(SXg).astype(int), 0, W_-1); iy = np.clip(np.round(SYg).astype(int), 0, H_-1)
        ok = (SXg >= 0) & (SXg < W_) & (SYg >= 0) & (SYg < H_); fr = np.where(ok[..., None], fr[iy, ix], 0)
    if rot or fade: fr = rot_all(fr, D(rot), FW/2, FH-20)
    if fade:
        rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
        e = rr.rand(FH, FW) < fade*.04; fr[e & (fr[..., 3] > 0)] = [255, 110, 40, 255]
    return outline(fr)

def build(p2):
    sh_ = Sheet(FW, FH); sp = lambda i, n, o=0: math.sin(i/n*math.pi*2+o)
    kf = lambda ks: [frame(**k, p2=p2) for k in ks]
    idle = lambda b: [frame(t=i, al=2*sp(i, 6), ar=-2*sp(i, 6), ha=1.5*sp(i, 6, 1), dy=round(1.5*sp(i, 6)), glow=1+.12*sp(i, 6), seed=i, p2=p2, back=b) for i in range(6)]
    move = lambda b: [frame(t=10+i, ll=9*sp(i, 8), lr=9*sp(i, 8), al=-9*sp(i, 8), ar=-9*sp(i, 8), ha=2*sp(i, 8), rot=2.5*sp(i, 8), dy=round(-3*abs(sp(i, 8))+2), seed=10+i, p2=p2, back=b) for i in range(8)]
    sh_.add('idle', idle(0)); sh_.add('move', move(0))
    # claw rake: the spiked left arm swings out then tears across the body
    sh_.add('w_swipe', kf([dict(t=1, al=25, ha=-2), dict(t=2, al=55, ha=-4, rot=-3, seed=2), dict(t=3, al=80, ha=-6, rot=-5, glow=1.15, seed=3)]))
    sh_.add('a_swipe', kf([dict(t=4, al=-35, ar=6, ha=4, rot=5, glow=1.3, seed=4, smearT=(FW/2-10, FH*.55, 92, 104, math.pi*.85, math.pi*.15)), dict(t=5, al=-22, ha=3, rot=3, seed=5), dict(t=6, al=-6, seed=6)]))
    # lunge
    sh_.add('w_charge', kf([dict(t=7, al=10, ar=-10, dy=2), dict(t=8, al=22, ar=-22, dy=5, sy=.97, seed=8), dict(t=9, al=32, ar=-32, dy=7, sy=.95, glow=1.2, seed=9)]))
    sh_.add('a_charge', [frame(t=12+i, al=-20+6*sp(i, 3), ar=20-6*sp(i, 3), ll=12*sp(i, 3), lr=12*sp(i, 3), rot=3*sp(i, 3), sx=1.05, sy=1.05, glow=1.3, embers=6, seed=12+i, p2=p2) for i in range(3)])
    # overhead slam (the old pounce): both arms rise, he hangs in the air, then drives them down
    sh_.add('w_leap', kf([dict(t=15, al=40, ar=-40, dy=3, sy=.97), dict(t=16, al=85, ar=-85, dy=7, sy=.94, ha=-4, hdy=-2, seed=16), dict(t=17, al=120, ar=-120, dy=9, sy=.92, ha=-6, hdy=-3, glow=1.25, seed=17)]))
    sh_.add('a_leap', kf([dict(t=18, al=130, ar=-130, dy=-14, ll=-6, lr=6, ha=-6, glow=1.3, seed=18), dict(t=19, al=-15, ar=15, dy=10, sy=.93, glow=1.5, crack=1, embers=16, seed=19, smearT=(FW/2, FH*.5, 96, 108, -math.pi*.95, -math.pi*.05)), dict(t=20, al=-5, ar=5, dy=6, sy=.96, glow=1.2, crack=.6, embers=8, seed=20)]))
    # roar: head back, maw blazing, arms flung wide
    roarw = [dict(t=21, al=15, ar=-15, ha=-3, hdy=-2), dict(t=22, al=30, ar=-30, ha=-6, hdy=-4, hsy=1.04, glow=1.2, seed=22), dict(t=23, al=45, ar=-45, ha=-8, hdy=-6, hsy=1.06, glow=1.4, roar=.4, seed=23)]
    roara = [dict(t=24, al=60, ar=-60, hdy=-7, hsy=1.08, glow=1.7, roar=1, embers=24, seed=24), dict(t=25, al=55, ar=-55, hdy=-6, hsy=1.07, glow=1.6, roar=.8, embers=18, seed=25), dict(t=26, al=30, ar=-30, hdy=-3, glow=1.3, roar=.3, embers=8, seed=26)]
    sh_.add('w_howl', kf(roarw)); sh_.add('a_howl', kf(roara)); sh_.add('w_cast', kf(roarw)); sh_.add('a_cast', kf(roara))
    sh_.add('stagger', kf([dict(t=27, al=-15, ar=15, ha=8, rot=-6, dy=3, glow=.7, seed=27), dict(t=28, al=-20, ar=22, ha=10, rot=-4, dy=5, glow=.6, seed=28)]))
    sh_.add('death', kf([dict(t=29, al=-20, ar=20, ha=10, rot=-6, dy=4, glow=.7, seed=29), dict(t=30, al=-30, ar=30, ha=16, ll=10, lr=-10, dy=22, sy=.9, glow=.5, embers=12, seed=30), dict(t=31, al=-40, ar=40, ha=22, dy=34, sy=.82, rot=6, glow=.3, embers=20, fade=.35, seed=31), dict(t=32, al=-45, ar=45, ha=24, dy=40, sy=.78, rot=8, glow=.15, embers=24, fade=.75, seed=32)]))
    sh_.add('idleB', idle(1)); sh_.add('moveB', move(1))
    return sh_

meta = {}
for p2 in (0, 1):
    shp = build(p2); R = shp.save(f'{OUT}demon{"2" if p2 else ""}.png')
    meta['p2' if p2 else 'p1'] = dict(rows=shp.rows, R=R)
meta.update(FW=FW, FH=FH, C=8, ax=FW//2, ay=round(1625*S+OY))
json.dump(meta, open(OUT + 'demon.json', 'w'))
print(meta['ax'], meta['ay'], meta['p1']['R'])
