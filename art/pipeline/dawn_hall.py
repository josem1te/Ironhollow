"""The Great Hall at dawn (docs/AFTER-THE-END-BRIEF.md, step 1): relights Alonzo's night painting.

  dawn_hall.py put-out <out.png>        the fires, candles and floating embers go out, the Ashkeeper is painted out
  dawn_hall.py relight <in.png> <out>   the firelight is divided out, morning light is painted in
  dawn_hall.py put-low <out.png>        only the bonfire's tall flames and embers go; the Ashkeeper stays
  dawn_hall.py long-night <in.png> <out>   the hall after The Long Night: cold, dim, windows dark, every other candle out

Needs numpy, scipy and Pillow. The furniture doesn't move, so the walking area, colliders and cut-outs
(hub_hall_fg.webp) of the night hall fit this one too.
"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter as G, binary_dilation, label, find_objects

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
SRC = os.path.join(ROOT, 'art', 'reference', 'great-hall-concept.webp')
W, H = 1376, 1856
Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
lum = lambda a: a @ np.array([.3, .59, .11], np.float32)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def poly(*ps):
    m = Image.new('L', (W, H), 0); d = ImageDraw.Draw(m)
    for p in ps: d.polygon([tuple(q) for q in p], fill=255)
    return np.array(m) > 0
def blur_in(a, m, s):  # blur that ignores what lies outside the room
    w = G(m.astype(np.float32), s) + 1e-4
    return np.stack([G(a[..., k] * m, s) / w for k in range(a.shape[2])], 2) if a.ndim == 3 else G(a * m, s) / w

ASHK = [[250,908],[262,903],[278,905],[290,914],[294,936],[302,955],[306,985],[308,1010],[303,1016],[307,1042],[301,1062],[280,1064],[262,1072],[246,1066],[232,1054],[224,1046],[230,1000],[228,975],[232,952],[246,938]]
FLAME = [[615,955],[618,915],[628,900],[634,880],[640,862],[652,862],[656,880],[672,878],[672,905],[680,925],[680,955]]
HEARTH = [[150,948],[158,928],[196,903],[214,893],[250,868],[254,935],[232,962],[232,985],[196,1000],[160,1010],[152,985]]

def fill_small(im, m):  # small holes: average of what surrounds them, growing inwards
    a = im.copy(); k = ~m
    while (~k).any():
        w = G(k.astype(np.float32), 1.6); g = np.stack([G(a[..., c] * k, 1.6) for c in range(3)], 2) / (w[..., None] + 1e-5)
        f = ~k & binary_dilation(k); a[f] = g[f]; k = k | f
    return a

def put_out(out, low=False):
    im = np.array(Image.open(SRC).convert('RGB')).astype(np.float32)
    # embers in the air over the fire
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    air = poly([[600,700],[720,700],[700,905],[676,900],[628,905],[626,840],[606,800]])
    em = binary_dilation(air & (r - b > 62) & (r > 105), iterations=2)
    im = fill_small(im, em)
    tmp = out + '.tmp.png'; Image.fromarray(np.uint8(im)).save(tmp)
    run = lambda a, b_, polys, R, ex, h: subprocess.check_call([sys.executable, os.path.join(HERE, 'inpaint.py'), a, b_, json.dumps(polys), str(R), json.dumps(ex), str(h)])
    # the flames above the stones: floor and rug from beside them
    run(tmp, tmp, [[[612,940],[616,908],[626,892],[630,872],[640,856],[654,856],[660,874],[676,872],[678,905],[684,922],[684,940]]], 70, [[[540,790],[630,790],[630,905],[540,905]],[[700,810],[790,810],[790,940],[700,940]],[[560,935],[740,935],[740,1030],[560,1030]]], 4)
    im = np.array(Image.open(tmp).convert('RGB')).astype(np.float32)
    if low: os.remove(tmp); Image.fromarray(np.uint8(im)).save(out); return
    # the Ashkeeper: the fireplace, its step and the rug's edge all run along the room's (2,-1) direction, so what she
    # hides is rebuilt by sliding the visible part along that line; only the plain rug under her is inpainted
    m = binary_dilation(poly(ASHK), iterations=3); xi, yi = X.astype(int), Y.astype(int)
    base = 943 - (X - 267) * .5; edge = 1021 - (X - 232) * .5
    def slide(reg, dx, dy, n=8):
        for k in range(1, n):
            sx, sy = np.clip(xi + dx * k, 0, W - 1), np.clip(yi + dy * k, 0, H - 1)
            ok = reg & m & ~m[sy, sx]; im[ok] = im[sy[ok], sx[ok]]; m[ok] = False; done.append(ok)
    done = []
    slide((X >= 253) & (X <= 281) & (Y < base), 0, -40)          # the pillar, from the bricks above
    slide((X < 253) & (Y < base), -14, 7)                          # the hearth's dark right side
    slide((X > 281) & (Y < edge - 26) & (Y < 962 + (X - 281) * .2), 30, 6)   # floor beside the logs
    slide(Y < edge + 24, -22, 11)                                  # the step and the rug's border
    rug = m.copy(); a = Image.fromarray(np.uint8(im)).crop((130, 900, 430, 1130)); a.save(tmp)
    ys, xs = np.nonzero(rug); hull = [[int(xs[ys == y].min()) - 130, int(y) - 900] for y in range(ys.min(), ys.max() + 1)] + [[int(xs[ys == y].max()) - 130, int(y) - 900] for y in range(ys.max(), ys.min() - 1, -1)]
    run(tmp, tmp, [hull], 75, [[[0,0],[300,0],[300,118],[238,118],[176,86],[70,142],[70,170],[134,186],[238,130],[300,130],[300,230],[0,230]]], 4)
    b_ = np.array(Image.open(tmp).convert('RGB')).astype(np.float32); full = im.copy(); full[900:1130, 130:430] = b_; im[rug] = full[rug]
    if os.environ.get('DBG'): Image.fromarray(np.uint8(im)).save(out); return
    Image.fromarray(np.uint8(im)).save(tmp)
    im = np.array(Image.open(tmp).convert('RGB')).astype(np.float32); os.remove(tmp)
    Image.fromarray(np.uint8(im)).save(out)

# windows in the left wall: u0,u1, top and bottom of the glass (image pixels); the sun stands behind that wall
CANDLES = [(502,668,34),(465,944,34),(512,757,34),(800,612,34),(1068,762,34),(1148,944,34),(1285,905,34),(1255,1020,34),(102,870,40),(271,795,34),(613,1527,44),(62,1150,34),(460,1393,30),(504,1437,26),(130,980,24),]
FLAMES = [(948,941),(932,967),(964,967),(1067,1051),(1091,1077),(838,1085),(496,656),(503,652),(509,657)]   # flames the search below misses
WIN = [(541, 611, 358, 622), (345, 408, 440, 652), (-30, 13, 720, 950)]
RWIN = [(1205, 1266, 600, 712), (1366, 1400, 690, 900)]
wall = lambda u: 783 + (600 - u) * .5   # where the left wall meets the floor

def tiles(im):   # floor over the bonfire: clean tiles from further back (one tile is 52 px)
    chairs = poly([[530,790],[602,796],[606,836],[628,850],[630,905],[540,925]], [[704,848],[738,810],[800,830],[800,945],[704,905]])
    for ps, d, g_ in (([[634,786],[690,786],[704,838],[640,842]], 52, 1.15), ([[634,836],[700,836],[702,900],[690,912],[628,912],[628,850]], 104, 1.9)):
        fl = G((poly(ps) & ~chairs).astype(np.float32), 3)[..., None]; im = im * (1 - fl) + np.roll(im, d, 0) * g_ * fl
    return im

def stones(im):
    for dx, dy in ((28, -7), (52, -6)):
        e = G((((X - 617 - dx) / 17) ** 2 + ((Y - 936 - dy) / 13) ** 2 < 1).astype(np.float32), 1.2)[..., None]
        im = im * (1 - e) + np.roll(im, (dy, dx), (0, 1)) * e
    return im

def relight(src, out):
    im = np.array(Image.open(src).convert('RGB')).astype(np.float32) / 255
    im = tiles(im); L = lum(im)
    # the red light in the great door's seam becomes plain daylight
    dm = poly([[935,360],[1000,360],[1010,770],[1070,830],[960,800],[900,745],[935,700]]); red = G((dm & (im[..., 0] > .22) & (im[..., 0] > im[..., 1] * 1.9)).astype(np.float32), 1.6)[..., None]
    im = im * (1 - red) + (im.max(2, keepdims=True) * np.array([1.0, .86, .62])) * red; L = lum(im)
    room = poly([[688,200],[1376,560],[1376,1330],[688,1705],[0,1345],[0,560]])
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    im = stones(im)
    L = lum(im); r, g, b = im[..., 0], im[..., 1], im[..., 2]
    # what still burns: hearth, bonfire logs and every candle. Fire turns to grey ash with the painting's own detail
    hot = np.zeros((H, W), np.float32)
    hot[poly(HEARTH) & (r > b * 1.35)] = 1
    hot[poly([[600,915],[700,915],[705,975],[665,995],[625,995],[600,975]]) & (r > .45) & (r > b * 1.6)] = 1
    hot = G(hot, 1.1)[..., None]
    fine = L - G(L, 3)
    ash = np.clip(.1 + fine * .55 + .05 * ss(.3, .9, L), .025, .4)[..., None] * np.array([1.0, .96, .95])
    # every candle: its glowing wax and flame become plain dull wax
    cand = np.zeros((H, W), bool)
    for cx, cy, cr in CANDLES: cand |= np.hypot(X - cx, Y - cy) < cr
    near = cand; lit = cand & (L > .5) & (r > b * .98); lab, n = label(binary_dilation(lit)); tip = np.zeros((H, W), bool)
    for k, sl in enumerate(find_objects(lab), 1):
        y0, x0 = sl[0].start, sl[1].start; hh = sl[0].stop - y0
        if hh < 9: tip[sl] |= lab[sl] == k; continue
        q = lab == k; tip |= q & (Y < y0 + min(11, hh * .45))
    for fx, fy in FLAMES: tip |= ((X - fx) / 4) ** 2 + ((Y - fy) / 8) ** 2 < 1
    tip = binary_dilation(tip, iterations=2); im = fill_small(im, tip); L = lum(im)
    cand = G((lit & ~tip).astype(np.float32), .8)[..., None]
    # divide the firelight out: brightness first, then most of its colour
    I = blur_in(im, room, 38); Il = lum(I); I2 = blur_in(im, room, 110)
    gain = (Il + .035) ** -.72
    tint = (I2 / (lum(I2)[..., None] + 1e-4)); tn = (I / (Il[..., None] + 1e-4))
    # only the orange part of the cast is removed, so red cloth stays red and nothing turns green beside it
    I3 = blur_in(np.where((r > 2.1 * g)[..., None] & (L < .3)[..., None], L[..., None] * np.array([1.15, .97, .95]), im), room, 24); w3 = I3 / (lum(I3)[..., None] + 1e-4)
    k = np.clip((w3[..., 0] - w3[..., 2]) * .72, 0, 1.)[..., None]
    warm = 1 + k * np.array([.62, -.10, -.62])
    alb = im * gain[..., None] / warm * .40
    
    al = lum(alb)[..., None]; alb = alb * (1 - cand) + (np.clip(al, .1, .5) * .8 * np.array([1, .93, .82])) * cand
    alb = np.clip(alb, 0, None); al = lum(alb)[..., None]
    sat = alb.max(2) - alb.min(2); alb = al + (alb - al) * (1.05 - .42 * ss(.12, .5, sat))[..., None]
    alb = alb * (1 - hot) + ash * 1.15 * hot
    # soot and stone round both fires keep their detail but lose the last of the glow
    rd = G(poly([[140,930],[240,860],[275,860],[275,985],[150,1045]], [[570,905],[735,905],[745,1015],[570,1020]]).astype(np.float32), 7)[..., None] * .75 * (1 - hot)
    alb = alb * (1 - rd) + lum(alb)[..., None] * np.array([1.04, .99, .95]) * rd
    # the smoke-stained air over the bonfire: keep the floor's detail, drop its colour
    hz = np.clip(1.9 * np.exp(-(((X - 662) / 70) ** 2 + ((Y - 850) / 82) ** 2) * 1.1), 0, 1) * ~poly([[535,795],[602,795],[604,838],[630,850],[630,868],[627,902],[535,925]], [[705,848],[740,812],[800,812],[800,945],[768,945],[706,922]]); hz = G(hz, .9)[..., None]
    al = lum(alb)[..., None]; alb = alb * (1 - hz) + al * np.array([.99, .95, 1.06]) * hz
    ch = G(near.astype(np.float32), 9)[..., None] * .6 * (1 - cand); al = lum(alb)[..., None]; alb = alb * (1 - ch) + (al * .85 * np.array([1.05, .98, .94])) * ch   # no glow round the dead candles
    # morning: cool shade everywhere, a soft gold spread from the window side, long window-shaped pools of sun
    amb = np.array([.66, .66, .80], np.float32) * 1.5
    spread = np.exp(-(((X - 620) / 620) ** 2 + ((Y - 930) / 420) ** 2))[..., None] * np.array([1.25, .86, .44])
    sun = np.zeros((H, W), np.float32)
    floor = poly([[600,783],[700,735],[1376,1075],[1376,1330],[930,1420],[690,1600],[0,1300],[0,1085]])
    K, WD = 1.3, 1.75   # how far the sun reaches in, and how much wider than the window its patch falls
    for u0, u1, t, b0 in WIN:
        # floor point (X,Y) is lit through window point (u,v): X = u + h*K, Y = wall(u) + h*K*.5, with h = wall(u) - v
        # subtracting gives u: Y - X*.5 = wall(u) - u*.5 = 1083 - u
        u = 1083 - (Y - X * .5); h = (X - u) / K; v = wall(u) - h
        a = (u - (u0 + u1) / 2) / (u1 - u0) / WD + .5; q = (v - t) / (b0 - t); arch = 1 - np.clip((q - 0) / .28, 0, 1)
        inx = ss(-.03, .06, a) * ss(1.03, .94, a); point = ss(0, .06, .5 - np.abs(a - .5) - arch ** 1.8 * .5 + .03)
        mull = 1 - .75 * np.exp(-((a - .5) / .035) ** 2); bars = 1 - .55 * np.exp(-((((q * 6) % 1) - .5) / .09) ** 2)
        sun = np.maximum(sun, inx * point * ss(-.02, .03, q) * ss(1.02, .96, q) * mull * bars * (.72 + .28 * ss(.0, 1., q)))
    sun = G(sun * floor, 2.2)
    # things that stand up catch the light a little more than the floor does, by the painting's own relief
    rel = np.clip(1 + (L - G(L, 6)) * 2.2, .7, 1.5)
    gold = np.array([1.75, 1.22, .62], np.float32)
    bounce = blur_in(sun, room, 60)[..., None] * np.array([1.25, .84, .46])
    o = alb * (amb + spread + bounce + (sun * rel)[..., None] * gold * 2.2) + sun[..., None] * np.array([.16, .115, .06]) * room[..., None]
    # walls: the far right wall faces the sun and warms toward the top; the window wall stays in shade
    rw = ss(690, 760, X) * (Y < 760 + (X - 690) * .5); o += alb * (rw * .55 * ss(1150, 500, Y - (X - 690) * .5))[..., None] * np.array([1., .74, .46])
    lw = (X < 690) * (Y < wall(X)); o *= (1 - .22 * lw)[..., None]
    # the glass itself
    for ws, col, k in ((WIN, np.array([1.25, .92, .55]), 1.5), (RWIN, np.array([.72, .74, .95]), .75)):
        for u0, u1, t, b0 in ws:
            a = (X - u0) / (u1 - u0); q = (Y - t) / (b0 - t); m = ((a > 0) & (a < 1) & (q > 0) & (q < 1)).astype(np.float32)
            sat = im.max(2) - im.min(2); m = G(m, 1.5) * ss(.04, .13, sat); gl = (im / (im.max(2, keepdims=True) + .03) * .35 + .65) * (.35 + L * 2.6)[..., None]
            o = o * (1 - m[..., None]) + gl * col * k * .62 * m[..., None]
            o += (G(m, 26) * .30 * k)[..., None] * col * room[..., None]
    # the table's candles stand in the sun: hold them back so they read as wax, not as lit
    tc = np.zeros((H, W), np.float32)
    for cx, cy, rx, ry in ((948, 958, 26, 26), (1067, 1062, 9, 20), (1091, 1086, 9, 14), (838, 1095, 13, 16)): tc = np.maximum(tc, np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2) ** 2))
    ol = lum(o)[..., None]; k_ = tc[..., None]; o = o * (1 - k_) + (ol + (o - ol) * .8) * np.minimum(1, 1.25 / (ol + .25)) * k_
    o = np.clip(o, 0, None); o = o * (1 + .12 * o) / (1 + .42 * o)                         # soft shoulder
    keep = ss(.012, .045, G(L, 2))[..., None] * room[..., None]                          # the void round the room stays black
    o = im * (1 - keep) * .8 + o * keep
    Image.fromarray(np.uint8(np.clip(o * 255, 0, 255))).save(out, **({'quality': 88, 'method': 6} if out.endswith('.webp') else {}))

OUT = [(465,944,34),(1068,762,34),(1285,905,34),(102,870,40),(613,1527,44),(1066,1058,30),(62,1150,34),(504,1437,26)]   # candles that have burnt out

def long_night(src, out):
    im = np.array(Image.open(src).convert('RGB')).astype(np.float32) / 255; im = stones(tiles(im)); L = lum(im); r, b = im[..., 0], im[..., 2]
    room = poly([[688,200],[1376,560],[1376,1330],[688,1705],[0,1345],[0,560]])
    near = np.zeros((H, W), bool)
    for cx, cy, cr in OUT: near |= np.hypot(X - cx, Y - cy) < cr
    lit = near & (L > .5) & (r > b * .98); lab, n = label(binary_dilation(lit)); tip = np.zeros((H, W), bool)
    for q, sl in enumerate(find_objects(lab), 1):
        hh = sl[0].stop - sl[0].start; w = lab == q; tip |= w if hh < 9 else w & (Y < sl[0].start + min(11, hh * .45))
    im = fill_small(im, binary_dilation(tip, iterations=2)); L = lum(im)
    wax = G((lit & ~tip).astype(np.float32), .8)
    # firelight: the big warm pools sink to a third, what is left turns cold
    I = lum(blur_in(im, room, 45)); g_ = (I + .06) ** -.55 * .62
    hot = G(((poly(HEARTH) & (r > b * 1.5)) | (poly([[600,925],[704,925],[706,978],[665,995],[628,995],[600,978]]) & (r > b * 1.9) & (L > .34))).astype(np.float32), 1.3)
    fl = lum(im)[..., None]; near_f = np.exp(-(((X - 650) / 230) ** 2 + ((Y - 965) / 130) ** 2))
    cold = im * .42 + fl * .58; o = cold * g_[..., None] * (np.array([.80, .93, 1.28]) * (1 + .55 * near_f[..., None]))
    # the fire itself: a low pale flame in the bonfire, embers only in the hearth
    pale = np.clip(L * 1.15, 0, 1)[..., None] ** 1.35 * np.array([.80, .88, 1.06]); emb = (im * .6 + fl * .4) * np.array([.46, .36, .36])
    f1 = (hot * (X > 500))[..., None]; f2 = (hot * (X < 500))[..., None]; o = o * (1 - f1 - f2) + pale * f1 + emb * f2
    # candles still burning keep a small warm light, the dead ones are grey wax
    warm = np.zeros((H, W), np.float32)
    for cx, cy, cr in CANDLES + [(948,955,42)]:
        if not any(abs(cx - a) + abs(cy - c) < 24 for a, c, _ in OUT): warm = np.maximum(warm, np.exp(-(((X - cx) / (cr * 1.5)) ** 2 + ((Y - cy) / (cr * 1.4)) ** 2)))
    warm = warm[..., None] * .85; o = o * (1 - warm) + im * .92 * warm
    o = o * (1 - wax[..., None]) + (np.clip(L, .1, .55)[..., None] * .5 * np.array([.92, .96, 1.1])) * wax[..., None]
    # the windows are dark
    for u0, u1, t, b0 in WIN + RWIN:
        a = (X - u0) / (u1 - u0); q = (Y - t) / (b0 - t); m = G(((a > -.1) & (a < 1.1) & (q > -.03) & (q < 1.03)).astype(np.float32), 2) * ss(.04, .13, im.max(2) - im.min(2)); o = o * (1 - m[..., None]) + (lum(im)[..., None] * .16 * np.array([.8, .9, 1.4])) * m[..., None]
    o = o * room[..., None] + im * .8 * ~room[..., None]
    Image.fromarray(np.uint8(np.clip(o * 255, 0, 255))).save(out, **({'quality': 88, 'method': 6} if out.endswith('.webp') else {}))

if __name__ == '__main__': {'put-out': put_out, 'put-low': lambda o: put_out(o, True), 'relight': relight, 'long-night': long_night}[sys.argv[1]](*sys.argv[2:])
