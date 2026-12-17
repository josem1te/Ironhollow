# The six redeemed knight souls (hub NPCs): cut-out rigs of art/reference/<name>-soul-concept.webp.
# Each soul: trailing cloak sways (ripple growing away from the shoulder), a gentle bob, rising ghost motes,
# and one accent of its own (Aldric's bells swing, Branna's ember breathes, Caspian's heart glows, Dain's lantern
# fails to catch, Elian's feather drifts while she sings, Fenwick's storm wisps crackle).
# Rows: idle (8), talk (8: brighter, accent stronger). One sheet per soul, front view only.
# Usage: python art/pipeline/souls.py [names...]   then   python art/pipeline/export.py soul_aldric ...
import os as _os
HERE = _os.path.dirname(_os.path.abspath(__file__))
REF = _os.path.join(HERE, '..', 'reference', '')
OUT = _os.path.join(HERE, '..', 'out', '')
import sys; sys.path.insert(0, HERE)
from rig import *
D = math.radians
S = .125
N = 8
NAVY = [10, 14, 34, 255]

def ghost_outline(fr):
    a = fr[..., 3] > 127
    n = np.zeros_like(a)
    n[1:] |= a[:-1]; n[:-1] |= a[1:]; n[:, 1:] |= a[:, :-1]; n[:, :-1] |= a[:, 1:]
    fr[n & ~a] = NAVY
    fr[..., 3] = np.where(fr[..., 3] > 127, 255, 0)
    return fr

def drop_specks(rgba, min_px=6):
    # the paintings fade into black with stray glow pixels: drop tiny islands so they don't become outlined dots
    a = rgba[..., 3] > 0
    try:
        from scipy import ndimage
        lab, n = ndimage.label(a); sz = ndimage.sum(a, lab, range(1, n+1))
        small = np.isin(lab, np.nonzero(sz < min_px)[0] + 1); rgba[small, 3] = 0
    except Exception: pass
    return rgba

# per soul: foot, cloak polygon + its shoulder pivot (cloaks all trail to the left), accent parts, overlay effect
SOULS = {
 'aldric': dict(foot=(640, 1570), cloak=[(330,520),(470,560),(470,1000),(430,1540),(60,1500),(90,1100),(250,780)], cpiv=(430,590),
                parts=[('chain', [(690,1010),(770,1020),(1080,1330),(1090,1455),(955,1455),(940,1330),(690,1090)], (730,1040), 5, 0),
                       ('bell', [(495,1000),(615,1000),(622,1152),(488,1152)], (555,1006), 9, 2.2)], fx='bells'),
 'branna': dict(foot=(690, 1560), cloak=[(470,640),(300,720),(180,900),(160,1350),(300,1460),(420,1300),(432,1000),(470,900)], cpiv=(470,700),
                parts=[], fx='ember', fxp=(748, 770)),
 'caspian': dict(foot=(690, 1530), cloak=[(560,900),(450,915),(330,915),(170,990),(150,1350),(300,1460),(440,1420),(560,1300)], cpiv=(560,960),
                 parts=[], fx='heart', fxp=(758, 735)),
 'dain': dict(foot=(700, 1575), cloak=[(445,700),(300,780),(110,1000),(90,1360),(250,1510),(425,1450),(450,1000)], cpiv=(440,760),
              parts=[('lantern', [(868,1098),(965,1098),(985,1325),(855,1325)], (918,1110), 4, 1.1)], fx='lantern', fxp=(918, 1262)),
 'elian': dict(foot=(650, 1605), cloak=[(470,560),(330,700),(200,1000),(130,1300),(150,1570),(420,1570),(470,1100)], cpiv=(470,610),
               parts=[('feather', [(395,515),(475,515),(525,645),(445,655)], (450,580), 0, 0),
                      ('ribbon', [(978,560),(1042,560),(1042,800),(978,800)], (1000,580), 6, .8)], fx='song', fxp=(752, 470)),
 'fenwick': dict(foot=(690, 1565), cloak=[(560,420),(330,455),(150,700),(95,1100),(75,1300),(250,1570),(450,1490),(480,1000),(560,800)], cpiv=(560,600),
                 parts=[], fx='storm'),
}

def build_soul(name):
    C = SOULS[name]
    src, _ = load(REF + name + '-soul-concept.webp', S, th=30)
    src = drop_specks(src)
    ys, xs = np.nonzero(src[..., 3] > 0)
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    MX, MT, MB = 12, 18, 6
    FW = int(x1 - x0 + 1 + 2*MX); FH = int(y1 - y0 + 1 + MT + MB)
    OX = int(MX - x0); OY = int(MT - y0)
    rig = Rig(src, FW, FH, OX, OY); sh = src.shape
    P = lambda pts: polymask(sh, pts, S)
    s = lambda p: (p[0]*S, p[1]*S)
    acc = [(n, P(poly), s(piv), amp, ph) for n, poly, piv, amp, ph in C['parts']]
    accm = np.zeros(sh[:2], bool)
    for a in acc: accm |= a[1]
    CLOAK = P(C['cloak']) & ~accm
    BODY = (src[..., 3] > 0) & ~CLOAK & ~accm
    cp = s(C['cpiv'])
    fxp = s(C['fxp']) if 'fxp' in C else None
    foot = s(C['foot'])

    def frame(i, talk=0, seed=0):
        t = i/N*math.pi*2; rnd = random.Random(seed*97 + i*13 + (500 if talk else 0))
        bob = round(1.2*math.sin(t))
        amp = 1.6 + .6*talk
        def wave(SX, SY):
            k = np.clip((cp[0] - SX)/30, 0, 1.6) * np.clip((SY - cp[1] + 6)/40, 0, 1.2)
            return (SX + np.sin(t + SY*.11)*amp*k, SY + np.cos(t*.5 + SX*.08)*.5*k)
        f = np.zeros((FH, FW, 4), np.float32)
        Rig.over(f, rig.part(CLOAK, pivot=cp, wave=wave, dy=bob))
        Rig.over(f, rig.part(BODY, pivot=(0, 0), dy=bob))
        for n, m, piv, a_, ph in acc:
            if n == 'feather':   # drifts on its own, slow figure-eight
                Rig.over(f, rig.part(m, pivot=piv, ang=D(8*math.sin(t+.6)), dx=round(2.2*math.sin(t*.5)), dy=bob + round(2.6*math.sin(t))))
            else:
                Rig.over(f, rig.part(m, pivot=piv, ang=D(a_*(1+.4*talk)*math.sin(t + ph)), dy=bob))
        # overlay accents, in frame space
        cx = lambda p: (p[0] + OX, p[1] + OY + bob)
        fx = C['fx']
        if fx == 'ember':   # the chest ember breathes: warm pixels brighten, sparks lift off
            k = 1 + (.35 + .25*talk)*(.5 + .5*math.sin(t))
            ex, ey = cx(fxp); yy, xx = np.mgrid[0:FH, 0:FW]
            near = (xx-ex)**2 + (yy-ey)**2 < (14*1.0)**2
            warm = (f[..., 0] > f[..., 2] + 25) & (f[..., 3] > 0) & near
            f[..., :3][warm] = np.clip(f[..., :3][warm]*k + [18*k, 6*k, 0], 0, 255)
        if fx == 'heart':   # a heartbeat of pale light under his hand (two beats per loop)
            hb = max(0, math.sin(t*2))**3
            ex, ey = cx(fxp); yy, xx = np.mgrid[0:FH, 0:FW]
            d2 = (xx-ex)**2 + (yy-ey)**2; m = (d2 < 9**2) & (f[..., 3] > 0)
            g = (1 - np.sqrt(d2[m])/9)*(.55*hb + .25*talk)
            f[..., :3][m] = np.clip(f[..., :3][m] + (g[:, None]*np.array([150, 190, 255])), 0, 255)
        if fx == 'storm':   # brighten the painted wisps in time
            pulse_blue(f, 1 + .25*math.sin(t*2) + .2*talk)
        f = ghost_outline(f)
        im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
        if fx == 'bells' and abs(math.sin(t)) > .92:   # the bell rings at the end of its swing: a tiny glint
            bx, by = cx(s((1015, 1420))); bx += round(math.sin(t)*3)
            dr.point([(bx-2, by-4), (bx+2, by-5), (bx, by-6)], fill=(255, 226, 150, 255))
        if fx == 'ember':
            ex, ey = cx(fxp)
            for _ in range(2 + 2*talk):
                y = ey - rnd.random()*16; dr.point((ex + (rnd.random()-.5)*10, y), fill=(255, 170, 70, 255) if rnd.random() < .6 else (255, 230, 160, 255))
        if fx == 'lantern':  # the lantern tries to catch: mostly a dim ember, a brief flare now and then
            lv = [.15, .25, .1, .85, .35, .12, .55, .2][i]; lv = min(1, lv + .3*talk)
            lx, ly = cx(fxp); lx += round(1.5*math.sin(t + 1.1))
            h = 1 + 3*lv
            dr.polygon([(lx-1.4, ly+1), (lx+1.4, ly+1), (lx, ly-h)], fill=(255, int(150+80*lv), 70, 255))
            if lv > .5: dr.point([(lx-1, ly-h-1), (lx+1, ly-h-2)], fill=(255, 210, 120, 255))
        if fx == 'song':     # notes of light drift up and away from her lips
            sx, sy = cx(fxp)
            for j in range(3 + 2*talk):
                ph = (i/N + j/3) % 1; x = sx + 4 + ph*16 + 2*math.sin(ph*9 + j); y = sy - 2 - ph*20
                col = (255, 236, 190, 255) if j % 2 else (200, 220, 255, 255)
                dr.point([(x, y), (x+1, y)], fill=col); dr.point((x+1, y-1), fill=col)
            for j in range(3):   # crown glints
                if rnd.random() < .5: gx, gy = cx(s((620 + 50*j, 300 + 25*(j % 2)))); dr.point((gx, gy), fill=(240, 248, 255, 255))
        if fx == 'storm':    # small bolts flicker around the body
            for _ in range(2 + 2*talk):
                bx = OX + (rnd.random()*.8 + .1)*(x1-x0) + x0; by = OY + y0 + (rnd.random()*.7 + .2)*(y1-y0) + bob
                bolt(dr, bx, by, bx + (rnd.random()-.5)*10, by + 6 + rnd.random()*8, rnd, col=(70, 120, 255), hot=(200, 225, 255))
        # rising ghost motes
        for _ in range(4 + 3*talk):
            x = OX + x0 + rnd.random()*(x1-x0); y = OY + y0 + rnd.random()*(y1-y0)*.95
            dr.point((x, y), fill=(205, 222, 255, 255) if rnd.random() < .7 else (150, 175, 235, 255))
        fr = np.array(im).astype(np.float32)
        if talk: fr[..., :3] = np.where(fr[..., 3:4] > 0, np.clip(fr[..., :3]*1.12 + 8, 0, 255), fr[..., :3])
        return fr

    sht = Sheet(FW, FH)
    sht.add('idle', [frame(i, seed=1) for i in range(N)])
    sht.add('talk', [frame(i, talk=1, seed=2) for i in range(N)])
    R = sht.save(OUT + 'soul_' + name + '.png')
    meta = dict(p1=dict(rows=sht.rows, R=R), FW=FW, FH=FH, C=8, ax=round(foot[0]+OX), ay=round(foot[1]+OY))
    print(name, json.dumps(meta))
    return meta

if __name__ == '__main__':
    names = sys.argv[1:] or list(SOULS)
    allm = {n: build_soul(n) for n in names}
    json.dump(allm, open(OUT + 'souls.json', 'w'))
