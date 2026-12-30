"""Build Ser Elian for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python elian_build.py <repo root> <out.json>
Reads art/models/elian-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: dark plate with gold rims, the open singing mouth, broken halo,
ragged white robe with a crimson lining, stole and tabard, choir spear and every pose. Then pack with kite_pack.html?m=elian3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/elian-';TRIS=9500;K6=1.9/1.904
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
# blackened steel, warm gold rims (raised, further down), black gaps
PLATE=[104,102,116];SHADE=[22,20,28];SUIT=[8,7,10];TRIM=[206,156,74];TRSH=[104,70,26]
tf=np.zeros(n);kdL=HC.mean(1);kds=HC[:,2]-HC[:,0]
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.012)] or [kd.find(p)[1]];tf[i]=np.mean((kdL[ids]>.50)&(kds[ids]<.17))
C=np.zeros((n,3));kind=[];hd=W0[:,B('Head')]+W0[:,B('neck')]>.5
worn=lambda p:math.sin(p[0]*31+p[2]*17)+math.sin(p[2]*43-p[1]*29+1.3)+math.sin(p[0]*57+p[1]*37+2.1)
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
def joint(p,ix):# black gaps drawn bold on purpose: eye slot and grille, collar, waist, elbows, between the legs
    x,y,z=p;a=abs(x);sd='Left' if x>0 else 'Right'
    if hd[ix] and y<-.02 and (1.758<z<1.80 and .012<a<.095 or 1.70<z<=1.758 and a<.09 and int((x+.2255)*24)%2==0):return 1
    if 1.10<z<1.15 and a<.17:return 1
    if .66<z<.98 and a<.055+.03*float(sm(.80,.98,z)):return 1
    t,d=seg(p,J(sd+'Arm'),J(sd+'ForeArm'))
    if .82<t<1. and d<.085 and a>.28:return 1
    return z<.90 and a<abs(J(sd+'Leg')[0])-.085
for i,p in enumerate(P):
    e=np.clip(CV[i],-1,1);w_=worn(p);lt=max(.42 if abs(p[0])>.52 else 0,TL[i])
    if 0:pass
    elif (L[i]<.13 and abs(p[0])<.50) or joint(p,i):k,c='suit',np.array(SUIT,float)
    else:k,c='plate',mix3(SHADE,PLATE,float(np.clip(.04+.78*lt**1.3+.16*np.clip(e,-.9,.6)+(-.12 if w_<-1.7 else 0),0,1)))
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind),'head from',P[hd].min(0).round(3),'to',P[hd].max(0).round(3))
HS=.24
def headup(q):q=np.array(q,float);k=1+HS*float(sm(1.52,1.62,q[2]));return np.array([q[0]*k,.01+(q[1]-.01)*k,1.56+(q[2]-1.56)*k if q[2]>1.56 else q[2]])
TB=31;NK=np.array([0,.03,1.55]);hu0=headup
def headup(q):q=hu0(q);u=float(sm(1.52,1.60,q[2]));return NK+R(-TB*u)@(q-NK)
P=np.array([headup(q) if hd[i] else q for i,q in enumerate(P)])
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.045,-.02,-.075]))
# the robe: seven chains from the back of the shoulders (the mantle) and nine round the hips, open at the sides of the tabard
NA=7;NF=9;CPT=[]
for u in np.linspace(-1,1,NA):CPT.append([np.array([u*w_,y+.05*(1-u*u),z]) for w_,y,z in((.215,.150,1.49),(.34,.25,1.08),(.46,.36,.64),(.56,.48,.22))])
for g in np.linspace(-112,112,NF):
    a=math.radians(g);CPT.append([np.array([rx*math.sin(a),.02-ry*math.cos(a),z]) for rx,ry,z in((.215,.165,1.045),(.285,.215,.78),(.345,.255,.50),(.40,.29,.20))])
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
WHT=[214,204,190];WHD=[150,138,126];RED_=[122,22,30];REDD=[78,14,22];GLD=[222,174,80]
# mantle: crimson lining inside, torn white outside
for u,l_,ph in((.6,2.5,1),(1.9,2.75,3),(3.,2.9,0),(4.1,2.75,4),(5.4,2.5,2)):strip(u,1.45,l_,-.035,RED_ if ph%2 else REDD,ph)
for u,l_,ph in((.30,2.35,0),(1.05,2.85,2),(1.9,2.5,4),(2.7,2.97,1),(3.5,2.65,6),(4.3,2.95,3),(5.1,2.55,5),(5.75,2.35,2)):strip(u,.98,l_,.012,WHT if ph!=4 else WHD,ph)
# robe skirt: white rags at the sides, a clean white tabard in front with a gold hem, the stole's two crimson ends over it
F0=NA;F1=NA+NF-1
for u,l_,ph in((.35,2.8,0),(1.1,2.5,2),(1.9,2.85,4),(6.1,2.85,1),(6.9,2.5,3),(7.65,2.8,5)):strip(F0+u,.95,l_,-.008,WHT if ph%4 else WHD,ph,F0,F1,14,.55)
strip(F0+4,1.15,2.35,-.012,WHT,.4,F0,F1,14,.86)
for u in(3.28,4.72):strip(F0+u,.62,2.75,-.045,RED_,u,F0,F1,15,.74)
H_=B('Head')
# the face under the visor: pale skin and an open mouth, bold enough to survive as cubes
for z,w_,y in((1.690,.058,-.128),(1.655,.054,-.130),(1.622,.038,-.122)):solid('body',tube([headup([-w_,y+.03,z]),headup([0,y,z]),headup([w_,y+.03,z])],[.026]*3,5),[232,198,178],H_)
solid('body',tube([headup([0,-.160,1.690]),headup([0,-.160,1.645])],[.024,.022],6),[26,6,10],H_)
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
    for s_ in(-1,1):line(M([(.145,1.415),(.21,1.415),(.27,1.45),(.31,1.50)]),s_)# shoulder plate
    ring(el,ha,.62,.16)# cuff
    line(M([(.10,.885),(.17,.885),(.235,.90)]))# hip plates
    kc=(abs(kn[0])-.005,.555);line(M([(kc[0]+.075*math.cos(g),kc[1]+.095*math.sin(g)) for g in np.linspace(-.35,math.pi+.35,11)]))# knee cop
    ring(kn,ft,.90,.16)# ankle
    line(M([(.0,1.815),(.05,1.812),(.095,1.812)]),-1,1,.009)# brow
# the stole over the breastplate, following the steel
def band(xz,w_,col,d=.020):
    v=[];ws=[];f=[]
    for x,z in xz:
        for s_ in(-1,1):
            p=on(x+s_*w_/2,z,-1,d)
            if p is None:p=np.array([x+s_*w_/2,v[-2][1] if len(v)>1 else -.12,z])
            v.append(p);g_=kp.find_n(p,3);w=sum(W[q[1]]/(q[2]+.01) for q in g_);ws.append(w/w.sum())
    for i in range(len(xz)-1):a=i*2;f+=[[a,a+2,a+1],[a+1,a+2,a+3],[a,a+1,a+2],[a+1,a+3,a+2]]
    part('body',v,f,[np.array(col,float)*(.80+.20*float(np.clip((p[2]-1.05)/.4,0,1))) for p in v],ws)
for sx in(-1,1):band([(sx*x,z) for x,z in((.090,1.50),(.098,1.44),(.100,1.38),(.098,1.32),(.092,1.26),(.086,1.20),(.080,1.14),(.078,1.08),(.078,1.03))],.072,RED_)
edge([on(0,z,-1,.012) for z in(1.40,1.34,1.28)],.012)# gold cross on the breast

# the broken halo: a tilted gold ring behind and above the helm, a piece missing over one brow
HC_=headup([0,.080,1.960]);TH=R(-24,8,0);q=[]
for g in np.linspace(-48,222,20):a=math.radians(g);q.append(HC_+TH@np.array([.235*math.cos(a),.235*math.sin(a),.012*math.sin(a*3)]))
solid('lit',tube(q,[.010]+[.024]*17+[.018,.006],5),[255,206,104],H_)
q=[HC_+TH@np.array([.25*math.cos(math.radians(g)),.25*math.sin(math.radians(g)),.03]) for g in(-112,-94,-76)];solid('lit',tube(q,[.006,.022,.008],5),[255,206,104],H_)
# the choir spear: local -z runs to the point. Dark shaft, gold bands and cross, a long steel blade, a crimson ribbon under it
O_=RW[SWD][:3,3];sp=lambda p:O_+np.array(p,float);STL=[214,210,214];LEN=1.02
solid('sword',tube([sp([0,0,.88]),sp([0,0,-LEN])],[.027,.027],6),[158,116,68],SWD)
for z in(.90,.55,-.18,-.60,-LEN+.05):solid('sword',tube([sp([0,0,z+.028]),sp([0,0,z-.028])],[.031,.031],6),GLD,SWD)
solid('sword',tube([sp([0,0,.90]),sp([0,0,1.0])],[.028,.004],5),GLD,SWD)
for sx in(-1,1):solid('sword',tube([sp([0,0,-LEN-.02]),sp([sx*.09,0,-LEN-.03]),sp([sx*.145,0,-LEN-.065])],[.028,.022,.007],5),GLD,SWD)
v=[];c=[];ST_=[(0,.030),(.05,.075),(.14,.082),(.30,.060),(.44,.030),(.52,.003)]
for t,h in ST_:
    for x,y,k in((h,0,[236,232,234]),(0,-.022,[132,124,134]),(-h,0,[176,170,178]),(0,.022,[132,124,134])):v.append(sp([x,y*(h/.08+.2),-LEN-.03-t]));c.append(k)
f=[]
for j in range(len(ST_)-1):
    for q in range(4):a,b=j*4+q,j*4+(q+1)%4;f+=[[a,a+4,b],[b,a+4,b+4]]
part('sword',v,f,c,[one_[SWD]]*len(v))
for y in(-.026,.026):solid('sword',tube([sp([0,y,-LEN-.08]),sp([0,y*.7,-LEN-.36])],[.011,.004],4),[140,26,34],SWD)
for sx,l_ in((1,.30),(-1,.22)):solid('sword',tube([sp([0,0,-LEN+.10]),sp([sx*.05,.02,-LEN+.10+l_*.4]),sp([sx*.045,.05,-LEN+.10+l_*.75]),sp([sx*.08,.06,-LEN+.10+l_])],[.026,.030,.024,.004],4,.45),RED_,SWD)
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
# the stance: upright and still, spear standing at the right side, chin lifted, always singing
ST=dict(z=-.02,rz=14,rx=0,sx=-2,n=-6,nz=-12,hy=0,AR=(-.45,-.06,-.26),AL=(.33,-.10,-.42),FR=(.02,-.10,0),FL=(-.01,.09,0),wR=6,wL=30,Sp=(-.20,.04,1),Sb=(-1,.1,0),tw=0,td=.42)
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=.86):# a procession: even steps, the spear carried upright
    def f(ph):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.20+.80*u,0) if u<.5 else (.20-.40*w*w*(3-2*w),.09*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0),f(.5);return S_(z=-.045-.014*math.cos(4*math.pi*t/d),rz=6+5*si(t,d),nz=-4-4*si(t,d),rx=5,sx=1,n=-6,FR=(.03,ya,za),FL=(-.03,yb,zb),wR=3,wL=6,pR=22*za/.09,pL=22*zb/.09,AR=(-.43,-.10-.03*si(t,d),-.24),AL=(.33,-.10+.12*si(t,d),-.40),Sp=(-.18,-.12,1))
TH_=dict(z=-.20,y=-.14,rx=10,sx=6,n=-6,FR=(.05,-.50,0),FL=(-.02,.30,.02),pL=20,wL=36)
LN_=dict(z=-.30,y=-.20,rx=16,sx=8,n=-12,FR=(.04,-.62,0),FL=(-.02,.48,.06),pL=48,wL=26)
HY=dict(z=.0,rz=4,rx=-5,sx=-12,n=-24,nz=-2,FR=(.02,-.06,0),FL=(-.02,.08,0),wL=22)
CL={
'idle':(3.4,lambda t:S_(z=-.022+.006*si(t,3.4),sx=-2-1.8*si(t,3.4,-.5),n=-6-4*si(t,3.4,-.9),hy=3*si(t,3.4,.4),AR=(-.45,-.06,-.26+.008*si(t,3.4,-.6)),AL=(.33,-.10+.02*si(t,3.4),-.41+.015*si(t,3.4,-.9)),Sp=(-.20+.015*si(t,3.4,.8),.04,1))),
'walk':(.86,walk),
# the long jab: drawn back along the ribs with both hands, then driven out in one line
'jab':(1.1,keys([(0,S_(),'s'),(.36,S_(z=-.10,y=.08,rz=56,sz=8,sx=-2,nz=-56,n=0,AR=(-.22,.20,-.14),AL=(.20,-.30,-.10),FR=(.03,-.20,0),FL=(-.01,.20,0),Sp=(-.02,-1,.02),Sb=(-1,0,0),tw=1,td=.46),'o'),(.46,S_(**TH_,rz=34,nz=-34,AR=(-.14,-.52,-.04),AL=(.30,.10,-.20),Sp=(0,-1,-.14),Sb=(-1,0,0),tw=.0),'i'),(.66,S_(**TH_,rz=36,nz=-36,AR=(-.14,-.52,-.05),AL=(.30,.14,-.20),Sp=(0,-1,-.16),Sb=(-1,0,0)),'o'),(1.1,S_(),'s')])),
# and the sweep: the whole length of it brought round
'sweep':(1.15,keys([(0,S_(),'s'),(.38,S_(z=-.08,y=.03,rz=-26,sz=-20,sx=-2,nz=34,AR=(-.42,.02,-.02),AL=(.10,-.36,-.10),FR=(.03,-.14,0),Sp=(-.95,.35,.30),Sb=(.2,.6,-.6),tw=.6),'o'),(.48,S_(z=-.17,y=-.10,rz=24,sz=12,rx=6,sx=5,nz=-28,AR=(-.14,-.54,-.12),AL=(.32,-.04,-.20),FR=(.04,-.40,0),FL=(-.02,.26,0),Sp=(-.15,-1,-.16),Sb=(.9,-.1,0)),'i'),(.64,S_(z=-.18,y=-.10,rz=48,sz=24,rx=6,sx=6,nz=-56,AR=(.18,-.42,-.18),AL=(.36,.20,-.20),FR=(.04,-.40,0),FL=(-.02,.26,0),Sp=(.92,-.40,-.10),Sb=(.4,.9,0)),'o'),(1.15,S_(),'s')])),
# the long thrust from far away: sunk behind the point, then everything goes into the line
'lunge':(1.35,keys([(0,S_(),'s'),(.46,S_(z=-.21,y=.14,rz=62,rx=6,sx=4,nz=-60,n=-4,AR=(-.24,.24,-.10),AL=(.18,-.30,.0),FR=(.03,-.20,0),FL=(.0,.28,0),Sp=(-.02,-1,.03),Sb=(-1,0,0),tw=1,td=.48),'o'),(.57,S_(**LN_,rz=40,nz=-36,AR=(-.12,-.60,.05),AL=(.22,.40,-.04),Sp=(0,-1,-.08),Sb=(-1,0,0)),'i'),(.92,S_(**LN_,rz=40,nz=-36,AR=(-.12,-.60,.04),AL=(.22,.40,-.05),Sp=(0,-1,-.10),Sb=(-1,0,0)),'l'),(1.35,S_(),'s')])),
# the hymn: spear lifted, the other arm opened, head thrown back, and the note is let go
'hymn':(1.9,keys([(0,S_(),'s'),(.66,S_(z=-.09,rz=10,rx=6,sx=10,n=16,nz=-6,AR=(-.24,-.34,-.10),AL=(.08,-.30,-.06),FR=(.02,-.10,0),FL=(.0,.12,0),Sp=(-.04,-.08,1)),'s'),(.80,S_(**HY,AR=(-.40,-.10,.30),AL=(.50,-.12,.14),Sp=(-.05,.02,1)),'i'),(1.40,S_(**HY,AR=(-.41,-.10,.31),AL=(.51,-.10,.16),Sp=(-.05,.03,1)),'l'),(1.9,S_(),'s')])),
# before the fight: head bowed over the spear, then it lifts and the singing starts
'salute':(2.7,keys([(0,S_(z=-.02,rz=4,sx=10,n=26,nz=-4,AR=(-.22,-.30,-.16),AL=(.06,-.30,-.14),FR=(.02,-.03,0),FL=(-.02,.03,0),wL=18,Sp=(.0,-.05,1)),'l'),(.80,S_(z=-.02,rz=4,sx=10,n=26,nz=-4,AR=(-.22,-.30,-.16),AL=(.06,-.30,-.14),FR=(.02,-.03,0),FL=(-.02,.03,0),wL=18,Sp=(.0,-.05,1)),'l'),(1.30,S_(**HY,AR=(-.38,-.14,.10),AL=(.48,-.14,.04),Sp=(-.05,.0,1)),'s'),(2.05,S_(**HY,AR=(-.38,-.14,.11),AL=(.49,-.13,.05),Sp=(-.05,.0,1)),'l'),(2.7,S_(),'s')])),
'stun':(2.0,lambda t:S_(z=-.13+.01*si(t,1),x=.02*si(t,2),rz=12,rx=10,sx=16,n=20+5*si(t,1,1),nz=-6+10*si(t,2,.6),AR=(-.26,-.30,-.22),AL=(.10,-.30,-.20),FR=(.0,-.15,0),FL=(.02,.14,0),Sp=(.12,-.16,1))),
# down onto both knees, still holding the spear upright, and the head goes back for one last line before it bows
'death':(3.4,keys([(0,S_(),'s'),(.28,S_(z=-.03,y=.10,rz=8,rx=-8,sx=-14,n=-18,nz=0,AR=(-.44,-.12,.0),AL=(.46,-.06,.0),FL=(-.01,.26,0),Sp=(-.25,.05,1)),'o'),(1.05,S_(z=-.36,y=.0,rz=8,rx=3,sx=6,n=4,nz=-4,AR=(-.24,-.36,-.02),AL=(.24,-.26,-.36),FR=(.02,-.24,0),FL=(.0,.26,.05),pL=44,wL=12,Sp=(-.03,-.03,1)),'s'),(1.60,S_(z=-.50,y=.0,rz=8,rx=0,sx=-4,n=-22,nz=-4,AR=(-.24,-.34,.04),AL=(.24,-.28,-.36),FR=(.02,-.26,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.02,-.03,1)),'s'),(2.75,S_(z=-.51,y=.0,rz=8,rx=8,sx=18,n=30,nz=-4,AR=(-.16,-.38,.06),AL=(.06,-.36,-.08),FR=(.02,-.26,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(.02,-.06,1)),'s'),(3.4,S_(z=-.51,y=.0,rz=8,rx=9,sx=20,n=34,nz=-4,AR=(-.16,-.38,.06),AL=(.06,-.36,-.08),FR=(.02,-.26,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(.02,-.06,1)),'l')])),
}
WIND={'idle':1.2,'walk':2.8,'lunge':3.0,'jab':1.2,'sweep':1.2,'hymn':2.0,'salute':1.3,'stun':.6}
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':1.95,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
