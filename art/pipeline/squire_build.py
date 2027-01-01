"""Build the Squire for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python squire_build.py <repo root> <out.json>
Reads art/models/squire-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: thick arm and leg bones, the glow behind his ribs, his eyes,
the blindfold's tails, the lamp on its pole (bone lamp, swings as a weight), the longsword that is too big for him (blade) and every pose.
Then pack with kite_pack.html?m=squire3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/squire-';TRIS=9500;K6=1.9/1.903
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
# blackened iron, old ashen bone, the deep blue of Vael's banner. One accent: cold lamp blue
PLATE=[100,106,122];SHADE=[16,18,25];SUIT=[7,8,12];TRIM=[134,140,154];BON=[206,194,168];BOD=[132,116,96];CLO=[44,70,128];CLD=[16,24,50];LIT=[120,200,255];LIH=[222,244,255]
headup=lambda q:np.array(q,float)
HS=1.42;HZ0=1.56# a bigger skull, so it reads when he is small
hu=lambda p:np.array([p[0]*HS,p[1]*HS,HZ0+(p[2]-HZ0)*HS])
hw_=W0[:,B('Head')]+W0[:,B('neck')]
for i,p in enumerate(P):
    if p[2]>1.57 and abs(p[0])<.145 and hw_[i]>.3:P[i]=hu(p);W0[i]=0;W0[i,B('Head')]=1
C=np.zeros((n,3));kind=[]
worn=lambda p:math.sin(p[0]*31+p[2]*17)+math.sin(p[2]*43-p[1]*29+1.3)+math.sin(p[0]*57+p[1]*37+2.1)
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
for i,p in enumerate(P):
    x,y,z=p;e=np.clip(CV[i],-1,1);w_=worn(p);q=float(np.clip(.08+.80*TL[i]**1.0 if TL[i]>0 else .06,0,1))+.18*float(np.clip(e,-.9,.6))+(-.10 if w_<-1.7 else 0);q=float(np.clip(q,0,1));r_,g_,b_=RG[i];lm=L[i]
    if W0[i,B('Head')]>.9 and z>1.57:
        k,c='bone',mix3(BOD,BON,min(1,q+.55))
    elif z>.62 and abs(x)<.24 and not(z<.90 and abs(x)<.13) and not(z>1.36 and abs(x)>.17 and x<0):k,c='plate',mix3(SHADE,PLATE,q)
    elif lm>.36 and r_>=b_*1.03 and z>.40 and W0[i,B('LeftHand')]+W0[i,B('RightHand')]+W0[i,B('LeftFoot')]+W0[i,B('RightFoot')]<.35 and not(z>1.15 and abs(x)<.36 and z<1.55 and abs(x)>.16):k,c='bone',mix3(BOD,BON,min(1,q+.25))
    elif b_>r_*1.5 and z<1.4 and abs(x)<.16:k,c='suit',np.array(SUIT,float)
    elif lm<.05 and abs(x)<.16 and .95<z<1.35:k,c='suit',np.array(SUIT,float)
    else:k,c='plate',mix3(SHADE,PLATE,q)
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind))
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.045,-.015,-.070]))
PT=np.array([-.05,.36,2.96]);LMP=bone('lamp',CH,PT)# where the crook ends
# the blindfold's two tails (they start at his head) and three rags at the back of his belt
NA=2;NF=3;CPT=[[np.array(q,float) for q in((-.17,.10,1.77),(-.25,.20,1.69),(-.31,.29,1.57),(-.35,.35,1.43))],[np.array(q,float) for q in((-.14,.15,1.75),(-.17,.25,1.63),(-.19,.32,1.49),(-.20,.36,1.34))]]
for g in(146,180,214):
    a=math.radians(g);CPT.append([np.array([rx*math.sin(a),.04-ry*math.cos(a),z]) for rx,ry,z in((.17,.15,.86),(.19,.18,.70),(.21,.20,.54),(.23,.22,.38))])
NC=len(CPT);PA=['Head']*NA+['Hips']*NF;CBN=[]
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


H_=B('Head');C_=B(CH)
# ---------- his bones, drawn thick. Two weights at each joint, so nothing opens when it bends
def bon(pts,rs,ks):# ks = the bone each point rides on
    v,f=tube(pts,rs,6);c=[];w=[]
    for i in range(len(pts)):
        for j in range(6):o=v[i*6+j]-np.array(pts[i]);c.append(mix3(BOD,BON,float(np.clip(.62+.5*(o@np.array([-.3,-.45,.84]))/max(rs[i],.01)*.7,0,1))));w.append(one_[ks[i]])
    for e in(0,-1):c.append(np.array(BOD,float));w.append(one_[ks[e]])
    part('body',v,f,c,w)
for sd in('Left','Right'):
    u,k_,f_=J(sd+'UpLeg'),J(sd+'Leg'),J(sd+'Foot');U_,K_2=B(sd+'UpLeg'),B(sd+'Leg');lp=lambda a,b,t:a+(b-a)*t;fw=np.array([0,-.012,0])
    bon([lp(u,k_,.25),lp(u,k_,.5),lp(u,k_,.8),lp(u,k_,.92)],[.058,.050,.056,.070],[U_]*4)
    bon([k_+[0,-.02,.055],k_+[0,-.03,0],k_+[0,-.02,-.055]],[.045,.085,.050],[K_2]*3)
    bon([lp(k_,f_,.10),lp(k_,f_,.35),lp(k_,f_,.72)],[.066,.050,.050],[K_2]*3)
    a,e,h=J(sd+'Arm'),J(sd+'ForeArm'),J(sd+'Hand');A_,E_2=B(sd+'Arm'),B(sd+'ForeArm')
    bon([a+[0,0,.02],lp(a,e,.15),lp(a,e,.5),lp(a,e,.9)],[.088,.070,.058,.068],[A_]*4);bon([lp(a,e,1.02),lp(e,h,.20)],[.060,.048],[E_2]*2)
# neck and spine
bon([(0,.03,1.44),(0,.02,1.52),(0,.005,1.60)],[.050,.055,.055],[C_,B('neck'),H_])
# ---------- the hollow in his chest: cold light, two bold ribs a side and the spine in front of it
S1,S2=B('Spine01'),B('Spine02')
fr=lambda x,z,d:np.array([x,-.118+.9*x*x+d,z])
v,f=tube([(0,-.055,1.035),(0,-.075,1.10),(0,-.080,1.19),(0,-.070,1.28),(0,-.060,1.33)],[.04,.070,.075,.060,.02],8,1.0);v=np.array(v);v[:,1]=-.190+(v[:,1]+.07)*.32
part('lit',v,f,[mix3(LIT,LIH,float(np.clip(1-abs(p[0])/.10,0,1))) for p in v],[one_[S1]]*len(v))
for z in(1.09,1.20):
    for sx in(-1,1):q=[fr(sx*x,z+.01*(1-x/.14)+(.0),-.055) for x in(.095,.12,.15,.175)];bon(q,[.020]*4,[S1]*4)
bon([(0,-.165,1.285),(0,-.172,1.25)],[.03]*2,[S1]*2)
# ---------- eyes under the edge of the blindfold, and the dark of his mouth and nose
def fc_(x,z,d=0):# the front of his skull at (x,z), leaned back so the face looks up at the camera
    return hu([x,-.158+2.2*x*x+max(0,z-1.70)*.55-d,z])
for x in(-.066,.066):
    solid('body',tube([fc_(x,1.745,.004),fc_(x,1.668,.004)],[.050,.050],6),[9,9,14],H_);solid('lit',tube([fc_(x*1.08,1.728,.030),fc_(x*1.08,1.686,.030)],[.036,.036],4),LIH,H_)
solid('body',tube([fc_(0,1.668,.012),fc_(0,1.638,.012)],[.020,.026],4),[9,9,14],H_)
solid('body',tube([fc_(x,1.600,.0) for x in(-.075,-.03,.03,.075)],[.022]*4,4),[9,9,14],H_)
for x in(-.062,-.020,.022,.064):solid('body',tube([fc_(x,1.618,.020),fc_(x,1.596,.020)],[.013,.013],4),[226,216,192],H_)
solid('body',tube([fc_(x,1.566,.004) for x in(-.07,-.03,.03,.07)],[.026]*4,5),[170,156,130],H_)
for x in(-.105,.105):solid('body',tube([fc_(x,1.668,-.01),fc_(x*.9,1.64,-.005)],[.026,.022],5),[196,182,154],H_)
q=[]
for g in np.linspace(0,360,25):a=math.radians(g);q.append(hu([.134*math.sin(a),.0-.146*math.cos(a),1.795+.010*math.sin(a)]))
solid('body',tube(q,[.030]*25,5),[46,74,140],H_)
def tail(k,rs,col):
    ts=np.linspace(0,2.95,12);v,f=tube([along(k,t) for t in ts],[float(np.interp(t,[0,1,2,2.95],rs)) for t in ts],5,.55);ws=[cw(k,k,0,ts[i]) for i in range(12) for _ in range(5)]+[cw(k,k,0,0),cw(k,k,0,2.95)];part('cloth',v,f,[np.array(col,float)*(1.05-.12*(i//5%3)) for i in range(60)]+[np.array(col,float)]*2,ws)
tail(0,[.024,.032,.034,.012],[46,74,140]);tail(1,[.024,.030,.032,.010],[32,52,104])
F0=NA;F1=NA+NF-1
for u,w_,l_,cl,ph in((.3,.7,2.1,[30,32,44],0),(1.,.8,2.8,[22,24,34],2),(1.7,.7,2.4,[30,32,44],3)):strip(F0+u,w_,l_,.02,cl,ph,F0,F1,13,.45)
# ---------- pale worn rims: collar, pauldron, gauntlets, boots, hip plates
for sx,sd in((1,'Left'),(-1,'Right')):
    el,ha,kn,ft=(J(sd+b) for b in('ForeArm','Hand','Leg','Foot'));ring(el,ha,.34,.17,.016);ring(kn,ft,.50,.16,.017)
face([(-.17,1.20),(-.10,1.33),(0,1.385),(.10,1.33),(.17,1.20)],.015,TRIM)
face([(-.23,.80),(-.10,.79)],.015,TRIM);face([(.10,.79),(.23,.80)],.015,TRIM)
# ---------- the lamp bearer's pole: up his back, one crook, over his head
PB=np.array([0,.235,0]);pq=[PB+[-.10,-.02,.62],PB+[0,.01,1.1],PB+[.11,.04,1.7],PB+[.21,.09,2.30],PB+[.27,.12,2.80],PB+[.27,.13,3.04],PB+[.20,.14,3.19],PB+[.07,.14,3.24],PB+[-.04,.13,3.16],PT+[0,0,.0]]
solid('body',tube(pq,[.030]*7+[.028,.026,.022],6),[66,70,86],C_)
for z in(.64,1.16,1.44,2.18):
    i=[abs(z-float(p[2])) for p in pq];p=np.array([np.interp(z,[q[2] for q in pq[:5]],[q[a] for q in pq[:5]]) for a in(0,1)]+[z]);solid('body',tube([p+[0,0,.022],p-[0,0,.022]],[.050,.050],6),[128,134,148],C_)
solid('body',tube([(.05,.22,1.44),(.05,.14,1.44)],[.04,.04],5),[40,30,26],C_)
# the lamp: ring, hood, glowing panes behind four iron corners, a heavy foot. It hangs from PT
def box(z0,z1,a,b,col,kind_='body',col1=None):# a square tube from half-width a (top) to b
    v=[];c=[]
    for z,w in((z0,a),(z1,b)):
        for x,y in((-w,-w),(w,-w),(w,w),(-w,w)):v.append(PT+[x,y,z]);c.append(np.array(col if z==z0 or col1 is None else col1,float))
    f=[]
    for j in range(4):k=(j+1)%4;f+=[[j,j+4,k],[k,j+4,k+4]]
    f+=[[0,1,2],[0,2,3],[4,6,5],[4,7,6]];part(kind_,v,f,c,[one_[LMP]]*len(v))
solid('body',tube([PT+[0,0,.02],PT-[0,0,.07]],[.020,.020],5),[128,134,148],LMP)
box(-.03,-.15,.012,.135,[92,98,116],col1=[52,56,70]);box(-.15,-.175,.135,.135,[140,146,160])
box(-.175,-.43,.104,.104,LIH,'lit',LIT)
for x in(-1,1):
    for y in(-1,1):solid('body',tube([PT+[x*.110,y*.110,-.17],PT+[x*.110,y*.110,-.44]],[.014,.014],4),[40,43,56],LMP)
box(-.43,-.475,.125,.135,[140,146,160])
# ---------- a knight's longsword, too long for him: local -z runs up the blade
def sword(K):
    O_=RW[K][:3,3];sp=lambda x,y,z:O_+np.array([x,y,z],float)
    solid('sword',tube([sp(0,0,.20),sp(0,0,-.07)],[.024,.026]),[44,34,34],K);solid('sword',tube([sp(0,0,.19),sp(0,0,.255)],[.042,.030]),[112,118,134],K)
    solid('sword',tube([sp(-.19,0,-.075),sp(-.10,0,-.09),sp(.10,0,-.09),sp(.19,0,-.075)],[.026,.032,.032,.026],5),[112,118,134],K)
    zs=[-.09,-.35,-.62,-.90,-1.14,-1.30];w=[.072,.068,.064,.058,.044,.004];v,f=tube([sp(0,0,z) for z in zs],[.020,.019,.018,.017,.015,.003],6,3.6);c=[]
    for p in v:x=p[0]-O_[0];c.append(mix3([96,102,118],[206,212,224],float(np.clip(.35+abs(x)/.06*.6,0,1)))*(.72 if math.sin(p[2]*31)>.75 else 1))
    part('sword',v,f,c,[one_[K]]*len(v))
sword(SWD)
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['body','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))];n3=len(AT)
print('points',len(AP),'body and cloth',n1,'sword',n2-n1,'light',n3-n2,'bones',nb)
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
# the stance: bowed under the pole, the longsword dragging behind him
ST=dict(z=-.045,rz=10,rx=2,sx=11,n=-24,nz=-8,hy=6,AR=(-.34,.10,-.44),AL=(.34,-.16,-.40),FR=(.0,.12,0),FL=(.0,-.10,0),wR=-16,wL=8,Sp=(-.30,.72,-.62),Sb=(-.9,-.3,0),tw=0,td=-.13)
VEC['tw']=0;VEC['td']=-.13
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=1.0):# a limp: one boot drags, the head bobs, the lamp swings on its own
    def f(ph,k,h):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.18*k+.72*k*u,0) if u<.5 else (.18*k-.36*k*w*w*(3-2*w),h*k*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0,1.,.05),f(.5,1.,.11);q=si(t,d);return S_(z=-.055-.022*math.cos(4*math.pi*t/d)-.014*q,ry=6*q,rz=8+7*q,nz=-6-5*q,rx=3,sx=12,n=-23+4*math.cos(4*math.pi*t/d-1.1),FR=(.0,ya,za),FL=(.0,yb,zb),wR=-8,wL=6,pR=14*za/.05,pL=24*zb/.11,AR=(-.34,.10-.03*q,-.44),AL=(.34,-.18+.10*q,-.38))
LU=dict(FR=(.02,-.36,0),FL=(.0,.20,.02),pL=18,wR=0,wL=24);RU=dict(FL=(.0,-.36,0),FR=(.0,.20,.02),pR=18,wL=0,wR=-24)
CL={
'idle':(2.8,lambda t:S_(z=-.045+.010*si(t,1.4),sx=11+2*si(t,1.4,-.6),n=-24+2.5*si(t,1.4,-1.2),hy=6+4*si(t,2.8),nz=-8+5*si(t,2.8,.5),AR=(-.34,.10,-.44+.008*si(t,1.4,-.7)),AL=(.34,-.16,-.40+.012*si(t,1.4,-1)))),
'walk':(1.0,walk),
# he heaves it up from behind with both hands, and it pulls him round after it
'cut1':(1.2,keys([(0,S_(),'s'),(.396,S_(z=-.08,y=.05,rz=-42,sz=-22,rx=2,sx=2,n=-4,nz=48,tw=1,AR=(-.34,.10,.02),FR=(.02,.18,0),FL=(.0,-.18,0),Sp=(-.55,.78,.25),Sb=(-.5,-.5,0)),'o'),(.50,S_(z=-.13,y=-.14,rz=24,sz=14,rx=8,sx=10,n=-28,nz=-28,tw=1,AR=(-.10,-.40,-.14),**LU,Sp=(-.05,-.98,-.10),Sb=(1,-.1,0)),'i'),(.70,S_(z=-.12,y=-.18,rz=56,sz=30,rx=6,ry=-8,sx=12,n=-26,nz=-60,tw=1,AR=(.22,-.30,-.24),**LU,Sp=(.92,-.05,-.28),Sb=(.3,.9,0)),'o'),(.88,S_(z=-.09,y=-.10,rz=48,sz=22,rx=8,ry=-10,sx=20,n=4,nz=-40,tw=.6,AR=(.10,-.28,-.36),**LU,Sp=(.80,.10,-.60),Sb=(.3,.9,0)),'s'),(1.2,S_(),'s')])),
'cut2':(1.2,keys([(0,S_(),'s'),(.396,S_(z=-.08,y=.04,rz=40,sz=24,rx=3,sx=4,n=-6,nz=-46,tw=1,AR=(.12,-.24,.04),FL=(.0,.16,0),FR=(.02,-.20,0),wR=0,wL=20,Sp=(.80,.52,.22),Sb=(.3,.9,0)),'o'),(.50,S_(z=-.13,y=-.14,rz=-20,sz=-14,rx=8,sx=10,n=-28,nz=24,tw=1,AR=(-.16,-.40,-.14),**RU,Sp=(-.15,-.97,-.12),Sb=(-1,-.1,0)),'i'),(.70,S_(z=-.12,y=-.18,rz=-52,sz=-28,rx=6,ry=8,sx=12,n=-26,nz=58,tw=1,AR=(-.34,-.10,-.24),**RU,Sp=(-.92,.10,-.25),Sb=(-.3,.9,0)),'o'),(.88,S_(z=-.09,y=-.10,rz=-40,sz=-18,rx=8,ry=9,sx=20,n=4,nz=36,tw=.5,AR=(-.34,-.02,-.36),**RU,Sp=(-.70,.50,-.50),Sb=(-.3,.9,0)),'s'),(1.2,S_(),'s')])),
# the run: the sword goes first and he hangs on to it
'lunge':(1.3,keys([(0,S_(),'s'),(.437,S_(z=-.13,y=.12,rz=-34,sz=-12,rx=10,sx=10,n=-12,nz=38,tw=1,AR=(-.30,.10,-.18),FR=(.02,.24,0),FL=(.0,-.16,0),Sp=(.25,-.95,.10),Sb=(0,0,-1)),'o'),(.55,S_(z=-.16,y=-.24,rz=-6,sz=4,rx=18,sx=10,n=-30,nz=4,tw=1,AR=(-.06,-.44,-.02),FL=(.0,-.40,0),FR=(.0,.30,.03),pR=34,Sp=(.04,-1,-.04),Sb=(0,0,-1)),'i'),(.80,S_(z=-.16,y=-.24,rz=-4,sz=4,rx=17,sx=10,n=-28,nz=4,tw=1,AR=(-.06,-.43,-.03),FL=(.0,-.40,0),FR=(.0,.30,.03),pR=34,Sp=(.04,-1,-.08),Sb=(0,0,-1)),'l'),(1.3,S_(),'s')])),
# before the fight: head down, asleep on his feet. The light wakes, he lifts his head, and he remembers the sword
'salute':(2.9,keys([(0,S_(z=-.07,rz=4,rx=6,sx=26,n=30,nz=0,hy=0),'l'),(.7,S_(z=-.07,rz=4,rx=6,sx=26,n=30,nz=0,hy=2),'l'),(1.3,S_(z=-.03,rz=4,rx=2,sx=8,n=-12,nz=-10,hy=-4),'s'),(1.8,S_(z=-.03,rz=4,rx=2,sx=8,n=-12,nz=10,hy=6),'s'),(2.3,S_(z=-.06,rz=-10,sx=10,n=-4,nz=8,tw=1,AR=(-.26,-.12,-.26),Sp=(-.25,-.55,.80),Sb=(0,-.8,-.5)),'s'),(2.9,S_(),'s')])),
'stun':(1.6,lambda t:S_(z=-.11+.014*si(t,.8),x=.04*si(t,1.6),rz=4,ry=6*si(t,1.6),rx=6,sx=18,n=-6+9*si(t,.8,1),nz=12*si(t,1.6,.6),hy=14*si(t,.8),AR=(-.34,-.06,-.44),AL=(.34,-.16,-.40),Sp=(-.45,-.45,-.76))),
# he goes down on both knees, the sword falls, and he looks up at the one he followed
'death':(3.6,keys([(0,S_(),'s'),(.28,S_(z=-.04,y=.10,rz=4,rx=-10,sx=-10,n=-24,nz=0,hy=12,AR=(-.46,-.02,-.16),AL=(.42,-.06,-.14),FR=(.0,.16,0),Sp=(-.85,-.1,-.2)),'o'),(1.0,S_(z=-.36,y=.02,rz=0,rx=8,sx=18,n=10,nz=0,hy=-6,AR=(-.36,-.14,-.42),AL=(.34,-.16,-.42),FR=(.0,.28,.05),FL=(.0,-.16,0),pR=46,Sp=(-.75,-.45,-.40)),'s'),(1.5,S_(z=-.47,y=.02,rz=0,rx=8,sx=24,n=22,nz=0,hy=0,AR=(-.34,-.16,-.44),AL=(.32,-.16,-.44),FR=(.0,.32,.08),FL=(.0,.26,.08),pR=62,pL=62,Sp=(-.86,-.46,-.10)),'i'),(2.5,S_(z=-.47,y=.02,rz=0,rx=0,sx=-2,n=-34,nz=0,hy=5,AR=(-.34,-.16,-.44),AL=(.20,-.38,-.18),FR=(.0,.32,.08),FL=(.0,.26,.08),pR=62,pL=62,Sp=(-.86,-.46,-.10)),'s'),(3.6,S_(z=-.48,y=.02,rz=0,rx=5,sx=14,n=-8,nz=5,hy=9,AR=(-.34,-.16,-.44),AL=(.28,-.26,-.42),FR=(.0,.32,.08),FL=(.0,.26,.08),pR=62,pL=62,Sp=(-.86,-.46,-.10)),'s')])),
}
WIND={'idle':1.4,'walk':2.6,'cut1':1.2,'cut2':1.2,'lunge':2.6,'salute':.8,'stun':.8}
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
def lamp_sim(Xs,loop):# the lamp hangs from the crook as a weight on a string; it may lean at most 50 degrees
    Ln=.30;dt=1/30/4;st=None;out=[]
    for ps in range(3 if loop else 1):
        out=[]
        for fi,X in enumerate(Xs):
            q=X[LMP][:3,3];q0=Xs[fi-1][LMP][:3,3] if fi else (Xs[-1][LMP][:3,3] if loop else q)
            if st is None:st=[q-[0,0,Ln]]*2
            for sub in range(4 if fi or loop else 1):
                a=q0+(q-q0)*(sub+1)/4;cur,old=st;p=cur+(cur-old)*.985+np.array([0,0,-9.8])*dt*dt;d=p-a;d/=np.linalg.norm(d);h=math.hypot(d[0],d[1])
                if h>.766:d=np.array([d[0]/h*.766,d[1]/h*.766,-.643])
                elif d[2]>0:d=np.array([d[0],d[1],-math.sqrt(1-h*h)])
                st=[a+d*Ln,cur]
            d=(st[0]-q)/Ln;Y=dict(X);O=np.eye(4);O[:3,:3]=between(np.array([0,0,-1.]),d);O[:3,3]=q;Y[LMP]=O;out.append(Y)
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
    Xs=lamp_sim(Xs,loop);Xs=robe_sim(Xs,loop,WIND.get(nm,0))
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
