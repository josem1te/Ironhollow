import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from sdf import *
from rig import Sheet, smear
import json
PI = math.pi
FW = FH = 216; HX, HY = 100, 148

def mixv(a, b, t):
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a+(b-a)*t
    if isinstance(a, dict):
        o = dict(a)
        for k, v in b.items(): o[k] = mixv(a[k], v, t) if k in a else v
        return o
    return b if t >= .5 else a
def tw(ks, n=3):
    out = []
    for i in range(n):
        u = i/(n-1)*(len(ks)-1); j = min(len(ks)-2, int(u)); out.append(mixv(ks[j], ks[j+1], u-j))
    return out

def golem(kind, p2):
    T = Tex(11 if kind == 'warden' else 23)
    if kind == 'warden':
        STONE = dict(tex=T, col=(92, 86, 98), col2=(58, 84, 46), t2=.58, up=1, crack=.035, ecol=(255, 50, 62), bump=.9, rimc=(170, 70, 90))
        DARK = dict(STONE, col=(62, 58, 70), rimc=(110, 50, 70))
        BRICK = dict(STONE, brick=(14, 8))
        FACE = dict(tex=T, col=(168, 160, 166), bump=.4, crack=.05, ecol=(255, 50, 62), rimc=(140, 90, 100))
        GLASS = dict(tex=T, col=(255, 70, 60), emit=1)
        WAX = dict(tex=T, col=(226, 214, 190), bump=.2, rimk=.3)
    else:
        STONE = dict(tex=T, col=(46, 38, 42), spec=.35, crack=.13, ecol=(255, 120, 30), bump=.8, rimc=(200, 90, 40), rimk=1.2)
        DARK = dict(STONE, col=(32, 26, 30), rimc=(140, 60, 30))
        FACE = dict(STONE, col=(58, 48, 50))
        GLASS = dict(tex=T, col=(255, 150, 40), emit=1)
        WAX = dict(tex=T, col=(90, 80, 70), bump=.3)
    HORN = dict(tex=T, col=(150, 132, 110) if kind == 'warden' else (70, 60, 58), bump=.3, spec=.2, rimc=(120, 80, 60))
    LAVA = dict(tex=T, col=(255, 130, 30), emit=1)

    def shade_emit(c, mat):
        return c
    def draw(q):
        q = dict(q)
        if p2: q['glow'] = q.get('glow', .4)+.6
        gl = q.get('glow', .4); C = Canvas(FW, FH)
        for M in (STONE, DARK, FACE): M['crack'] = (.03 if kind == 'warden' else .11)+.04*max(0, gl-.6)
        if kind == 'warden': BRICK['crack'] = STONE['crack']; BRICK['glow'] = .55+.6*gl
        STONE['glow'] = DARK['glow'] = .55+.6*gl
        L = q.get('lean', 0); cs, sn = math.cos(L), math.sin(L); ox = HX+q.get('ox', 0); oy = HY+q.get('oy', 0)+q.get('cr', 0)
        P = lambda x, y: (ox+x*cs-y*sn, oy+x*sn+y*cs)
        def limb(o, a, b, l1, l2):
            k = (o[0]+math.sin(a)*l1, o[1]+math.cos(a)*l1); e = (k[0]+math.sin(a+b)*l2, k[1]+math.cos(a+b)*l2); return k, e
        if q.get('rubble'):
            rr = random.Random(5+q['n'])
            for i in range(22):
                x = 30+rr.random()*150; r = 7+rr.random()*12-q['n']*1.5; y = 200-r*.6-rr.random()*(4 if q['n'] else 14)
                C.ell((x, y), r, r*.7, rr.random(), STONE if i % 5 else DARK)
            if kind == 'warden': C.ell((104, 186), 8, 6, 0, dict(GLASS, col=(140, 30, 30) if q['n'] else (255, 60, 50)))
            else: C.ell((104, 190), 40, 7, 0, dict(LAVA, col=(200, 70, 20) if q['n'] else (255, 120, 30)))
            return C
        # view: 0 front three-quarter, 1 side profile (facing right), 2 back three-quarter
        VW = q.get('view', 2 if q.get('back') else 0); SV = VW == 1
        sh = P(30, -60); shB = P(-28, -64)
        if SV: sh = P(6, -60); shB = P(-6, -64)
        def leg(a, b, dx, M, back):
            hip = P(dx, 0); k, f = limb(hip, a, -b, 26, 26)
            C.slab(hip, k, 26, 22, M); C.ell(k, 11, 10, 0, M); C.slab(k, f, 20, 24, M)
            C.poly([(f[0]-12, f[1]-8), (f[0]+20, f[1]-8), (f[0]+24, f[1]+4), (f[0]-13, f[1]+4)], M, bevel=4)
        def arm(o, a, b, M, back):
            k, e = limb(o, a, b, 26, 28)
            C.slab(o, k, 24, 20, M); C.ell(k, 11, 10, 0, M); C.slab(k, e, 22, 30, M)
            fa = math.atan2(e[1]-k[1], e[0]-k[0]); fc = (e[0]+math.cos(fa)*8, e[1]+math.sin(fa)*8); ca, sa = math.cos(fa), math.sin(fa)
            C.poly([(fc[0]+(-12)*ca-(-15)*sa, fc[1]+(-12)*sa+(-15)*ca), (fc[0]+14*ca-(-17)*sa, fc[1]+14*sa+(-17)*ca), (fc[0]+16*ca-15*sa, fc[1]+16*sa+15*ca), (fc[0]+(-12)*ca-15*sa, fc[1]+(-12)*sa+15*ca)], M, bevel=5)
            for j in range(3): C.px(fc[0]+12*ca-(-8+j*8)*sa, fc[1]+12*sa+(-8+j*8)*ca, (30, 24, 34))
            if kind == 'colossus':
                for i in range(3):
                    x = e[0]-8+i*8; l = 4+((i+q.get('fl', 0)) % 3)*4
                    C.cap((x, e[1]+12), (x, e[1]+12+l), 2.2, 1.4, LAVA)
            else:
                for i in range(3): C.ell((e[0]-4+i*3, e[1]+16+i*5), 2.6, 3.6, 0, dict(DARK, crack=0))
            return e
        leg(q.get('lB', -.2), q.get('kB', .4), -4 if SV else -12, DARK, 1)
        arm(shB, q.get('aB', -.1), q.get('eB', .25), DARK, 1)
        BK = VW == 2
        if SV and kind == 'warden':
            # side: a narrow chapel flank, one lancet slit of eclipse glass, a buttress behind, pinnacles fore and aft
            C.poly([P(-24, -18), P(-38, -22), P(-36, -62), P(-24, -84)], DARK, bevel=4)
            C.poly([P(-26, -14), P(-30, -62), P(-20, -90), P(-4, -98), P(12, -96), P(24, -84), P(30, -62), P(26, -14), P(14, 6), P(-16, 6)], BRICK, bevel=7)
            C.slab(P(-28, -16), P(28, -16), 10, 10, DARK, 3)
            g = .6+.5*gl
            C.poly([P(14, -30), P(26, -30), P(26, -62), P(20, -74), P(14, -62)], DARK, bevel=2)
            C.poly([P(16, -33), P(24, -33), P(24, -61), P(20, -70), P(16, -61)], dict(GLASS, col=(min(255, 90+150*g), 18+22*g, 30+14*g)), bevel=1)
            for y in (-44, -54):
                for x in range(16, 25): C.px(*P(x, y), (20, 10, 16))
            for dx_, h in ((22, 22), (-18, 18)):
                b0 = P(dx_, -86); C.poly([(b0[0]-6, b0[1]), (b0[0]+6, b0[1]), (b0[0], b0[1]-h)], STONE, bevel=3)
            c0 = P(-4, -98); C.cap((c0[0], c0[1]), (c0[0], c0[1]-9), 3, 3, WAX)
            fl = q.get('fl', 0); C.px(c0[0], c0[1]-13, (255, 200, 80)); C.px(c0[0], c0[1]-14-(fl % 2), (255, 240, 170))
        elif SV:
            # side: the rock mass seen edge-on, the core's glow wrapping round the chest, seams along the flank
            C.poly([P(-32, -18), P(-36, -58), P(-24, -90), P(-4, -102), P(18, -98), P(32, -80), P(36, -50), P(30, -14), P(14, 8), P(-18, 8)], STONE, bevel=8)
            k2 = .7+.5*gl
            C.ell(P(28, -52), 6*k2, 12*k2, 0, dict(LAVA, col=(255, 110+60*min(1, gl), 30)))
            C.ell(P(31, -52), 2.5*k2, 6*k2, 0, dict(LAVA, col=(255, 230, 140)))
            for sg in ([(26, -64), (12, -60), (0, -66), (-14, -60), (-28, -64)], [(26, -40), (10, -34), (-6, -38), (-22, -30)]):
                for a, b in zip(sg, sg[1:]):
                    C.cap(P(*a), P(*b), 1.2+.4*gl, .9+.3*gl, dict(LAVA, col=(255, 100+50*min(1, gl), 30)))
            C.ell(P(-6, -88), 7, 5, 0, dict(LAVA, col=(255, 120, 30)))
        elif kind == 'warden' and BK:
            # back: bare cracked masonry, moss in the seams, the eclipse light leaking through one deep fissure
            C.poly([P(-42, -14), P(-48, -64), P(-32, -88), P(-12, -98), P(14, -98), P(34, -88), P(48, -64), P(42, -14), P(24, 6), P(-24, 6)], BRICK, bevel=7)
            C.slab(P(-44, -16), P(44, -16), 10, 10, DARK, 3)
            rm = random.Random(9)
            for i in range(40):
                x = -38+rm.random()*76; y = -90+rm.random()*90
                C.px(*P(x, y), (58+rm.randint(0, 20), 84+rm.randint(0, 20), 46))
            g = .6+.5*gl; pts = [(2, -92), (-4, -78), (3, -64), (-3, -50), (4, -36), (0, -22), (5, -8)]
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                for k in range(9):
                    u = k/8; x = x0+(x1-x0)*u; y = y0+(y1-y0)*u
                    C.px(*P(x, y), (min(255, 120+130*g), 20+20*g, 30)); C.px(*P(x+1, y), (40, 8, 14))
            for sx in (-1, 1):
                for j, (dx_, h) in enumerate(((36, 26), (24, 18))):
                    b0 = P(sx*dx_, -86+j*6); C.poly([(b0[0]-6, b0[1]), (b0[0]+6, b0[1]), (b0[0], b0[1]-h)], STONE, bevel=3)
        elif kind == 'warden':
            C.poly([P(-42, -14), P(-48, -64), P(-32, -88), P(-12, -98), P(14, -98), P(34, -88), P(48, -64), P(42, -14), P(24, 6), P(-24, 6)], BRICK, bevel=7)
            C.slab(P(-44, -16), P(44, -16), 10, 10, DARK, 3)
            # gothic window with eclipse glass
            g = .6+.5*gl
            C.poly([P(-16, -26), P(18, -26), P(18, -66), P(1, -88), P(-16, -66)], DARK, bevel=3)
            C.poly([P(-12, -30), P(14, -30), P(14, -66), P(1, -84), P(-12, -66)], dict(GLASS, col=(min(255, 90+150*g), 18+22*g, 30+14*g)), bevel=2)
            for x in (-6, 1, 8):
                for y in range(-66, -30): C.px(*P(x, y), (20, 10, 16))
            for y in (-44, -56):
                for x in range(-12, 15): C.px(*P(x, y), (20, 10, 16))
            ec = P(1, -50)
            for i in range(40): a = i/40*PI*2; C.px(ec[0]+math.cos(a)*7, ec[1]+math.sin(a)*7, (30, 8, 14))
            # pinnacles + candles
            for sx in (-1, 1):
                for j, (dx_, h) in enumerate(((36, 26), (24, 18))):
                    b0 = P(sx*dx_, -86+j*6); C.poly([(b0[0]-6, b0[1]), (b0[0]+6, b0[1]), (b0[0], b0[1]-h)], STONE, bevel=3)
                c0 = P(sx*16, -98); C.cap((c0[0], c0[1]), (c0[0], c0[1]-8-(sx > 0)*3), 3, 3, WAX)
                fx = c0[0]; fy = c0[1]-12-(sx > 0)*3; fl = q.get('fl', 0)
                C.px(fx, fy, (255, 200, 80)); C.px(fx, fy-1-(fl % 2), (255, 240, 170)); C.px(fx+(1 if fl % 3 == 0 else 0), fy-2, (255, 150, 40))
        else:
            C.poly([P(-46, -18), P(-52, -60), P(-36, -92), P(-6, -104), P(24, -100), P(46, -80), P(52, -50), P(44, -14), P(22, 8), P(-26, 8)], STONE, bevel=8)
            if BK:
                # back: armored rock plates, molten seams running down the spine instead of the core
                segs = [[(0, -98), (-4, -84), (2, -72), (-3, -60), (3, -46), (-2, -32), (2, -20)], [(-38, -72), (-26, -66), (-16, -68), (-3, -60)], [(-3, -60), (12, -56), (24, -58), (38, -48)], [(-32, -30), (-18, -26), (-8, -24), (2, -20)], [(2, -20), (14, -18), (24, -12), (34, -16)]]
                for sg in segs:
                    for a, b in zip(sg, sg[1:]):
                        C.cap(P(*a), P(*b), 1.3+.5*gl, 1.0+.4*gl, dict(LAVA, col=(255, 100+50*min(1, gl), 30)))
            else:
                cr = P(4, -52); k2 = .7+.5*gl
                C.ell(cr, 13*k2, 12*k2, 0, dict(LAVA, col=(255, 110+60*min(1, gl), 30)))
                C.ell(cr, 6*k2, 6*k2, 0, dict(LAVA, col=(255, 230, 140)))
            for sx in (-1, 1):
                v = P(sx*34, -84)
                C.ell(v, 7, 5, 0, dict(LAVA, col=(255, 120, 30)))
        leg(q.get('lF', .25), q.get('kF', .45), 6 if SV else 10, STONE, 0)
        C.ell(sh, 17 if SV else 20, 16, -.2, STONE)
        # head
        hd = P(14, -108) if kind == 'warden' else P(30, -96)
        if SV and kind == 'warden':
            # hooded head in profile, the stone mask jutting forward, one eye
            hd = P(16, -108)
            C.poly([(hd[0]-20, hd[1]+14), (hd[0]-20, hd[1]-14), (hd[0]-6, hd[1]-30), (hd[0]+10, hd[1]-24), (hd[0]+16, hd[1]+2), (hd[0]+8, hd[1]+18)], DARK, bevel=5)
            C.poly([(hd[0]+2, hd[1]-14), (hd[0]+20, hd[1]-12), (hd[0]+22, hd[1]+4), (hd[0]+12, hd[1]+16), (hd[0]+2, hd[1]+6)], FACE, bevel=4)
            e2 = (255, 70, 60) if gl < .9 else (255, 210, 190)
            for x in range(5):
                for y in range(3): C.px(hd[0]+12+x, hd[1]-6+y, (20, 10, 14))
            for x in range(1, 4): C.px(hd[0]+12+x, hd[1]-5, e2)
            for y in range(4): C.px(hd[0]+19, hd[1]+3+y, (40, 30, 38))
        elif SV:
            # horned head in profile, thrust forward; the near horn sweeps back over the shoulder
            hd = P(34, -94)
            C.cap((hd[0]-6, hd[1]-6), (hd[0]-20, hd[1]-16), 4, 3, HORN)
            C.ell((hd[0]+2, hd[1]), 13, 11, 0, FACE)
            b0 = (hd[0]-2, hd[1]-8); m1 = (b0[0]-10, b0[1]-10); m2 = (m1[0]-12, m1[1]+2)
            C.cap(b0, m1, 5, 3.5, HORN); C.cap(m1, m2, 3.5, 1, HORN)
            for x in range(4): C.px(hd[0]+7+x, hd[1]-2, (255, 200, 60))
            for x in range(7): C.px(hd[0]+6+x, hd[1]+6, (255, 110, 30))
        elif kind == 'warden' and BK:
            hd = (hd[0]-6, hd[1])
            C.poly([(hd[0]-22, hd[1]+14), (hd[0]-20, hd[1]-16), (hd[0]-4, hd[1]-30), (hd[0]+16, hd[1]-22), (hd[0]+24, hd[1]+2), (hd[0]+16, hd[1]+18)], DARK, bevel=5)
            for y in range(-24, 14, 6):
                for x in range(-16, 18): C.px(hd[0]+x, hd[1]+y, (36, 32, 42))
        elif kind == 'colossus' and BK:
            hd = (hd[0]-14, hd[1])
            C.ell((hd[0]+4, hd[1]), 14, 12, 0, DARK)
            for sx, a0 in ((-1, -2.2), (1, -1.1)):
                b0 = (hd[0]+4+sx*8, hd[1]-8); m1 = (b0[0]+math.cos(a0)*12, b0[1]+math.sin(a0)*12); m2 = (m1[0]+math.cos(a0+.9*sx)*12, m1[1]+math.sin(a0+.9*sx)*12)
                C.cap(b0, m1, 5, 3.5, HORN); C.cap(m1, m2, 3.5, 1, HORN)
            C.cap((hd[0]+4, hd[1]-10), (hd[0]+4, hd[1]+8), 1.6, 1.2, LAVA)
        elif kind == 'warden':
            C.poly([(hd[0]-22, hd[1]+14), (hd[0]-20, hd[1]-16), (hd[0]-4, hd[1]-30), (hd[0]+16, hd[1]-22), (hd[0]+24, hd[1]+2), (hd[0]+16, hd[1]+18)], DARK, bevel=5)
            C.poly([(hd[0]-8, hd[1]-14), (hd[0]+18, hd[1]-14), (hd[0]+19, hd[1]+4), (hd[0]+6, hd[1]+16), (hd[0]-8, hd[1]+6)], FACE, bevel=4)
            e2 = (255, 70, 60) if gl < .9 else (255, 210, 190)
            for ex in (hd[0]-3, hd[0]+10):
                for x in range(5):
                    for y in range(3): C.px(ex+x, hd[1]-6+y, (20, 10, 14))
                for x in range(1, 4): C.px(ex+x, hd[1]-5, e2)
            for y in range(5): C.px(hd[0]+5, hd[1]+3+y, (40, 30, 38))
            for x in range(-6, 17, 2): C.px(hd[0]+x, hd[1]-15, (40, 34, 44))
        else:
            C.ell((hd[0]+4, hd[1]), 14, 12, 0, FACE)
            for sx, a0 in ((-1, -2.2), (1, -1.1)):
                b0 = (hd[0]+4+sx*8, hd[1]-8); m1 = (b0[0]+math.cos(a0)*12, b0[1]+math.sin(a0)*12); m2 = (m1[0]+math.cos(a0+.9*sx)*12, m1[1]+math.sin(a0+.9*sx)*12)
                C.cap(b0, m1, 5, 3.5, HORN); C.cap(m1, m2, 3.5, 1, HORN)
            for x in range(4): C.px(hd[0]+6+x, hd[1]-2, (255, 200, 60)); C.px(hd[0]+13+x, hd[1]-1, (255, 160, 40))
            for x in range(8): C.px(hd[0]+4+x, hd[1]+6, (255, 110, 30))
        arm(sh, q.get('aF', .2), q.get('eF', .25), STONE, 0)
        rr = random.Random(int(q.get('fl', 0))*7+3)
        for i in range(int(8+20*max(0, gl-.5))):
            x = HX-60+rr.random()*130; y = 20+rr.random()*120
            C.px(x, y, (255, 120, 40) if kind == 'colossus' else (255, 70, 70))
        return C
    def frame(q, smearT=None):
        C = draw(q); out = C.result()
        if smearT:
            im = Image.fromarray(out.astype(np.uint8), 'RGBA'); d = ImageDraw.Draw(im)
            smear(d, *smearT, (255, 90, 70) if kind == 'warden' else (255, 150, 50), (255, 230, 210)); out = np.array(im).astype(float)
        return out
    sh_ = Sheet(FW, FH); sp = lambda i: math.sin(i/6*PI*2)
    R = lambda ks, sm=None: [frame(k, smearT=(sm if j == 0 else None)) for j, k in enumerate(tw(ks))]
    I0 = dict(glow=.4)
    sh_.add('idle', [frame(dict(oy=round(-sp(i)*2), lean=.03*sp(i), aF=.15+.12*sp(i), eF=.25+.1*sp(i), aB=-.12-.1*sp(i), eB=.25+.1*sp(i), fl=i, glow=.35+.15*sp(i))) for i in range(6)])
    sh_.add('move', [frame(dict(lean=.1+.05*math.cos(i/6*PI*2), oy=-round(abs(sp(i))*4), lF=sp(i)*.75, kF=max(0, -sp(i))*1.1+.1, lB=-sp(i)*.75, kB=max(0, sp(i))*1.1+.1, aF=.1-sp(i)*.6, eF=.3+max(0, sp(i))*.4, aB=-.1+sp(i)*.6, eB=.3+max(0, -sp(i))*.4, fl=i, glow=.4)) for i in range(6)])
    sh_.add('idleB', [frame(dict(oy=round(-sp(i)*2), lean=.03*sp(i), aF=.15+.12*sp(i), eF=.25+.1*sp(i), aB=-.12-.1*sp(i), eB=.25+.1*sp(i), fl=i, glow=.35+.15*sp(i), back=1)) for i in range(6)])
    sh_.add('moveB', [frame(dict(lean=.1+.05*math.cos(i/6*PI*2), oy=-round(abs(sp(i))*4), lF=sp(i)*.75, kF=max(0, -sp(i))*1.1+.1, lB=-sp(i)*.75, kB=max(0, sp(i))*1.1+.1, aF=.1-sp(i)*.6, eF=.3+max(0, sp(i))*.4, aB=-.1+sp(i)*.6, eB=.3+max(0, -sp(i))*.4, fl=i, glow=.4, back=1)) for i in range(6)])
    sh_.add('w_slam', R([I0, dict(lean=-.06, aF=2.0, eF=.6, aB=2.0, eB=.6, glow=.6, cr=2), dict(lean=-.16, aF=2.95, eF=.2, aB=2.9, eB=.2, glow=.9, oy=-3)]))
    sh_.add('a_slam', R([dict(lean=.34, cr=12, aF=1.1, eF=.7, aB=1.0, eB=.7, lF=.6, kF=.9, lB=-.3, kB=.6, glow=1), dict(lean=.24, cr=8, aF=.9, eF=.5, aB=.8, eB=.5, lF=.4, kF=.6, lB=-.3, kB=.4, glow=.6), dict(lean=.08, cr=3, aF=.4, eF=.3, aB=.3, glow=.45)], (HX+14, HY-56, 40, 60, -2.2, .3)))
    sh_.add('w_swipe', R([I0, dict(lean=-.08, aF=-.6, eF=.4, aB=.4, glow=.6), dict(lean=-.14, ox=-2, aF=-1.1, eF=.6, aB=.6, glow=.85)]))
    sh_.add('a_swipe', R([dict(lean=.2, cr=3, aF=1.75, eF=-.1, aB=-.4, lF=.4, lB=-.3, glow=1), dict(lean=.14, cr=2, aF=2.3, eF=-.2, aB=-.5, lF=.4, lB=-.3, glow=.6), dict(lean=.05, aF=1.2, eF=.2, aB=-.2, glow=.45)], (HX+20, HY-46, 42, 62, -1.2, .5)))
    sh_.add('w_charge', R([I0, dict(lean=.3, cr=6, aF=-.7, eF=.6, aB=-.8, eB=.6, lF=.3, kF=.6, lB=-.4, kB=.4, glow=.7), dict(lean=.42, cr=9, aF=-1, eF=.7, aB=-1.1, eB=.7, lF=.5, kF=.9, lB=-.5, kB=.5, glow=.9)]))
    sh_.add('a_charge', [frame(dict(lean=.48, cr=6, aF=-.6-.3*math.sin(i/3*PI*2), eF=.5, aB=-.6+.3*math.sin(i/3*PI*2), lF=math.sin(i/3*PI*2)*.8, kF=max(0, -math.sin(i/3*PI*2))*.9+.2, lB=-math.sin(i/3*PI*2)*.8, kB=max(0, math.sin(i/3*PI*2))*.9+.2, glow=1, fl=i)) for i in range(3)])
    sh_.add('w_cast', R([I0, dict(lean=-.05, aF=1.4, eF=-.3, aB=1.4, eB=-.3, glow=.8), dict(lean=-.18, aF=2.7, eF=-.2, aB=2.6, eB=-.2, glow=1.15, oy=-2)]))
    sh_.add('a_cast', R([dict(lean=.3, cr=12, aF=.7, eF=.4, aB=.6, eB=.4, lF=.5, kF=.9, lB=-.3, kB=.6, glow=1.2), dict(lean=.15, cr=5, aF=.5, eF=.3, aB=.4, glow=.8), dict(lean=.05, cr=2, aF=.3, aB=.2, glow=.5)], (HX+16, HY-50, 36, 56, -1.9, .25)))
    sh_.add('w_leap', R([I0, dict(lean=.25, cr=14, aF=-.6, eF=.6, aB=-.7, eB=.6, lF=.8, kF=1.5, lB=-.1, kB=1.4, glow=.8), dict(lean=.32, cr=18, aF=-.9, eF=.7, aB=-1, eB=.7, lF=1, kF=1.8, lB=.1, kB=1.7, glow=1)]))
    sh_.add('a_leap', [frame(dict(lean=-.1, oy=-8, aF=2.8, eF=.2, aB=2.7, eB=.2, lF=.9, kF=1.4, lB=-.4, kB=1.2, glow=1))] + sh_.frames[sh_.rows['a_slam'][0]:sh_.rows['a_slam'][0]+2])
    sh_.add('stagger', [frame(dict(lean=-.3, ox=-4, cr=4, aF=-.3, eF=.9, aB=-.6, eB=.8, lF=.3, lB=-.4, glow=.2)), frame(dict(lean=-.22, ox=-3, cr=6, aF=.2, eF=.9, aB=-.2, eB=.8, lF=.35, kF=.5, lB=-.35, kB=.5, glow=.35))])
    sh_.add('death', [frame(dict(lean=-.3, ox=-4, cr=6, aF=-.4, eF=.9, aB=-.7, glow=.4)), frame(dict(lean=.35, cr=26, aF=.4, eF=.4, aB=.2, lF=1.4, kF=2.2, lB=.5, kB=2.4, glow=.2)), frame(dict(rubble=1, n=0)), frame(dict(rubble=1, n=1))])
    # side-profile rows (v0.22) go last so every older frame keeps its index
    sh_.add('idleS', [frame(dict(oy=round(-sp(i)*2), lean=.03*sp(i), aF=.1+.1*sp(i), eF=.25+.1*sp(i), aB=-.05-.08*sp(i), eB=.25+.1*sp(i), lF=.12, lB=-.12, fl=i, glow=.35+.15*sp(i), view=1)) for i in range(6)])
    sh_.add('moveS', [frame(dict(lean=.1+.05*math.cos(i/6*PI*2), oy=-round(abs(sp(i))*4), lF=sp(i)*.6, kF=max(0, -sp(i))*.7+.1, lB=-sp(i)*.6, kB=max(0, sp(i))*.7+.1, aF=.1-sp(i)*.6, eF=.3+max(0, sp(i))*.4, aB=-.1+sp(i)*.6, eB=.3+max(0, -sp(i))*.4, fl=i, glow=.4, view=1)) for i in range(6)])
    return sh_

for kind in sys.argv[1:] or ['warden', 'colossus']:
    meta = {}
    for p2 in (0, 1):
        s = golem(kind, p2); R = s.save(f'{OUT}{kind}{"2" if p2 else ""}.png'); meta['p2' if p2 else 'p1'] = dict(rows=s.rows, R=R)
    meta.update(FW=FW, FH=FH, C=8, ax=HX, ay=HY+52)
    json.dump(meta, open(f'{OUT}{kind}.json', 'w')); print(kind, meta['ay'])
