"""Build Ser Aldric for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python aldric_build.py <repo root> <out.json>
Reads art/models/aldric-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: the cracked bell that is his head (hollow, two eyes in the dark),
the spiked mace (blade), the bell shield (shld, rides his left forearm), candles, torn cloak, belt bells, and every pose.
Then pack with kite_pack.html?m=aldric3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/aldric-';TRIS=9500;K6=1.9/1.903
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
# blackened iron, cold; old bronze for the bell and trims; pale wax. One accent: candle gold
PLATE=[104,108,122];SHADE=[17,18,24];SUIT=[7,7,10];TRIM=[150,112,58];PALE=[150,152,160];WAX=[208,198,176];BRZ=[120,82,42];BRD=[58,38,20];CLO=[58,50,64];CLD=[20,16,24]
headup=lambda q:np.array(q,float)
# a thicker waist for a man this heavy
for i,p in enumerate(P):
    if abs(p[0])<.27:k=1+.16*float(sm(.88,1.0,p[2])*(1-sm(1.08,1.20,p[2])));P[i]=[p[0]*k,.02+(p[1]-.02)*k,p[2]]
# the model's own bell goes (a cleaner one is made below); what hangs under it belongs to the chest
hb=W0[:,B('Head')]+W0[:,B('neck')];W0[:,B(CH)]+=hb;W0[:,B('Head')]=0;W0[:,B('neck')]=0
gone_=np.array([(p[2]>1.315 and math.hypot(p[0],p[1]+.03)<.225) or (p[2]>1.56) for p in P]);T=np.array([t for t in T if not gone_[t].all()])
C=np.zeros((n,3));kind=[]
worn=lambda p:math.sin(p[0]*31+p[2]*17)+math.sin(p[2]*43-p[1]*29+1.3)+math.sin(p[0]*57+p[1]*37+2.1)
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
def joint(p):# black gaps drawn bold on purpose: under the bell, elbows, between the legs
    x,y,z=p;a=abs(x);sd='Left' if x>0 else 'Right'
    if z>1.25 and a<.21:return 1
    if .60<z<.84 and a<.05+.04*float(sm(.70,.84,z)):return 1
    t,d=seg(p,J(sd+'Arm'),J(sd+'ForeArm'))
    if .84<t<1. and d<.075 and a>.30:return 1
    return z<.78 and a<abs(J(sd+'Leg')[0])-.11
for i,p in enumerate(P):
    x,y,z=p;wx=L[i]>.45 and z>1.1;e=np.clip(CV[i],-1,1);w_=worn(p);lt=max(.35 if abs(x)>.55 else 0,TL[i]);q=float(np.clip(.05+.78*lt**1.25+.18*np.clip(e,-.9,.6)+(-.12 if w_<-1.7 else 0),0,1))
    if warm[i]>.085 and L[i]<.45 and z<1.45:k,c='brz',mix3(BRD,BRZ,q)
    elif joint(p) or (L[i]<.07 and abs(x)<.50):k,c='suit',np.array(SUIT,float)
    else:k,c='plate',mix3(SHADE,PLATE,q)
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind),'bell points gone',int(gone_.sum()))
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.055,-.015,-.060]))
AXL=bone('shld','LeftForeArm',J('LeftForeArm')*.35+J('LeftHand')*.65+np.array([.05,-.11,0]))
# the torn cloak: five chains off his back; the rags and bells at his belt: three
NA=5;NF=3;CPT=[]
for u in np.linspace(-1,1,NA):CPT.append([np.array([u*w_,y+.05*(1-u*u),z]) for w_,y,z in((.27,.235,1.30),(.40,.34,.98),(.52,.44,.60),(.62,.55,.22))])
for g in(-26,0,26):
    a=math.radians(g);CPT.append([np.array([rx*math.sin(a),.02-ry*math.cos(a),z]) for rx,ry,z in((.22,.20,.90),(.25,.235,.70),(.28,.255,.50),(.30,.27,.32))])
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
CLK=[40,33,46];CLKD=[24,19,29];PAL=[78,68,82];AMB=[255,176,70];AMH=[255,232,160];IRN=[62,64,74];IRL=[142,146,158]
for u,w_,l_,ph in((.3,1.1,2.3,0),(1.1,1.2,2.95,1),(2.0,1.3,2.5,2),(2.9,1.2,2.95,3),(3.7,1.0,2.2,4)):strip(u,w_,l_,-.012,CLKD if ph%2 else CLK,ph,0,NA-1)
for u,w_,l_,ph in((.7,.32,2.6,2),(2.2,.30,2.2,1),(3.2,.32,2.9,5)):strip(u,w_,l_,.030,PAL,ph,0,NA-1)
F0=NA;F1=NA+NF-1
for u,w_,l_,cl,ph in((.45,.7,2.0,CLK,0),(1.,.8,2.9,CLKD,2),(1.6,.7,2.3,CLK,3)):strip(F0+u,w_,l_,-.02,cl,ph,F0,F1,13,.45)
H_=B('Head')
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


def face(xz,r,col,d=.010):
    q=[on(x,z,-1,d) for (x0,z0),(x1,z1) in zip(xz,xz[1:]) for x,z in[(x0+(x1-x0)*t,z0+(z1-z0)*t) for t in np.linspace(0,1,6)]];q=[p for p in q if p is not None]
    if len(q)>1:edge(q,r,col)

def chain(pts,r=.016):
    L_=[np.array(p,float) for p in pts];q=[]
    for a,b in zip(L_,L_[1:]):
        m=max(1,int(np.linalg.norm(b-a)/.045));q+=[a+(b-a)*k/m for k in range(m)]
    for i,p in enumerate(q):
        g_=kp.find_n(p,3);w=sum(W[x[1]]/(x[2]+.01) for x in g_);w=w/w.sum();v,f=tube([p+[0,-.008,.012],p+[0,-.008,-.012]],[r,r],4);part('body',v,f,[np.array(IRL if i%2 else [70,70,82],float)]*len(v),[w]*len(v))


# ---------- the bell that is his head. Rim at z 1.30, leaning a little forward; the front is broken open and two eyes look out of the dark
BO=np.array([0,-.045,1.400]);BT=R(-17)
def bp(r,a,z):return BO+BT@np.array([r*math.sin(a),-r*math.cos(a),z])# a=0 is the front
PROF=[(0,.365),(.055,.370),(.060,.318),(.11,.275),(.17,.232),(.25,.206),(.34,.194),(.42,.188),(.43,.214),(.48,.214),(.49,.184),(.56,.176),(.60,.13),(.615,.0)]
def gap(z):# the break's left and right edge in metres across, by height: wide and jagged below, a hairline above
    Z=(0,.05,.10,.16,.21,.26,.31,.36,.42);l=(-.120,-.110,-.150,-.140,-.145,-.090,-.085,-.030,-.0);r=(.125,.150,.130,.150,.130,.115,.055,.060,.01);return (float(np.interp(z,Z,l)),float(np.interp(z,Z,r)))
def shell(prof,hole,colf,kind_='body'):
    M_=40;v=[];f=[];c=[];zs=[];rs=[]
    for (z0,r0),(z1,r1) in zip(prof,prof[1:]):
        m=max(1,int(math.hypot(z1-z0,r1-r0)/.022));zs+=[z0+(z1-z0)*k/m for k in range(m)];rs+=[r0+(r1-r0)*k/m for k in range(m)]
    zs.append(prof[-1][0]);rs.append(prof[-1][1])
    for z,r in zip(zs,rs):
        for j in range(M_):a=(j+.5)/M_*2*math.pi;a=a if a<math.pi else a-2*math.pi;v.append(bp(r,a,z));c.append(colf(z,a,r))
    for i in range(len(zs)-1):
        for j in range(M_):
            a=(j+1)/M_*2*math.pi;a=a if a<math.pi else a-2*math.pi;x=a*(rs[i]+rs[i+1])/2;zm=(zs[i]+zs[i+1])/2
            if hole and abs(a)<1 and zm<.415:
                l_,r_=gap(zm)
                if l_<x<r_:continue
            p,q=i*M_+j,i*M_+(j+1)%M_;f+=[[p,q,p+M_],[q,q+M_,p+M_]]
    part(kind_,v,f,c,[one_[H_]]*len(v))
def bcol(z,a,r):
    lt=.50+.34*math.cos(a+.7)+.25*(z/.6-.4);nz=math.sin(a*7+z*23)+math.sin(a*13-z*41);lt+=-.22 if nz<-1.25 else .05*nz
    if .42<z<.49 or z<.055:lt+=.22
    if .38<z<.42 or .055<z<.10 or .49<z<.515:lt-=.34
    l_,r_=gap(z);x=a*r
    if abs(a)<1 and z<.415 and min(abs(x-l_),abs(x-r_))<.030:return np.array([250,205,135],float)
    return mix3(BRD,[150,106,56],float(np.clip(lt,0,1)))
shell(PROF,True,bcol)
shell([(-.02,.20),(.10,.165),(.22,.130),(.38,.115),(.42,.0)],False,lambda z,a,r:np.array([4,4,6],float))# the dark inside
for a0 in(0,):# the loop it used to hang by
    solid('body',tube([bp(0,0,0)+BT@np.array(q) for q in((-.120,0,.57),(-.128,0,.76),(-.075,0,.84),(.075,0,.84),(.128,0,.76),(.120,0,.57))],[.020]*6,5),[150,108,56],H_)
for x in(-.066,.060):# his eyes
    c_0=BO+BT@np.array([x,-.195,.200]);solid('lit',tube([c_0+[0,0,.024],c_0-[0,0,.024]],[.032,.032],4),AMH,H_)
# wax over the crown of the bell, running down
for a,l,r in((-2.5,.20,.020),(-1.2,.13,.020),(1.5,.20,.020),(2.5,.12,.020)):
    q=[bp(float(np.interp(z,[p[0] for p in PROF],[p[1] for p in PROF]))+.006,a,z) for z in np.linspace(.600,.600-l,7)];solid('body',tube(q,[r]*5+[r*1.15,r*.5],5),WAX,H_)
# bronze growing down out of the rim into the iron, like roots
for a,pts in((-.9,[(-.20,1.20),(-.235,1.10),(-.19,1.02)]),(-.55,[(-.13,1.19),(-.10,1.10)]),(.62,[(.13,1.20),(.155,1.09),(.11,1.02),(.13,.97)]),(1.0,[(.21,1.21),(.235,1.13)])):
    q=[bp(.30,a,.01)]+[p for p in(on(x,z,-1,.006) for x,z in pts) if p is not None]
    if len(q)>1:edge(q,.024,[112,76,40])
# trims: pauldrons, forearms, knees, boots, belt
for sx,sd in((1,'Left'),(-1,'Right')):
    M=lambda q:[(sx*x,z) for x,z in q];el,ha,kn,ft=(J(sd+b) for b in('ForeArm','Hand','Leg','Foot'))
    ring(el,ha,.10,.17,.014);ring(el,ha,.90,.15,.013)
    kc=abs(kn[0])+.012;line(M([(kc-.085,.47),(kc-.055,.56),(kc,.62),(kc+.055,.56),(kc+.085,.47),(kc,.36),(kc-.085,.47)]),-1,0,.014)
    ring(kn,ft,.84,.17,.015)
face([(-.20,.93),(0,.90),(.20,.93)],.020,[120,88,46])
# cathedral windows carved in the breastplate
for c0,h0,w0 in((0,1.18,.052),(-.115,1.12,.045),(.115,1.12,.045)):face([(c0-w0,.97),(c0-w0,h0-.05),(c0,h0),(c0+w0,h0-.05),(c0+w0,.97)],.013,PALE)
# candles on both shoulders
def candle(x,y,z,h,r=.020):
    q=np.array([x,y,z]);g_=kp.find_n(q,6);w=sum(W[t[1]]/(t[2]+.01) for t in g_);w=w/w.sum()
    v,f=tube([q-[0,0,.03],q+[0,0,h]],[r,r],6);part('body',v,f,[np.array(WAX,float)*(.8 if p[2]<z else 1) for p in v],[w]*len(v))
    v,f=tube([q+[0,0,h+.012],q+[0,0,h+.045],q+[0,0,h+.095]],[.014,.026,.004],5);part('lit',v,f,[np.array(AMB if p[2]>z+h+.05 else AMH,float) for p in v],[w]*len(v))
top=lambda x,y:max([p[2] for p in P if abs(p[0]-x)<.035 and abs(p[1]-y)<.045 and p[2]<1.5] or [1.4])
for x,y,h in((-.37,.00,.13),(-.33,.11,.07),(.42,.00,.14),(.38,.11,.07)):candle(x,y,top(x,y)-.015,h)
# chains and small bells from the belt
def bells(k,t1):
    for i,t in enumerate(np.linspace(.05,t1,int(t1*7))):
        p=along(k,t)+np.array([0,-.05,0]);v,f=tube([p+[0,0,.016],p+[0,0,-.016]],[.017,.017],4);part('body',v,f,[np.array(IRL if i%2 else [64,66,76],float)]*len(v),[cw(k,k,0,t)]*len(v))
    p=along(k,t1)+np.array([0,-.06,-.02]);v,f=tube([p,p-[0,0,.03],p-[0,0,.075],p-[0,0,.10]],[.016,.028,.034,.046],6);part('body',v,f,[np.array([120,82,42],float)]*len(v),[cw(k,k,0,t1)]*len(v))
bells(F0,1.25);bells(F1,1.75)
# ---------- the mace: local -z runs up the haft to the head
def mace(K):
    O_=RW[K][:3,3];sp=lambda x,y,z:O_+np.array([x,y,z],float)
    solid('sword',tube([sp(0,0,.20),sp(0,0,-.46)],[.026,.028]),[66,42,30],K);solid('sword',tube([sp(0,0,.19),sp(0,0,.25)],[.040,.020]),[150,108,56],K)
    for z in(.10,-.14,-.24,-.34):solid('sword',tube([sp(0,0,z+.014),sp(0,0,z-.014)],[.035,.035]),[104,76,42],K)
    solid('sword',tube([sp(0,0,-.40),sp(0,0,-.455),sp(0,0,-.60),sp(0,0,-.68)],[.070,.125,.138,.075],6),IRN,K)
    for z in(-.455,-.61):solid('sword',tube([sp(0,0,z+.012),sp(0,0,z-.012)],[.146,.146],6),[150,108,56],K)
    for j in range(6):
        a=j*math.pi/3+.5;d=np.array([math.cos(a),math.sin(a),0])
        for z in((-.50,) if j%2 else (-.56,)):q=sp(0,0,z);solid('sword',tube([q+d*.10,q+d*.16,q+d*.245],[.044,.032,.003],4),[170,172,182],K)
    solid('sword',tube([sp(0,0,-.66),sp(0,0,-.72),sp(0,0,-.80)],[.044,.032,.003],4),[170,172,182],K)
mace(SWD)
# ---------- the shield: face looks along local -y, point down
def shield(K):
    O_=RW[K][:3,3];bow=lambda x:.55*x*x;sp=lambda x,z,d=0:O_+np.array([x,bow(x)+d,z],float);SH=1.0
    OUTL=[(0,.52),(.26,.40),(.27,-.12),(.17,-.36),(0,-.56),(-.17,-.36),(-.27,-.12),(-.26,.40)];hw=lambda z:float(np.interp(z,[-.56,-.36,-.12,.40,.52],[0.005,.17,.27,.26,.005]))
    zs=np.linspace(-.56,.52,25);v=[];c=[];f=[];m=9
    for d_ in(-.024,.024):
        for z in zs:
            for j in range(m):
                x=hw(z)*(j/(m-1)*2-1);v.append(sp(x,z,d_));lt=.42+.3*(z+.5)-.25*(x/.27);q=math.sin(x*37+z*21)+math.sin(z*33-x*19);c.append(mix3([24,25,32],[92,96,110],float(np.clip(lt-(.2 if q<-1.3 else 0),0,1))) if d_<0 else np.array([40,30,26],float))
    N_=len(zs)
    for s_ in(0,1):
        for i in range(N_-1):
            for j in range(m-1):
                a=s_*N_*m+i*m+j;t_=[[a,a+1,a+m],[a+1,a+m+1,a+m]];f+=t_ if not s_ else [q[::-1] for q in t_]
    part('body',v,f,c,[one_[K]]*len(v))
    L_=lambda q,r,col,d=-.030:solid('body',tube([sp(x,z,d) for (x0,z0),(x1,z1) in zip(q,q[1:]) for x,z in[(x0+(x1-x0)*t,z0+(z1-z0)*t) for t in np.linspace(0,1,6)]],[r]*6*(len(q)-1),5),col,K)
    L_(OUTL+OUTL[:1],.032,[132,92,48],-.006)
    L_([(-.15,-.22),(-.15,.16),(-.08,.28),(0,.36),(.08,.28),(.15,.16),(.15,-.22)],.016,[150,154,166]);L_([(.02,-.20),(-.03,-.30),(.02,-.40)],.012,[176,178,186])
    # the bell on it
    v=[];c=[];f=[];BL=[(.20,.030),(.17,.060),(.08,.072),(0,.090),(-.06,.125),(-.095,.130)]
    for z,w in BL:
        for x,d in((-w,-.03),(-w*.5,-.085),(w*.5,-.085),(w,-.03)):v.append(sp(x,z,d));c.append(mix3([84,54,26],[190,140,74],.75-.9*max(0,x/.13)*.5+(.2 if z<-.05 else 0)))
    for i in range(len(BL)-1):
        for j in range(3):a=i*4+j;f+=[[a,a+4,a+1],[a+1,a+4,a+5],[a,a+1,a+4],[a+1,a+5,a+4]]
    part('body',v,f,c,[one_[K]]*len(v));solid('body',tube([sp(0,-.10,-.07),sp(0,-.145,-.07)],[.026,.022],5),[190,140,74],K);solid('body',tube([sp(0,.20,-.045),sp(0,.27,-.035)],[.016,.016],4),[150,108,56],K)
shield(AXL)
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['body','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))];n3=len(AT)
print('points',len(AP),'body and cloth',n1,'mace and shield',n2-n1,'light',n3-n2,'bones',nb)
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
VEC={'Sp':(-.2,-.7,-.6),'Sb':(-1,0,0),'AL':(.34,-.34,.06),'AR':(-.2,-.3,-.2),'FL':(0,0,0),'FR':(0,0,0),'Tp':(.1,0,1),'Tb':(.45,-.9,0)}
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
    for hn,fn in(('RightHand','RightForeArm'),('LeftHand','LeftForeArm')):# fists: the right one closes round the haft, the left one grips the shield's strap
        h_=B(hn);fa=X[h_][:3,3]-X[B(fn)][:3,3];fa/=np.linalg.norm(fa);r0=RW[h_][:3,3]-J(fn);r0/=np.linalg.norm(r0);Q=between(r0,fa)
        if hn[0]=='R':
            tw=between(Q@np.array([0,0,-1.]),-z);v_,an=aa(tw);Q=(axrot(v_,min(an,1.1)*.8) if an>1e-4 else np.eye(3))@Q
        X[h_][:3,:3]=Q@RW[h_][:3,:3]
    M=np.eye(4);M[:3,:3]=np.c_[x,np.cross(z,x),z];M[:3,3]=(X[B('RightHand')]@np.linalg.inv(RW[B('RightHand')])@np.r_[RW[SWD][:3,3],1])[:3];X[SWD]=M
    # the shield: Tp = its top, Tb = where its face looks; it sits just outside the forearm
    z=np.array(g('Tp',VEC['Tp']),float);z/=np.linalg.norm(z);y=-np.array(g('Tb',VEC['Tb']),float);y-=z*(y@z);y/=np.linalg.norm(y)
    M=np.eye(4);M[:3,:3]=np.c_[np.cross(y,z),y,z];M[:3,3]=X[B('LeftForeArm')][:3,3]*.35+X[B('LeftHand')][:3,3]*.65-y*.115;X[AXL]=M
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
# the stance: bowed under the bell, shield side forward, the mace hanging low and heavy
ST=dict(z=-.055,rz=-14,rx=4,sx=8,n=-9,nz=12,hy=0,AR=(-.50,.02,-.40),AL=(.38,-.30,-.20),FR=(.0,.12,0),FL=(-.02,-.14,0),wR=-22,wL=8,Sp=(-.35,-.45,-.85),Sb=(-.9,.2,.2),Tp=(.05,-.06,1),Tb=(.55,-.83,.05))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=1.0):# slow and planted; the bell nods a beat behind every step
    def f(ph,k):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.20*k+.80*k*u,0) if u<.5 else (.20*k-.40*k*w*w*(3-2*w),.11*k*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0,1.),f(.5,1.);q=si(t,d);return S_(z=-.07-.028*math.cos(4*math.pi*t/d),ry=5*q,rz=-10+7*q,nz=8-5*q,nx=0,rx=7,sx=8,n=-11+4*math.cos(4*math.pi*t/d-1.2),FR=(.02,ya,za),FL=(-.02,yb,zb),wR=-10,wL=8,pR=24*za/.11,pL=24*zb/.11,AR=(-.50,.02-.08*q,-.40),AL=(.38,-.30+.03*q,-.20))
LU=dict(FR=(.04,-.42,0),FL=(.0,.24,.02),pL=18,wR=0,wL=30);RU=dict(FL=(-.02,-.42,0),FR=(.0,.24,.02),pR=18,wL=0,wR=-30)
KN=dict(FR=(.02,-.28,0),FL=(.0,.26,.05),pL=40,wR=-8,wL=16)
CL={
'idle':(2.8,lambda t:S_(z=-.055+.012*si(t,1.4),sx=8+1.8*si(t,1.4,-.6),n=-9+2.5*si(t,1.4,-1.2),hy=3*si(t,2.8),nz=12+4*si(t,2.8,.5),AR=(-.50,.02,-.40+.012*si(t,1.4,-.7)),AL=(.38,-.30,-.20+.014*si(t,1.4,-1)))),
'walk':(1.0,walk),
# the mace dragged up from behind him and swung flat
'cut1':(1.2,keys([(0,S_(),'s'),(.396,S_(z=-.10,y=.06,rz=-48,sz=-20,rx=4,sx=4,n=-4,nz=52,AR=(-.50,.24,.05),AL=(.28,-.40,-.10),FR=(.02,.20,0),FL=(.0,-.22,0),Sp=(-.60,.70,.15),Sb=(-.5,-.5,0)),'o'),(.50,S_(z=-.15,y=-.16,rz=26,sz=14,rx=13,sx=12,n=-14,nz=-30,AR=(-.14,-.58,-.14),AL=(.46,.02,-.22),**LU,Sp=(-.05,-.97,-.12),Sb=(1,-.1,0),Tp=(.25,.25,1),Tb=(.95,-.3,0)),'i'),(.68,S_(z=-.15,y=-.16,rz=48,sz=24,rx=13,sx=14,n=-14,nz=-54,AR=(.20,-.44,-.24),AL=(.44,.14,-.22),**LU,Sp=(.90,-.30,-.20),Sb=(.3,.9,0),Tp=(.3,.3,1),Tb=(.95,-.1,0)),'o'),(1.2,S_(),'s')])),
# and dragged back the other way
'cut2':(1.2,keys([(0,S_(),'s'),(.396,S_(z=-.10,y=.04,rz=42,sz=24,rx=5,sx=6,n=-6,nz=-50,AR=(.16,-.40,.02),AL=(.44,.10,-.18),FL=(-.02,.18,0),FR=(.02,-.22,0),wR=0,wL=26,Sp=(.85,.30,.10),Sb=(.3,.9,0),Tp=(.25,.25,1),Tb=(.95,-.2,0)),'o'),(.50,S_(z=-.15,y=-.16,rz=-20,sz=-14,rx=13,sx=12,n=-14,nz=26,AR=(-.28,-.56,-.12),AL=(.34,-.24,-.18),**RU,Sp=(-.20,-.96,-.15),Sb=(-1,-.1,0)),'i'),(.68,S_(z=-.15,y=-.16,rz=-46,sz=-24,rx=13,sx=12,n=-14,nz=54,AR=(-.56,-.12,-.18),AL=(.30,-.36,-.16),**RU,Sp=(-.90,-.05,-.20),Sb=(-.3,.9,0)),'o'),(1.2,S_(),'s')])),
# the early ring: he holds the blow high while the bell sounds, and only then lets it fall
'bell':(1.6,keys([(0,S_(),'s'),(.528,S_(z=-.08,y=.08,rz=-34,sz=-12,rx=-6,sx=-4,n=2,nz=40,AR=(-.46,.06,.42),AL=(.24,-.44,-.02),FR=(.02,.20,0),FL=(.0,-.22,0),Sp=(-.25,.45,.85),Sb=(-.5,-.8,.3)),'o'),(.67,S_(z=-.19,y=-.18,rz=24,sz=12,rx=18,sx=18,n=-20,nz=-28,AR=(-.12,-.58,-.22),AL=(.46,.0,-.20),**LU,Sp=(.0,-.90,-.45),Sb=(.5,-.3,-1),Tp=(.25,.25,1),Tb=(.95,-.3,0)),'i'),(.95,S_(z=-.19,y=-.18,rz=34,sz=16,rx=18,sx=20,n=-20,nz=-38,AR=(-.02,-.54,-.28),AL=(.46,.04,-.20),**LU,Sp=(.25,-.85,-.45),Sb=(.5,.3,-1),Tp=(.25,.25,1),Tb=(.95,-.3,0)),'o'),(1.6,S_(),'s')])),
# the dash: behind the shield, all his weight in it
'bash':(1.3,keys([(0,S_(),'s'),(.437,S_(z=-.15,y=.12,rz=-30,sz=-10,rx=14,sx=14,n=-16,nz=32,AL=(.20,-.30,-.10),AR=(-.50,.14,-.34),FR=(.02,.26,0),FL=(-.02,-.18,0),Tb=(.1,-1,0)),'o'),(.55,S_(z=-.19,y=-.24,rz=-22,sz=-8,rx=24,sx=12,n=-24,nz=26,AL=(.16,-.58,-.02),AR=(-.48,.24,-.26),FL=(-.02,-.46,0),FR=(.0,.34,.03),pR=34,Tp=(.02,-.18,1),Tb=(.05,-1,-.1),Sp=(-.45,.65,-.55)),'i'),(.78,S_(z=-.19,y=-.24,rz=-20,sz=-8,rx=23,sx=12,n=-23,nz=24,AL=(.16,-.57,-.02),AR=(-.48,.24,-.26),FL=(-.02,-.46,0),FR=(.0,.34,.03),pR=34,Tp=(.02,-.18,1),Tb=(.05,-1,-.1),Sp=(-.45,.65,-.55)),'l'),(1.3,S_(),'s')])),
# off the ground, mace overhead, straight down
'heavy':(1.6,keys([(0,S_(),'s'),(.48,S_(z=-.22,rz=-6,rx=12,sx=14,n=-20,nz=6,AR=(-.44,.14,-.10),Sp=(-.45,.80,-.10),Sb=(-.4,-.4,.4)),'o'),(.80,S_(z=.05,rz=-8,rx=-6,sx=-12,n=-4,nz=6,AR=(-.30,.02,.48),AL=(.34,-.30,.02),FR=(.0,-.08,.20),FL=(.0,.14,.16),pL=34,pR=14,Sp=(-.12,.55,.80),Sb=(-.2,-.9,.3)),'l'),(.92,S_(z=-.30,y=-.12,rz=4,rx=22,sx=20,n=-26,nz=0,AR=(-.12,-.56,-.34),AL=(.44,-.10,-.18),**KN,Sp=(.0,-.72,-.66),Sb=(-.1,-.4,-1),Tp=(.25,.1,1),Tb=(.8,-.6,0)),'i'),(1.17,S_(z=-.31,y=-.12,rz=4,rx=22,sx=21,n=-25,nz=0,AR=(-.12,-.56,-.35),AL=(.44,-.10,-.18),**KN,Sp=(.0,-.72,-.66),Sb=(-.1,-.4,-1),Tp=(.25,.1,1),Tb=(.8,-.6,0)),'o'),(1.6,S_(),'s')])),
# the Toll: he bows, draws the mace out wide, and strikes his own head
'toll':(1.9,keys([(0,S_(),'s'),(.35,S_(z=-.09,rz=0,rx=8,sx=18,n=10,nz=0,AR=(-.54,-.20,-.24),AL=(.42,-.18,-.20),FR=(.0,.04,0),FL=(.0,-.04,0),wL=20,Sp=(-.75,-.50,-.20),Sb=(-.3,-.2,1),Tp=(.1,0,1),Tb=(.75,-.65,0)),'s'),(.68,S_(z=-.07,rz=-8,sz=-8,rx=2,sx=6,n=4,nz=10,hy=-5,AR=(-.62,-.14,.18),AL=(.44,-.14,-.20),FR=(.0,.04,0),FL=(.0,-.04,0),wL=20,Sp=(-.80,-.20,.60),Sb=(.3,-.2,1),Tp=(.1,0,1),Tb=(.75,-.65,0)),'o'),(.78,S_(z=-.08,rz=4,sz=4,rx=5,sx=10,n=0,nz=-8,hy=12,AR=(-.60,-.16,.20),AL=(.46,-.10,-.20),FR=(.0,.04,0),FL=(.0,-.04,0),wL=20,Sp=(.60,-.02,.42),Sb=(.5,0,-1),Tp=(.1,0,1),Tb=(.80,-.6,0)),'i'),(.90,S_(z=-.09,rz=2,rx=4,sx=10,n=-4,nz=-4,hy=-9,AR=(-.66,-.16,.12),AL=(.48,-.08,-.18),FR=(.0,.04,0),FL=(.0,-.04,0),wL=20,Sp=(-.10,-.15,.95),Sb=(1,0,.1),Tp=(.1,0,1),Tb=(.80,-.6,0)),'o'),(1.05,S_(z=-.09,rz=2,rx=4,sx=10,n=-4,nz=-4,hy=7,AR=(-.64,-.16,.02),AL=(.48,-.08,-.18),FR=(.0,.04,0),FL=(.0,-.04,0),wL=20,Sp=(-.40,-.25,.80),Sb=(1,0,.4)),'s'),(1.20,S_(z=-.085,rz=0,rx=5,sx=11,n=-5,nz=0,hy=-5,AR=(-.60,-.12,-.10),AL=(.44,-.14,-.18),FR=(.0,.04,0),FL=(.0,-.04,0),wL=20,Sp=(-.62,-.45,.20),Sb=(.4,0,1)),'s'),(1.9,S_(),'s')])),
# before the fight: he lifts one fist to still the bell, listens, then takes up the mace
'salute':(2.9,keys([(0,S_(z=-.05,rz=0,rx=7,sx=18,n=16,nz=0),'l'),(.8,S_(z=-.05,rz=0,rx=4,sx=12,n=10,nz=0,hy=6,AR=(-.34,-.26,.20),Sp=(.1,-.3,.95),Sb=(-1,0,0),Tb=(.7,-.7,0)),'s'),(1.5,S_(z=-.05,rz=0,rx=3,sx=11,n=6,nz=-10,hy=-6,AR=(-.34,-.26,.21),Sp=(.1,-.3,.95),Sb=(-1,0,0),Tb=(.7,-.7,0)),'s'),(2.1,S_(z=-.07,rz=-12,sx=6,n=-4,AR=(-.56,-.06,-.10),Sp=(-.75,-.35,.35),Sb=(-.4,0,1)),'s'),(2.9,S_(),'s')])),
'stun':(1.6,lambda t:S_(z=-.15+.014*si(t,.8),x=.03*si(t,1.6),rz=4,rx=12,sx=18,n=12+6*si(t,.8,1),nz=10*si(t,1.6,.6),hy=12*si(t,.8),AR=(-.46,-.12,-.44),AL=(.42,-.14,-.34),Sp=(-.45,-.40,-.72),Tp=(.35,-.25,1),Tb=(.8,-.5,-.2))),
# he goes down on both knees, and the bell bows to the floor in silence
'death':(3.6,keys([(0,S_(),'s'),(.28,S_(z=-.04,y=.10,rz=4,rx=-10,sx=-10,n=-12,nz=0,hy=14,AR=(-.58,-.02,-.10),AL=(.50,-.10,-.06),FR=(.0,.18,0),Sp=(-.85,-.1,.0),Tp=(.3,.2,1),Tb=(.8,-.5,0)),'o'),(1.1,S_(z=-.34,y=.02,rz=0,rx=8,sx=14,n=4,nz=0,hy=-6,AR=(-.46,-.18,-.36),AL=(.46,-.18,-.34),FR=(.0,.26,.05),FL=(.0,-.22,0),pR=44,wR=-8,Sp=(-.72,-.45,-.30),Tp=(.35,-.10,1),Tb=(.8,-.5,0)),'s'),(1.6,S_(z=-.44,y=.02,rz=0,rx=9,sx=18,n=8,nz=0,AR=(-.46,-.16,-.40),AL=(.48,-.16,-.38),FR=(.0,.32,.08),FL=(.0,-.26,0),pR=60,wR=-8,Sp=(-.84,-.45,-.14),Tp=(.55,-.25,.8),Tb=(.7,-.3,.5)),'i'),(2.8,S_(z=-.45,y=.02,rz=-2,rx=16,sx=30,n=30,nz=3,AR=(-.44,-.18,-.38),AL=(.46,-.16,-.38),FR=(.0,.32,.08),FL=(.0,-.26,0),pR=60,wR=-8,Sp=(-.86,-.46,-.10),Tp=(.6,-.25,.75),Tb=(.65,-.3,.6)),'s'),(3.6,S_(z=-.45,y=.02,rz=-2,rx=17,sx=32,n=35,nz=3,AR=(-.44,-.18,-.38),AL=(.46,-.16,-.38),FR=(.0,.32,.08),FL=(.0,-.26,0),pR=60,wR=-8,Sp=(-.86,-.46,-.10),Tp=(.6,-.25,.75),Tb=(.65,-.3,.6)),'l')])),
}
WIND={'idle':1.4,'walk':2.6,'cut1':1.2,'cut2':1.2,'bell':1.0,'bash':2.4,'heavy':1.2,'toll':.6,'salute':1.4,'stun':.8}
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
                        rest=pts[j]-pts[j-1];up=Rm@rest*.4+rest*.6;p+=(new[j-1]+up-p)*((.16 if j==1 else .10) if k<NA else (.30 if j==1 else .20) if k<NA+NF else .24)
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
    Xs=robe_sim(Xs,loop,WIND.get(nm,0))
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
