# Procedural "painted" pixel renderer: shaded capsules/ellipses/bevelled polygons with textures, emissive cracks, rim light.
import numpy as np, math, random
from PIL import Image, ImageDraw

def vnoise(w, h, cell, seed):
    rs = np.random.RandomState(seed); gw, gh = w//cell+3, h//cell+3
    g = rs.rand(gh, gw)
    ys = np.arange(h)/cell; xs = np.arange(w)/cell
    y0 = ys.astype(int); x0 = xs.astype(int); fy = (ys-y0)[:, None]; fx = (xs-x0)[None, :]
    fy = fy*fy*(3-2*fy); fx = fx*fx*(3-2*fx)
    a = g[y0][:, x0]; b = g[y0][:, x0+1]; c = g[y0+1][:, x0]; d = g[y0+1][:, x0+1]
    return (a*(1-fx)+b*fx)*(1-fy)+(c*(1-fx)+d*fx)*fy

def fbm(w, h, seed, base=24, oct=4):
    n = np.zeros((h, w)); amp = 1; tot = 0
    for o in range(oct):
        n += vnoise(w, h, max(2, base >> o), seed+o*17)*amp; tot += amp; amp *= .5
    return n/tot

TEXW = 512
class Tex:
    def __init__(self, seed):
        self.n = fbm(TEXW, TEXW, seed, 32, 5)
        r = fbm(TEXW, TEXW, seed+99, 40, 3); self.ridge = 1-np.abs(r*2-1)   # crack lines where ridge ~1
        self.fine = fbm(TEXW, TEXW, seed+7, 6, 2)
    def at(self, arr, u, v):
        iu = (np.round(u).astype(int)) % TEXW; iv = (np.round(v).astype(int)) % TEXW
        return arr[iv, iu]

class Canvas:
    def __init__(s, W, H, light=(-.55, -.7, .45), rim=(.8, -.2, .2)):
        s.W, s.H = W, H
        s.col = np.zeros((H, W, 3)); s.a = np.zeros((H, W), bool); s.emi = np.zeros((H, W, 3))
        yy, xx = np.mgrid[0:H, 0:W]; s.X = xx+.5; s.Y = yy+.5
        L = np.array(light); s.L = L/np.linalg.norm(L); Rm = np.array(rim); s.Rm = Rm/np.linalg.norm(Rm)
    def shade(s, m, nx, ny, nz, u, v, mat):
        tx = mat['tex']; n = tx.at(tx.n, u, v); fine = tx.at(tx.fine, u, v)
        if mat.get('emit'):
            c = np.array(mat['col'], float)[None, :]*(.8+.35*n[:, None]); c = c + np.clip(nz-.6, 0, 1)[:, None]*120
            return c, c
        # bump the normal with texture
        nx = nx + (fine-.5)*mat.get('bump', .5); ny = ny + (n-.5)*mat.get('bump', .5)*.6
        l = np.sqrt(nx*nx+ny*ny+nz*nz)+1e-6; nx, ny, nz = nx/l, ny/l, nz/l
        dif = np.clip(nx*s.L[0]+ny*s.L[1]+nz*s.L[2], 0, 1)
        rim = np.clip(nx*s.Rm[0]+ny*s.Rm[1]+nz*s.Rm[2], 0, 1)**3*np.clip(1-nz, 0, 1)
        base = np.array(mat['col'], float)[None, :]*(.65+.7*n[:, None])
        if 'col2' in mat:  # second tone by noise (moss / plates)
            k = np.clip((tx.at(tx.n, u*1.7+40, v*1.7)-mat.get('t2', .6))*6, 0, 1)[:, None]
            up = np.clip(-ny, 0, 1)[:, None] if mat.get('up') else 1
            k = k*up; base = base*(1-k)+np.array(mat['col2'], float)[None, :]*(.7+.6*fine[:, None])*k
        if mat.get('brick'):
            bw, bh = mat['brick']; row = np.floor(v/bh); uu = u + (row % 2)*bw*.5
            mort = (np.abs((v % bh)) < 1.2) | (np.abs((uu % bw)) < 1.2)
            base = base*np.where(mort, .45, 1.0)[:, None]
        c = base*(mat.get('amb', .32)+.95*dif[:, None]) + np.array(mat.get('rimc', (90, 90, 120)))[None, :]*rim[:, None]*mat.get('rimk', .9)
        if mat.get('spec'):
            hx, hy, hz = s.L[0], s.L[1], s.L[2]+1; hl = math.sqrt(hx*hx+hy*hy+hz*hz)
            sp = np.clip((nx*hx+ny*hy+nz*hz)/hl, 0, 1)**24*mat['spec']; c = c+sp[:, None]*255
        # emissive cracks
        emi = np.zeros_like(c)
        if mat.get('crack'):
            r = tx.at(tx.ridge, u, v); k = np.clip((r-(1-mat['crack']))/mat['crack'], 0, 1)**2
            ec = np.array(mat.get('ecol', (255, 60, 60)), float)[None, :]
            c = c*(1-k[:, None]*.85) + ec*k[:, None]*mat.get('glow', 1)
            emi = ec*k[:, None]
        return c, emi
    def _put(s, m, c, emi):
        s.col[m] = c; s.a[m] = True; s.emi[m] = emi
    def cap(s, a, b, r0, r1, mat, uoff=0):
        ax, ay = a; bx, by = b; dx, dy = bx-ax, by-ay; L2 = dx*dx+dy*dy+1e-6; Ln = math.sqrt(L2)
        t = np.clip(((s.X-ax)*dx+(s.Y-ay)*dy)/L2, 0, 1); cx = ax+dx*t; cy = ay+dy*t; r = r0+(r1-r0)*t
        px = s.X-cx; py = s.Y-cy; d2 = px*px+py*py; m = d2 < r*r
        if not m.any(): return
        rr = r[m]; nx = px[m]/rr; ny = py[m]/rr; nz = np.sqrt(np.clip(1-nx*nx-ny*ny, 0, 1))
        ux, uy = dx/Ln, dy/Ln; u = t[m]*Ln + uoff; v = (px[m]*-uy+py[m]*ux)*1.0 + 200
        c, e = s.shade(m, nx, ny, nz, u*1.0, v, mat); s._put(m, c, e)
    def ell(s, c0, rx, ry, rot, mat, uoff=0):
        cx, cy = c0; co, si = math.cos(rot), math.sin(rot)
        px = s.X-cx; py = s.Y-cy; lx = (px*co+py*si)/rx; ly = (-px*si+py*co)/ry; m = lx*lx+ly*ly < 1
        if not m.any(): return
        nlx, nly = lx[m], ly[m]; nz = np.sqrt(np.clip(1-nlx*nlx-nly*nly, 0, 1))
        nx = nlx*co-nly*si; ny = nlx*si+nly*co
        c, e = s.shade(m, nx, ny, nz, lx[m]*rx+uoff, ly[m]*ry+100, mat); s._put(m, c, e)
    def slab(s, a, b, w0, w1, mat, bevel=4):
        dx, dy = b[0]-a[0], b[1]-a[1]; L = math.hypot(dx, dy)+1e-6; nx, ny = -dy/L, dx/L
        s.poly([(a[0]+nx*w0/2, a[1]+ny*w0/2), (b[0]+nx*w1/2, b[1]+ny*w1/2), (b[0]-nx*w1/2, b[1]-ny*w1/2), (a[0]-nx*w0/2, a[1]-ny*w0/2)], mat, bevel)
    def poly(s, pts, mat, bevel=6, uoff=0):
        im = Image.new('L', (s.W, s.H), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255)
        m0 = np.array(im) > 0
        if not m0.any(): return
        # bevel normal from a blurred mask
        f = m0.astype(float); k = bevel
        for ax in (0, 1):
            cs = np.cumsum(np.pad(f, [(k+1, k) if ax == 0 else (0, 0), (0, 0) if ax == 0 else (k+1, k)]), axis=ax)
            f = ((cs[2*k+1:] - cs[:-2*k-1]) if ax == 0 else (cs[:, 2*k+1:] - cs[:, :-2*k-1]))/(2*k+1)
        gy, gx = np.gradient(f); m = m0
        nx = -gx[m]*k*1.6; ny = -gy[m]*k*1.6; nz = np.clip(f[m], .2, 1)
        c, e = s.shade(m, nx, ny, nz, s.X[m]+uoff, s.Y[m], mat); s._put(m, c, e)
    def glow(s, c0, r, col, k=1.0):
        d = np.sqrt((s.X-c0[0])**2+(s.Y-c0[1])**2); g = np.clip(1-d/r, 0, 1)**2*k
        s.emi += np.array(col, float)[None, None, :]*g[..., None]*.0  # placeholder (kept for API)
        m = g > .05; s.col[m] = s.col[m]*(1-g[m, None]*.6)+np.array(col, float)[None, :]*g[m, None]; s.a |= (g > .35)
    def px(s, x, y, col):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.W and 0 <= y < s.H: s.col[y, x] = col; s.a[y, x] = True
    def result(s, levels=7):
        c = np.clip(s.col, 0, 255)
        # posterize with 2x2 ordered dither for the pixel-art finish
        bay = np.array([[0, 2], [3, 1]])/4.0-.375; d = bay[np.arange(s.H)[:, None] % 2, np.arange(s.W)[None, :] % 2]
        q = 255/(levels-1); c = np.round(c/q + d[..., None]*.9)*q
        out = np.zeros((s.H, s.W, 4)); out[..., :3] = np.clip(c, 0, 255); out[..., 3] = s.a*255
        a = s.a; n = np.zeros_like(a); n[1:] |= a[:-1]; n[:-1] |= a[1:]; n[:, 1:] |= a[:, :-1]; n[:, :-1] |= a[:, 1:]
        e = n & ~a; out[e] = [6, 4, 8, 255]
        return out
