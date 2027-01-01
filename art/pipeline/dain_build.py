"""Build Ser Dain for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python dain_build.py <repo root> <out.json>
Reads art/models/dain-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: blackened plate with a church window on the chest, thick shoulder
spires, torn hood, ragged cloak and hip rags, a chain, the slab sword with amber runes, the caged lantern on its own swinging bone (lamp) and every pose.
Then pack with kite_pack.html?m=dain3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/dain-';TRIS=9500;K6=1.9/1.904
rad=math.radians
def R(rx=0,ry=0,rz=0):
    a,b,c=map(rad,(rx,ry,rz));X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Z@Y@X
def axrot(k,a):
    k=k/max(np.linalg.norm(k),1e-9);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def aa(M):
    a=math.acos(np.clip((np.trace(M)-1)/2,-1,1));return np.array([M[2,1]-M[1,2],M[0,2]-M[2,0],M[1,0]-M[0,1]]),a
def between(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);v=np.cross(a,b);s=np.linalg.norm(v);return np.eye(3) if s<1e-8 else axrot(v,math.atan2(s,a@b))
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);s=bpy.context.scene
    arm=[o for o in s.objects if o.type=='ARMATURE'];ms=[o for o in s.objects if o.type=='MESH' and (o.find_armature() or not arm)][0];return s,(arm or [None])[0],ms
def W4(M):# world matrix without scale, metres: feet at 0, top of the hood at 2.6, facing -y
    A=np.array(M,float);O=np.eye(4);U,_,V=np.linalg.svd(A[:3,:3]);O[:3,:3]=U@V;O[:3,3]=A[:3,3];return O
rng=np.random.RandomState(7)
s,_,hi=load(MOD+'150k.glb');me=hi.data;im=[i for i in bpy.data.images if i.size[0]>0][0];w,h=im.size;px=np.empty(w*h*4,'f4');im.pixels.foreach_get(px);px=px.reshape(h,w,4)
n=len(me.vertices);HP=np.array([(hi.matrix_world@v.co)[:] for v in me.vertices]);HN=np.empty(n*3);me.vertices.foreach_get('normal',HN);HN=HN.reshape(-1,3)
HN=np.array([(hi.matrix_world.to_3x3()@v.normal).normalized()[:] for v in me.vertices])
lv=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
rgb=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1),:3];HC=np.zeros((n,3));c=np.zeros(n);np.add.at(HC,lv,rgb);np.add.at(c,lv,1);HC/=np.maximum(c,1)[:,None]
ed=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);cen=np.zeros((n,3));cnt=np.zeros(n)
HP=HP*K6+[0,0,.952*K6]
for a,b in ((0,1),(1,0)):np.add.at(cen,ed[:,a],HP[ed[:,b]]);np.add.at(cnt,ed[:,a],1)
conv=np.einsum('ij,ij->i',HP-cen/np.maximum(cnt,1)[:,None],HN)
for _ in range(3):
    t=np.zeros(n);np.add.at(t,ed[:,0],conv[ed[:,1]]);np.add.at(t,ed[:,1],conv[ed[:,0]]);conv=(conv+t/np.maximum(cnt,1))/2
conv/=np.percentile(conv,97);kd=KDTree(n);[kd.insert(p,i) for i,p in enumerate(HP)];kd.balance()
# ---------- body
s,arm,ms=load(MOD+'rigged.glb');arm.animation_data_clear();arm.data.pose_position='REST';bpy.context.view_layer.update()
KEEP=[b for b in arm.data.bones if not any(k in b.name for k in('head_end','headfront'))]
names=[b.name for b in KEEP];par=[names.index(b.parent.name) if b.parent else -1 for b in KEEP];RW=[W4(arm.matrix_world@b.matrix_local) for b in KEEP]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
MW=np.array(ms.matrix_world);ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=min(1,TRIS/len(ms.data.loop_triangles));d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3]
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent));RW.append(M);return len(names)-1
CH='Spine';c_=B(CH);W0=np.zeros((n,len(names)));GN={g.index:(B(g.name) if g.name in names else B('Head')) for g in ms.vertex_groups}
for i,v in enumerate(me.vertices):
    for g in v.groups:W0[i,GN[g.group]]+=g.weight
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
# hip plates ride mostly on the hips, or the lunge would fold them (his hands hang outside .4: leave them to the arms)
for i,(x,y,z) in enumerate(P):
    if .62<z<1.10 and .15+max(0,(.76-z))<abs(x)<.32:W0[i]*=.45;W0[i,B('Hips')]+=.55
RG=np.zeros((n,3));CV=np.zeros(n);UP=np.zeros(n);FR=np.zeros(n);TL=np.zeros(n)
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.010)] or [kd.find(p)[1]];RG[i]=np.median(HC[ids],0);CV[i]=np.clip(np.mean(conv[ids]),-1,1);m=HN[ids].mean(0);UP[i]=np.clip(m[2],-1,1);FR[i]=-m[1];TL[i]=np.clip(m@np.array([-.25,-.45,.86]),-1,1)
mix3=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
L=RG.mean(1);warm=RG[:,0]-RG[:,2];HZ=1.625
# blackened iron, worn pale edges, dark violet-brown cloth, near-black gaps. No red: red belongs to the warnings
PLATE=[104,108,124];SHADE=[20,20,28];SUIT=[7,6,10];TRIM=[140,136,142];TRSH=[70,68,76];CLO=[66,52,66];CLD=[24,18,26]
C=np.zeros((n,3));kind=[];hd=W0[:,B('Head')]+W0[:,B('neck')]>.5
worn=lambda p:math.sin(p[0]*31+p[2]*17)+math.sin(p[2]*43-p[1]*29+1.3)+math.sin(p[0]*57+p[1]*37+2.1)
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
def joint(p,ix):# black gaps drawn bold on purpose: the hood's mouth, elbows, between the legs
    x,y,z=p;a=abs(x);sd='Left' if x>0 else 'Right'
    if z>1.535 and y<.12 and a<.085*float(sm(1.755,1.60,z))+.004 and z<1.75 and (y>-.125 or L[ix]<.16):return 1
    if .66<z<.98 and a<.055+.03*float(sm(.80,.98,z)):return 1
    t,d=seg(p,J(sd+'Arm'),J(sd+'ForeArm'))
    if .82<t<1. and d<.080 and a>.28:return 1
    return z<.90 and a<abs(J(sd+'Leg')[0])-.085
for i,p in enumerate(P):
    x,y,z=p;e=np.clip(CV[i],-1,1);w_=worn(p);lt=max(.35 if abs(x)>.52 else 0,TL[i])
    # the scarf lies on the breastplate, one end hanging on his right
    cl=(z>1.53 and abs(x)<.16) or (z>1.33 and abs(x)<.20 and warm[i]>.008 and L[i]<.44) or (1.10<z<1.48 and -.23<x<-.12 and warm[i]>.012)
    if joint(p,i) or (L[i]<.10 and abs(x)<.50):k,c='suit',np.array(SUIT,float)
    elif cl:k,c='cloth',mix3(CLD,CLO,float(np.clip(.18+.70*max(0,TL[i])+.18*e,0,1)))
    else:k,c='plate',mix3(SHADE,PLATE,float(np.clip(.03+.76*lt**1.3+.16*np.clip(e,-.9,.6)+(-.12 if w_<-1.7 else 0),0,1)))
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind),'head from',P[hd].min(0).round(3),'to',P[hd].max(0).round(3))
HS=.24
def headup(q):q=np.array(q,float);k=1+HS*float(sm(1.50,1.60,q[2]));z=q[2] if q[2]<1.70 else 1.70+(q[2]-1.70)*.50;return np.array([q[0]*k*(1+.45*float(sm(1.66,1.80,q[2]))),.01+(q[1]-.01)*k,1.54+(z-1.54)*k if z>1.54 else z])
TB=40;NK=np.array([0,.04,1.52]);hu0=headup
def headup(q):q=hu0(q);u=float(sm(1.48,1.58,q[2]));return NK+R(-TB*u)@(q-NK)
P=np.array([headup(q) if hd[i] else q for i,q in enumerate(P)])
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.045,-.02,-.075]))
LMP=bone('lamp','LeftHand',J('LeftHand')+np.array([.045,-.02,-.080]))
# the cloak: seven chains from the back of the shoulders; the rags at his belt: five across the front of the hips
NA=7;NF=5;CPT=[]
for u in np.linspace(-1,1,NA):CPT.append([np.array([u*w_,y+.05*(1-u*u),z]) for w_,y,z in((.235,.155,1.45),(.35,.27,1.05),(.47,.40,.62),(.58,.55,.24))])
for g in np.linspace(-62,62,NF):
    a=math.radians(g);CPT.append([np.array([rx*math.sin(a),.02-ry*math.cos(a),z]) for rx,ry,z in((.20,.155,1.02),(.245,.195,.80),(.28,.225,.58),(.30,.25,.38))])
NC=len(CPT);PA=[CH]*NA+['Hips']*NF;CBN=[]
for k in range(NC):
    q=[]
    for j in range(3):q.append(bone(f'rb{k}{"abc"[j]}',f'rb{k}{"abc"[j-1]}' if j else PA[k],CPT[k][j]))
    CBN.append(q)
nb=len(names);one_=np.eye(nb);W=np.zeros((n,nb));W[:,:W0.shape[1]]=W0
def part(kind,v,f,c,wt):
    o=n+sum(map(len,XP));XP.append(np.array(v,float));XT.append(np.array(f)+o);XC.append(np.array(c,float));XK.append(kind);XW.append(np.array(wt))
def tube(pts,rs,a=6,flat=1.):
    pts=np.array(pts,float);v=[];f=[];N=len(pts)
    for i in range(N):
        t=pts[min(N-1,i+1)]-pts[max(0,i-1)];t/=np.linalg.norm(t);o=np.array([0,0,1.])-t*t[2];o=o/np.linalg.norm(o) if np.linalg.norm(o)>.2 else np.array([0,-1.,0]);b=np.cross(t,o)
        for j in range(a):w_=2*math.pi*(j+.5)/a;v.append(pts[i]+rs[i]*(math.cos(w_)*b*flat+math.sin(w_)*o))
    for i in range(N-1):
        for j in range(a):p,q=i*a+j,i*a+(j+1)%a;f+=[[p,q,p+a],[q,q+a,p+a]]
    for e,k in((0,1),(N-1,-1)):
        v.append(pts[e]);c=len(v)-1
        for j in range(a):p,q=e*a+j,e*a+(j+1)%a;f.append([c,q,p] if k>0 else [c,p,q])
    return v,f
def solid(kind,vf,col,k):v,f=vf;part(kind,v,f,np.tile(np.array(col,float),(len(v),1)) if np.ndim(col)==1 else col,[one_[k]]*len(v))
def cw(k0,k1,f,t):# weights down a chain, shared between two neighbours; t 0..3
    w=np.zeros(nb)
    for k,q in((k0,1-f),(k1,f)):
        a=float(sm(.8,1.2,t));b=float(sm(1.8,2.2,t));w[CBN[k][0]]+=q*(1-a);w[CBN[k][1]]+=q*(a-b);w[CBN[k][2]]+=q*b
    h=1-float(sm(0,.25,t));w*=1-h;w[B(PA[k0])]+=h;return w
def along(k,t):j=min(2,int(t));return np.array(CPT[k][j])*(1-(t-j))+np.array(CPT[k][j+1])*(t-j)
def strip(u0,wd,ln,off,col,ph,lo=0,hi=NA-1,rows=15,tip=.62):# u0 = place across the chains lo..hi, ln = length in chain links
    v=[];c=[];ws=[];fc=[]
    for r_ in range(rows):
        q_=r_/(rows-1);t=q_*ln;nar=(1-.15*q_)*(1-max(0,(q_-tip)/(1-tip))**1.5*.95)
        for s_ in(-1,-.4,.4,1):
            u=np.clip(u0+wd*.5*s_*nar+.10*math.sin(t*2.2+ph)*q_,lo,hi-.001);k=int(u);f=u-k;p=along(k,t)*(1-f)+along(k+1,t)*f;v.append(p+np.array([0,off+.014*math.sin(t*4+ph),off*.5 if lo else 0]));ws.append(cw(k,k+1,f,t));c.append(np.array(col)*(.70+.34*float(sm(0,.9,t)))*(.84 if s_ in(-1,1) else 1))
    for r_ in range(rows-1):
        for q in range(3):a=r_*4+q;t_=[[a,a+1,a+4],[a+1,a+5,a+4]];fc+=t_+[z[::-1] for z in t_]
    part('cloth',v,fc,c,ws)
CLK=[58,46,60];CLKD=[28,21,30];PAL=[92,78,90];AMB=[255,176,78];AMH=[255,226,150];IRN=[62,64,76];IRL=[130,134,148]
for u,l_,ph in((.35,2.5,0),(1.15,2.9,1),(2.1,2.65,2),(3.,3.,3),(3.95,2.7,4),(4.9,2.95,5),(5.65,2.45,6)):strip(u,1.22,l_*.99,-.012,CLKD if ph%2 else CLK,ph)
for u,w_,l_,ph in((.7,.36,2.75,2),(2.5,.30,2.95,5),(4.4,.36,2.85,1),(5.5,.28,2.6,4)):strip(u,w_,l_,.030,PAL,ph)
F0=NA;F1=NA+NF-1
for u,w_,l_,cl,ph in((.5,.8,2.1,CLKD,0),(1.55,.9,2.75,CLK,2),(2.5,.9,2.95,CLKD,3),(3.5,.8,2.4,CLK,5)):strip(F0+u,w_,l_,-.02,cl,ph,F0,F1,13,.45)
H_=B('Head')
# the hood's torn peak, closing the hole at the back of the tip
solid('body',tube([headup(p) for p in([.012,.04,1.76],[.016,.085,1.82],[.02,.13,1.83],[.03,.19,1.79])],[.062,.056,.044,.010],6),CLO,H_)
for sx in(-1,1):solid('lit',tube([headup([sx*.024,-.118,1.640]),headup([sx*.056,-.112,1.650])],[.021,.017],4),AMH,H_)
# silver edging: real raised rims laid along the lines of the picture (paint alone breaks up, the points sit wider apart than the lines)
from mathutils import kdtree as _kt
kp=_kt.KDTree(n)
for i,p in enumerate(P):kp.insert(p,i)
kp.balance()
def edge(pts,r=.014,col=TRIM):# every point rides with the armour under it; darker where the silver has worn
    pts=[np.array(p,float) for p in pts]
    if not len(pts):return
    q=[pts[0]]
    for a,b in zip(pts,pts[1:]):
        m=max(1,int(np.linalg.norm(b-a)/.03));q+=[a+(b-a)*(k+1)/m for k in range(m)]
    v,f=tube(q,[r]*len(q),5);ws=[]
    for p in v:g_=[x for x in kp.find_n(p,3)];w=sum(W[x[1]]/(x[2]+.01) for x in g_);ws.append(w/w.sum())
    up=lambda p:.60+.40*float(np.clip((p[2]-.1)/1.4,0,1));c=[np.array(col,float)*up(p)*(.62 if worn(p)<-1.35 else 1) for p in v];part('body',v,f,c,ws)
def on(x,z,s_=-1,d=.006):# the armour's surface at (x,z), front (s_ -1) or back (1)
    k=(abs(HP[:,0]-x)<.016)&(abs(HP[:,2]-z)<.016)
    return None if not k.any() else np.array([x,HP[k][:,1].min()-d if s_<0 else HP[k][:,1].max()+d,z])
def line(xz,s_=-1,h_=0,r=.014):
    q=[]
    for (x0,z0),(x1,z1) in zip(xz,xz[1:]):q+=[on(x0+(x1-x0)*t,z0+(z1-z0)*t,s_) for t in np.linspace(0,1,7)]
    q=[p for p in q if p is not None]
    if len(q)>1:edge([headup(p) for p in q] if h_ else q,r)
def ring(a,b,t,box,r=.014,a0=0,a1=360,rot=None):# round a limb at t along the bone a-b
    c_=a+(b-a)*t;ax=(b-a)/np.linalg.norm(b-a);e1=np.cross(ax,[0,1.,0]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);D_=HP-c_;k=(abs(D_@ax)<.018)&(np.linalg.norm(D_,axis=1)<box);Q=D_[k];q=[]
    if len(Q)<8:return
    an_=np.degrees(np.arctan2(Q@e2,Q@e1))%360;rd=np.hypot(Q@e1,Q@e2)
    for g in np.linspace(a0,a1,17):
        m=np.minimum(abs(an_-g%360),360-abs(an_-g%360))<14
        if m.any():h=np.percentile(rd[m],85)+.004;q.append(c_+h*(math.cos(math.radians(g))*e1+math.sin(math.radians(g))*e2))
    edge(q,r)

for sx,sd in((1,'Left'),(-1,'Right')):
    M=lambda q:[(sx*x,z) for x,z in q];ar,el,ha,ul,kn,ft=(J(sd+b) for b in('Arm','ForeArm','Hand','UpLeg','Leg','Foot'))
    for s_ in(-1,1):line(M([(.160,1.43),(.170,1.385),(.235,1.355),(.315,1.375)]),s_,0,.011)# shoulder plate
    ring(el,ha,.84,.16,.011)# cuffs
    line(M([(.145,.985),(.20,.87),(.285,.72)]),-1,0,.011)# pointed hip plates
    kc=abs(kn[0])+.012;line(M([(kc-.075,.60),(kc-.045,.655),(kc,.695),(kc+.045,.655),(kc+.075,.60),]),-1,0,.011)# knee: a pointed arch
    ring(kn,ft,.90,.16,.011)# ankle
    # the spires: thick enough to survive as cubes, leaning up and out, the outer pair shorter
    for b_,t_,r in(([.235,.030,1.455],[.385,.045,1.900],.050),([.330,.030,1.400],[.610,.055,1.560],.036)):
        q0,q1=(np.array([sx*v[0],v[1],v[2]]) for v in(b_,t_));g_=kp.find_n(q0,6);w=sum(W[x[1]]/(x[2]+.01) for x in g_);w=w/w.sum()
        v,f=tube([q0,q0+(q1-q0)*.5,q1],[r,r*.72,.006],5);part('body',v,f,[mix3(IRN,TRIM,float(np.clip((p[2]-q0[2])/(q1[2]-q0[2]),0,1))**1.6) for p in v],[w]*len(v))
# the hood's arched iron rim
line([(-.088,1.535),(-.090,1.60),(-.066,1.675),(-.030,1.735),(0,1.775),(.030,1.735),(.066,1.675),(.090,1.60),(.088,1.535)],-1,1,.021)
# the church window on his chest: a tall pointed arch, a mullion and a cross bar, dark between
def face(xz,r,col,d=.010):
    q=[on(x,z,-1,d) for (x0,z0),(x1,z1) in zip(xz,xz[1:]) for x,z in[(x0+(x1-x0)*t,z0+(z1-z0)*t) for t in np.linspace(0,1,6)]];q=[p for p in q if p is not None]
    if len(q)>1:edge(q,r,col)
for x in(-.045,-.015,.015,.045):face([(x,1.085),(x,1.27-abs(x)*.9)],.018,[14,12,18],.002)
face([(-.082,1.07),(-.084,1.20),(-.060,1.275),(0,1.345),(.060,1.275),(.084,1.20),(.082,1.07),(-.082,1.07)],.020,TRIM);face([(0,1.08),(0,1.33)],.015,TRIM);face([(-.07,1.205),(.07,1.205)],.014,TRIM)
# a chain across the breast from shoulder to belt: links laid one by one
def chain(pts,r=.016):
    L_=[np.array(p,float) for p in pts];q=[]
    for a,b in zip(L_,L_[1:]):
        m=max(1,int(np.linalg.norm(b-a)/.045));q+=[a+(b-a)*k/m for k in range(m)]
    for i,p in enumerate(q):
        g_=kp.find_n(p,3);w=sum(W[x[1]]/(x[2]+.01) for x in g_);w=w/w.sum();v,f=tube([p+[0,-.008,.012],p+[0,-.008,-.012]],[r,r],4);part('body',v,f,[np.array(IRL if i%2 else [70,70,82],float)]*len(v),[w]*len(v))
q=[on(x,z,-1,.022) for x,z in((.165,1.395),(.135,1.33),(.11,1.25),(.125,1.17),(.16,1.10),(.165,1.03))];chain([p for p in q if p is not None])
# the sword: a broad slab, chipped, its tip cut at a slant; amber runes burn low in the groove. Local -z runs to the point, +x is one edge
O_=RW[SWD][:3,3];sp=lambda p:O_+np.array(p,float);BL=1.08
solid('sword',tube([sp([0,0,.24]),sp([0,0,-.05])],[.024,.026]),[34,28,34],SWD);solid('sword',tube([sp([0,0,.23]),sp([0,0,.265]),sp([0,0,.30])],[.026,.044,.012]),IRL,SWD)
solid('sword',tube([sp([-.165,0,-.035]),sp([-.09,0,-.065]),sp([.09,0,-.065]),sp([.165,0,-.035])],[.016,.032,.032,.016],5),IRL,SWD)
v=[];c=[];ST_=[0,.12,.24,.37,.50,.63,.76,.88,.94,1.]
for j,t in enumerate(ST_):
    z=-.08-BL*t;h0=.104+.008*(j%2);a_=h0 if t<.9 else h0*max(.05,(1-t)/.12);b_=h0+(.010 if j%3==1 else 0) if t<.97 else h0*.35
    for x,y,k in((a_,0,[206,206,214]),(a_*.45,-.020,[70,70,84]),(-b_*.45,-.020,[54,54,66]),(-b_,0,[150,150,162]),(-b_*.45,.020,[54,54,66]),(a_*.45,.020,[70,70,84])):v.append(sp([x,y,z]));c.append(k)
f=[]
for j in range(len(ST_)-1):
    for q in range(6):a,b=j*6+q,j*6+(q+1)%6;f+=[[a,a+6,b],[b,a+6,b+6]]
part('sword',v,f,c,[one_[SWD]]*len(v))
for y in(-.0235,.0235):
    for i,t in enumerate(np.linspace(.10,.80,8)):
        z=-.08-BL*t;sg=1 if i%2 else -1;solid('lit',tube([sp([-.022*sg,y,z+.040]),sp([.022*sg,y,z+.010]),sp([-.010*sg,y,z-.030])],[.0095,.0105,.006],4),[214,120,44],SWD)
# the lantern: hangs from his fist by a ring. Iron cage with a pointed cap, six bars, and a fire that never quite catches
O2=RW[LMP][:3,3];lp=lambda p:O2+np.array(p,float);RAD=.160;ZT=-.17;ZB=-.56
q=[lp([.075*math.sin(a),0,-.065-.075*math.cos(a)+.055]) for a in np.linspace(0,2*math.pi,10)];solid('sword',tube(q,[.013]*10,4),IRL,LMP)
def disc(z0,z1,r0,r1,col):solid('sword',tube([lp([0,0,z0]),lp([0,0,z1])],[r0,r1],8),col,LMP)
disc(-.085,-.10,.030,.040,IRL);disc(-.10,ZT+.01,.038,RAD*.98,IRN);disc(ZT+.012,ZT-.030,RAD*1.14,RAD*1.14,IRL);disc(ZB+.030,ZB-.012,RAD*1.14,RAD*1.14,IRL);disc(ZB-.012,ZB-.045,RAD*.90,RAD*.55,IRN)
for i in range(6):
    a=math.pi*(i+.5)/3;x,y=RAD*math.cos(a),RAD*math.sin(a);solid('sword',tube([lp([x,y,ZT-.01]),lp([x*1.06,y*1.06,(ZT+ZB)/2]),lp([x,y,ZB+.01])],[.0155]*3,4),IRN,LMP)
    solid('sword',tube([lp([x*1.10,y*1.10,ZT+.01]),lp([x*1.16,y*1.16,ZT+.055])],[.016,.004],4),IRL,LMP)
solid('lit',tube([lp([0,0,ZB+.035]),lp([0,0,ZB+.09]),lp([.008,0,ZB+.17]),lp([-.006,0,ZT-.04])],[.060,.092,.066,.010],7),AMB,LMP)
solid('lit',tube([lp([0,0,ZB+.05]),lp([0,0,ZB+.10]),lp([0,0,ZB+.19])],[.090,.096,.030],5),AMH,LMP)
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['body','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))]
n3=len(AT)
print('points',len(AP),'body and cloth',n1,'sword',n2-n1,'light',n3-n2,'bones',nb,'eyes near',P[hd][:,1].min())
# ---------- poses. Hands are placed from the chest in the world's directions (his right is -x, forward is -y), feet from where they stand at rest
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)]
root=B('Hips');order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
SPL=[B('Spine02'),B('Spine01'),B('Spine')];SIDE=(('R','Right',-1),('L','Left',1));NB=B('neck')
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={i:[j for j in order if j==i or i in anc(j)] for i in [B(a+b) for a in('Left','Right') for b in('Arm','Hand','UpLeg','Foot')]}
VEC={'Sp':(-.2,-.7,-.6),'Sb':(-1,0,0),'AL':(.34,-.34,.06),'AR':(-.2,-.3,-.2),'FL':(0,0,0),'FR':(0,0,0)}
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sx')/3,g('sy')/3,g('sz')/3)
    D[NB]=R(g('n')*.4,g('hy')*.4,g('nz')*.4);D[B('Head')]=R(g('n')*.6,g('hy')*.6,g('nz')*.6);X={}
    def fw(only=None):
        for i in (only or order):
            Lm=RL[i].copy();Ri=RW[i][:3,:3];Lm[:3,:3]=Lm[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+[g('x'),g('y'),g('z')];X[i]=M
            else:X[i]=X[par[i]]@Lm
    fw()
    def solve(sub,end,tgt,sa,q,q0,lo,hi,it=40):
        for _ in range(it):
            sa(q);e=tgt-X[end][:3,3]
            if np.linalg.norm(e)<1e-3:break
            m=len(q);J_=np.zeros((3,m));b0=X[end][:3,3].copy()
            for k in range(m):q1=q.copy();q1[k]+=1e-3;sa(q1);J_[:,k]=(X[end][:3,3]-b0)/1e-3
            iJ=J_.T@np.linalg.inv(J_@J_.T+2e-3*np.eye(3));q=np.clip(q+np.clip(iJ@e+(np.eye(m)-iJ@J_)@((q0-q)*.08),-.3,.3),lo,hi)
        sa(q)
    for a,sd,sx in SIDE:
        u_,f_,h_=B(sd+'Arm'),B(sd+'ForeArm'),B(sd+'Hand');tgt=X[c_][:3,3]+np.array(g('A'+a,VEC['A'+a]));sub=[u_,f_,h_]
        if a=='L' and g('tw')>0:q_=np.array(g('Sp',VEC['Sp']),float);tgt=tgt*(1-g('tw'))+(X[B('RightHand')][:3,3]+q_/np.linalg.norm(q_)*g('td',.42))*g('tw')
        def sa(q):D[u_]=R(math.degrees(q[0]),math.degrees(q[1])*sx,math.degrees(q[2])*sx);D[f_]=axrot(np.array([1.,sx*-.25,0]),q[3]);fw(sub)
        r=tgt-X[u_][:3,3];Ch=X[c_][:3,:3]@RW[c_][:3,:3].T;r=Ch.T@r;fwd=max(0,-r[1]);up=max(0,r[2]+.1);q0=np.array([-2.6*fwd-1.2*up,-.3*min(1,up*2),0,-.5-.9*max(0,1-np.linalg.norm(r)/.50)])
        solve(sub,h_,tgt,sa,q0.copy(),q0,np.array([-3.2,-1.6,-1.6,-2.5]),np.array([1.2,1.6,1.6,.0]));fw(SUB[u_])
        # wrist: the hand follows the forearm, half turned toward the blade for the sword hand
        a0,b0_,f0=B(sd+'UpLeg'),B(sd+'Leg'),B(sd+'Foot');tgt=RW[f0][:3,3]+np.array(g('F'+a,(0,0,0)));sub=[a0,b0_,f0];yw=g('w'+a)
        def sl(q):D[a0]=R(0,0,yw*.8-0*g('rz'))@axrot(np.array([0,1.,0]),q[1])@axrot(np.array([1.,0,0]),q[0]);D[b0_]=axrot(np.array([1.,0,0]),q[2]);fw(sub)
        q0=np.array([-.25,0,.35]);solve(sub,f0,tgt,sl,q0.copy(),q0,np.array([-2.2,-1.2,.02]),np.array([1.4,1.2,2.5]),30)
        want=R(0,0,yw)@R(g('p'+a))@RW[f0][:3,:3];Ri=RW[f0][:3,:3];D[f0]=Ri@(np.linalg.inv(X[b0_][:3,:3]@RL[f0][:3,:3])@want)@Ri.T;fw(SUB[a0])
    z=-np.array(g('Sp',VEC['Sp']),float);z/=np.linalg.norm(z);x=-np.array(g('Sb',VEC['Sb']),float);x-=z*(x@z);x/=np.linalg.norm(x)
    # the sword hand closes round the hilt: its fingers point along the grip's side
    h_=B('RightHand');fa=X[h_][:3,3]-X[B('RightForeArm')][:3,3];fa/=np.linalg.norm(fa);r0=RW[h_][:3,3]-J('RightForeArm');r0/=np.linalg.norm(r0);Q=between(r0,fa);tw=between(Q@np.array([0,0,-1.]),-z);v_,an=aa(tw)
    X[h_][:3,:3]=(axrot(v_,min(an,1.1)*.8) if an>1e-4 else np.eye(3))@Q@RW[h_][:3,:3]
    M=np.eye(4);M[:3,:3]=np.c_[x,np.cross(z,x),z];M[:3,3]=(X[h_]@np.linalg.inv(RW[h_])@np.r_[RW[SWD][:3,3],1])[:3];X[SWD]=M
    M=np.eye(4);M[:3,3]=(X[B('LeftHand')]@np.linalg.inv(RW[B('LeftHand')])@np.r_[RW[LMP][:3,3],1])[:3];a_=math.atan2(X[c_][1,0],X[c_][0,0])*.5;M[:3,:3]=R(0,0,math.degrees(a_));X[LMP]=M
    return X
def mix(a,b,u):
    o={}
    for k in set(a)|set(b):
        d0=VEC.get(k,0);x,y=a.get(k,d0),b.get(k,d0);o[k]=tuple(np.array(x)*(1-u)+np.array(y)*u) if isinstance(d0,tuple) else x*(1-u)+y*u
    return o
E_={'s':lambda u:u*u*(3-2*u),'i':lambda u:u*u,'o':lambda u:1-(1-u)**2,'l':lambda u:u}
def keys(K):
    def f(t):
        for (a,p,_),(b,q,e) in zip(K,K[1:]):
            if t<=b:return mix(p,q,E_[e]((t-a)/(b-a)))
        return K[-1][1]
    return f
# the stance: stooped, the lantern held out ahead of him, the slab trailing at his right
ST=dict(z=-.045,rz=-16,rx=5,sx=8,n=-7,nz=14,hy=0,AR=(-.42,.02,-.40),AL=(.30,-.42,.10),FR=(.0,.18,0),FL=(.0,-.20,0),wR=-34,wL=4,Sp=(-.80,-.20,-.42),Sb=(.1,-.9,.3))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=.80):# uneven: a long step on the left, a dragging one on the right, the light always first
    def f(ph,k):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.25*k+1.0*k*u,0) if u<.5 else (.25*k-.50*k*w*w*(3-2*w),.11*k*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0,.86),f(.5,1.06);return S_(z=-.08-.020*math.cos(4*math.pi*t/d)-.012*si(t,d),ry=2.5*si(t,d),rz=-10+6*si(t,d),nz=9-5*si(t,d),rx=9,sx=8,n=-12,FR=(.02,ya,za),FL=(-.02,yb,zb),wR=-6,wL=4,pR=26*za/.11,pL=26*zb/.11,AR=(-.43,.05-.05*si(t,d),-.40),AL=(.30,-.42+.03*si(t,d),.10+.02*si(t,d*.5)),Sp=(-.45,.55,-.50),Sb=(.3,.5,.8))
DS=dict(z=-.29,y=-.16,rz=32,rx=24,sx=14,n=-26,nz=-22,FR=(.03,-.56,0),FL=(-.02,.48,.06),pL=48,wR=4,wL=24)
KN=dict(wL=8,pL=62)
CL={
'idle':(3.2,lambda t:S_(z=-.06+.010*si(t,3.2),sx=8+2.0*si(t,3.2,-.6),n=-7+3*si(t,3.2,-1),hy=6*si(t,3.2,.4),AR=(-.42,.02,-.40+.012*si(t,3.2,-.7)),AL=(.30+.02*si(t,3.2,1),-.42+.012*si(t,1.6),.10+.020*si(t,3.2,-.9)),Sp=(-.80+.02*si(t,3.2,.8),-.20,-.42))),
'walk':(.80,walk),
# dragged up behind him and swung across, slab and shoulder together
'cut1':(1.15,keys([(0,S_(),'s'),(.38,S_(z=-.07,y=.05,rz=-34,sz=-18,rx=0,sx=0,nz=44,n=-4,AR=(-.46,.10,.14),AL=(.20,-.42,-.02),FR=(.0,.20,0),FL=(.0,-.22,0),Sp=(-.45,.80,.35),Sb=(-.2,-.5,.8)),'o'),(.48,S_(z=-.19,y=-.16,rz=22,sz=12,rx=14,sx=12,n=-14,nz=-28,AR=(-.16,-.55,-.14),AL=(.44,-.06,-.04),FR=(.03,-.44,0),FL=(-.02,.28,0),wR=4,wL=34,Sp=(-.10,-.92,-.38),Sb=(.9,-.2,-.2)),'i'),(.64,S_(z=-.20,y=-.16,rz=44,sz=22,rx=14,sx=14,n=-14,nz=-54,AR=(.16,-.42,-.38),AL=(.42,.14,-.10),FR=(.03,-.44,0),FL=(-.02,.28,0),wR=4,wL=34,Sp=(.80,-.40,-.45),Sb=(.5,.5,-.6)),'o'),(1.15,S_(),'s')])),
# and brought back, backhanded
'cut2':(1.15,keys([(0,S_(),'s'),(.38,S_(z=-.13,rz=50,sz=24,rx=8,sx=8,nz=-62,n=-6,AR=(.20,-.34,-.16),AL=(.40,.16,-.06),FR=(.03,-.30,0),FL=(-.02,.24,0),wR=4,wL=34,Sp=(.80,.45,-.05),Sb=(.4,-.8,.3)),'o'),(.48,S_(z=-.17,y=-.14,rz=10,sz=-2,rx=10,sx=9,n=-12,nz=-10,AR=(-.12,-.57,-.06),AL=(.42,-.16,.0),FR=(.03,-.42,0),FL=(-.02,.26,0),wR=4,wL=30,Sp=(-.05,-1,-.10),Sb=(-1,0,.2)),'i'),(.64,S_(z=-.16,y=-.14,rz=-16,sz=-20,rx=8,sx=6,n=-10,nz=28,AR=(-.52,-.22,.06),AL=(.36,-.34,.04),FR=(.03,-.42,0),FL=(-.02,.26,0),wR=4,wL=26,Sp=(-.90,-.05,.28),Sb=(-.2,.9,.3)),'o'),(1.15,S_(),'s')])),
# the light goes first: he folds behind the lantern, then drives the slab through where it was
'lunge':(1.25,keys([(0,S_(),'s'),(.42,S_(z=-.26,y=.10,rz=-40,rx=14,sx=18,n=-24,nz=42,AR=(-.34,.30,-.20),AL=(.16,-.50,.12),FR=(.0,.28,.03),FL=(.0,-.26,0),pR=30,Sp=(-.20,-.90,-.05),Sb=(.2,-.2,1)),'o'),(.53,S_(**DS,AR=(-.14,-.58,.02),AL=(.44,.20,.10),Sp=(0,-1,-.05),Sb=(-1,0,0)),'i'),(.80,S_(**DS,AR=(-.14,-.58,.0),AL=(.44,.24,.06),Sp=(0,-1,-.08),Sb=(-1,0,0)),'l'),(1.25,S_(),'s')])),
# the lantern drawn in against his chest, then thrust out and up at arm's length as it flares
'flare':(1.4,keys([(0,S_(),'s'),(.46,S_(z=-.15,y=.07,rz=-34,rx=14,sx=22,n=8,nz=32,AR=(-.44,.10,-.36),AL=(.06,-.30,.00),FR=(.0,.24,.02),FL=(.0,-.16,0),pR=18,Sp=(-.55,.40,-.55)),'o'),(.57,S_(z=-.10,y=-.14,rz=-46,sz=-14,rx=6,sx=0,n=-20,nz=58,AR=(-.46,.16,-.26),AL=(.10,-.62,.28),FR=(.0,.34,.04),FL=(.0,-.40,0),pR=34,Sp=(-.70,.50,-.35)),'i'),(.86,S_(z=-.10,y=-.14,rz=-46,sz=-14,rx=6,sx=0,n=-20,nz=58,AR=(-.46,.16,-.26),AL=(.10,-.61,.30),FR=(.0,.34,.04),FL=(.0,-.40,0),pR=34,Sp=(-.70,.50,-.35)),'l'),(1.4,S_(),'s')])),
# both feet, the slab over his head, straight down
'heavy':(1.6,keys([(0,S_(),'s'),(.50,S_(z=-.24,rz=10,rx=12,sx=12,n=-20,nz=-8,AR=(-.30,-.06,.28),AL=(.34,-.34,-.06),FR=(.0,-.16,0),FL=(.0,.20,0),wR=4,wL=30,Sp=(-.10,.70,.60),Sb=(-1,0,0)),'o'),(.80,S_(z=.02,rz=12,rx=-4,sx=-10,n=-8,nz=-10,AR=(-.40,.02,.43),AL=(.38,-.24,.14),FR=(.02,-.20,.10),FL=(-.02,.14,.14),pL=30,wR=4,wL=26,Sp=(0,.45,.90),Sb=(-1,0,0)),'l'),(.92,S_(z=-.34,y=-.14,rz=20,rx=20,sx=18,n=-18,nz=-18,AR=(-.12,-.54,-.34),AL=(.40,-.18,.02),FR=(.04,-.40,0),FL=(-.02,.30,.03),pL=26,wR=4,wL=26,Sp=(0,-.80,-.46),Sb=(-1,0,0)),'i'),(1.18,S_(z=-.35,y=-.14,rz=20,rx=20,sx=19,n=-17,nz=-18,AR=(-.12,-.53,-.36),AL=(.40,-.18,.0),FR=(.04,-.40,0),FL=(-.02,.30,.03),pL=26,wR=4,wL=26,Sp=(0,-.80,-.46),Sb=(-1,0,0)),'o'),(1.6,S_(),'s')])),
# before the fight: he lifts the lantern to see who it is, holds it there, and lets it sink again
'salute':(2.9,keys([(0,S_(z=-.05,rz=-8,rx=8,sx=20,n=18,nz=6,AL=(.32,-.26,-.20),FR=(.0,.06,0),FL=(.0,-.06,0)),'l'),(.90,S_(z=-.02,rz=-30,rx=2,sx=2,n=-16,nz=34,AL=(.16,-.48,.34),FR=(.0,.14,0),FL=(.0,-.16,0)),'s'),(1.75,S_(z=-.02,y=-.02,rz=-32,rx=3,sx=4,n=-18,nz=36,hy=-5,AL=(.14,-.50,.35),FR=(.0,.14,0),FL=(.0,-.16,0)),'l'),(2.9,S_(),'s')])),
'stun':(2.0,lambda t:S_(z=-.20+.012*si(t,1),x=.025*si(t,2),rz=-6,rx=14,sx=24,n=20+5*si(t,1,1),nz=6+10*si(t,2,.6),AR=(-.34,-.24,-.44),AL=(.34,-.30,-.22),FR=(.0,.16,0),FL=(.02,-.18,0),Sp=(-.45,-.74,-.40))),
# he goes down on both knees and sets the lantern on the stones before him, as if someone might still be coming; then it goes out
'death':(3.8,keys([(0,S_(),'s'),(.28,S_(z=-.03,y=.10,rz=-4,rx=-9,sx=-14,n=-18,nz=0,AR=(-.52,-.06,-.10),AL=(.46,-.20,.12),FR=(.0,.28,0),Sp=(-.7,-.3,-.2)),'o'),(1.15,S_(z=-.38,y=.02,rz=-4,rx=6,sx=14,n=4,nz=2,AR=(-.34,-.24,-.34),AL=(.24,-.44,-.02),FR=(.02,.26,.05),FL=(.0,-.24,0),pR=44,wR=-8,Sp=(-.75,-.35,-.30)),'s'),(1.65,S_(z=-.50,y=.02,rz=-2,rx=8,sx=18,n=8,nz=0,AR=(-.34,-.20,-.36),AL=(.18,-.46,-.20),FR=(.02,.34,.08),FL=(.0,-.28,0),pR=62,wR=-8,Sp=(-.85,-.40,-.14)),'i'),(2.8,S_(z=-.51,y=.02,rz=-2,rx=14,sx=28,n=24,nz=-4,AR=(-.32,-.20,-.36),AL=(.16,-.42,-.19),FR=(.02,.34,.08),FL=(.0,-.28,0),pR=62,wR=-8,Sp=(-.85,-.42,-.10)),'s'),(3.8,S_(z=-.51,y=.02,rz=-2,rx=15,sx=30,n=32,nz=-4,AR=(-.32,-.20,-.36),AL=(.16,-.41,-.18),FR=(.02,.34,.08),FL=(.0,-.28,0),pR=62,wR=-8,Sp=(-.85,-.42,-.10)),'l')])),
}
WIND={'idle':1.3,'walk':3.4,'lunge':3.2,'cut1':1.2,'cut2':1.2,'flare':2.0,'heavy':1.4,'salute':1.4,'stun':.6}
LOOP=('idle','walk','stun')
SEG=[(a+b,a+c,r) for a in('Left','Right') for b,c,r in(('UpLeg','Leg',.125),('Leg','Foot',.105))]
def robe_sim(Xs,loop,wind):
    st=None;dt=1/30/4
    for ps in range(3 if loop else 2):
        out=[]
        if ps and not loop:Xs0=Xs
        for fi,X in enumerate(Xs):
            Xp=Xs[fi-1] if fi else (Xs[-1] if loop else X);tau=fi/30;M_=lambda Y,k:Y[B(PA[k])]@np.linalg.inv(RW[B(PA[k])])
            if st is None:st=[[[(M_(X,k)@np.r_[p,1])[:3] for p in pts]]*2 for k,pts in enumerate(CPT)]
            for sub in range(4 if fi or loop or ps else 60):
                u=min(1,(sub+1)/4);caps=[[Xp[B(q)][:3,3]*(1-u)+X[B(q)][:3,3]*u for q in s_[:2]]+[s_[2]] for s_ in SEG];new_=[]
                for k,pts in enumerate(CPT):
                    M,Mq=M_(X,k),M_(Xp,k);cur,old=st[k];Rm=M[:3,:3];new=[(Mq@np.r_[pts[0],1])[:3]*(1-u)+(M@np.r_[pts[0],1])[:3]*u]
                    for j in range(1,4):
                        v=(cur[j]-old[j])*.955;fl=1.1*math.sin(tau*2.3+k*1.7+j)*(j/3);p=cur[j]+v+np.array([fl,wind*(j/3)*3.0+fl*.8,-3.2])*dt*dt*4
                        rest=pts[j]-pts[j-1];up=Rm@rest*.4+rest*.6;p+=(new[j-1]+up-p)*((.16 if j==1 else .10) if k<NA else (.30 if j==1 else .20))
                        for a,b,r in caps:
                            ab=b-a;t=np.clip((p-a)@ab/(ab@ab),0,1);dv=p-a-t*ab;l=np.linalg.norm(dv)
                            if l<r+.03:p=p+dv/max(l,1e-6)*(r+.03-l)
                        p[2]=max(p[2],.04);d_=p-new[j-1];new.append(new[j-1]+d_/max(np.linalg.norm(d_),1e-6)*np.linalg.norm(rest))
                    new_.append([new,cur])
                st=new_
            Y={i:X[i] for i in X}
            for k,pts in enumerate(CPT):
                new=st[k][0];M=M_(X,k)
                for j in range(3):Rr=M[:3,:3];w0=Rr@(pts[j+1]-pts[j]);O=np.eye(4);O[:3,:3]=between(w0,new[j+1]-new[j])@Rr;O[:3,3]=new[j];Y[CBN[k][j]]=O
            out.append(Y)
        if not loop:break
    return out
def lamp_sim(Xs,loop):# the lantern hangs from his fist as a weight on a string; it may lean at most 55 degrees, and stands on the floor when his hand is low
    dt=1/120;hs=[X[LMP][:3,3].copy() for X in Xs];b=hs[0]-[0,0,.34];o=b.copy();out=[]
    for ps in range(3 if loop else 2):
        out=[]
        for fi,X in enumerate(Xs):
            h1=hs[fi];h0=hs[fi-1] if fi else (hs[-1] if loop else h1)
            for s_ in range(4 if fi or loop or ps==0 else 90):
                h=h0+(h1-h0)*min(1,(s_+1)/4);v=(b-o)*.988;o=b.copy();b=b+v+np.array([0,0,-9.8])*dt*dt;d=b-h;d/=max(np.linalg.norm(d),1e-6)
                if d[2]>-.57:d[2]=-.57;q=np.hypot(d[0],d[1]);d[:2]*=math.sqrt(1-.57**2)/max(q,1e-6)
                b=h+d*.34
            k=float(sm(.60,.52,h1[2]));d=(b-h1)/.34*(1-k)+np.array([0,0,-1.])*k;d/=np.linalg.norm(d);Y=X;Y[LMP]=X[LMP].copy();Y[LMP][:3,:3]=between(np.array([0,0,-1.]),d)@(R(0,0,0) if 0 else LR[fi]);out.append(Y)
    return out
# ---------- into the game's space (y up, facing +z)
AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],float);gp=lambda q:np.array([q[0],q[2],-q[1]])
def G(M):
    O=np.eye(4);O[:3,:3]=AX@M[:3,:3];O[:3,3]=gp(M[:3,3]);return O
def quat(m):
    t=np.trace(m)
    if t>0:s=math.sqrt(t+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=[0]*4;q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s
    q=np.array(q);return q/np.linalg.norm(q)
AP0=AP.copy();AP=np.array([gp(p) for p in AP]);perm=order;at={o:i for i,o in enumerate(perm)};g0=[G(RW[o]) for o in perm];pr=[at[par[o]] if par[o]>=0 else -1 for o in perm];assert pr.count(-1)==1 and perm[0]==root
loc=lambda X:[X[i] if pr[i]<0 else np.linalg.inv(X[pr[i]])@X[i] for i in range(nb)]
bones=[{'n':names[o],'p':pr[i],'lp':l[:3,3].tolist(),'lq':quat(l[:3,:3]).tolist(),'ls':[1,1,1]} for i,(o,l) in enumerate(zip(perm,loc(g0)))]
clips=[]
for nm,(dur,fn) in CL.items():
    loop=nm in LOOP;nf=round(dur*30)+1;Xs=[pose(fn(min(dur,f/30))) for f in range(nf)]
    if loop:Xs=Xs[:-1]
    LR=[X[LMP][:3,:3].copy() for X in Xs];Xs=lamp_sim(Xs,loop);Xs=robe_sim(Xs,loop,WIND.get(nm,0))
    if loop:Xs.append(Xs[0])
    Q=np.zeros((nf,nb,4));H_=np.zeros((nf,3));lo=[];hi_=[]
    for f,X in enumerate(Xs):
        L=loc([G(X[o]) for o in perm])
        for b in range(nb):
            q=quat(L[b][:3,:3])
            if f and q@Q[f-1,b]<0:q=-q
            Q[f,b]=q
        H_[f]=L[0][:3,3]
        sk=np.array([G(X[i])@np.linalg.inv(G(RW[i])) for i in range(nb)]);v=np.einsum('nb,bij,nj->ni',AW[::7],sk,np.c_[AP,np.ones(len(AP))][::7]);lo.append(v[:,1].min());hi_.append(v[:,1].max())
    clips.append(({'n':nm,'d':dur,'nf':nf,'yaw':0},np.round(Q*32767).astype('<i2'),H_.astype('<f4')));print(f'{nm:7} {dur:.2f}s {nf} frames, lowest {min(lo):.2f}, highest {max(hi_):.2f}')
o4=np.argsort(-AW[:,perm],axis=1)[:,:4];w4=np.take_along_axis(AW[:,perm],o4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1);o4=np.where(wi>0,o4,0)
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':1.95,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
