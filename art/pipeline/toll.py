# The Toll Collector (mini-boss, Demon King chapter): cut-out rig of art/reference/toll-collector-concept.webp.
# Parts: coin hammer (with gripping hand and chain), the brass bell on his back, swinging lantern, two legs, trailing cape, body.
# One sheet (no phase 2), front view only.
# Usage: python art/pipeline/toll.py   then   python art/pipeline/export.py toll
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
D = math.radians
S = .15
src, _ = load(REF + 'toll-collector-concept.webp', S, th=12)
FW, FH = 280, 262
FOOT = (640, 1590)
OX = round(FW*.42 - FOOT[0]*S); OY = round(FH - 10 - FOOT[1]*S)
rig = Rig(src, FW, FH, OX, OY)
sh = src.shape
P = lambda pts: polymask(sh, pts, S)
HAMMER = P([(870,1150),(1010,1150),(1345,1200),(1345,1570),(1000,1570),(900,1460),(850,1260)])
BELL = P([(325,225),(865,225),(870,600),(700,640),(560,650),(380,725),(330,640)])
LANT = P([(395,850),(495,850),(495,1035),(395,1035)])
LEGL = P([(335,1390),(525,1390),(525,1600),(335,1600)]) & ~HAMMER
LEGR = P([(680,1360),(905,1360),(905,1575),(680,1575)]) & ~HAMMER
CAPE = P([(60,1520),(80,1100),(200,900),(300,880),(330,1000),(300,1520)]) & ~LANT
alpha = src[..., 3] > 0
BODY = alpha & ~HAMMER & ~BELL & ~LANT & ~LEGL & ~LEGR & ~CAPE
s = lambda x, y: (x*S, y*S)
HAND, BP, LP, CP, LLP, LRP = s(925, 1210), s(600, 680), s(445, 855), s(310, 920), s(430, 1400), s(790, 1370)
HEAD = s(1170, 1385)
EYES = [s(757, 722), s(812, 735)]
def dk(p, k): p = p.copy(); p[..., :3] *= k; return p
def rotp(p, piv, ang):
    c, s_ = math.cos(ang), math.sin(ang); x, y = p[0]-piv[0], p[1]-piv[1]
    return (x*c - y*s_ + piv[0], x*s_ + y*c + piv[1])
def gold(fr, k):  # brighten the glowing cracks, coins and lantern
    r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
    m = (r > 150) & (g > 100) & (b < r*.6) & (fr[..., 3] > 0)
    fr[..., :3][m] = np.clip(fr[..., :3][m]*k, 0, 255); return fr

def frame(t=0, hm=0, hx=0, hy=0, bl=0, by=0, la=0, ll=0, lr=0, ca=0, cw=1.0, rot=0, dx=0, dy=0, glow=1.0, eye=1.0, smearT=None,
          rings=0, coins=0, dust=0, fade=0, back=0, seed=0):
    rnd = random.Random(seed*67 + int(t*29))
    wave = lambda SX, SY: (SX + np.sin(t*1.2 + SY*.1)*1.4*cw*np.clip((CP[0]-SX)/25, 0, 1.6), SY)
    f = np.zeros((FH, FW, 4), np.float32)
    parts = [(CAPE, dict(pivot=CP, bend=D(ca), blen=45, wave=wave)), (BELL, dict(pivot=BP, ang=D(bl), dy=by)),
             (LEGL, dict(pivot=LLP, ang=D(ll))), (LEGR, dict(pivot=LRP, ang=D(lr))), (BODY, dict(pivot=(0, 0))),
             (LANT, dict(pivot=LP, ang=D(la))), (HAMMER, dict(pivot=HAND, ang=D(hm), dx=hx, dy=hy))]
    if back: parts = [parts[6], parts[5], parts[0], parts[2], parts[3], parts[4], parts[1]]
    for m, kw in parts:
        kw = dict(kw); kw['dx'] = kw.get('dx', 0) + dx; kw['dy'] = kw.get('dy', 0) + dy
        p = rig.part(m, **kw)
        if back: p = dk(p, .4)
        Rig.over(f, p)
    if glow != 1 and not back: f = gold(f, glow)
    im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
    if eye > 0 and not back:
        for ex, ey in EYES:
            ex += OX+dx; ey += OY+dy
            dr.line([(ex-1, ey), (ex+1, ey)], fill=(255, 214, 110, 255) if eye > 1.1 else (235, 170, 60, 255))
    bx, by_ = BP[0]+OX+dx, BP[1]+OY+dy+by-22
    for i in range(rings):  # bell toll: rings of sound around the bell
        r = 22 + i*9 + rnd.random()*2
        dr.arc([bx-r, by_-r*.75, bx+r, by_+r*.75], 200+i*6, 340-i*6, fill=(255, 205, 100, 255) if i % 2 == 0 else (190, 130, 50, 255), width=1)
    hx_, hy_ = rotp(HEAD, HAND, D(hm)); hx_ += OX+dx+hx; hy_ += OY+dy+hy
    for i in range(coins):  # coins and sparks thrown from the hammer head
        a = rnd.random()*math.pi + math.pi; r = 6 + rnd.random()*26
        x, y = hx_ + math.cos(a)*r, hy_ + math.sin(a)*r*.7
        dr.rectangle([x, y, x+1, y+1], fill=(255, 200, 80, 255) if rnd.random() < .6 else (170, 110, 40, 255))
    for i in range(dust):
        x = hx_ + (rnd.random()-.5)*60; y = min(FH-6, hy_ + 6) - rnd.random()*10
        dr.point((x, y), fill=(120, 108, 96, 255) if rnd.random() < .6 else (80, 72, 66, 255))
    if smearT: smear(dr, *smearT, (180, 130, 60), (255, 225, 150))
    fr = np.array(im).astype(np.float32)
    if rot: fr = rot_all(fr, D(rot), FW*.42, FH-10)
    if fade: rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
    return outline(fr)

def build():
    sh_ = Sheet(FW, FH); sp = lambda i, n, o=0: math.sin(i/n*math.pi*2+o)
    idle = lambda i, back=0: frame(t=i, hm=2*sp(i, 6), bl=1.5*sp(i, 6, 1), by=round(.6*sp(i, 6)), la=8*sp(i, 6), ca=3*sp(i, 6), dy=round(.8*sp(i, 6)), glow=1+.12*sp(i, 6, 2), back=back, seed=i)
    move = lambda i, back=0: frame(t=i*1.4, hm=5*sp(i, 6), bl=3*sp(i, 6), by=round(-1.5*abs(sp(i, 6))), la=18*sp(i, 6, .6), ll=9*sp(i, 6), lr=-9*sp(i, 6), ca=7+4*sp(i, 6), cw=1.6, rot=(2 if not back else -2), dy=round(-2*abs(sp(i, 6))), back=back, seed=i+6)
    sh_.add('idle', [idle(i) for i in range(6)])
    sh_.add('move', [move(i) for i in range(6)])
    # overhead slam: hammer hauled up over the shoulder, then brought straight down (coins and dust burst)
    sh_.add('w_slam', [frame(t=12, hm=-40, hy=-8, bl=-3, la=-10, rot=-2, seed=12), frame(t=13, hm=-90, hx=-10, hy=-30, bl=-6, la=-18, rot=-4, eye=1.3, seed=13), frame(t=14, hm=-125, hx=-18, hy=-52, bl=-8, by=-2, la=-24, rot=-6, glow=1.3, eye=1.5, seed=14)])
    sh_.add('a_slam', [frame(t=15, hm=14, hx=-6, hy=2, bl=6, by=3, la=22, ll=-4, rot=5, dy=1, glow=1.4, eye=1.5, coins=14, dust=24, seed=15,
                             smearT=(round(880*S+OX), round(900*S+OY), 62, 74, D(-100), D(25))),
                       frame(t=16, hm=8, hx=-6, hy=8, bl=4, by=2, la=14, rot=4, dy=2, coins=8, dust=16, seed=16), frame(t=17, hm=4, hy=3, bl=2, la=6, rot=2, dust=6, seed=17)])
    # sideways sweep: hammer drawn back, then swung across low
    sh_.add('w_swipe', [frame(t=18, hm=-25, hx=-6, rot=-2, la=-8, seed=18), frame(t=19, hm=-50, hx=-14, hy=-6, rot=-4, la=-14, bl=-4, eye=1.3, seed=19), frame(t=20, hm=-65, hx=-20, hy=-8, rot=-5, la=-18, bl=-5, eye=1.4, seed=20)])
    sh_.add('a_swipe', [frame(t=21, hm=45, hx=6, hy=4, rot=5, la=20, bl=5, ca=8, coins=8, seed=21, smearT=(round(HAND[0]+OX), round(HAND[1]+OY), 46, 58, D(-40), D(70))),
                        frame(t=22, hm=30, hx=4, hy=3, rot=3, la=12, bl=3, coins=4, seed=22), frame(t=23, hm=10, rot=1, la=5, seed=23)])
    # bell toll (cast): he hunches and heaves his shoulders; the bell swings and rings, cracks blaze
    sh_.add('w_cast', [frame(t=24, bl=-6, by=2, la=-8, dy=2, glow=1.3, seed=24), frame(t=25, bl=-12, by=3, la=-14, dy=3, glow=1.6, eye=1.3, rings=1, seed=25), frame(t=26, bl=-16, by=4, la=-18, dy=4, glow=1.9, eye=1.5, rings=2, seed=26)])
    sh_.add('a_cast', [frame(t=27, bl=14, by=-4, la=24, rot=2, glow=2.3, eye=1.6, rings=5, seed=27), frame(t=28, bl=-8, by=-2, la=-16, glow=1.8, rings=4, seed=28), frame(t=29, bl=4, la=6, glow=1.3, rings=2, seed=29)])
    sh_.add('stagger', [frame(t=30, hm=15, bl=10, la=20, rot=-7, ll=-6, glow=.7, eye=.6, seed=30), frame(t=31, hm=20, bl=14, la=26, rot=-5, ll=-8, glow=.6, eye=.5, seed=31)])
    sh_.add('death', [frame(t=32, hm=20, bl=12, la=24, rot=-8, glow=.6, eye=.6, seed=32), frame(t=33, hm=35, hy=8, bl=24, by=6, la=40, rot=8, dy=6, glow=.4, eye=.3, coins=10, seed=33),
                      frame(t=34, hm=55, hy=14, bl=40, by=12, la=55, rot=20, dy=14, glow=.25, eye=0, coins=14, fade=.3, seed=34), frame(t=35, hm=70, hy=18, bl=50, by=16, la=65, rot=28, dy=18, glow=0, eye=0, coins=16, fade=.72, seed=35)])
    sh_.add('idleB', [idle(i, 1) for i in range(6)])
    sh_.add('moveB', [move(i, 1) for i in range(6)])
    return sh_

if __name__ == '__main__':
    shp = build(); R = shp.save(OUT + 'toll.png')
    meta = dict(p1=dict(rows=shp.rows, R=R), FW=FW, FH=FH, C=8, ax=round(FOOT[0]*S+OX), ay=round(FOOT[1]*S+OY))
    json.dump(meta, open(OUT + 'toll.json', 'w')); print(json.dumps(meta))
