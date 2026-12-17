"""The First Smith (v0.71): rig Alonzo's concept art/reference/first-smith-concept.webp into game/smith.webp and
game/smith_blade.webp.

The concept is cut from its black background (stray sparks dropped: the game throws its own). His anvil is cut away,
because in the Forge he works the painted anvil; the glowing blade goes to its own layer (smith_blade.webp) so the
game can draw it in front of that anvil and heat it up and cool it down. The molten arm is rigged as two bones,
the upper arm on the shoulder and the forearm (with fist, handle and hammer) on the elbow, and swung through one
overhead strike:

  frame 0 rest (the concept pose), 1-2 lift, 3-5 the swing down (smeared), 6 impact, 7 bounce

The game picks the frame from the time to and since each hammer hit (the Forge song's beat), so the recovery is
the swing played back slower. Frames are exported at EX of the concept's scale; the game scales them to the room.
Usage:  python art/pipeline/smith.py
"""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

SRC = 'art/reference/first-smith-concept.webp'
EX = .4                        # export scale (game shows him at about .36 of the concept)
BOX = (100, 20, 1560, 1800)    # frame crop in concept pixels (room for the swing to the right)
SH = (765, 720)                # shoulder pivot
EL = (905, 690)                # elbow pivot
FOOT = (540, 1750)             # sort point: between his boots
# (upper arm, forearm) clockwise degrees per frame. v0.72 (Alonzo: "more arcady if it helps make him more lifelike"):
# 12 frames, a deeper wind-up and twice the swing frames; the strike lands further out on the blade so the slag arm
# comes down in front of his apron, not over his beard. 0 rest, 1-3 wind-up, 4-9 swing, 10 impact, 11 bounce.
POSE = [(0, 0), (-4, -8), (-9, -18), (-13, -27), (4, 14), (16, 48), (27, 88), (38, 126), (46, 160), (51, 186), (53, 202), (50, 195)]
SMEAR = {6: [(-11, -40)], 7: [(-11, -38)], 8: [(-8, -34)], 9: [(-5, -26)]}
COLS, ROWS = 4, 3

im = np.array(Image.open(SRC).convert('RGB')).astype(np.float32)
im = np.pad(im, ((0, 0), (0, 240), (0, 0)))   # room on the right for the swing
H, W, _ = im.shape
lum = im.max(axis=2)
# background: near-black regions that are large (the border, the gaps between limbs); his dark clothes stay
dk = lum <= 5
lab, n = ndimage.label(dk)
sizes = ndimage.sum(dk, lab, range(1, n + 1))
big = np.zeros(n + 1, bool)
big[1:] = sizes > 2500
op = ~big[lab]
lab, n = ndimage.label(op)
sizes = ndimage.sum(op, lab, range(1, n + 1))
keep = np.zeros(n + 1, bool)
keep[1:] = sizes > 4000   # drops the stray sparks
op = keep[lab]


def poly(pts):
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return np.array(m) > 0


# the anvil and its stump (everything under the blade, right of his leg)
anvil = poly([(788, 1370), (1265, 1370), (1265, 1760), (812, 1760), (812, 1600), (850, 1500), (835, 1420)])
# the blade: a band along it from the tongs' jaws to the tip
blade = poly([(548, 1236), (700, 1248), (900, 1280), (1085, 1335), (1085, 1378), (960, 1372), (760, 1318), (548, 1290)])
fore = poly([(480, 140), (780, 140), (780, 330), (1080, 470), (1075, 565), (985, 560), (985, 720), (925, 745),
             (862, 705), (840, 600), (800, 470), (770, 425), (560, 440), (480, 300)])
yy, xx = np.mgrid[0:H, 0:W]
fore |= ((yy < 462) & (xx >= 470)) | ((xx >= 960) & (yy < 720))   # everything above his head is hammer and arm
upper = poly([(745, 608), (880, 636), (945, 700), (935, 765), (862, 795), (748, 795)]) & ~fore
sat = (im.max(axis=2) - im.min(axis=2)) / (im.max(axis=2) + 1)
beard = (lum > 80) & (sat < .2)
upper &= ~beard
op &= ~anvil
bl = op & blade
# sparks and the blade's glow beside it stay out of his body (the game throws its own sparks)
hot = (im[..., 0] > 140) & (im[..., 0] - im[..., 2] > 70)
op &= ~(~blade & (xx >= 790) & (yy > 900) & (yy < 1380))
op &= ~(~blade & hot & (xx >= 640) & (yy > 1100) & (yy < 1400))
bl = op & blade
fo = op & fore
up = op & upper
body = op & ~bl & ~fo & ~up

rgba = np.dstack([im, np.full((H, W), 255, np.float32)]).astype(np.uint8)


def layer(mask, src=rgba):
    a = src.copy()
    a[..., 3] = np.where(mask, 255, 0)
    return Image.fromarray(a)


# fill the shoulder the upper arm uncovers from the nearest body pixels, inside his outline
fill = poly([(735, 600), (800, 625), (820, 800), (740, 820)]) & (fo | up)
if fill.any():
    _, idx = ndimage.distance_transform_edt(~body, return_indices=True)
    filled = rgba.copy()
    filled[fill] = rgba[idx[0][fill], idx[1][fill]]
    body_img = layer(body | fill, filled)
else:
    body_img = layer(body)
fore_img, up_img = layer(fo), layer(up)
# a lava plug for the elbow joint
r = 46
plug = Image.new('RGBA', (2 * r, 2 * r), (0, 0, 0, 0))
src = layer(up | fo).crop((EL[0] - r, EL[1] - r, EL[0] + r, EL[1] + r))
m = Image.new('L', (2 * r, 2 * r), 0)
ImageDraw.Draw(m).ellipse((6, 6, 2 * r - 6, 2 * r - 6), fill=255)
plug.paste(src, (0, 0), Image.composite(src.getchannel('A'), m, m))
plug.putalpha(Image.fromarray(np.minimum(np.array(src.getchannel('A')), np.array(m))))


def rot(img, deg, c):
    return img.rotate(-deg, center=c, resample=Image.BICUBIC)


def arm(a1, a2, alpha=1.):
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    u = rot(up_img, a1, SH)
    f = rot(rot(fore_img, a2 - a1, EL), a1, SH)   # a2 is the forearm's total turn; the elbow turns a2-a1 on top of the shoulder
    el = np.array(SH) + np.array([[np.cos(np.radians(a1)), -np.sin(np.radians(a1))], [np.sin(np.radians(a1)), np.cos(np.radians(a1))]]) @ (np.array(EL) - np.array(SH))
    p = rot(plug, (a1 + a2) * .5, (r, r))
    out.alpha_composite(u)
    out.alpha_composite(p, (int(el[0] - r), int(el[1] - r)))
    out.alpha_composite(f)
    if alpha < 1:
        a = np.array(out)
        a[..., 3] = (a[..., 3] * alpha).astype(np.uint8)
        out = Image.fromarray(a)
    return out


frames = []
for i, (a1, a2) in enumerate(POSE):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    fr.alpha_composite(body_img)
    for k, (d1, d2) in enumerate(SMEAR.get(i, [])):
        fr.alpha_composite(arm(a1 + d1, a2 + d2, .22 + .14 * k))
    fr.alpha_composite(arm(a1, a2))
    # hard alpha: the game uses alpha test, like the souls
    a = np.array(fr)
    a[..., 3] = np.where(a[..., 3] > 110, 255, 0)
    frames.append(Image.fromarray(a).crop(BOX))

fw, fh = int((BOX[2] - BOX[0]) * EX), int((BOX[3] - BOX[1]) * EX)
sheet = Image.new('RGBA', (fw * COLS, fh * ROWS), (0, 0, 0, 0))
for i, f in enumerate(frames):
    sheet.paste(f.resize((fw, fh), Image.LANCZOS), ((i % COLS) * fw, (i // COLS) * fh))
a = np.array(sheet)
a[..., 3] = np.where(a[..., 3] > 128, 255, 0)
Image.fromarray(a).save('game/smith.webp', quality=90, alpha_quality=100, method=6)

ys, xs = np.nonzero(bl)
bb = (xs.min() - 4, ys.min() - 4, xs.max() + 5, ys.max() + 5)
bimg = layer(bl).crop(bb)
bimg = bimg.resize((int(bimg.width * EX), int(bimg.height * EX)), Image.LANCZOS)
Image.fromarray(np.array(bimg)).save('game/smith_blade.webp', lossless=True)

meta = {'EX': EX, 'FW': fw, 'FH': fh, 'ax': round((FOOT[0] - BOX[0]) * EX, 1), 'ay': round((FOOT[1] - BOX[1]) * EX, 1),
        'blade': [round((bb[0] - BOX[0]) * EX, 1), round((bb[1] - BOX[1]) * EX, 1), bimg.width, bimg.height]}
print(json.dumps(meta))
Image.fromarray(np.array(sheet)).resize((sheet.width // 3, sheet.height // 3)).save('art/out/smith_preview.png') if __import__('os').path.isdir('art/out') else None
