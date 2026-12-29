"""Build Ser Fenwick for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python fenwick_build.py <repo root> <out.json>
Reads art/models/fenwick-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: worn navy plate, broken silver edges, jagged crown, plume, torn
cape, curved storm blade with three sets of lightning (parts.arc, one shown at a time) and every pose. Then pack with kite_pack.html?m=fenwick3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/fenwick-';TRIS=9500;K6=1.9/1.904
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
# worn navy plate, silver edges made thicker than the model's own so they survive as cubes, black gaps
PLATE=[62,82,150];SHADE=[15,19,42];SUIT=[7,8,14];TRIM=[196,204,222];TRSH=[70,80,112]
tf=np.zeros(n);kdL=HC.mean(1);kds=HC[:,2]-HC[:,0]
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.012)] or [kd.find(p)[1]];tf[i]=np.mean((kdL[ids]>.50)&(kds[ids]<.17))
C=np.zeros((n,3));kind=[];hd=W0[:,B('Head')]+W0[:,B('neck')]>.5
worn=lambda p:math.sin(p[0]*31+p[2]*17)+math.sin(p[2]*43-p[1]*29+1.3)+math.sin(p[0]*57+p[1]*37+2.1)
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
def joint(p,ix):# black gaps drawn bold on purpose: visor slot, collar, waist, elbows, between the legs, behind the knees
    x,y,z=p;a=abs(x);sd='Left' if x>0 else 'Right'
    if hd[ix] and 1.70<z<1.738 and y<.03 and int((math.atan2(x,-y-.02)+3.14)/.36)%2==1:return 1
    if hd[ix] and y<-.03 and (1.645<z<1.678 and a<.10 or 1.53<z<=1.645 and a<.10 and int((x+.2255)*22)%2==0):return 1
    if 1.075<z<1.135 and a<.17:return 1
    if .66<z<.98 and a<.055+.03*float(sm(.80,.98,z)):return 1
    t,d=seg(p,J(sd+'Arm'),J(sd+'ForeArm'))
    if .80<t<1. and d<.085 and a>.28:return 1
    return z<.90 and a<abs(J(sd+'Leg')[0])-.085
for i,p in enumerate(P):
    e=np.clip(CV[i],-1,1);w_=worn(p);lt=max(0,TL[i])
    if hd[i] and ((1.69<p[2]<1.75 and p[1]<.06 and not joint(p,i) or math.hypot(p[0],p[1]+.01)>.118 and p[2]>1.75)):k,c='trim',mix3(TRSH,TRIM,float(np.clip(.30+.62*lt+.12*e,0,1)))
    elif L[i]<.13 or joint(p,i):k,c='suit',np.array(SUIT,float)
    else:k,c='plate',mix3(SHADE,PLATE,float(np.clip(.04+.78*lt**1.3+.16*np.clip(e,-.9,.6)+(-.12 if w_<-1.7 else 0),0,1)))
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind),'head from',P[hd].min(0).round(3),'to',P[hd].max(0).round(3))
HS=.24
def headup(q):q=np.array(q,float);k=1+HS*float(sm(1.52,1.62,q[2]));return np.array([q[0]*k,.01+(q[1]-.01)*k,1.56+(q[2]-1.56)*k if q[2]>1.56 else q[2]])
TB=20;NK=np.array([0,.05,1.55]);hu0=headup
def headup(q):q=hu0(q);u=float(sm(1.52,1.60,q[2]));return NK+R(-TB*u)@(q-NK)
P=np.array([headup(q) if hd[i] else q for i,q in enumerate(P)])
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.045,-.02,-.075]))
# the torn cape: seven chains from the back of the shoulders; the plume: four more from the top of the helm
NA=7;PK=headup([0,.075,1.845]);CPT=[]
for u in np.linspace(-1,1,NA):CPT.append([np.array([u*w_,y+.05*(1-u*u),z]) for w_,y,z in((.235,.155,1.47),(.33,.27,1.07),(.42,.38,.66),(.50,.50,.26))])
for u,h in((-.9,-.05),(-.3,.07),(.3,.07),(.9,-.05)):CPT.append([PK,PK+[u*.09,.13,.13+h*.6],PK+[u*.19,.33,.13+h],PK+[u*.27,.56,.0+h]])
NC=len(CPT);PA=[CH]*NA+['Head']*4;CBN=[]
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
CAPE=[34,46,100];CAPD=[16,20,48];PALE=[104,112,146]
for u,l_,ph in((.35,2.45,0),(1.15,2.9,1),(2.1,2.6,2),(3.,3.,3),(3.95,2.7,4),(4.9,2.95,5),(5.65,2.4,6)):strip(u,1.25,l_*.99,-.012,CAPD if ph%2 else CAPE,ph)
for u,w_,l_,ph in((.7,.42,2.75,2),(2.5,.34,2.95,5),(4.4,.42,2.85,1),(5.5,.30,2.6,4)):strip(u,w_,l_,.030,PALE,ph)
for u,w_,l_,ph,cl in((7.25,.75,2.7,0,CAPE),(8.,1.,2.98,1,[60,84,160]),(8.9,1.,2.7,3,CAPE),(9.7,.75,2.9,4,[60,84,160]),(7.6,.30,2.6,2,[150,160,190]),(8.5,.36,2.95,5,[196,204,226]),(9.4,.30,2.5,3,[150,160,190])):strip(u,w_,l_,.018 if cl[0]>100 else -.01,cl,ph,NA,NA+3,14,.5)
H_=B('Head')
for sx in(-1,1):solid('lit',tube([headup([sx*.030,-.150,1.665]),headup([sx*.075,-.135,1.668])],[.013,.011],4),[120,190,255],H_)
solid('body',tube([PK+[0,-.01,-.035],PK+[0,.012,.02],PK+[0,.03,.05]],[.045,.040,.030],7),[186,194,214],H_)
for g in(-62,-31,0,31,62):# dark slots through the crown band
    a=math.radians(g);x,y=.112*math.sin(a),-.022-.128*math.cos(a);solid('body',tube([headup([x,y,1.700]),headup([x*1.02,y-.004,1.742])],[.018,.018],4),[8,9,18],H_)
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
def line(xz,s_=-1):
    q=[]
    for (x0,z0),(x1,z1) in zip(xz,xz[1:]):q+=[on(x0+(x1-x0)*t,z0+(z1-z0)*t,s_) for t in np.linspace(0,1,7)]
    q=[p for p in q if p is not None]
    if len(q)>1:edge(q)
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
    for s_ in(-1,1):line(M([(.185,1.625),(.158,1.53),(.155,1.445),(.185,1.385),(.27,1.41),(.33,1.45),(.385,1.485)]),s_)# shoulder plate
    ring(ar,el,.66,.20);ring(el,ha,.80,.16)# upper arm, elbow, cuff
    line(M([(.02,1.285),(.08,1.268),(.14,1.225),(.195,1.16)]))# breastplate
    line(M([(.13,.95),(.145,.835),(.22,.78),(.285,.745)]))# hip plate
    kc=(abs(kn[0])-.012,.500);line(M([(kc[0]+.094*math.cos(g),kc[1]+.108*math.sin(g)) for g in np.linspace(-.35,math.pi+.35,11)]))# knee cop
    ring(kn,ft,.90,.16)# ankle

# the crown's spikes, uneven and jagged: one tall horn over the brow, broken ones beside it
for a,b,c,r in(((0,-.155,1.785),(.010,-.175,1.93),(-.006,-.150,2.13),.027),((.055,-.135,1.79),(.075,-.140,1.86),(.068,-.130,1.925),.020),((-.060,-.130,1.79),(-.080,-.130,1.835),(-.092,-.120,1.875),.020),((.105,-.085,1.78),(.135,-.080,1.83),(.130,-.070,1.885),.018),((-.105,-.085,1.78),(-.138,-.080,1.84),(-.134,-.070,1.905),.018),((.115,-.02,1.76),(.142,-.005,1.80),(.150,.01,1.85),.018),((-.115,-.02,1.76),(-.142,-.005,1.80),(-.150,.01,1.84),.018)):
    solid('body',tube([headup(p) for p in(a,b,c)],[r*1.15,r,r*.30],5),TRIM,H_)
# the storm blade: broad, single-edged, bending back to a hooked point; local -z runs to the point, +x is the edge
O_=RW[SWD][:3,3];sp=lambda p:O_+np.array(p,float);BL=1.30;SLV=[206,214,232]
solid('sword',tube([sp([0,0,.17]),sp([0,0,-.05])],[.020,.022]),[40,38,56],SWD);solid('sword',tube([sp([0,0,.16]),sp([0,0,.195]),sp([0,0,.235])],[.020,.038,.010]),SLV,SWD)
for q in([[0,0,-.055],[.085,0,-.045],[.150,0,-.095],[.175,0,-.150]],[[0,0,-.055],[-.080,0,-.050],[-.130,0,.0],[-.150,0,.060]]):solid('sword',tube([sp(p) for p in q],[.030,.026,.020,.008]),SLV,SWD)
cx=lambda t:-.03*t+.16*max(0,t-.45)**1.6*-1.9;hw=lambda t:.052+.030*float(sm(.15,.72,t));ST_=[0,.14,.28,.42,.56,.70,.82,.92,1.]
v=[];c=[]
for j,t in enumerate(ST_):
    z=-.07-BL*t;m=cx(t);h=hw(t)*(1 if t<.8 else max(.06,1-((t-.8)/.2)**1.3));e=.018*(1 if t<.9 else .5)
    jag=.012*(j%2)
    for x,y,k in((m+h,0,[236,242,252]),(m,-e,[104,118,158]),(m-h-jag,0,[150,162,192]),(m,e,[104,118,158])):v.append(sp([x,y,z]));c.append(k)
f=[]
for j in range(len(ST_)-1):
    for q in range(4):a,b=j*4+q,j*4+(q+1)%4;f+=[[a,a+4,b],[b,a+4,b+4]]
part('sword',v,f,c,[one_[SWD]]*len(v))
solid('sword',tube([sp([cx(.80)-.07,0,-.07-BL*.80]),sp([cx(.80)-.135,0,-.07-BL*.775]),sp([cx(.8)-.175,0,-.07-BL*.72])],[.020,.016,.004],4),SLV,SWD)
# lightning in the blade: a steady vein, then three sets of arcs that take turns
EL=[150,200,255];EH=[226,242,255]
def zig(pts,r,seed,col):
    g=np.random.RandomState(seed);q=[np.array(p,float)+(g.uniform(-1,1,3)*[.030,.016,.018] if 0<i<len(pts)-1 else 0) for i,p in enumerate(pts)];solid('lit',tube([sp(p) for p in q],[r]*(len(q)-1)+[r*.4],4),col,SWD)
for y in(-.022,.022):zig([[cx(t),y,-.07-BL*t] for t in np.linspace(.04,.88,10)],.0105,3,EL)
nl=[len(XT)]
for A in range(3):
    g=np.random.RandomState(20+A)
    for y in(-.024,.024):zig([[cx(t)+.5*hw(t)*math.sin(t*19+A*2.1),y,-.07-BL*t] for t in np.linspace(.08+.05*A,.92,12)],.012,30+A,EH)
    for q in range(3):
        t=.22+.25*q+.09*A;sg=1 if (q+A)%2 else -1;m=cx(t)+sg*hw(t);zig([[m,0,-.07-BL*t],[m+sg*.05,.02,-.05-BL*t-.05],[m+sg*.07,-.02,-.07-BL*t-.10],[m+sg*.13,.01,-.07-BL*t-.15]],.0125,40+A*5+q,EH)
    nl.append(len(XT))
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['body','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);ARC=[]
for a,b in [(0,nl[0])]+list(zip(nl,nl[1:])):
    k0=len(AT);AT=np.r_[AT,np.concatenate([t for t,q in list(zip(XT,XK))[a:b] if q=='lit'])];ARC.append([k0,len(AT)])
n3=len(AT)
print('points',len(AP),'body and cloth',n1,'sword',n2-n1,'light',n3-n2,'bones',nb,'eyes near',P[hd][:,1].min())
# ---------- poses. Hands are placed from the chest in the world's directions (his right is -x, forward is -y), feet from where they stand at rest
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)]
root=B('Hips');order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
SPL=[B('Spine02'),B('Spine01'),B('Spine')];SIDE=(('L','Left',1),('R','Right',-1));NB=B('neck')
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={i:[j for j in order if j==i or i in anc(j)] for i in [B(a+b) for a in('Left','Right') for b in('Arm','Hand','UpLeg','Foot')]}
VEC={'Sp':(-.2,-.7,-.6),'Sb':(-1,0,0),'AL':(.3,.1,-.35),'AR':(-.2,-.3,-.2),'FL':(0,0,0),'FR':(0,0,0)}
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
# his stance: heavy and low, blade trailing down at his side, always about to leave
ST=dict(z=-.075,rz=26,rx=6,sx=7,n=-2,nz=-20,hy=0,AR=(-.34,-.30,-.40),AL=(.40,-.10,-.42),FR=(.0,-.20,0),FL=(.0,.20,0),wR=6,wL=40,Sp=(-.30,-.74,-.60),Sb=(.25,-.55,.8))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=.72):# he covers ground fast: long heavy strides, blade held back
    def f(ph):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.27+1.08*u,0) if u<.5 else (.27-.54*w*w*(3-2*w),.13*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0),f(.5);return S_(z=-.085-.022*math.cos(4*math.pi*t/d),rz=8+7*si(t,d),nz=-6-6*si(t,d),rx=15,sx=8,n=-12,FR=(.02,ya,za),FL=(-.02,yb,zb),wR=4,wL=8,pR=30*za/.13,pL=30*zb/.13,AR=(-.42,.02-.05*si(t,d),-.40),AL=(.40,-.12+.16*si(t,d),-.40),Sp=(-.45,.62,-.50),Sb=(.3,.5,.8))
DS=dict(z=-.30,y=-.16,rz=30,rx=24,sx=12,n=-24,nz=-22,FR=(.03,-.56,0),FL=(-.02,.48,.06),pL=48,wR=4,wL=24)
RISE=dict(z=.0,rz=6,rx=-6,sx=-8,n=0,nz=-4,FR=(.02,-.06,0),FL=(-.02,.12,0),wL=22,Sb=(-1,0,0))
CL={
'idle':(2.8,lambda t:S_(z=-.075+.011*si(t,2.8),sx=7+1.8*si(t,2.8,-.6),n=-2+2*si(t,2.8,-1),hy=5*si(t,2.8,.4),AR=(-.34,-.30,-.40+.014*si(t,2.8,-.7)),AL=(.40,-.10,-.42+.015*si(t,2.8,-.9)),Sp=(-.30+.03*si(t,2.8,.8),-.74,-.60))),
'walk':(.72,walk),
# hauled back over his shoulder, then a long diagonal cut
'cut1':(1.15,keys([(0,S_(),'s'),(.38,S_(z=-.05,y=.05,rz=-22,sz=-16,rx=-5,sx=-6,nz=34,n=0,AR=(-.44,.02,.22),AL=(.24,-.42,-.12),Sp=(-.25,.80,.55),Sb=(-.2,-.5,.8)),'o'),(.48,S_(z=-.19,y=-.16,rz=22,sz=12,rx=14,sx=10,n=-10,nz=-30,AR=(-.16,-.56,-.14),AL=(.42,.10,-.24),FR=(.03,-.44,0),FL=(-.02,.28,0),Sp=(-.10,-.92,-.38),Sb=(.9,-.2,-.2)),'i'),(.64,S_(z=-.20,y=-.16,rz=44,sz=24,rx=14,sx=12,n=-10,nz=-58,AR=(.18,-.42,-.40),AL=(.40,.22,-.24),FR=(.03,-.44,0),FL=(-.02,.28,0),Sp=(.80,-.35,-.55),Sb=(.5,.5,-.6)),'o'),(1.15,S_(),'s')])),
# and back again: the blade ripped across from the other side
'cut2':(1.15,keys([(0,S_(),'s'),(.38,S_(z=-.13,rz=52,sz=26,rx=8,sx=6,nz=-66,AR=(.22,-.34,-.16),AL=(.38,.16,-.26),FR=(.03,-.30,0),Sp=(.80,.45,-.10),Sb=(.4,-.8,.3)),'o'),(.48,S_(z=-.17,y=-.14,rz=12,sz=-2,rx=10,sx=7,n=-8,nz=-12,AR=(-.12,-.58,-.06),AL=(.42,-.06,-.24),FR=(.03,-.42,0),FL=(-.02,.26,0),Sp=(-.05,-1,-.10),Sb=(-1,0,.2)),'i'),(.64,S_(z=-.16,y=-.14,rz=-14,sz=-20,rx=8,sx=4,n=-6,nz=26,AR=(-.52,-.24,.08),AL=(.42,-.16,-.24),FR=(.03,-.42,0),FL=(-.02,.26,0),Sp=(-.90,-.05,.32),Sb=(-.2,.9,.3)),'o'),(1.15,S_(),'s')])),
# the lightning dash: he coils over his knees, then he is simply somewhere else, blade first
'bolt':(1.2,keys([(0,S_(),'s'),(.42,S_(z=-.31,y=.10,rz=48,rx=20,sx=20,n=-26,nz=-50,AR=(-.38,.26,-.34),AL=(.24,-.44,-.36),FR=(.0,-.22,0),FL=(.0,.32,.05),pL=36,Sp=(-.25,.72,-.10),Sb=(.2,-.2,1)),'o'),(.52,S_(**DS,AR=(-.16,-.62,.02),AL=(.40,.36,-.10),Sp=(0,-1,-.03),Sb=(.4,0,.9)),'i'),(.80,S_(**DS,AR=(-.16,-.62,.0),AL=(.40,.36,-.10),Sp=(0,-1,-.06),Sb=(.4,0,.9)),'l'),(1.2,S_(),'s')])),
# he holds the blade up and the storm answers
'storm':(1.8,keys([(0,S_(),'s'),(.60,S_(z=-.10,rz=8,rx=0,sx=0,n=-4,nz=-6,AR=(-.16,-.34,.06),AL=(.34,-.18,-.40),FR=(.0,-.10,0),FL=(.0,.14,0),Sp=(.04,-.18,1),Sb=(-1,0,0)),'s'),(.74,S_(**RISE,AR=(-.46,.02,.44),AL=(.46,.02,-.08),Sp=(.0,.02,1)),'i'),(1.30,S_(**RISE,AR=(-.46,.02,.45),AL=(.47,.02,-.06),Sp=(.0,.05,1)),'l'),(1.8,S_(),'s')])),
# both feet, all his weight, straight down
'heavy':(1.6,keys([(0,S_(),'s'),(.50,S_(z=-.24,rz=14,rx=12,sx=10,n=-18,nz=-12,AR=(-.30,-.06,.30),AL=(.30,-.30,-.20),FR=(.0,-.16,0),Sp=(-.10,.70,.60),Sb=(-1,0,0)),'o'),(.80,S_(z=.02,rz=14,rx=-6,sx=-14,n=-4,nz=-12,AR=(-.42,.02,.44),AL=(.28,-.18,.30),FR=(.02,-.20,.10),FL=(-.02,.14,.14),pL=30,Sp=(0,.45,.90),Sb=(-1,0,0)),'l'),(.92,S_(z=-.34,y=-.14,rz=20,rx=20,sx=18,n=-16,nz=-18,AR=(-.12,-.54,-.36),AL=(.22,-.38,-.40),FR=(.04,-.40,0),FL=(-.02,.30,.03),pL=26,Sp=(0,-.78,-.50),Sb=(-1,0,0)),'i'),(1.18,S_(z=-.35,y=-.14,rz=20,rx=20,sx=19,n=-15,nz=-18,AR=(-.12,-.53,-.38),AL=(.22,-.38,-.41),FR=(.04,-.40,0),FL=(-.02,.30,.03),pL=26,Sp=(0,-.78,-.50),Sb=(-1,0,0)),'o'),(1.6,S_(),'s')])),
# before the fight he lifts the blade to the sky, waits for it to answer, and lets it fall to his side
'salute':(2.6,keys([(0,S_(z=-.02,rz=8,rx=2,sx=8,n=20,nz=-6,FR=(.0,-.04,0),FL=(.0,.06,0),wL=20),'l'),(.80,S_(**RISE,AR=(-.46,.0,.42),AL=(.40,.0,-.40),Sp=(-.05,-.04,1)),'s'),(1.55,S_(**{**RISE,'n':-6},AR=(-.47,.02,.44),AL=(.42,.0,-.34),Sp=(-.05,.0,1)),'l'),(1.95,S_(z=-.10,rz=20,nz=-14,AR=(-.50,-.28,-.10),AL=(.42,-.06,-.36),Sp=(-.75,-.60,-.20)),'i'),(2.6,S_(),'s')])),
'stun':(2.0,lambda t:S_(z=-.20+.012*si(t,1),x=.025*si(t,2),rz=14,rx=14,sx=20,n=20+5*si(t,1,1),nz=-6+10*si(t,2,.6),AR=(-.34,-.26,-.44),AL=(.20,-.36,-.38),FR=(.0,-.18,0),FL=(.02,.16,0),Sp=(-.45,-.74,-.40))),
# the storm lets go of him: he drops to both knees, the blade slides from its line, and he folds over it
'death':(3.4,keys([(0,S_(),'s'),(.28,S_(z=-.03,y=.10,rz=8,rx=-9,sx=-16,n=-20,nz=0,AR=(-.52,-.06,.08),AL=(.52,-.06,.06),FL=(.0,.28,0),Sp=(-.7,-.3,.3)),'o'),(1.05,S_(z=-.36,y=.0,rz=12,rx=6,sx=12,n=10,nz=-8,AR=(-.24,-.40,.0),AL=(.30,-.24,-.40),FR=(.02,-.26,0),FL=(.0,.26,.05),pL=44,wL=12,Sp=(-.15,-.60,-.50)),'s'),(1.50,S_(z=-.50,y=.0,rz=12,rx=8,sx=14,n=16,nz=-8,AR=(-.20,-.44,-.02),AL=(.10,-.42,-.10),FR=(.02,-.28,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.12,-.72,-.42)),'i'),(2.6,S_(z=-.51,y=.0,rz=12,rx=14,sx=26,n=30,nz=-6,AR=(-.18,-.44,-.06),AL=(.08,-.42,-.14),FR=(.02,-.28,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.12,-.80,-.30)),'s'),(3.4,S_(z=-.51,y=.0,rz=12,rx=15,sx=28,n=34,nz=-6,AR=(-.18,-.44,-.06),AL=(.08,-.42,-.15),FR=(.02,-.28,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.12,-.80,-.30)),'l')])),
}
WIND={'idle':1.3,'walk':4.2,'bolt':3.2,'cut1':1.2,'cut2':1.2,'storm':1.8,'heavy':1.4,'salute':1.5,'stun':.6}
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':1.95,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3],'arc':ARC}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
