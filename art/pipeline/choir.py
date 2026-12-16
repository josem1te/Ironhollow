# Choir of Two (mini-boss duo, Seraph chapter): cut-out rig of art/reference/choir-of-two-concept.webp.
# The concept is close to mirror-symmetric about x=688: the white-plumed knight on the left, the crimson-plumed knight on the right,
# their spears crossing. Each knight gets her own sheet: the crimson one is rigged from the mirrored image with the same part
# polygons, then flipped back. The other knight's spear is cut out and the hole it leaves is filled from the surrounding pixels.
# Phase 2 sheets are the enraged state (when her twin falls): crimson light wings, reddened plume and spear.
# Usage: python art/pipeline/choir.py   then   python art/pipeline/export.py choirw choirw2 choirr choirr2
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
from scipy import ndimage
D = math.radians
S = .13
FW, FH = 250, 244
FOOT = (560, 1575)
OX = round(FW*.52 - FOOT[0]*S); OY = round(FH - 14 - FOOT[1]*S)
MID = 688
TIP, BUTT = (112, 262), (884, 1655)          # her own spear (in left-knight coordinates)
OTIP, OBUTT = (1376-112, 262), (1376-884, 1655)  # her twin's spear, which crosses her legs

def band(p0, p1, w):
    dx, dy = p1[0]-p0[0], p1[1]-p0[1]; L = math.hypot(dx, dy); nx, ny = -dy/L*w/2, dx/L*w/2
    return [(p0[0]+nx, p0[1]+ny), (p1[0]+nx, p1[1]+ny), (p1[0]-nx, p1[1]-ny), (p0[0]-nx, p0[1]-ny)]

def inpaint(img, hole):
    # fill hole pixels from the nearest known pixel (keeps the pixel-art palette, no blur)
    out = img.copy(); known = ~hole
    if hole.any():
        _, (iy, ix) = ndimage.distance_transform_edt(~known, return_indices=True)
        out[hole] = img[iy[hole], ix[hole]]
    return out

def knight(flip):
    src, _ = load(REF + 'choir-of-two-concept.webp', S, th=14)
    if flip: src = src[:, ::-1].copy()
    sh = src.shape; P = lambda pts: polymask(sh, pts, S)
    alpha = src[..., 3] > 0
    half = P([(0, 0), (MID, 0), (MID, 1856), (0, 1856)])
    other = P(band(OTIP, OBUTT, 30)) | P([(MID, 0), (1376, 0), (1376, 1856), (MID, 1856)])
    shaft = P(band(TIP, BUTT, 26))
    SPEAR = (P([(96, 240), (175, 300), (345, 500), (300, 560), (200, 560), (140, 420)]) | shaft |
             P([(330, 690), (420, 690), (425, 800), (330, 800)]) | P([(525, 1015), (615, 1015), (615, 1105), (525, 1105)])) & alpha
    SPEAR &= ~(P(band(OTIP, OBUTT, 30)) & ~shaft)
    mine = (alpha & half & ~P(band(OTIP, OBUTT, 30))) | SPEAR
    # her twin's spear crossing her shins leaves a gap: fill it from around
    gap = alpha & half & P(band(OTIP, OBUTT, 30)) & ~shaft
    base = src.copy(); base[~mine & ~gap] = 0; base = inpaint(base, gap); base[gap, 3] = 255
    # the body behind her own spear, for when the spear moves away
    body_src = inpaint(base, shaft & ~P([(330, 690), (420, 690), (425, 800), (330, 800)]) & ~P([(525, 1015), (615, 1015), (615, 1105), (525, 1105)]))
    a2 = base[..., 3] > 0
    HEAD = P([(455, 385), (690, 385), (690, 610), (610, 730), (465, 730), (440, 560)]) & a2 & ~SPEAR
    CAPE = P([(90, 1000), (260, 880), (430, 880), (440, 1520), (220, 1520), (90, 1460)]) & a2 & ~SPEAR
    LEGL = P([(400, 1180), (540, 1180), (545, 1600), (350, 1600)]) & a2 & ~SPEAR
    LEGR = P([(545, 1180), (690, 1180), (690, 1620), (545, 1620)]) & a2 & ~SPEAR
    BODY = a2 & ~SPEAR & ~HEAD & ~CAPE & ~LEGL & ~LEGR
    return dict(base=base, body=body_src, SPEAR=SPEAR & a2, HEAD=HEAD, CAPE=CAPE, LEGL=LEGL, LEGR=LEGR, BODY=BODY)

s = lambda x, y: (x*S, y*S)
SPV, NECK, CP, LLP, LRP, SHO = s(477, 920), s(545, 735), s(430, 900), s(470, 1180), s(615, 1180), s(560, 800)
TIPs = s(*TIP)
def rotp(p, piv, ang):
    c, s_ = math.cos(ang), math.sin(ang); x, y = p[0]-piv[0], p[1]-piv[1]
    return (x*c - y*s_ + piv[0], x*s_ + y*c + piv[1])
def dk(p, k): p = p.copy(); p[..., :3] *= k; return p
def redden(fr, k):
    r, g, b = fr[..., 0], fr[..., 1], fr[..., 2]
    m = (r > g*1.5) & (r > 70) & (fr[..., 3] > 0)
    fr[..., :3][m] = np.clip(fr[..., :3][m]*np.array([k, .8, .8]), 0, 255)
    pl = (fr[..., 3] > 0); fr[..., 1][pl] *= .93; fr[..., 2][pl] *= .93
    return fr

def wings(dr, cx, cy, t, k):
    # crimson light wings: two fans of long tapered feathers sweeping up and out from behind her shoulders
    for side in (-1, 1):
        bx = cx + side*7
        for i in range(9):
            a = math.radians(-90 + side*(22 + i*11) + math.sin(t*1.6 + i*.7)*2.5*k)
            L = (78 - i*4.5)*k; w = 7 - i*.4
            x1, y1 = bx + math.cos(a)*L, cy + math.sin(a)*L
            nx, ny = -math.sin(a)*w/2, math.cos(a)*w/2
            mx, my = bx + math.cos(a)*L*.45, cy + math.sin(a)*L*.45
            dr.polygon([(bx, cy), (mx+nx, my+ny), (x1, y1), (mx-nx, my-ny)], fill=(150, 14, 26, 255))
            dr.line([(bx, cy), (bx + math.cos(a)*L*.9, cy + math.sin(a)*L*.9)], fill=(255, 90, 84, 255), width=1)
        dr.ellipse([bx-3, cy-3, bx+3, cy+3], fill=(255, 140, 120, 255))
def make(K, p2):
    rig = Rig(K['base'], FW, FH, OX, OY)
    def frame(t=0, sp=0, sx_=0, sy_=0, hd=0, ca=0, cw=1.0, ll=0, lr=0, rot=0, dx=0, dy=0, wk=1.0, glint=0, streak=0, smearT=None,
              burst=0, fade=0, back=0, seed=0):
        rnd = random.Random(seed*59 + int(t*23))
        wave = lambda SX, SY: (SX + np.sin(t*1.25 + SY*.11)*1.5*cw*np.clip((CP[0]-SX)/25, 0, 1.6), SY)
        under = Image.new('RGBA', (FW, FH), (0, 0, 0, 0))
        if p2 and not back: wings(ImageDraw.Draw(under), SHO[0]+OX+dx, SHO[1]+OY+dy-12, t, wk)
        f = np.array(under).astype(np.float32)
        parts = [(K['CAPE'], dict(pivot=CP, bend=D(ca), blen=40, wave=wave, img=K['body'])), (K['LEGL'], dict(pivot=LLP, ang=D(ll), img=K['body'])),
                 (K['LEGR'], dict(pivot=LRP, ang=D(lr), img=K['body'])), (K['BODY'], dict(pivot=(0, 0), img=K['body'])),
                 (K['HEAD'], dict(pivot=NECK, ang=D(hd), img=K['body'])), (K['SPEAR'], dict(pivot=SPV, ang=D(sp), dx=sx_, dy=sy_))]
        if back: parts = [parts[5], parts[4], parts[3], parts[1], parts[2], parts[0]]
        for m, kw in parts:
            kw = dict(kw); kw['dx'] = kw.get('dx', 0) + dx; kw['dy'] = kw.get('dy', 0) + dy
            p = rig.part(m, **kw)
            if back: p = dk(p, .4)
            Rig.over(f, p)
        if p2 and not back: f = redden(f, 1.25)
        im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
        tx, ty = rotp(TIPs, SPV, D(sp)); tx += OX+dx+sx_; ty += OY+dy+sy_
        hot = (255, 120, 110) if p2 else (255, 250, 240)
        if glint and not back:
            r = 2 + glint*2; dr.line([(tx-r*2, ty), (tx+r*2, ty)], fill=hot+(255,)); dr.line([(tx, ty-r*2), (tx, ty+r*2)], fill=hot+(255,))
        if streak:  # thrust speed lines behind the spear tip
            ang = math.atan2(ty-(SPV[1]+OY+dy+sy_), tx-(SPV[0]+OX+dx+sx_))
            for k in (-3, 3):
                x0, y0 = tx - math.cos(ang)*streak + math.sin(ang)*k, ty - math.sin(ang)*streak - math.cos(ang)*k
                dr.line([(x0, y0), (tx - math.cos(ang)*8 + math.sin(ang)*k, ty - math.sin(ang)*8 - math.cos(ang)*k)], fill=(200, 70, 70, 255) if p2 else (200, 196, 210, 255))
        for i in range(burst):  # radiance motes around her (sync cast)
            a = rnd.random()*math.pi*2; r = 30 + rnd.random()*40
            dr.point((SHO[0]+OX+dx+math.cos(a)*r, SHO[1]+OY+dy+math.sin(a)*r*.8), fill=hot+(255,) if rnd.random() < .6 else (160, 30, 40, 255))
        if smearT: smear(dr, *smearT, (150, 40, 50) if p2 else (170, 170, 190), hot)
        fr = np.array(im).astype(np.float32)
        if rot: fr = rot_all(fr, D(rot), FW*.52, FH-14)
        if fade: rr = np.random.RandomState(seed); m = rr.rand(FH, FW) < fade; fr[m, 3] = 0
        return outline(fr)
    sh_ = Sheet(FW, FH); sn = lambda i, n, o=0: math.sin(i/n*math.pi*2+o)
    idle = lambda i, back=0: frame(t=i, sp=1.5*sn(i, 6), hd=1.2*sn(i, 6, 1), ca=3*sn(i, 6), dy=round(.7*sn(i, 6)), wk=1+.06*sn(i, 6), back=back, seed=i)
    move = lambda i, back=0: frame(t=i*1.5, sp=3*sn(i, 6), hd=1.5*sn(i, 6), ca=8+4*sn(i, 6), cw=1.7, ll=8*sn(i, 6), lr=-8*sn(i, 6), rot=(2 if not back else -2), dy=round(-1.5*abs(sn(i, 6))), back=back, seed=i+6)
    sh_.add('idle', [idle(i) for i in range(6)])
    sh_.add('move', [move(i) for i in range(6)])
    # thrust: spear levelled, drawn back, then driven forward (tip leads, speed lines)
    sh_.add('w_thrust', [frame(t=12, sp=-30, sx_=4, sy_=2, hd=-2, seed=12), frame(t=13, sp=-55, sx_=10, sy_=3, hd=-3, ca=-4, rot=-2, glint=1, seed=13), frame(t=14, sp=-62, sx_=16, sy_=4, hd=-4, ca=-6, rot=-3, glint=2, seed=14)])
    sh_.add('a_thrust', [frame(t=15, sp=-62, sx_=-22, sy_=0, hd=3, ca=10, rot=5, ll=-6, streak=30, glint=1, seed=15), frame(t=16, sp=-60, sx_=-16, hd=2, ca=7, rot=3, streak=14, seed=16), frame(t=17, sp=-35, sx_=-4, hd=1, ca=3, seed=17)])
    # sweep: spear raised back, then cut across in a wide arc
    sh_.add('w_sweep', [frame(t=18, sp=20, hd=-2, ca=-3, seed=18), frame(t=19, sp=38, sy_=-4, hd=-4, ca=-5, rot=-2, glint=1, seed=19), frame(t=20, sp=50, sy_=-6, hd=-5, ca=-7, rot=-3, glint=2, seed=20)])
    sh_.add('a_sweep', [frame(t=21, sp=-70, sx_=-6, hd=4, ca=10, rot=5, seed=21, smearT=(round(SPV[0]+OX), round(SPV[1]+OY), 64, 80, D(-150), D(-60))), frame(t=22, sp=-55, sx_=-4, hd=3, ca=7, rot=3, seed=22), frame(t=23, sp=-25, hd=1, ca=3, seed=23)])
    # sync cast: spear raised upright, light gathers, then a radiant burst
    sh_.add('w_cast', [frame(t=24, sp=12, sy_=-4, hd=-3, glint=1, burst=4, wk=1.1, seed=24), frame(t=25, sp=22, sy_=-9, hd=-5, ca=-4, glint=2, burst=10, wk=1.2, seed=25), frame(t=26, sp=28, sy_=-13, hd=-6, ca=-6, glint=3, burst=16, wk=1.3, seed=26)])
    sh_.add('a_cast', [frame(t=27, sp=24, sy_=-8, hd=3, ca=6, rot=2, glint=3, burst=28, wk=1.4, seed=27), frame(t=28, sp=12, sy_=-4, hd=2, glint=1, burst=12, wk=1.15, seed=28), frame(t=29, sp=4, burst=4, seed=29)])
    sh_.add('stagger', [frame(t=30, sp=14, hd=10, ca=8, rot=-7, ll=-5, wk=.8, seed=30), frame(t=31, sp=20, hd=13, ca=10, rot=-5, ll=-7, wk=.7, seed=31)])
    sh_.add('death', [frame(t=32, sp=18, hd=12, rot=-8, wk=.7, seed=32), frame(t=33, sp=40, sy_=8, hd=18, ca=12, rot=9, dy=6, wk=.5, seed=33),
                      frame(t=34, sp=70, sy_=16, hd=22, ca=16, rot=22, dy=14, wk=.3, fade=.3, seed=34), frame(t=35, sp=85, sy_=20, hd=24, ca=18, rot=30, dy=18, wk=.1, fade=.72, seed=35)])
    sh_.add('idleB', [idle(i, 1) for i in range(6)])
    sh_.add('moveB', [move(i, 1) for i in range(6)])
    return sh_

if __name__ == '__main__':
    meta = {}
    for name, flip in (('choirw', 0), ('choirr', 1)):
        K = knight(flip)
        for p2 in (0, 1):
            shp = make(K, p2)
            if flip: shp.frames = [f[:, ::-1].copy() for f in shp.frames]
            R = shp.save(f'{OUT}{name}{"2" if p2 else ""}.png')
            meta.setdefault(name, dict(FW=FW, FH=FH, C=8))['p2' if p2 else 'p1'] = dict(rows=shp.rows, R=R)
        ax = round(FOOT[0]*S+OX); meta[name].update(ax=(FW-1-ax) if flip else ax, ay=round(FOOT[1]*S+OY))
    json.dump(meta, open(OUT + 'choir.json', 'w')); print(json.dumps({k: dict(ax=v['ax'], ay=v['ay'], R=v['p1']['R']) for k, v in meta.items()}))
