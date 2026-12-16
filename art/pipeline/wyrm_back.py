# v0.28 Storm Wyrm back-view stand-in. The shipped "B" rows are the front art darkened; this builds rows that read as
# the Wyrm seen from behind: a mirrored far wing spread over the head, the head tucked low behind the shoulders, the body
# in cool shadow with its storm spine lit, the near wing over the body. Still made from the front painting, so it is a
# stand-in until there is real back reference art.
# Appends rows idleK, moveK, flapK, glideK after the shipped frames of game/wyrm.png and wyrm2.png; every shipped frame
# stays as it was. Run:  python wyrm_back.py   (prints the new row indices for ART_BOSS in index.html)
import os, sys, math, random
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
_src = open(os.path.join(HERE, 'dragon.py')).read()
exec(_src[:_src.index('def frame(')])   # setup only: art, masks, pivots (no sheet build)
GAME = os.path.join(HERE, '..', '..', 'game')
SHO = s(905, 830)   # far shoulder: where the mirrored wing hinges

def back(t=0, wa=0, wsy=1, tb=0, ta=0, ha=0, dy=0, rot=0, p2=0, seed=0):
    rnd = random.Random(seed*97+int(t*31)+500)
    f = np.zeros((FH, FW, 4), np.float32)
    cool = (.78, .86, 1.15)
    # far wing: the near wing mirrored about the far shoulder, in deep shadow, beating opposite-handed
    far = rig.part(WING, WP, ang=D(-wa), sy=wsy, sx=-.92, dx=SHO[0]-WP[0], dy=dy+SHO[1]-WP[1]+4)
    Rig.over(f, dk(far, .5, cool))
    # head: low and pulled in behind the shoulders, only the crown shows over the back
    Rig.over(f, dk(rig.part(HEAD, HP, ang=D(ha+14), dx=-22, dy=dy+16), .3, cool))
    Rig.over(f, dk(rig.part(BODY, (0, 0), dy=dy), .68, cool))
    Rig.over(f, dk(rig.part(TAIL, TP, ang=D(ta), bend=D(tb), blen=110, dy=dy), .7, cool))
    Rig.over(f, dk(rig.part(WING, WP, ang=D(wa), sy=wsy, sx=1.05, dy=dy), .82, (.9, .92, 1.05)))
    f = pulse_blue(f, 1.25 if p2 else 1)
    im = Image.fromarray(f.astype(np.uint8), 'RGBA'); dr = ImageDraw.Draw(im)
    # the storm spine is what you see from behind: a lit ridge of crackle along the back, more in phase 2
    for k in range(len(SPINE)-1):
        a, b = SPINE[k], SPINE[k+1]
        bolt(dr, a[0]*S+OX, a[1]*S+OY+dy-3, b[0]*S+OX, b[1]*S+OY+dy-3, rnd, w=2 if k < 4 else 1)
    for i in range(4 + (5 if p2 else 0)):
        x, y = SPINE[rnd.randrange(len(SPINE))]; x, y = x*S+OX, y*S+OY+dy
        bolt(dr, x, y, x+(rnd.random()-.5)*26, y-6-rnd.random()*16, rnd)
    fr = np.array(im).astype(np.float32)
    if rot: fr = rot_all(fr, D(rot), 150, 150)
    return outline(fr)

sp = lambda i, n: math.sin(i/n*math.pi*2)
def rows(p2):
    return {
        'idleK': [back(t=i, wa=-8*sp(i, 6), tb=6*sp(i, 6), ta=3*sp(i, 6), ha=2*sp(i, 6), dy=round(-2*sp(i, 6)), seed=i, p2=p2) for i in range(6)],
        'moveK': [back(t=i+10, wa=-14*sp(i, 6), tb=9*sp(i, 6), ta=4*sp(i, 6), dy=round(-3*sp(i, 6)), rot=4, seed=i+10, p2=p2) for i in range(6)],
        'flapK': [back(t=30+i, wa=-30*math.cos(i/6*math.pi*2), wsy=.82+.18*abs(math.cos(i/6*math.pi*2)), tb=7*sp(i, 6), dy=round(4*math.sin(i/6*math.pi*2)), seed=30+i, p2=p2) for i in range(6)],
        'glideK': [back(t=40+i, wa=4+3*sp(i, 4), tb=4*sp(i, 4), seed=40+i, p2=p2) for i in range(4)]}

if __name__ == '__main__':
    C = 8; START = 82   # shipped wyrm sheets hold frames 0-81
    out = {}
    for p2 in (0, 1):
        path = os.path.join(GAME, 'wyrm' + ('2' if p2 else '') + '.png')
        oldP = Image.open(path); old = oldP.convert('RGBA')
        R0 = old.size[1]//FH
        # the shipped sheets are 8-bit palette PNGs; new frames are snapped to that same palette so nothing old changes
        pal = np.array(oldP.getpalette()[:3*256], np.float32).reshape(-1, 3)
        trn = oldP.info.get('transparency')
        if isinstance(trn, int): ta = np.full(len(pal), 255, np.uint8); ta[trn] = 0   # one transparent index
        else: ta = np.frombuffer(trn, np.uint8)
        used = np.unique(np.array(oldP))   # snap only to colours the sheet really uses
        opaque = np.array([i for i in used if i >= len(ta) or ta[i] == 255])
        clear = next(i for i in range(len(pal)) if i < len(ta) and ta[i] == 0)
        new = rows(p2); n = START; meta = {}
        for k, frs in new.items():
            meta[k] = [n, len(frs)]; n += len(frs)
        R = (n+C-1)//C
        idx = np.full((FH*R, FW*C), clear, np.uint8); idx[:old.size[1], :] = np.array(oldP)
        P_ = pal[opaque]
        i = START
        for k, frs in new.items():
            for fr in frs:
                rgb = fr[..., :3].reshape(-1, 1, 3); a = fr[..., 3].reshape(-1) > 127
                near = np.empty(len(a), np.int64)
                for c0 in range(0, len(a), 20000):
                    near[c0:c0+20000] = ((rgb[c0:c0+20000] - P_[None])**2).sum(2).argmin(1)
                q = np.where(a, opaque[near], clear).reshape(FH, FW).astype(np.uint8)
                y0, x0 = (i//C)*FH, (i % C)*FW; idx[y0:y0+FH, x0:x0+FW] = q; i += 1
        p = Image.fromarray(idx, 'P'); p.putpalette(oldP.getpalette())
        if len(sys.argv) > 1 and sys.argv[1] == 'preview':
            p.save(os.path.join(OUT, 'wyrm_back_preview' + ('2' if p2 else '') + '.png'), transparency=trn)
        else:
            p.save(path, optimize=True, transparency=trn)
        out['p2' if p2 else 'p1'] = (meta, R, R0)
    print(out)
