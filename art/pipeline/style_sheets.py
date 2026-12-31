#!/usr/bin/env python3
"""The character style (docs/CHARACTER-STYLE.md) for the bosses that are still painted sheets.
Reads game/<name>.png, writes game/<name>_st.png: 2x2 blocks, a few shades per material, one-block dark outline.
Same size and frame layout, so the game swaps one picture for the other. Needs numpy and Pillow.
  python art/pipeline/style_sheets.py [name ...]"""
import sys, os
import numpy as np
from PIL import Image
G = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'game')
OUT = (7, 5, 10)
IRON = ['#15151b', '#25262f', '#3c3e4b', '#626776', '#a0a6b6']
RED = ['#250f14', '#431a20', '#652a30', '#874246']  # dried blood: saturated red belongs to the attack warnings
CHOIR = dict(fw=250, fh=244, ram=dict(p=['#1f1c22', '#4b4649', '#7f7875', '#afa79f', '#e0d9ce'], d=['#0e0c11', '#1b171f', '#2d2731', '#463d47'], r=RED, g=['#d9b878', '#fff0cc']),
             Q=dict(p=[.16, .44, .74, .93], d=[.35, .7, .92], r=[.3, .7, .92], g=[.5]))
CF = dict(
    acolyte=dict(fill=1, fw=230, fh=196, ram=dict(d=['#100d13', '#1d1921', '#302932', '#4c424a'], p=['#453a33', '#7d6a58', '#b59d80', '#e2cfaa'], g=['#c9742a', '#ffb658', '#fff0c4']),
                 Q=dict(d=[.35, .7, .93], p=[.25, .6, .88], g=[.3, .7])),
    toll=dict(fw=280, fh=262, ram=dict(d=IRON, p=['#1f1812', '#3b2c1b', '#5f4726', '#8a6836', '#b98f4c'], g=['#e79a34', '#ffe39a']),
              Q=dict(d=[.28, .68, .9, .98], p=[.2, .52, .82, .95], g=[.5])),
    choirw=CHOIR, choirr=CHOIR, choirw2=CHOIR, choirr2=CHOIR)


def hexs(v): return np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in v], np.uint8)


def kind(name, c):
    """material of every block from its own colour"""
    r, g, b = [c[..., i] for i in range(3)]
    mx, mn = c.max(-1), c.min(-1)
    L = r * .3 + g * .59 + b * .11
    sat = (mx - mn) / np.maximum(mx, 1)
    hue = (g - b) / np.maximum(r - b, 1)
    k = np.full(L.shape, 'd')
    if name == 'acolyte':
        k[(L > 52) & (r > b * 1.12)] = 'p'
        k[(r > 205) & (g > 110) & (sat > .32)] = 'g'
    elif name == 'toll':
        k[(sat > .3) & (r >= g) & (hue > .25) & (L > 24)] = 'p'
        k[(r > 188) & (g > 118) & (sat > .4)] = 'g'
    else:
        k[L > 60] = 'p'
        k[(sat > .42) & (hue < .32) & (r > 46)] = 'r'
        k[(r > 225) & (g > 170) & (sat > .22)] = 'g'
    return k, L


def run(name):
    cf = CF[name]
    a = np.asarray(Image.open(os.path.join(G, name + '.png')).convert('RGBA')).astype(np.float32)
    H, W = a.shape[0] // 2, a.shape[1] // 2
    q = a[:H * 2, :W * 2].reshape(H, 2, W, 2, 4).transpose(0, 2, 1, 3, 4).reshape(H, W, 4, 4)
    al = q[..., 3] > 127
    L4 = (q[..., :3] * [.3, .59, .11]).sum(-1)
    ink = al & (L4 > 15)                               # painted pixels, not the old thin outline
    w = np.where(ink, 1 + L4 / 90, 0)[..., None]       # lighter pixels count for more, so thin trim survives
    n = ink.sum(-1)
    c = (q[..., :3] * w).sum(2) / np.maximum(w.sum(2), 1e-6)
    solid = (n >= 2) | ((np.where(al, L4, 0).max(-1) > 130) & (n >= 1))
    dark = (al.sum(-1) >= 3) & ~solid                  # deep shadow inside the figure
    # drop crumbs: blocks with almost no neighbours, unless they are light (sparks, embers)
    f = (solid | dark).astype(np.int32)
    p = np.pad(f, 2)
    nb = sum(p[2 + y:2 + y + H, 2 + x:2 + x + W] for y in range(-2, 3) for x in range(-2, 3)) - f
    k, L = kind(name, c)
    crumb = (nb < 5) & (k != 'g') & (L < 95)
    solid &= ~crumb
    dark &= ~crumb
    out = np.zeros((H, W, 4), np.uint8)
    fh = cf['fh'] // 2
    if cf.get('fill'):                                 # his empty hood is a hole in the old sheet and showed the floor: anything closed in becomes shadow
        full0 = solid | dark
        for y in range(0, H, fh):
            for x in range(0, W, cf['fw'] // 2):
                t = full0[y:y + fh, x:x + cf['fw'] // 2]
                air = np.zeros((t.shape[0] + 2, t.shape[1] + 2), bool); air[0] = air[-1] = air[:, 0] = air[:, -1] = True
                free = np.pad(~t, 1, constant_values=True)
                while True:
                    g = air.copy(); g[1:] |= air[:-1]; g[:-1] |= air[1:]; g[:, 1:] |= air[:, :-1]; g[:, :-1] |= air[:, 1:]; g &= free
                    if (g == air).all(): break
                    air = g
                dark[y:y + fh, x:x + cf['fw'] // 2] |= ~t & ~air[1:-1, 1:-1]
    ref = np.zeros((H, W), bool)
    ref[:fh] = True                                    # the first row of frames (standing) sets where shades split
    for m, ram in cf['ram'].items():
        ram = hexs(ram)
        s = solid & (k == m)
        v = L[s & ref] if (s & ref).sum() > 30 else L[s]
        if not v.size: continue
        th = np.quantile(v, cf['Q'][m])
        out[s, :3] = ram[np.searchsorted(th, L[s])]
        out[s, 3] = 255
    out[dark] = (*OUT, 255)
    on = solid
    fw = cf['fw'] // 2
    e = np.zeros_like(on)                              # one block of outline, never across a frame's edge
    for y in range(0, H, fh):
        for x in range(0, W, fw):
            t = on[y:y + fh, x:x + fw]
            o = np.zeros_like(t)
            o[1:] |= t[:-1]; o[:-1] |= t[1:]; o[:, 1:] |= t[:, :-1]; o[:, :-1] |= t[:, 1:]
            e[y:y + fh, x:x + fw] = o & ~t
    out[e & (out[..., 3] == 0)] = (*OUT, 255)
    im = Image.fromarray(np.repeat(np.repeat(out, 2, 0), 2, 1), 'RGBA')
    pals = sorted(tuple(map(int, u)) for u in np.unique(out[out[..., 3] > 0][:, :3], axis=0))
    rgb = np.asarray(im)
    ix = np.zeros(rgb.shape[:2], np.uint8)
    for i, u in enumerate(pals): ix[(rgb[..., 3] > 0) & (rgb[..., :3] == u).all(-1)] = i + 1
    pim = Image.fromarray(ix, 'P')
    pim.putpalette([0, 0, 0] + [v for u in pals for v in u])
    full = Image.new('P', (int(a.shape[1]), int(a.shape[0])), 0)
    full.putpalette(pim.getpalette()); full.paste(pim, (0, 0))
    dst = os.path.join(G, name + '_st.png')
    full.save(dst, transparency=0, optimize=True, bits=8)
    print(name, full.size, len(pals), 'colours', os.path.getsize(dst) // 1024, 'KB (was', os.path.getsize(os.path.join(G, name + '.png')) // 1024, 'KB)')


for n in sys.argv[1:] or CF: run(n)
