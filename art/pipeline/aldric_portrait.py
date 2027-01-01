# Ser Aldric's portrait for v2.52: the bell head of picture 2 painted into the old portrait, the bell on his back removed
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
import sys;R=sys.argv[1].rstrip('/')+'/'# usage: python aldric_portrait.py <repo root>
src=Image.open(R+'game/gport_aldric.webp').convert('RGBA');W,H=src.size
er=Image.new('L',(W,H),0);d=ImageDraw.Draw(er)
d.polygon([(262,0),(W,0),(W,250),(556,268),(543,261),(528,266),(519,252),(512,238),(497,214),(480,204),(465,191),(450,184),(434,181),(425,163),(414,158),(400,165),(386,180),(378,202),(376,235),(262,235),(262,154)],fill=255)
A=np.array(src);A[np.array(er)>0,3]=0
# what sat behind the helm: dark collar
o=Image.fromarray(A);k=Image.new('RGBA',(W,H),(0,0,0,0));ImageDraw.Draw(k).polygon([(255,165),(385,175),(385,262),(330,262),(262,240)],fill=(9,8,12,255));k.alpha_composite(o);o=k
# the bell, cut from picture 2
P=Image.open(R+'art/reference/aldric-picture-2.webp').convert('RGB');p=np.array(P).astype(float);f=1024/900
yy,xx=np.mgrid[0:1024,0:1024]/f;L=p.mean(2);sat=p.max(2)-p.min(2);bg=(sat<12)&(L>105)
poly=Image.new('L',(1024,1024),0);ImageDraw.Draw(poly).polygon([(int(x*f),int(y*f)) for x,y in((410,10),(482,10),(520,70),(522,150),(556,238),(561,262),(540,290),(505,300),(500,322),(408,322),(395,300),(345,290),(330,262),(336,240),(372,150),(374,70))],fill=255)
bell=(np.array(poly)>0)&~bg
hole=(xx>408)&(xx<482)&(yy>150)&(yy<300)&(L<60);bell|=hole
bell&=~((yy>292)&(xx>405)&(xx<500)&(L>40)&(sat<22))
root=(yy>280)&(yy<425)&(xx>338)&(xx<545)&(p[...,0]>p[...,2]*1.28)&(p[...,0]>48)&~((xx>527)&(yy>300))
rm=np.array(Image.fromarray((root*255).astype('uint8')).filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MaxFilter(7)))>0
m=Image.fromarray(((bell|rm)*255).astype('uint8')).filter(ImageFilter.MedianFilter(5))
c=np.clip((p/255)**1.25*255*1.02,0,255);g=Image.fromarray(c.astype('uint8'));g.putalpha(m)
S=.70;q=.5;g=g.crop((int(325*f),int(8*f),int(566*f),int(430*f)));w,h=g.size;s=g.resize((int(w*S*q),int(h*S*q)),Image.LANCZOS)
a=np.array(s).astype(float);al=a[...,3]>120;rgb=a[...,:3];rgb=(rgb-95)*1.35+84;rgb=np.round(np.clip(rgb,0,255)/15)*15
# the eyes stay bright; the lit side catches a pale edge
e=(a[...,0]>190)&(a[...,2]<140)&(a[...,1]>150);rgb[e]=(255,214,110)
ro=np.zeros(al.shape,bool);ro[int(300*f*S*q):]=True;rgb[ro]=rgb[ro]*.72;ed=al&~np.roll(al,1,1)&~ro;rgb[ed]=rgb[ed]*.5+np.array([214,172,104])*.5;ed2=al&~np.roll(al,-1,1);rgb[ed2]*=.45
t=np.dstack([np.clip(rgb,0,255),al*255]).astype('uint8');t=Image.fromarray(t).rotate(-4,Image.NEAREST,expand=True);t=t.resize((t.width*2,t.height*2),0)
cx=322;x0=cx-t.width//2;y0=4
sh=Image.new('RGBA',(W,H),(0,0,0,0));z=Image.new('RGBA',t.size,(6,5,8,255));z.putalpha(t.split()[3].point(lambda v:int(v*.8)));sh.alpha_composite(z,(x0+4,y0+8));body=o.split()[3];sa=np.minimum(np.array(sh)[...,3],np.array(body));sh.putalpha(Image.fromarray(sa))
o.alpha_composite(sh);o.alpha_composite(t,(x0,y0))
# his candles move to the shoulder
def candle(box,at,k):
    c=src.crop(box);a=np.array(c).astype(int);a[...,3]=np.where(a[...,:3].mean(2)>58,255,0);c=Image.fromarray(a.astype('uint8'));c=c.resize((max(1,int(c.width*k)),int(c.height*k)),0);o.alpha_composite(c,at)
candle((296,100,312,150),(196,172),.9);candle((314,56,340,136),(212,148),.95)
o.save(R+'game/gport_aldric2.webp',quality=92,exact=False)
