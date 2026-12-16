# Cut-out rig: animates the user's boss art by warping parts (wings, tail, head, arm, ribbons) and bakes sprite sheets.
import numpy as np, json, math, random, sys
from PIL import Image, ImageDraw

def load(path, scale, th=16):
    im = Image.open(path).convert('RGB')
    W, H = im.size
    sm = im.resize((round(W*scale), round(H*scale)), Image.LANCZOS)
    a = np.array(sm).astype(np.float32)
    lum = a.max(2)
    alpha = (lum > th).astype(np.float32)
    rgba = np.dstack([a, alpha*255])
    return rgba, scale

def polymask(shape, pts, s):
    h, w = shape[:2]
    m = Image.new('L', (w, h), 0)
    ImageDraw.Draw(m).polygon([(x*s, y*s) for x, y in pts], fill=255)
    return np.array(m) > 0

class Rig:
    def __init__(self, src, FW, FH, ox, oy):
        self.src = src; self.h, self.w = src.shape[:2]; self.FW, self.FH = FW, FH; self.ox, self.oy = ox, oy  # where the art's origin sits in the frame
        yy, xx = np.mgrid[0:FH, 0:FW]; self.X = xx.astype(np.float32); self.Y = yy.astype(np.float32)
    def sample(self, sx, sy, mask=None, img=None):
        img = self.src if img is None else img
        ix = np.round(sx).astype(int); iy = np.round(sy).astype(int)
        ok = (ix >= 0) & (iy >= 0) & (ix < self.w) & (iy < self.h)
        out = np.zeros((self.FH, self.FW, 4), np.float32)
        ixc = np.clip(ix, 0, self.w-1); iyc = np.clip(iy, 0, self.h-1)
        v = img[iyc, ixc]
        if mask is not None: ok = ok & mask[iyc, ixc]
        out[ok] = v[ok]
        return out
    # part transform: rotate about pivot by angle that may grow with distance (bend), plus optional extra offset / scale
    def part(self, mask, pivot, ang=0.0, bend=0.0, blen=1.0, dx=0, dy=0, sx=1.0, sy=1.0, wave=None, img=None, vw=0):
        px, py = pivot
        X = self.X - self.ox - dx; Y = self.Y - self.oy - dy   # dest in art space
        rx = X - px; ry = Y - py
        d = np.sqrt(rx*rx + ry*ry)
        a = ang + bend*np.clip(d/blen, 0, 1.5)
        if vw: a = a*np.clip(.45 - ry/vw, .15, 1.0)
        c, s = np.cos(-a), np.sin(-a)
        qx = rx*c - ry*s; qy = rx*s + ry*c
        qx /= sx; qy /= sy
        SX = qx + px; SY = qy + py
        if wave is not None: SX, SY = wave(SX, SY)
        return self.sample(SX, SY, mask, img)
    @staticmethod
    def over(dst, src):
        a = src[..., 3:4] / 255.0
        dst[..., :3] = dst[..., :3]*(1-a) + src[..., :3]*a
        dst[..., 3:4] = np.maximum(dst[..., 3:4], src[..., 3:4])
        return dst

def rot_all(frame, ang, cx, cy, dx=0, dy=0):
    H, W = frame.shape[:2]; yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    X = xx - cx - dx; Y = yy - cy - dy; c, s = math.cos(-ang), math.sin(-ang)
    SX = X*c - Y*s + cx; SY = X*s + Y*c + cy
    ix = np.round(SX).astype(int); iy = np.round(SY).astype(int)
    ok = (ix >= 0) & (iy >= 0) & (ix < W) & (iy < H)
    out = np.zeros_like(frame); out[ok] = frame[np.clip(iy, 0, H-1), np.clip(ix, 0, W-1)][ok]
    return out

def outline(fr):
    a = fr[..., 3] > 127
    n = np.zeros_like(a)
    n[1:] |= a[:-1]; n[:-1] |= a[1:]; n[:, 1:] |= a[:, :-1]; n[:, :-1] |= a[:, 1:]
    edge = n & ~a
    fr[edge] = [4, 3, 6, 255]
    fr[..., 3] = np.where(fr[..., 3] > 127, 255, 0)
    return fr

def bolt(draw, x0, y0, x1, y1, rnd, col=(140, 180, 255), hot=(235, 245, 255), w=1):
    n = 6; px, py = x0, y0
    for i in range(1, n+1):
        x = x0+(x1-x0)*i/n + (rnd.random()-.5)*7; y = y0+(y1-y0)*i/n + (rnd.random()-.5)*7
        draw.line([(px, py), (x, y)], fill=col+(255,), width=w+1); draw.line([(px, py), (x, y)], fill=hot+(255,), width=w)
        px, py = x, y

def smear(draw, cx, cy, r0, r1, a0, a1, col, hot):
    n = max(26, int(abs(a1-a0)*r1/1.2))
    for i in range(n+1):
        f = i/n; a = a0+(a1-a0)*f; rr = r0+(r1-r0)*(.35+.65*math.sin(f*math.pi))
        for r in np.arange(r0, rr, .7):
            x = cx+math.cos(a)*r; y = cy+math.sin(a)*r
            e = (r-r0)/max(1, rr-r0); draw.point((x, y), fill=(hot if e < .4 else col)+(255,))

def pulse_blue(fr, k):
    b = fr[..., 2]; r = fr[..., 0]
    m = (b > r + 40) & (b > 110) & (fr[..., 3] > 0)
    fr[..., :3][m] = np.clip(fr[..., :3][m]*k, 0, 255)
    return fr

class Sheet:
    def __init__(self, FW, FH, C=8): self.FW, self.FH, self.C = FW, FH, C; self.frames = []; self.rows = {}
    def add(self, name, frames):
        self.rows[name] = [len(self.frames), len(frames)]; self.frames += frames
    def save(self, path):
        n = len(self.frames); R = (n+self.C-1)//self.C
        im = Image.new('RGBA', (self.FW*self.C, self.FH*R), (0, 0, 0, 0))
        for i, f in enumerate(self.frames):
            im.paste(Image.fromarray(f.astype(np.uint8), 'RGBA'), ((i % self.C)*self.FW, (i//self.C)*self.FH))
        im.save(path, optimize=True)
        return R
