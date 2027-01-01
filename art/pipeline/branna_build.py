"""Build Ser Branna for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python branna_build.py <repo root> <out.json>
Reads art/models/branna-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours, and the lava cracks). Made here: basalt plate, a furnace mouth in the
breastplate, slag spikes, the lamp in her helmet, two axes (blade = right, axl = left), a flying braid, an ember-edged half cloak, and every pose.
Lava: the 'crack' part is a cloud of specks; the game lights every cube a speck touches, in the speck's colour (parts.hc).
Then pack with kite_pack.html?m=branna3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/branna-';TRIS=9500;K6=1.9/1.903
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
# cooled lava: warm black basalt, scorched brown round the seams, ash on the edges. The fire is amber-orange; red belongs to the warnings
PLATE=[104,96,98];SHADE=[20,16,19];SUIT=[9,6,7];TRIM=[146,134,128];HEAT=[142,62,20];CLO=[62,48,46];CLD=[22,16,18]
C=np.zeros((n,3));kind=[];hd=W0[:,B('Head')]+W0[:,B('neck')]>.5
worn=lambda p:math.sin(p[0]*31+p[2]*17)+math.sin(p[2]*43-p[1]*29+1.3)+math.sin(p[0]*57+p[1]*37+2.1)
# the cracks the model came with: how much of each cube-sized cell of the skin is glowing
S0=.045;org=(HC[:,0]-HC[:,2]>.25)&(HC[:,0]>.42)&(HC[:,0]-HC[:,1]>.10)&~((HP[:,2]>1.55)&(abs(HP[:,0])<.19));CE={}
for p,o in zip(HP,org):
    e=CE.setdefault(tuple(np.floor(p/S0).astype(int)),[0,0,np.zeros(3)]);e[0]+=1
    if o:e[1]+=1;e[2]+=p
HOT=[(e[2]/e[1],e[1]/e[0]) for e in CE.values() if e[1]>2 and e[1]/e[0]>.13]
print('cells',len(CE),'glowing',len(HOT))
kh=KDTree(max(1,len(HOT)));[kh.insert(p,i) for i,(p,_) in enumerate(HOT)];kh.balance()
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
def joint(p,ix):# black gaps drawn bold on purpose: round the lamp, neck, elbows, between the legs
    x,y,z=p;a=abs(x);sd='Left' if x>0 else 'Right'
    if z>1.60 and z<1.765 and y<-.09 and a<.105:return 1
    if 1.475<z<1.535 and a<.10:return 1
    if .66<z<.96 and a<.05+.03*float(sm(.80,.96,z)):return 1
    t,d=seg(p,J(sd+'Arm'),J(sd+'ForeArm'))
    if .80<t<1. and d<.075 and a>.28:return 1
    return z<.90 and a<abs(J(sd+'Leg')[0])-.10
for i,p in enumerate(P):
    x,y,z=p;e=np.clip(CV[i],-1,1);w_=worn(p);lt=max(.35 if abs(x)>.52 else 0,TL[i]);hq=kh.find(p)[2]
    if joint(p,i) or (L[i]<.09 and abs(x)<.50):k,c='suit',np.array(SUIT,float)
    else:k,c='plate',mix3(SHADE,PLATE,float(np.clip(.04+.78*lt**1.25+.18*np.clip(e,-.9,.6)+(-.12 if w_<-1.7 else 0),0,1)));c=mix3(c,HEAT,.72*float(sm(.085,.035,hq)))
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind),'head from',P[hd].min(0).round(3),'to',P[hd].max(0).round(3))
HS=.10;TB=30;NK=np.array([0,.04,1.50])
def headup(q):q=np.array(q,float);k=1+HS*float(sm(1.48,1.60,q[2]));q=np.array([q[0]*k,.01+(q[1]-.01)*k,1.52+(q[2]-1.52)*k if q[2]>1.52 else q[2]]);u=float(sm(1.46,1.56,q[2]));return NK+R(-TB*u)@(q-NK)
P=np.array([headup(q) if hd[i] else q for i,q in enumerate(P)])
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.055,-.015,-.080]))
AXL=bone('axl','LeftHand',J('LeftHand')+np.array([.055,-.015,-.080]))
# the half cloak off her right shoulder: five chains; the rags at her belt: three; the braid: one, thrown out past her left shoulder
NA=5;NF=3;CPT=[]
for u in np.linspace(-1,.25,NA):CPT.append([np.array([u*w_,y+.05*(1-u*u),z]) for w_,y,z in((.235,.165,1.42),(.38,.28,1.06),(.53,.42,.64),(.66,.56,.27))])
for g in(-24,0,24):
    a=math.radians(g);CPT.append([np.array([rx*math.sin(a),.02-ry*math.cos(a),z]) for rx,ry,z in((.20,.165,1.02),(.24,.20,.80),(.27,.225,.60),(.29,.245,.42))])
CPT.append([headup([.09,.165,1.56]),np.array([.37,.24,1.47]),np.array([.55,.30,1.28]),np.array([.66,.33,1.03])])
NC=len(CPT);PA=[CH]*NA+['Hips']*NF+['Head'];CBN=[]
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
CLK=[44,33,33];CLKD=[28,20,22];PAL=[66,50,46];AMB=[255,160,52];AMH=[255,224,140];IRN=[70,64,68];IRL=[142,132,128]
HX=[]# extra lava specks: (place, heat 0..1)
def emb(u0,lo,hi,ln,off,wd):# the hem still burns
    for du in np.linspace(-.5,.5,4):
        u=float(np.clip(u0+du*wd*.55,lo,hi-.001));k=int(u);f=u-k
        for t in(ln*.80,ln*.90,ln*.97):HX.append((along(k,t)*(1-f)+along(k+1,t)*f+np.array([0,off,0]),.10+.35*(t/ln-.8)*5))
for u,w_,l_,ph in((.3,1.1,2.35,0),(1.1,1.2,2.95,1),(2.0,1.2,2.55,2),(2.9,1.2,2.9,3),(3.7,1.0,2.2,4)):strip(u,w_,l_,-.012,CLKD if ph%2 else CLK,ph,0,NA-1);emb(u,0,NA-1,l_,-.012,w_*.6)
for u,w_,l_,ph in((.7,.34,2.7,2),(2.45,.32,2.9,5)):strip(u,w_,l_,.030,PAL,ph,0,NA-1)
F0=NA;F1=NA+NF-1
for u,w_,l_,cl,ph in((.45,.7,2.2,CLK,0),(1.,.8,2.9,CLKD,2),(1.6,.7,2.4,CLK,3)):strip(F0+u,w_,l_,-.02,cl,ph,F0,F1,13,.45);emb(F0+u,F0,F1,l_,-.02,.4)
# the braid: three strands as one knotted rope, its end alight
kb=NC-1;BP=[along(kb,t) for t in np.linspace(0,2.45,12)]
for i,p in enumerate(BP):
    t=2.45*i/11;q=along(kb,min(2.99,t+.22));v,f=tube([p,(p+q)/2,q],[.030,.056,.030],6);part('cloth',v,f,[np.array([74,62,60] if i%2 else [44,36,38],float)]*len(v),[cw(kb,kb,0,t)]*len(v))
    if i%2:HX+=[(p+np.array(o_)*.05,.15+.06*i) for o_ in((0,-1,0),(0,0,1),(0,-.7,-.7),(.7,0,.7))]
p0=along(kb,2.45);v,f=tube([p0,along(kb,2.52)],[.060,.060],6);part('cloth',v,f,[np.array(IRL,float)]*len(v),[cw(kb,kb,0,2.45)]*len(v))
for a in range(5):
    w_=a*1.256;e=along(kb,2.98)+np.array([.05*math.cos(w_)+.05,.05*math.sin(w_),-.02*a+.03]);v,f=tube([along(kb,2.52),(along(kb,2.75)+e)/2,e],[.030,.030,.008],4);part('cloth',v,f,[np.array([120,62,24],float)]*len(v),[cw(kb,kb,0,2.8)]*len(v));HX+=[((along(kb,2.75)+e)/2,.45),(e,.9)]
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

# the lamp that is her face: an iron ring, two bars and the fire behind them
LC=np.array([0,-.178,1.682])
def lamp(r,d,m=12):return [headup(LC+np.array([r*math.cos(a),d,r*1.06*math.sin(a)])) for a in np.linspace(0,2*math.pi,m+1)]
for r,d,k_,c_2 in((.128,.000,.030,[160,146,138]),(.104,.018,.016,[24,16,18])):solid('body',tube(lamp(r,d),[k_]*13,5),c_2,H_)
def disc(r,d,col):
    c=headup(LC+np.array([0,d-.012,0]));q=lamp(r,d)[:-1];solid('lit',([c]+q,[[0,1+i,1+(i+1)%12] for i in range(12)]+[[0,1+(i+1)%12,1+i] for i in range(12)]),col,H_)
disc(.098,-.012,AMB);disc(.066,-.022,AMH)
for x in(-.034,.034):solid('sword',tube([headup(LC+np.array([x,-.046,-.085])),headup(LC+np.array([x,-.046,.085]))],[.0095,.0095],4),[30,20,20],H_)
# helmet: the ridge over the crown and the riveted band
q=[headup([0,y,z+.006]) for y,z in((-.165,1.79),(-.12,1.845),(-.04,1.885),(.05,1.890),(.12,1.855),(.17,1.79))];edge(q,.030,TRIM)
for sx,sd in((1,'Left'),(-1,'Right')):
    M=lambda q:[(sx*x,z) for x,z in q];ar,el,ha,ul,kn,ft=(J(sd+b) for b in('Arm','ForeArm','Hand','UpLeg','Leg','Foot'))
    ring(el,ha,.20,.17,.013);ring(el,ha,.88,.15,.012)# forearm guards
    line(M([(.09,1.00),(.16,.90),(.30,.80)]),-1,0,.012)# hip plates
    kc=abs(kn[0])+.005;line(M([(kc-.080,.52),(kc-.050,.60),(kc,.655),(kc+.050,.60),(kc+.080,.52)]),-1,0,.013)# knee: a pointed arch
    ring(kn,ft,.86,.17,.014)# boot cuff
# the slag on her right shoulder: three short thick spikes, hot at the root
for q0,q1,r in(([-.24,.05,1.50],[-.30,.06,1.86],.056),([-.33,.045,1.47],[-.52,.06,1.76],.054),([-.39,.04,1.39],[-.66,.05,1.54],.048)):
    q0,q1=np.array(q0),np.array(q1);g_=kp.find_n(q0,6);w=sum(W[x[1]]/(x[2]+.01) for x in g_);w=w/w.sum();v,f=tube([q0,q0+(q1-q0)*.5,q1],[r,r*.74,.008],5)
    part('body',v,f,[mix3(HEAT if np.linalg.norm(p-q0)<.09 else IRN,TRIM,float(np.clip(np.linalg.norm(p-q0)/np.linalg.norm(q1-q0),0,1))**1.7) for p in v],[w]*len(v));HX+=[(q0+(q1-q0)*t+np.array([0,-r*.9,0]),.5-t) for t in(.06,.2)]
# the furnace in her breastplate: a pointed iron door frame round a mouth of fire
A0=1.10
face([(-.088,A0),(-.090,A0+.13),(-.062,A0+.205),(0,A0+.275),(.062,A0+.205),(.090,A0+.13),(.088,A0),(-.088,A0)],.021,TRIM)
for z in np.arange(A0+.025,A0+.245,.022):
    for x in np.arange(-.066,.067,.022):
        if abs(x)<.070*min(1,(A0+.262-z)/.11):
            p=on(x,z,-1,.0)
            if p is not None:HX.append((p,1.05-3.0*max(0,z-A0-.06)-3*abs(x)))
# wide seams running out of the furnace over the breast, and down the thighs and shins
def seam(xz,h):
    for (x0,z0),(x1,z1) in zip(xz,xz[1:]):
        for t in np.linspace(0,1,8):
            p=on(x0+(x1-x0)*t,z0+(z1-z0)*t,-1,0)
            if p is not None:HX.append((p,h))
for sx in(-1,1):
    seam([(sx*.055,1.31),(sx*.105,1.375),(sx*.085,1.43)],.55);seam([(sx*.09,1.20),(sx*.145,1.235),(sx*.165,1.30)],.45)
    seam([(sx*.16,.80),(sx*.20,.73),(sx*.175,.67)],.35);seam([(sx*.245,.46),(sx*.215,.37),(sx*.26,.29),(sx*.235,.22)],.55);seam([(sx*.215,.37),(sx*.175,.31)],.35)
# each seam is two cubes wide where it can be: a second line of specks beside it. And slag glows between the plates: belt, shoulders, boots
for sx in(-1,1):
    seam([(sx*.11,1.16),(sx*.16,1.13)],.3);seam([(sx*.045,1.44),(sx*.13,1.455)],.35);seam([(sx*.105,1.04),(sx*.175,1.0)],.4);seam([(sx*.225,.80),(sx*.255,.70)],.3)
    seam([(sx*.275,.46),(sx*.245,.37),(sx*.29,.29)],.3);seam([(sx*.30,1.40),(sx*.335,1.33)],.35)
# a chain from the belt, with a ring at its end
for i,t in enumerate(np.linspace(.05,2.15,15)):
    k=F0+1;p=along(k,t)+np.array([0,-.055,0]);v,f=tube([p+[0,0,.016],p+[0,0,-.016]],[.018,.018],4);part('body',v,f,[np.array(IRL if i%2 else [74,66,68],float)]*len(v),[cw(k,k,0,t)]*len(v))
p=along(F0+1,2.25)+np.array([0,-.06,0]);v,f=tube([p+np.array([.05*math.sin(a),0,.05*math.cos(a)]) for a in np.linspace(0,2*math.pi,9)],[.017]*9,4);part('body',v,f,[np.array(IRL,float)]*len(v),[cw(F0+1,F0+1,0,2.25)]*len(v))
# ---------- the axes. Local -z runs up the haft to the head, -x is the cutting edge; a broad chipped crescent, a spike behind it, and lava through the iron
def axe(K):
    O_=RW[K][:3,3];AS=1.34;sp=lambda x,z,y=0:O_+np.array([x*AS,y*AS,(z if z>-.1 else -.1+(z+.1)*AS)],float)
    solid('sword',tube([sp(0,.27),sp(0,-.60)],[.024,.027]),[74,46,30],K);solid('sword',tube([sp(0,.26),sp(0,.30),sp(0,.335)],[.028,.044,.012]),IRL,K)
    for z in(.16,.08,-.10,-.20):solid('sword',tube([sp(0,z+.014),sp(0,z-.014)],[.031,.031]),[112,74,46],K)
    Z0=-.47;solid('sword',tube([sp(0,Z0+.13),sp(0,Z0-.13)],[.050,.050],6),IRN,K);solid('sword',tube([sp(.03,Z0),sp(.10,Z0),sp(.22,Z0+.02)],[.052,.040,.005],5),IRL,K);solid('sword',tube([sp(0,-.59),sp(0,-.70)],[.034,.005],5),IRL,K)
    # the blade, as rows from the socket out to the edge: (x, half height up, half height down, thickness, colour)
    v=[];c=[];f=[];m=7;ROW=((-.03,.085,.085,.030,[44,36,38]),(-.12,.125,.135,.026,[50,40,40]),(-.21,.200,.225,.020,[62,52,52]),(-.275,.262,.300,.012,[92,82,80]),(-.315,.285,.335,.002,[206,194,182]))
    for r_,(x,a,b,th,col) in enumerate(ROW):
        for s_ in(-1,1):
            for j in range(m):
                q=j/(m-1)*2-1;zz=Z0+(q*a if q>0 else q*b);bow=.085*q*q*(r_/4)**1.3;chip=.018 if r_==4 and j in(2,5) else 0;v.append(sp(x+bow+chip,zz,s_*th));c.append(col)
    for r_ in range(4):
        for s_ in(0,1):
            for j in range(m-1):
                a=(r_*2+s_)*m+j;b=a+2*m;t_=[[a,b,a+1],[a+1,b,b+1]];f+=t_ if s_ else [z[::-1] for z in t_]
        for j,sg in((0,1),(m-1,-1)):
            a=(r_*2)*m+j;b=a+m;d=a+2*m;e=b+2*m;t_=[[a,b,d],[b,e,d]];f+=t_ if sg>0 else [z[::-1] for z in t_]
    part('sword',v,f,c,[one_[K]]*len(v))
    th=lambda x:float(np.interp(-x,[.03,.12,.21,.275],[.030,.026,.020,.012]))+.004
    for s_ in(-1,1):
        for pts,r,col in(([(-.02,0),(-.10,.015),(-.17,-.02),(-.245,.01)],.0165,AMH),([(-.10,.015),(-.15,.09),(-.185,.15),(-.20,.205)],.0135,AMB),([(-.17,-.02),(-.185,-.10),(-.16,-.165),(-.19,-.24)],.0135,AMB),([(-.15,.09),(-.225,.095)],.011,AMB),([(-.185,-.10),(-.24,-.125)],.011,AMB),([(-.05,-.005),(-.085,-.085)],.011,AMB)):
            solid('lit',tube([sp(x,Z0+z,s_*th(x)) for x,z in pts],[r*1.45]*(len(pts)-1)+[r*.8],4),col,K)
for K in(SWD,AXL):axe(K)
# ---------- lava: one tiny triangle per speck
ALL=[(headup(p) if p[2]>1.5 and abs(p[0])<.2 else p,float(np.clip(.15+f*1.1,0,1))) for p,f in HOT]+[(np.array(p,float),float(np.clip(h,0,1))) for p,h in HX];hc=lambda h:mix3([224,92,16],[255,146,36],h/.5) if h<.5 else mix3([255,146,36],[255,222,126],(h-.5)/.5)
for p,h in ALL:part('crack',[p,p+[.004,0,0],p+[0,0,.004]],[[0,1,2]],[hc(h)]*3,[one_[c_]]*3)
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['body','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))]
n3=len(AT);AT=np.r_[AT,np.concatenate(K_(['crack']))];n4=len(AT)
print('points',len(AP),'body and cloth',n1,'axes',n2-n1,'light',n3-n2,'specks',n4-n3,'bones',nb)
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
VEC={'Sp':(-.2,-.7,-.6),'Sb':(-1,0,0),'AL':(.34,-.34,.06),'AR':(-.2,-.3,-.2),'FL':(0,0,0),'FR':(0,0,0),'Tp':(.2,-.7,-.6),'Tb':(1,0,0)}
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
    for hn,fn,wb,ks,kb in(('RightHand','RightForeArm',SWD,'Sp','Sb'),('LeftHand','LeftForeArm',AXL,'Tp','Tb')):
        z=-np.array(g(ks,VEC[ks]),float);z/=np.linalg.norm(z);x=-np.array(g(kb,VEC[kb]),float);x-=z*(x@z);x/=np.linalg.norm(x)
        # the fist closes round the haft: its fingers point along the grip's side
        h_=B(hn);fa=X[h_][:3,3]-X[B(fn)][:3,3];fa/=np.linalg.norm(fa);r0=RW[h_][:3,3]-J(fn);r0/=np.linalg.norm(r0);Q=between(r0,fa);tw=between(Q@np.array([0,0,-1.]),-z);v_,an=aa(tw)
        X[h_][:3,:3]=(axrot(v_,min(an,1.1)*.8) if an>1e-4 else np.eye(3))@Q@RW[h_][:3,:3]
        M=np.eye(4);M[:3,:3]=np.c_[x,np.cross(z,x),z];M[:3,3]=(X[h_]@np.linalg.inv(RW[h_])@np.r_[RW[wb][:3,3],1])[:3];X[wb]=M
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
# the stance: wide, low and square on, chest open so the furnace shows, an axe out at each side
ST=dict(z=-.085,rz=-7,rx=2,sx=2,n=-4,nz=6,hy=0,AR=(-.46,-.16,-.27),AL=(.46,-.18,-.27),FR=(-.10,.10,0),FL=(.10,-.14,0),wR=-28,wL=24,Sp=(-.66,-.58,-.40),Sb=(-.74,.50,.44),Tp=(.66,-.58,-.40),Tb=(.74,.50,.44))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=.66):# quick, rolling miner's stride, leaning into it, axes pumping
    def f(ph,k):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.26*k+1.04*k*u,0) if u<.5 else (.26*k-.52*k*w*w*(3-2*w),.14*k*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0,1.),f(.5,1.);q=si(t,d);return S_(z=-.10-.028*math.cos(4*math.pi*t/d),ry=4*q,rz=-4+10*q,nz=3-8*q,rx=13,sx=5,n=-15,FR=(-.03,ya,za),FL=(.03,yb,zb),wR=-10,wL=10,pR=28*za/.14,pL=28*zb/.14,AR=(-.45,-.04-.16*q,-.33),AL=(.45,-.04+.16*q,-.33),Sp=(-.70,.05,-.55),Tp=(.70,.05,-.55))
LU=dict(FR=(.0,-.46,0),FL=(.06,.30,.02),pL=22,wR=4,wL=34);RU=dict(FL=(.0,-.46,0),FR=(-.06,.30,.02),pR=22,wL=-4,wR=-34)
KN=dict(FR=(-.06,-.30,0),FL=(.08,.30,.05),pL=44,wR=-10,wL=20)
CL={
'idle':(2.2,lambda t:S_(z=-.085+.014*si(t,1.1),x=.012*si(t,2.2),sx=2+2.2*si(t,1.1,-.6),n=-4+2*si(t,1.1,-1),nz=6+4*si(t,2.2,.4),AR=(-.44,-.16+.015*si(t,1.1),-.27+.016*si(t,1.1,-.7)),AL=(.44,-.18-.015*si(t,1.1),-.27+.016*si(t,1.1,-1.1)),Sp=(-.66,-.58+.06*si(t,2.2),-.40),Tp=(.66,-.58-.06*si(t,2.2),-.40))),
'walk':(.66,walk),
# right axe: hauled back past her hip and ripped across
'cut1':(1.05,keys([(0,S_(),'s'),(.35,S_(z=-.13,y=.05,rz=-44,sz=-22,rx=4,sx=0,nz=52,n=-6,AR=(-.48,.18,.06),AL=(.26,-.40,-.20),FR=(.0,.22,0),FL=(.0,-.24,0),Sp=(-.55,.70,.30),Sb=(-.5,-.5,0),Tp=(.5,-.6,-.45)),'o'),(.44,S_(z=-.19,y=-.18,rz=26,sz=14,rx=14,sx=10,n=-14,nz=-32,AR=(-.12,-.56,-.16),AL=(.46,.10,-.22),**LU,Sp=(-.05,-.95,-.20),Sb=(1,-.1,0),Tp=(.70,.45,-.45)),'i'),(.60,S_(z=-.19,y=-.18,rz=50,sz=26,rx=14,sx=12,n=-14,nz=-60,AR=(.20,-.42,-.26),AL=(.42,.26,-.20),**LU,Sp=(.88,-.35,-.20),Sb=(.3,.9,0),Tp=(.55,.65,-.45)),'o'),(1.05,S_(),'s')])),
# and the left one straight after it
'cut2':(1.05,keys([(0,S_(),'s'),(.35,S_(z=-.13,y=.03,rz=46,sz=24,rx=4,sx=0,nz=-54,n=-6,AL=(.48,.18,.06),AR=(-.26,-.40,-.20),FL=(.0,.22,0),FR=(.0,-.24,0),wR=-4,wL=34,Tp=(.55,.70,.30),Tb=(.5,-.5,0),Sp=(-.5,-.6,-.45)),'o'),(.44,S_(z=-.19,y=-.18,rz=-26,sz=-14,rx=14,sx=10,n=-14,nz=32,AL=(.12,-.56,-.16),AR=(-.46,.10,-.22),**RU,Tp=(.05,-.95,-.20),Tb=(-1,-.1,0),Sp=(-.70,.45,-.45)),'i'),(.60,S_(z=-.19,y=-.18,rz=-50,sz=-26,rx=14,sx=12,n=-14,nz=60,AL=(-.20,-.42,-.26),AR=(-.42,.26,-.20),**RU,Tp=(-.88,-.35,-.20),Tb=(-.3,.9,0),Sp=(-.55,.65,-.45)),'o'),(1.05,S_(),'s')])),
# the throw: wound up over her shoulder like a pick, then let go low. The game flies the axe itself out along the line and back into her fist
'throw':(1.5,keys([(0,S_(),'s'),(.50,S_(z=-.16,y=.10,rz=-46,sz=-20,rx=-6,sx=-10,nz=54,n=-2,AR=(-.36,.16,.40),AL=(.22,-.50,-.02),FR=(.0,.28,0),FL=(.0,-.30,0),pR=10,Sp=(-.25,.70,.60),Sb=(-.2,-.5,.8),Tp=(.65,-.60,-.25)),'o'),(.62,S_(z=-.24,y=-.20,rz=32,sz=18,rx=24,sx=18,n=-26,nz=-34,AR=(-.06,-.58,-.26),AL=(.48,.16,-.10),**LU,Sp=(.0,-.97,-.20),Sb=(0,-.2,-1),Tp=(.70,.55,-.30)),'i'),(.95,S_(z=-.22,y=-.18,rz=36,sz=18,rx=20,sx=16,n=-24,nz=-38,AR=(-.06,-.58,-.18),AL=(.48,.18,-.12),**LU,Sp=(.0,-.97,-.10),Sb=(0,-.2,-1),Tp=(.70,.55,-.30)),'l'),(1.10,S_(z=-.15,y=-.06,rz=8,rx=8,sx=8,n=-12,nz=-8,AR=(-.26,-.46,-.02),AL=(.46,.0,-.24),FR=(-.04,-.20,0),FL=(.08,.12,0),Sp=(-.35,-.75,.35),Sb=(0,-.5,-1)),'o'),(1.5,S_(),'s')])),
# both axes driven into the floor; the heat goes down through them
'plant':(1.5,keys([(0,S_(),'s'),(.46,S_(z=.02,rz=0,rx=-9,sx=-16,n=0,nz=0,AR=(-.34,-.06,.44),AL=(.34,-.06,.44),FR=(-.10,.06,.02),FL=(.10,-.06,.02),pR=12,pL=12,Sp=(-.30,.25,.90),Sb=(-.2,-1,0),Tp=(.30,.25,.90),Tb=(.2,-1,0)),'o'),(.60,S_(z=-.36,y=-.04,rz=0,rx=16,sx=18,n=-28,nz=0,AR=(-.30,-.44,-.30),AL=(.30,-.44,-.30),FR=(-.14,-.16,0),FL=(.14,.10,.03),pL=24,Sp=(-.30,-.55,-.75),Sb=(-.1,-.9,-.5),Tp=(.30,-.55,-.75),Tb=(.1,-.9,-.5)),'i'),(.98,S_(z=-.37,y=-.04,rz=0,rx=16,sx=19,n=-30,nz=0,AR=(-.30,-.44,-.31),AL=(.30,-.44,-.31),FR=(-.14,-.16,0),FL=(.14,.10,.03),pL=24,Sp=(-.30,-.55,-.75),Sb=(-.1,-.9,-.5),Tp=(.30,-.55,-.75),Tb=(.1,-.9,-.5)),'l'),(1.5,S_(),'s')])),
# off the ground, both axes over her head, straight down
'heavy':(1.5,keys([(0,S_(),'s'),(.46,S_(z=-.28,rz=0,rx=12,sx=12,n=-20,AR=(-.42,.10,-.14),AL=(.42,.10,-.14),Sp=(-.55,.70,-.20),Sb=(-.4,-.5,-.4),Tp=(.55,.70,-.20),Tb=(.4,-.5,-.4)),'o'),(.75,S_(z=.04,rz=0,rx=-6,sx=-14,n=-6,AR=(-.30,.02,.46),AL=(.30,.02,.46),FR=(-.06,-.10,.20),FL=(.06,.16,.16),pL=36,pR=14,Sp=(-.25,.50,.80),Sb=(-.2,-.9,.3),Tp=(.25,.50,.80),Tb=(.2,-.9,.3)),'l'),(.86,S_(z=-.34,y=-.12,rz=0,rx=20,sx=18,n=-24,AR=(-.16,-.55,-.30),AL=(.16,-.55,-.30),**KN,Sp=(-.12,-.86,-.40),Sb=(-.1,-.4,-1),Tp=(.12,-.86,-.40),Tb=(.1,-.4,-1)),'i'),(1.10,S_(z=-.35,y=-.12,rz=0,rx=20,sx=19,n=-23,AR=(-.16,-.54,-.31),AL=(.16,-.54,-.31),**KN,Sp=(-.12,-.86,-.40),Sb=(-.1,-.4,-1),Tp=(.12,-.86,-.40),Tb=(.1,-.4,-1)),'o'),(1.5,S_(),'s')])),
# before the fight: she strikes the axes together over the furnace, and it wakes
'salute':(2.6,keys([(0,S_(z=-.05,rx=6,sx=14,n=16,nz=0,Sp=(-.60,-.25,-.70),Tp=(.60,-.25,-.70)),'l'),(.75,S_(z=-.07,rz=0,rx=-2,sx=-8,n=-8,nz=0,AR=(-.48,-.10,.14),AL=(.48,-.10,.14),Sp=(-.55,-.25,.80),Sb=(-.8,0,-.5),Tp=(.55,-.25,.80),Tb=(.8,0,-.5)),'s'),(.90,S_(z=-.10,rz=0,rx=5,sx=6,n=-10,nz=0,AR=(-.24,-.44,-.04),AL=(.24,-.44,-.04),Sp=(.35,-.45,.82),Sb=(-.9,0,.4),Tp=(-.35,-.45,.82),Tb=(.9,0,.4)),'i'),(1.25,S_(z=-.10,rz=0,rx=4,sx=4,n=-10,nz=0,AR=(-.27,-.43,-.03),AL=(.27,-.43,-.03),Sp=(.30,-.45,.84),Sb=(-.9,0,.4),Tp=(-.30,-.45,.84),Tb=(.9,0,.4)),'o'),(1.9,S_(z=-.09,rz=-3,rx=-3,sx=-9,n=-10,nz=2,AR=(-.52,-.06,-.12),AL=(.52,-.08,-.12),Sp=(-.85,-.25,-.10),Tp=(.85,-.25,-.10)),'s'),(2.6,S_(),'s')])),
'stun':(1.6,lambda t:S_(z=-.20+.014*si(t,.8),x=.035*si(t,1.6),rz=4,rx=14,sx=20,n=18+6*si(t,.8,1),nz=-6+12*si(t,1.6,.6),AR=(-.38,-.20,-.40),AL=(.40,-.16,-.40),Sp=(-.55,-.35,-.66),Tp=(.62,-.30,-.60))),
# the axes go down first; she kneels, and the fire in her goes out
'death':(3.4,keys([(0,S_(),'s'),(.25,S_(z=-.04,y=.10,rz=6,rx=-12,sx=-18,n=-16,nz=0,AR=(-.54,-.04,-.04),AL=(.54,-.06,-.02),FR=(-.10,.22,0),Sp=(-.85,-.1,.1),Tp=(.85,-.1,.1)),'o'),(1.0,S_(z=-.40,y=.02,rz=0,rx=8,sx=14,n=4,nz=0,AR=(-.40,-.24,-.34),AL=(.40,-.24,-.34),FR=(-.02,.28,.05),FL=(.10,-.24,0),pR=46,wR=-10,Sp=(-.72,-.45,-.34),Tp=(.72,-.45,-.34)),'s'),(1.5,S_(z=-.50,y=.02,rz=0,rx=8,sx=18,n=8,nz=0,AR=(-.40,-.22,-.40),AL=(.40,-.22,-.40),FR=(-.02,.34,.08),FL=(.10,-.28,0),pR=62,wR=-10,Sp=(-.84,-.45,-.16),Tp=(.84,-.45,-.16)),'i'),(2.6,S_(z=-.51,y=.02,rz=-2,rx=15,sx=30,n=28,nz=3,AR=(-.38,-.22,-.40),AL=(.38,-.22,-.40),FR=(-.02,.34,.08),FL=(.10,-.28,0),pR=62,wR=-10,Sp=(-.86,-.46,-.10),Tp=(.86,-.46,-.10)),'s'),(3.4,S_(z=-.51,y=.02,rz=-2,rx=16,sx=32,n=34,nz=3,AR=(-.38,-.22,-.40),AL=(.38,-.22,-.40),FR=(-.02,.34,.08),FL=(.10,-.28,0),pR=62,wR=-10,Sp=(-.86,-.46,-.10),Tp=(.86,-.46,-.10)),'l')])),
}
WIND={'idle':1.6,'walk':4.2,'throw':2.2,'cut1':1.4,'cut2':1.4,'plant':.8,'heavy':1.4,'salute':1.6,'stun':.8}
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':1.95,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3],'crack':[n3,n4],'hc':1}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
