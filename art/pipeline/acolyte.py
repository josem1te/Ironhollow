# The Candle Acolyte (mini-boss, Warden chapter): cut-out rig of art/reference/candle-acolyte-concept.webp.
# Parts: candle staff (with hand), hood, trailing cape, body. One sheet (no phase 2), front view only.
# Usage: python art/pipeline/acolyte.py   then   python art/pipeline/export.py acolyte
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
D = math.radians
S = .125
src, _ = load(REF + 'candle-acolyte-concept.webp', S, th=12)
# the painting's soft candle halo would cut out as a dark disc: around the flame keep only the candle and flame themselves
_y0, _y1, _x0, _x1 = round(330*S), round(545*S), round(900*S), round(1165*S)
_box = src[_y0:_y1, _x0:_x1]; _box[..., 3] = np.where(_box[..., :3].max(2) > 75, 255, 0)
FW, FH = 230, 196
FOOT = (690, 1565)
OX = round(FW*.42 - FOOT[0]*S); OY = round(FH - 8 - FOOT[1]*S)
rig = Rig(src, FW, FH, OX, OY)
sh = src.shape
P = lambda pts: polymask(sh, pts, S)
STAFF = P([(905,330),(1160,330),(1160,960),(1010,960),(1010,1060),(955,1500),(850,1500),(880,1060),(905,960)])
HOOD = P([(440,440),(740,430),(870,640),(880,870),(780,900),(600,900),(470,780)]) & ~STAFF
CAPE = P([(140,1520),(160,1250),(300,1050),(430,960),(470,1100),(440,1520)]) & ~STAFF
alpha = src[..., 3] > 0
BODY = alpha & ~STAFF & ~HOOD & ~CAPE
s = lambda x, y: (x*S, y*S)
HAND, NECK, CP = s(945, 1010), s(680, 890), s(450, 1000)
FLAME = s(1048, 430)
EYES = [s(702, 758), s(772, 758)]
def dk(p, k): p = p.copy(); p[..., :3] *= k; return p

def rotp(p, piv, ang):
    c, s_ = math.cos(ang), math.sin(ang); x, y = p[0]-piv[0], p[1]-piv[1]
    return (x*c - y*s_ + piv[0], x*s_ + y*c + piv[1])

def frame(t=0, st=0, sx_=0, sy_=0, hd=0, ca=0, cw=1.0, rot=0, dx=0, dy=0, fl=1.0, eye=1.0, smearT=None, motes=0, fade=0, back=0, seed=0):
    rnd = random.Random(seed*71 + int(t*31))
    wave = lambda SX, SY: (SX + np.sin(t*1.3 + SY*.12)*1.4*cw*np.clip((CP[0]-SX)/25, 0, 1.6), SY)
    f = np.zeros((FH, FW, 4), np.float32)
    parts = [(CAPE, dict(pivot=CP, bend=D(ca), blen=40, wave=wave)), (BODY, dict(pivot=(0, 0))),
             (HOOD, dict(pivot=NECK, ang=D(hd))), (STAFF, dict(pivot=HAND, ang=D(st), dx=sx_, dy=sy_))]
    if back: parts = [parts[3], parts[2], parts[1], parts[0]]
    for m, kw in parts:
        kw = dict(kw); kw['dx'] = kw.get('dx', 0) + dx; kw['dy'] = kw.get('dy', 0) + dy
        p = rig.part(m, **kw)
        if back: p = dk(p, .38)
        Rig.over(f, p)
    im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
    # flame: flickering tongue on the candle, following the staff
    fx, fy = rotp(FLAME, HAND, D(st)); fx += OX + dx + sx_; fy += OY + dy + sy_
    if fl > 0 and not back:
        h = (3 + rnd.random()*2)*fl; w = 1.6*fl**.5
        dr.polygon([(fx-w, fy+2), (fx+w, fy+2), (fx+(rnd.random()-.5)*1.5, fy-h)], fill=(255, 170, 60, 255))
        dr.ellipse([fx-.8*w, fy-1, fx+.8*w, fy+2], fill=(255, 236, 170, 255))
        for k in range(int(3*fl)): dr.point((fx+(rnd.random()-.5)*4*fl, fy-h-rnd.random()*4*fl), fill=(255, 140, 40, 255))
    if eye > 0 and not back:
        for ex, ey in EYES:
            ex += OX+dx+round(math.sin(D(hd))*2); ey += OY+dy
            dr.line([(ex-1, ey), (ex+1, ey)], fill=(255, 190, 90, 255) if eye > 1.1 else (230, 140, 60, 255))
    for i in range(motes):
        x = fx + (rnd.random()-.5)*50; y = fy + 10 + rnd.random()*70
        dr.point((x, y), fill=(255, 190, 90, 255) if rnd.random() < .6 else (200, 90, 30, 255))
    if smearT: smear(dr, *smearT, (200, 110, 40), (255, 220, 150))
    fr = np.array(im).astype(np.float32)
    if rot: fr = rot_all(fr, D(rot), FW*.42, FH-8)
    if fade: rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
    return outline(fr)

def build():
    sh_ = Sheet(FW, FH); sp = lambda i, n, o=0: math.sin(i/n*math.pi*2+o)
    sh_.add('idle', [frame(t=i, st=2*sp(i, 6), hd=1.5*sp(i, 6, 1), ca=3*sp(i, 6), dy=round(.8*sp(i, 6)), fl=1+.15*sp(i, 6, 2), seed=i) for i in range(6)])
    sh_.add('move', [frame(t=i*1.5, st=4*sp(i, 6), hd=2*sp(i, 6), ca=8+4*sp(i, 6), cw=1.8, rot=3, dy=round(-1.5*abs(sp(i, 6))), seed=i+6) for i in range(6)])
    # staff swing: candle lifted back, then a forward-down sweep (embers fly off the flame)
    sh_.add('w_swipe', [frame(t=12, st=-14, hd=-3, ca=-3, seed=12), frame(t=13, st=-30, hd=-5, ca=-5, rot=-2, fl=1.2, seed=13), frame(t=14, st=-42, hd=-7, ca=-7, rot=-4, fl=1.3, eye=1.3, seed=14)])
    sh_.add('a_swipe', [frame(t=15, st=38, sx_=-4, sy_=4, hd=5, ca=9, rot=5, fl=1.3, eye=1.3, motes=8, seed=15, smearT=(round(HAND[0]+OX-4), round(HAND[1]+OY+4), 64, 76, D(-122), D(-40))), frame(t=16, st=28, sx_=-3, sy_=3, hd=3, ca=6, rot=3, motes=4, seed=16), frame(t=17, st=10, hd=1, ca=2, seed=17)])
    # candle cast (relight / fire): staff raised high, flame swells, embers gather
    sh_.add('w_cast', [frame(t=18, st=-6, sy_=-4, hd=-4, fl=1.4, motes=4, seed=18), frame(t=19, st=-10, sy_=-8, hd=-7, ca=-4, fl=1.9, eye=1.3, motes=10, seed=19), frame(t=20, st=-12, sy_=-11, hd=-9, ca=-6, fl=2.4, eye=1.5, motes=16, seed=20)])
    sh_.add('a_cast', [frame(t=21, st=8, sy_=-6, hd=4, ca=6, rot=3, fl=2.8, eye=1.5, motes=22, seed=21), frame(t=22, st=4, sy_=-3, hd=2, fl=1.6, motes=10, seed=22), frame(t=23, st=0, fl=1.1, motes=3, seed=23)])
    sh_.add('stagger', [frame(t=24, st=18, hd=10, ca=8, rot=-8, fl=.6, eye=.6, seed=24), frame(t=25, st=24, hd=13, ca=10, rot=-6, fl=.5, eye=.5, seed=25)])
    sh_.add('death', [frame(t=26, st=20, hd=12, rot=-8, fl=.6, eye=.6, seed=26), frame(t=27, st=40, sy_=6, hd=18, ca=12, rot=10, dy=6, fl=.35, eye=.3, motes=6, seed=27),
                      frame(t=28, st=65, sy_=12, hd=22, ca=16, rot=24, dy=14, fl=.15, eye=0, motes=8, fade=.35, seed=28), frame(t=29, st=80, sy_=16, hd=24, ca=18, rot=32, dy=18, fl=0, eye=0, fade=.75, seed=29)])
    sh_.add('idleB', [frame(t=i, st=2*sp(i, 6), hd=1.5*sp(i, 6, 1), ca=3*sp(i, 6), dy=round(.8*sp(i, 6)), back=1, seed=i) for i in range(6)])
    sh_.add('moveB', [frame(t=i*1.5, st=4*sp(i, 6), hd=2*sp(i, 6), ca=8+4*sp(i, 6), cw=1.8, rot=-3, dy=round(-1.5*abs(sp(i, 6))), back=1, seed=i+6) for i in range(6)])
    return sh_

if __name__ == '__main__':
    shp = build(); R = shp.save(OUT + 'acolyte.png')
    meta = dict(p1=dict(rows=shp.rows, R=R), FW=FW, FH=FH, C=8, ax=round(FOOT[0]*S+OX), ay=round(FOOT[1]*S+OY))
    json.dump(meta, open(OUT + 'acolyte.json', 'w')); print(json.dumps(meta))
