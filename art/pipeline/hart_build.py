"""Build the Drowned Hart for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python hart_build.py <repo root> <out.json>
Reads art/models/hart-walk.glb (body + skeleton, from hart_rig.py), hart-stag-run.glb (Meshy's gallop) and hart-150k.glb (colours).
Made here: bones for the knight's head and arms, the elk's jaw, the boughs and the cloak; the swinging lamp; the hunting bow; the glow; every pose.
Index ranges: body, then sword (lamp cage, chain, bow: a clean mesh), then bolt (everything that glows), whose vertex colours are codes:
r = the light's own number, g = what it is (0 the elk's eye, .25 the knight's eyes, .5 foxfire, .75 the lamp).
Then pack with kite_pack.html?m=hart3d; always do both, then rename the two files to hart3d_v2.json and hart3d_v2_rp.bin (the names the game loads; use a new number if clip names change)."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/hart-';TRIS=16000;HGT=3.6;CUBE=.040# CUBE must match H3L.vx.size in the game
rad=math.radians
def R(rx=0,ry=0,rz=0):
    a,b,c=map(rad,(rx,ry,rz));X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Z@Y@X
def axrot(k,a):
    k=k/np.linalg.norm(k);K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]);return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
sm=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=f);s=bpy.context.scene
    arm=[o for o in s.objects if o.type=='ARMATURE'];ms=[o for o in s.objects if o.type=='MESH' and (o.find_armature() or not arm)][0];return s,(arm or [None])[0],ms
nrm=lambda M:np.array([[*(np.array(M)[i,:3]),0] for i in range(3)]+[[0,0,0,1]])
def W4(M):# world matrix without scale
    A=np.array(M,float);O=np.eye(4);U,_,V=np.linalg.svd(A[:3,:3]);O[:3,:3]=U@V;O[:3,3]=A[:3,3];return O

# ---------- Meshy's gallop, frame by frame
s,arm,_=load(MOD+'stag-run.glb');A=arm.animation_data.action;RUN=[]
for f in range(int(A.frame_range[0]),int(A.frame_range[1])):
    s.frame_set(f);bpy.context.view_layer.update();RUN.append({b.name:W4(arm.matrix_world@b.matrix) for b in arm.pose.bones})
# ---------- the detailed model, for its colours and ridges
s,_,hi=load(MOD+'150k.glb');me=hi.data;im=[i for i in bpy.data.images if i.size[0]>0][0];w,h=im.size;px=np.empty(w*h*4,'f4');im.pixels.foreach_get(px);px=px.reshape(h,w,4)
n=len(me.vertices);HP=np.array([(hi.matrix_world@v.co)[:] for v in me.vertices]);HN=np.array([(hi.matrix_world.to_3x3()@v.normal).normalized()[:] for v in me.vertices])
lv=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
rgb=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1),:3];HC=np.zeros((n,3));c=np.zeros(n);np.add.at(HC,lv,rgb);np.add.at(c,lv,1);HC/=np.maximum(c,1)[:,None]
ed=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);cen=np.zeros((n,3));cnt=np.zeros(n)
for a,b in ((0,1),(1,0)):np.add.at(cen,ed[:,a],HP[ed[:,b]]);np.add.at(cnt,ed[:,a],1)
conv=np.einsum('ij,ij->i',HP-cen/np.maximum(cnt,1)[:,None],HN)
for _ in range(3):
    t=np.zeros(n);np.add.at(t,ed[:,0],conv[ed[:,1]]);np.add.at(t,ed[:,1],conv[ed[:,0]]);conv=(conv+t/np.maximum(cnt,1))/2
conv/=np.percentile(conv,97)
# ---------- body: thin, weights
s,arm,ms=load(MOD+'walk.glb');arm.animation_data_clear();arm.data.pose_position='REST';bpy.context.view_layer.update()
names=[b.name for b in arm.data.bones];par=[names.index(b.parent.name) if b.parent else -1 for b in arm.data.bones];RW=[W4(arm.matrix_world@b.matrix_local) for b in arm.data.bones]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=min(1,TRIS/len(ms.data.loop_triangles));d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;MW=np.array(ms.matrix_world);P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
GN=[names.index(g.name) for g in ms.vertex_groups];B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3].copy()
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent) if parent else -1);RW.append(M);return len(names)-1
W0=np.zeros((n,len(names)))
for i,v in enumerate(me.vertices):
    for g in v.groups:W0[i,GN[g.group]]+=g.weight
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
kd=KDTree(len(HP));[kd.insert(p,i) for i,p in enumerate(HP)];kd.balance();H0=P[:,2].min();ZT=P[:,2].max();SC=HGT/(ZT-H0);U=CUBE/SC# U: one cube, in the model's own units
P0=P.copy();x_,y_,z_=P.T;ax=np.abs(x_);pk=KDTree(n);[pk.insert(p,i) for i,p in enumerate(P0)];pk.balance()
hb=[B(k) for k in names if k in('neck_05','head','head_01','head_02','jaw','jaw_01','jaw_02') or k[:4]=='ear.'];hw=W0[:,hb].sum(1)
legw=W0[:,[i for i,k in enumerate(names) if any(q in k for q in('Leg','Upr','Lwr','Horse','Foot','Toe'))]].sum(1)
ant=(hw>.5)&(z_>.44)
TR=(z_>.18)&(y_>-.25)|(z_>.25)&(ax>.2)&(hw<.5)# the tree (and the knight's hood)
def seg(p,a,b):d=b-a;t=np.clip((p-a)@d/(d@d),0,1);return np.linalg.norm(p-(a+t[:,None]*d),axis=1),t
# ---------- new bones and what they carry
S0=lambda *a:np.array(a,float)
MAW=bone('maw','neck_05',S0(0,-.52,.262));KN=bone('kn','chest',S0(0,-.075,.235));TK=bone('trk','chest',S0(0,.07,.16))
ARM={}
for sd,sx,el,wr in(('Left',1,(.272,-.205,-.175),(.262,-.285,-.325)),('Right',-1,(-.275,-.225,-.150),(-.300,-.385,-.290))):
    a=bone(sd+'Arm','chest',S0(.250*sx,-.125,.02));b=bone(sd+'ForeArm',sd+'Arm',S0(*el));c=bone(sd+'Hand',sd+'ForeArm',S0(*wr));ARM[sd]=(a,b,c)
BG={}
for sd,sx in(('L',1),('R',-1)):a=bone(f'bg{sd}a','trk',S0(.10*sx,.04,.47));b=bone(f'bg{sd}b',f'bg{sd}a',S0(.46*sx,.04,.58));BG[sd]=(a,b)
FF=bone('flapF','chest',S0(0,-.13,-.27));FM=bone('flapM','spine_04',S0(0,.17,-.27))
LX=(P0[:,0]>.60)&(P0[:,0]<.68)&(P0[:,2]>.45);lp=np.median(P0[LX],0);LAMP=bone('lamp','bgLb',lp);print('lamp hangs at',lp.round(3))
nb=len(names);one=np.eye(nb);W=np.zeros((n,nb));W[:,:W0.shape[1]]=W0
def give(i,m):# hand the share m of each point to bone i
    global W
    W=W*(1-m)[:,None]+one[i]*m[:,None]
give(MAW,sm(.262,.250,z_)*sm(.150,.165,z_)*sm(-.515,-.56,y_)*(ax<.10)*np.clip(hw,0,1))
kn=sm(.222,.262,z_)*sm(.125,.095,ax)*sm(-.002,-.03,y_)*sm(-.262,-.235,y_)*(z_<.47)*(hw<.5);tr=TR&(kn<.02)
give(TK,tr*sm(.16,.30,z_));give(KN,kn)
for sd,sx in(('L',1),('R',-1)):give(BG[sd][0],tr*sm(.09,.24,x_*sx)*sm(.28,.42,z_));give(BG[sd][1],tr*sm(.36,.56,x_*sx)*sm(.28,.42,z_))
aw=np.zeros(n)
for sd,sx in(('Left',1),('Right',-1)):
    a,b,c=ARM[sd];J3=[RW[i][:3,3] for i in(a,b,c)];hd=J3[2]+(J3[2]-J3[1])*.8;d1,t1=seg(P0,J3[0],J3[1]);d2,t2=seg(P0,J3[1],J3[2]);d3,t3=seg(P0,J3[2],hd)
    m=np.minimum(np.minimum(d1,d2),d3*.8);k2=sm(-.02,.02,d1-d2);far=np.clip(k2*sm(-.22,-.27,z_)+sm(-.27,-.31,y_),0,1);m=sm(.092,.070,m)*np.maximum(sm(.200,.226,x_*sx),far*sm(.10,.13,x_*sx))*sm(.055,.0,z_)*(legw<.5);k3=sm(-.015,.015,d2-d3)*k2
    W=W*(1-m)[:,None]+m[:,None]*(one[a]*((1-k2)[:,None])+one[b]*((k2-k3)[:,None])+one[c]*(k3[:,None]));aw+=m
# the scan fused the arms to the ribs: cut the skin that would stretch between them like webbing
Q=P0.copy()
for sd,sx in(('Left',1),('Right',-1)):
    for i in ARM[sd]:Q+=W[:,i][:,None]*S0(.5*sx,-.3,.3)
E3=np.stack([np.linalg.norm(Q[T[:,a]]-Q[T[:,b]],axis=1)/np.maximum(np.linalg.norm(P0[T[:,a]]-P0[T[:,b]],axis=1),1e-6) for a,b in((0,1),(1,2),(2,0))]).max(0)
web=(E3>6)&(P0[T].mean(1)[:,2]<-.06);print('webbing cut',int(web.sum()));T=T[~web]
cl=(z_<-.30)&(z_>-.66)&(legw<.12)&(aw<.05);give(FF,cl*sm(-.30,-.46,z_)*(y_<.03));give(FM,cl*sm(-.30,-.46,z_)*(y_>=.03)*(y_<.33))
print('points carried: jaw',int((W[:,MAW]>.5).sum()),'knight',int((W[:,KN]>.5).sum()),'arms',int((aw>.5).sum()),'boughs',int((W[:,[*BG['L'],*BG['R']]].sum(1)>.5).sum()),'cloak',int(cl.sum()))
# ---------- shape: thin things need two cubes to survive, the two faces must read on a phone
N0=np.array([(ms.matrix_world.to_3x3()@v.normal).normalized()[:] for v in me.vertices])
P=P+N0*(.009*ant+.007*(aw>.5)+.006*(legw>.6)*(z_<-.35)+.004*(W[:,MAW]>.5))[:,None]
HV=J('neck_05');P=HV+(P-HV)*(1+.16*np.clip(hw,0,1))[:,None]
KV=S0(0,-.06,.24);KS=lambda q,m=1.:q+m*((q-KV)*.34+S0(0,-.012,.022));P=P*(1-kn[:,None])+kn[:,None]*KS(P)
# ---------- colours: near-black hide and bark, dark moss, cold iron, grey bone. No red anywhere
C=np.zeros((n,3));rng=np.random.RandomState(7);FUN=np.zeros(n,bool);armr=((aw>.4)|((y_<-.02)&(ax>.10)&(z_<.17)&(z_>-.34)&(legw<.5)&(y_>-.36)))&(hw<.4)
for i,p in enumerate(P0):
    ids=[x[1] for x in kd.find_range(p,.010)] or [kd.find(p)[1]];q=np.median(HC[ids],0);e=float(np.clip(np.mean(conv[ids]),-1,1));up=float(np.clip(HN[ids].mean(0)[2],0,1));l=q.mean();sh=(.52+.60*up)*(1+.55*np.clip(e,-.7,1))*(.93+.14*rng.rand())
    FUN[i]=l>.42 and q[1]-q[2]>.05 and q[1]>=q[0]-.03
    moss=float(sm(-.004,.018,q[1]-q[0]));bone=float(sm(.21,.34,l))*(1-moss)
    base=np.array([58,63,80.]) if armr[i] or kn[i]>.4 else np.array([44,39,36.]) if not TR[i] else np.array([58,50,43.])
    if TR[i] and kn[i]<.4:bone*=.12
    if armr[i] or kn[i]>.4:sh*=.92+.55*max(0,e);bone*=.25
    c=base*sh*(1-moss)+np.array([37,48,29.])*(.50+.80*up)*(.86+.28*rng.rand())*moss;C[i]=c*(1-bone)+np.array([172,163,138.])*(.60+.40*up)*(1+.45*min(0,e))*bone
C[W[:,MAW]>.5]=C[W[:,MAW]>.5]*.4+np.array([165,157,134.])*.6
def near(q,r):return np.linalg.norm(P0-np.array(q),axis=1)<r
C[near((-.066,-.537,.358),.034)]=(9,9,12)# the shattered eye
C[near((.066,-.537,.358),.034)]=(20,22,14);C[near((.012,-.205,.300),.026)]=(8,8,10)# the good eye's socket, the knight's open mouth
C[FUN]=C[FUN]*.3+np.array([120,140,70.])*.7
print('body',len(T),'triangles',n,'points, one cube',round(U,4),'foxfire points',int(FUN.sum()))
XP,XT,XC,XW,XK=[],[],[],[],[]
def part(kind,v,f,c,wt):
    o=n+sum(map(len,XP));XP.append(np.array(v,float));XT.append(np.array(f)+o);XC.append(np.tile(np.array(c,float),(len(v),1)) if np.ndim(c)==1 else np.array(c,float));XK.append(kind);XW.append(np.array(wt) if np.ndim(wt)==2 else np.tile(wt,(len(v),1)))
def tube(pts,rs,a=6,flat=1.):
    pts=np.array(pts,float);v=[];f=[];N=len(pts)
    for i in range(N):
        t=pts[min(N-1,i+1)]-pts[max(0,i-1)];t/=np.linalg.norm(t);o=np.array([0,0,1.])-t*t[2];o=o/np.linalg.norm(o) if np.linalg.norm(o)>.2 else np.array([0,-1.,0]);b=np.cross(t,o)
        for j in range(a):w_=2*math.pi*(j+.5)/a;v.append(pts[i]+rs[i]*(math.cos(w_)*b*flat+math.sin(w_)*o))
    for i in range(N-1):
        for j in range(a):p,q=i*a+j,i*a+(j+1)%a;f+=[[p,q,p+a],[q,q+a,p+a]]
    return v,f
def box(c,h,R3=np.eye(3)):
    v=[np.array(c)+R3@(np.array(h)*[i&1 and 1 or -1,i>>1&1 and 1 or -1,i>>2 and 1 or -1]) for i in range(8)];return v,[[0,2,1],[1,2,3],[4,5,6],[5,7,6],[0,1,4],[1,5,4],[2,6,3],[3,6,7],[0,4,2],[2,4,6],[1,3,5],[3,7,5]]
lit=lambda k,v,f,wt,id_=0:part('lit',v,f,[id_,k,128],wt)
# foxfire: little shelves growing out of the ribs, the arms and the back
got=[]
for i in rng.permutation(np.where(FUN&(hw<.3)&(kn<.1))[0]):
    p=P[i];N=N0[i]*[1,1,.15];N/=max(np.linalg.norm(N),1e-6)
    if any(np.linalg.norm((p-g)*[1,1,1.7])<.030 for g in got) or len(got)>70:continue
    got.append(p);side=np.cross(N,[0,0,1.]);v,f=box(p+N*.010,[.030,.020,.011],np.c_[side,N,[0,0,1.]]);lit(128,v,f,W[i],rng.randint(1,255))
print('foxfire shelves',len(got))
# eyes: one for the elk (the other socket is smashed), two for the knight
i=pk.find([.075,-.545,.360])[1];e=HV+(np.array([.080,-.542,.364])-HV)*1.16;v,f=box(e,[.024,.030,.027]);lit(0,v,f,one[B('neck_05')])
for sx in(-1,1):
    e=KS(np.array([.043*sx,-.186,.345]));v,f=box(e,[.027,.034,.018]);lit(64,v,f,one[KN],3+sx)
# the lamp: an old iron cage on a chain, drawn long and pointed like a chapel spire. Its bone is turned by the game, as a weight on a string
IR=np.array([50,49,58.]);z0=lp[2];Lw=one[LAMP];cx,cy=lp[0],lp[1];CH=.20;LS=1.55
for k in range(6):z=z0-.012-k*CH/6;v,f=box([cx,cy,z],[.015,.006,.018] if k%2 else [.006,.015,.018]);part('iron',v,f,IR*.9,Lw)
zt=z0-CH;ring=lambda r,z,a=6,ph=.5:[np.array([cx+LS*r*math.cos(2*math.pi*(j+ph)/a),cy+LS*r*math.sin(2*math.pi*(j+ph)/a),zt+(z-zt)*LS]) for j in range(a)]
def lathe(prof,c):
    v=[];f=[]
    for r,z in prof:v+=ring(r,z)
    for i in range(len(prof)-1):
        for j in range(6):p,q=i*6+j,i*6+(j+1)%6;f+=[[p,p+6,q],[q,p+6,q+6]]
    part('iron',v,f,c,Lw)
lathe([(.004,zt),(.014,zt-.020),(.018,zt-.045),(.058,zt-.085),(.064,zt-.098),(.050,zt-.104)],IR)
lathe([(.050,zt-.226),(.064,zt-.232),(.058,zt-.246),(.022,zt-.262),(.004,zt-.300)],IR*.9)
for a,b in zip(ring(.051,zt-.102),ring(.051,zt-.228)):v,f=tube([a,b],[.0105,.0105],4);part('iron',v,f,IR*1.05,Lw)
v,f=box([cx,cy,zt-.166*LS],[.046,.046,.076]);lit(191,v,f,Lw)
# her bow: grey ash, caught in the boughs on the other side, its string long broken
bw=np.median(P0[(x_<-.40)&(x_>-.48)&(z_>.48)&(y_<.02)&TR],0) if ((x_<-.40)&(x_>-.48)&(z_>.48)&(y_<.02)&TR).any() else S0(-.44,-.1,.55)
bc=bw+S0(0,-.075,-.02);AX2=np.array([.42,-.10,.90]);AX2/=np.linalg.norm(AX2);BK=np.cross(AX2,[0,-1.,0]);BK/=np.linalg.norm(BK);pt=lambda u:bc+AX2*(.36*u)+BK*(.105*(1-u*u)-.035*abs(u)**6)
us=np.linspace(-1,1,19);v,f=tube([pt(u) for u in us],[.0065+.0085*(1-abs(u))**.6 for u in us],5);part('iron',v,f,np.repeat([np.array([150,134,104.])*(1.05 if abs(u)>.16 else .55) for u in us],5,0),one[BG['R'][0]])
v,f=tube([pt(.97),pt(.9)+S0(.012,-.01,-.09),pt(.8)+S0(.022,-.012,-.22),pt(.7)+S0(.012,-.01,-.34)],[.0035]*4,4);part('iron',v,f,[176,170,150],one[BG['R'][0]]);print('bow at',bc.round(3))
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q==k];AT=T;n0=len(AT);AT=np.r_[AT,np.concatenate(K_('iron'))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_('lit'))];n2=len(AT);assert len(AP)<65536
print('points',len(AP),'triangles',n0,'iron',n1-n0,'light',n2-n1,'bones',nb)
# ---------- poses
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)];LEG={}
for sd in 'LR':
    LEG['F'+sd]=[B('clavicle.'+sd),B('frontUpr.'+sd),B('frontLwr.'+sd),B('frontHorselink.'+sd),B('frontFoot.'+sd)]
    LEG['R'+sd]=[B(f'rearLeg.{sd}_02'),B('rearLwr.'+sd),B('rearHorselink.'+sd),B('rearFoot.'+sd),B(f'rearLeg.{sd}_06')]
root=B('root');SPL=[B(k) for k in('hips','spine2','spine_04','chest')];TAIL=[B(k) for k in('tail1','tail2','tail3','tail4','tail_05')];NK=[B('neck_02'),B('neck1'),B('neck2')];HEAD=B('neck_05')
order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={k:[j for j in order if j==c[0] or c[0] in anc(j)] for k,c in LEG.items()}
# the gallop as turns on top of the resting pose
NM={k:i for i,k in enumerate(names)};GAL=[]
for fr in RUN:
    D={}
    for i in order:
        if names[i] not in fr:continue
        Ri=RW[i][:3,:3];M=fr[names[i]][:3,:3] if par[i]<0 else fr[names[par[i]]][:3,:3].T@fr[names[i]][:3,:3];D[i]=Ri@RL[i][:3,:3].T@M@Ri.T if par[i]>=0 else M@Ri.T
    GAL.append((D,fr[names[root]][:3,3]-RW[root][:3,3]))
def gal(u):# u 0..1 round the gallop
    k=(u%1)*len(GAL);a,b=GAL[int(k)%len(GAL)],GAL[(int(k)+1)%len(GAL)];w=k-int(k);D={}
    for i in a[0]:X,_,V=np.linalg.svd(a[0][i]*(1-w)+b[0][i]*w);D[i]=X@V
    return D,a[1]*(1-w)+b[1]*w
# keys: x y z (move), rx ry rz (whole body), sp sy sz (spine), n nz (neck down / to the side), h hy hz (head), j (jaw, + opens), t tz (tail), kx ky kz (knight's head: + nods down),
# aL aR (arm: out-and-forward swing, raise to the side, twist, elbow, wrist), tr tl (tree leans back / sideways), b (boughs up), bs (boughs swing), cf cm (cloak)
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};ro=np.zeros(3);base=p.get('gal')
    if base is not None:
        q,ro=gal(base);w=g('gw',1)
        for i,M in q.items():D[i]=M
    M=lambda i,Q:D.__setitem__(i,Q@D[i])
    M(root,R(g('rx'),g('ry'),g('rz')))
    for i in SPL:M(i,R(g('sp')/4,g('sy')/4,g('sz')/4))
    for i in NK:M(i,R(g('n')/3,0,g('nz')/3))
    M(HEAD,R(g('h'),g('hy'),g('hz')));D[MAW]=R(g('j'));D[KN]=R(g('kx'),g('ky'),g('kz'));D[TK]=R(g('tr'),g('tl'),0)
    for k,i in enumerate(TAIL):M(i,R(g('t')/5,0,g('tz')*(.10+.05*k)))
    for sd,sx in(('Left',1),('Right',-1)):
        a=p.get('a'+sd[0],(0,0,0,0,0));A,B_,C_=ARM[sd];D[A]=R(-a[0],-a[1]*sx,-a[2]*sx);D[B_]=R(-a[3]);D[C_]=R(-a[4])
    for sd,sx in(('L',1),('R',-1)):D[BG[sd][0]]=R(g('bs')*.5,-g('b')*sx,g('bs')*.35);D[BG[sd][1]]=R(g('bs')*.6,-g('b')*sx*.8,g('bs')*.3)
    D[FF]=R(g('cf'));D[FM]=R(g('cm'))
    def fw(X,only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+ro+(np.array([g('x'),g('y'),g('z')]) if i==root else 0);X[i]=M
            else:X[i]=X[par[i]]@L
        return X
    X=fw({})
    if base is not None:return X
    ik=g('ik',1)
    for k,c in LEG.items():
        tgt=RW[c[3]][:3,3]+np.array(g(k,(0,0,0)));ang=np.zeros(4)
        def setl(a):
            D[c[0]]=axrot(np.array([0,1.,0]),a[3])@axrot(np.array([1.,0,0]),a[0]);D[c[1]]=axrot(np.array([1.,0,0]),a[1]);D[c[2]]=axrot(np.array([1.,0,0]),a[2]);fw(X,c[:4])
        if ik>0:
            for _ in range(26):
                setl(ang);e=tgt-X[c[3]][:3,3]
                if np.linalg.norm(e)<1e-4:break
                Jm=np.zeros((3,4))
                for q in range(4):
                    a=ang.copy();a[q]+=1e-3;setl(a);Jm[:,q]=(X[c[3]][:3,3]-(tgt-e))/1e-3
                st=Jm.T@np.linalg.solve(Jm@Jm.T+2e-4*np.eye(3),e);ang=np.clip(ang+np.clip(st,-.25,.25),-1.5,1.5)
        fk=np.array([*map(rad,g('k'+k,(0,0,0))),0]);ang=ang*ik+fk*(1-ik);setl(ang);i=c[3];have=X[i][:3,:3];want=R(g('p'+k))@RW[i][:3,:3]
        if ik>0:
            dl=want@have.T;an_=math.acos(np.clip((np.trace(dl)-1)/2,-1,1))
            if an_>1e-5:v=np.array([dl[2,1]-dl[1,2],dl[0,2]-dl[2,0],dl[1,0]-dl[0,1]]);Q=axrot(v,an_*ik)@have;Ri=RW[i][:3,:3];D[i]=Ri@(np.linalg.inv(X[par[i]][:3,:3]@RL[i][:3,:3])@Q)@Ri.T
        fw(X,SUB[k])
    return X
FIVE=('aL','aR')
def mix(a,b,u):
    o={}
    for k in set(a)|set(b):
        d0=(0,)*5 if k in FIVE else (0,0,0) if len(k)>1 and k[-2:] in LEG and k[0]!='p' else (1 if k=='ik' else 0);x,y=a.get(k,d0),b.get(k,d0);o[k]=tuple(np.array(x)*(1-u)+np.array(y)*u) if isinstance(d0,tuple) else x*(1-u)+y*u
    return o
E_={'s':lambda u:u*u*(3-2*u),'i':lambda u:u*u,'o':lambda u:1-(1-u)**2,'l':lambda u:u}
def keys(K):
    def f(t):
        for (a,p,_),(b,q,e) in zip(K,K[1:]):
            if t<=b:return mix(p,q,E_[e]((t-a)/(b-a)))
        return K[-1][1]
    return f
# asleep in phase 1, the knight hangs on the elk's neck; awake (AW) he sits up, looks out and reaches
ST=dict(z=-.010,n=2,h=2,j=2,nz=-9,hz=-3,FL=(.01,-.03,0),FR=(-.01,.05,0),RL=(.02,.04,0),RR=(-.02,-.05,0),kx=20,ky=8,aL=(0,2,0,0,0),aR=(0,2,0,0,0))
S_=lambda **k:{**ST,**k}
AWK=dict(kx=-10,ky=0,kz=8,aL=(38,16,0,34,10),aR=(30,18,0,26,10),nz=-13,n=6)
si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
LIE=dict(z=-.545,rx=0,ik=0,kFL=(6,-86,164),kFR=(-4,-74,160),kRL=(4,34,-122),kRR=(-4,38,-126),n=66,nz=26,h=-26,hz=16,hy=6,j=-3,kx=38,ky=14,aL=(-6,0,0,0,0),aR=(-10,0,0,-12,0),b=-5,t=6,cf=0,cm=0)
WT,WA,WD=1.45,.150,.66
def walk(t):
    o=dict(ST);u0=t/WT
    for k,ph in(('RL',0),('FL',.25),('RR',.5),('FR',.75)):
        u=(u0+ph)%1
        if u<WD:y,z=-WA+2*WA*u/WD,0
        else:v=(u-WD)/(1-WD);e=v*v*(3-2*v);y,z=WA-2*WA*e,.10*math.sin(math.pi*v)
        o[k]=(.012 if k[1]=='L' else -.012,y,z);o['p'+k]=30*math.sin(math.pi*max(0,(u-WD)/(1-WD)))
    o.update(z=-.030+.012*si(t,WT/2),ry=2.4*si(t,WT,.6),rz=2*si(t,WT),sz=-4*si(t,WT,.3),n=4+4*si(t,WT/2,1),h=1-3*si(t,WT/2,.4),nz=-9+3*si(t,WT,.8),tz=10*si(t,WT,-.8),kx=20+4*si(t,WT/2,.2),ky=8+5*si(t,WT,.2),aL=(7*si(t,WT,.4),2,0,5,0),aR=(-7*si(t,WT,.4),2,0,5,0),tl=1.6*si(t,WT,.2),b=1.8*si(t,WT/2,-.6),bs=1.5*si(t,WT,-.4),cf=6*si(t,WT,1),cm=5*si(t,WT,0));return o
RT_=.62
def run(t,**k):
    u=t/RT_;o=dict(gal=u,n=8,h=0,nz=-6,kx=8+10*si(t,RT_,.8),ky=6,aL=(26+16*si(t,RT_,.4),14,0,24,0),aR=(22+16*si(t,RT_,1.2),14,0,24,0),b=5*si(t,RT_,-.6),tr=5+3*si(t,RT_,-.3),bs=3*si(t,RT_,.4),cf=24+8*si(t,RT_),cm=20+8*si(t,RT_,1),j=5);o.update(k);return o
CL={
'idle':(3.6,lambda t:S_(z=-.010+.005*si(t,3.6),n=2+2*si(t,3.6,-.6),h=2-1.5*si(t,3.6,-1),tz=7*si(t,3.6),kx=20+4*si(t,3.6,-1.2),b=1.2*si(t,3.6,-.6),bs=1.2*si(t,3.6,.8),j=2+1.5*si(t,3.6,-.4),aL=(2*si(t,3.6,.4),2,0,0,0),aR=(2*si(t,3.6,1.4),2,0,3,0),cf=2*si(t,3.6),cm=2*si(t,3.6,1))),
'awake':(2.4,lambda t:S_(**{**AWK,'z':-.02+.006*si(t,2.4),'kx':-10+5*si(t,2.4,.5),'ky':9*si(t,2.4,1.1),'aL':(42+9*si(t,2.4,.4),18,0,34+10*si(t,1.2),14*si(t,1.2,1)),'aR':(34+9*si(t,2.4,1.7),20,0,28+10*si(t,1.2,2),14*si(t,1.2,3)),'b':3+2*si(t,2.4,-.6),'bs':1.5*si(t,2.4,.8),'n':6+2*si(t,2.4,-.6),'j':6+3*si(t,2.4),'tz':10*si(t,2.4)})),
'rest':(4.8,lambda t:{**LIE,'z':-.545+.006*si(t,4.8),'n':66+1.2*si(t,4.8,-.5),'kx':38+2*si(t,4.8,-.8),'b':-5+.8*si(t,4.8,-.6)}),
'wake':(4.2,keys([(0,dict(LIE),'s'),(.55,{**LIE,'n':58,'h':-20,'kx':30,'j':2},'s'),(1.05,{**LIE,'n':10,'nz':6,'h':-4,'hz':0,'hy':0,'j':6,'z':-.53,'kx':20,'b':2,'tr':3},'o'),(1.35,{**LIE,'n':4,'nz':0,'h':0,'hz':0,'hy':0,'j':4,'z':-.52,'kx':20,'b':3,'tr':3},'s'),(2.15,S_(z=-.16,rx=7,n=26,h=-10,kx=26,b=-4,tr=-5,RL=(.03,.02,0),RR=(-.03,-.03,0)),'s'),(2.65,S_(z=.01,rx=-3,n=-12,h=8,j=4,b=5,tr=4),'s'),(3.0,S_(z=.0,rx=-3,n=-22,h=-4,j=20,kx=-18,ky=0,aL=(46,34,0,20,20),aR=(40,36,0,20,20),b=9,tr=4),'o'),(3.6,S_(z=.0,rx=-3,n=-23,h=-4,j=22,kx=-20,ky=0,aL=(48,36,0,22,20),aR=(42,38,0,22,20),b=10,tr=4),'l'),(4.2,S_(),'s')])),
'walk':(WT,walk),
'run':(RT_,run),
'charge':(RT_,lambda t:run(t,n=44+3*si(t,RT_),h=-24,nz=0,j=2,aL=(58+10*si(t,RT_,.4),10,0,30,0),aR=(52+10*si(t,RT_,1.2),10,0,30,0),kx=-14)),
'hook':(1.7,keys([(0,S_(),'s'),(.50,S_(z=-.05,rz=-12,sz=-12,nz=-46,hz=-14,n=30,h=-8,hy=-10,tl=-5,b=4,bs=-7,kx=10,ky=-12),'o'),(.62,S_(z=-.055,rz=-13,sz=-13,nz=-50,hz=-15,n=32,h=-8,hy=-10,tl=-6,b=4,bs=-8,kx=10,ky=-12),'l'),(.78,S_(z=-.06,y=-.06,rz=8,sz=8,nz=26,hz=12,n=36,h=-14,hy=8,tl=5,b=-3,bs=9,FR=(-.02,-.14,0)),'i'),(.94,S_(z=-.05,y=-.06,rz=15,sz=14,nz=48,hz=16,n=26,h=-6,hy=12,tl=7,b=-2,bs=8,FR=(-.02,-.14,0)),'o'),(1.7,S_(),'s')])),
'rear':(2.0,keys([(0,S_(),'s'),(.25,S_(z=-.08,y=.03,rx=3,n=12),'s'),(.85,S_(y=.12,z=.10,rx=-34,n=-8,h=22,j=16,kx=-10,aL=(70,24,0,10,20),aR=(62,26,0,10,20),tr=8,b=7,FL=(.02,-.14,.50),FR=(-.02,-.04,.40),pFL=62,pFR=58,RL=(.03,.05,0),RR=(-.03,.0,0),cf=26,cm=16),'o'),(1.02,S_(y=.12,z=.105,rx=-36,n=-10,h=22,j=17,kx=-12,aL=(72,26,0,10,20),aR=(64,28,0,10,20),tr=9,b=8,FL=(.02,-.16,.52),FR=(-.02,-.06,.42),pFL=64,pFR=60,RL=(.03,.05,0),RR=(-.03,.0,0),cf=28,cm=17),'l'),(1.16,S_(y=-.03,z=-.09,rx=6,n=20,h=-8,j=4,kx=24,tr=-6,b=-8,FL=(.03,-.13,0),FR=(-.03,-.10,0)),'i'),(1.4,S_(y=-.02,z=-.08,rx=4,n=12,h=-4,kx=20,tr=-2,b=-3,FL=(.03,-.13,0),FR=(-.03,-.10,0)),'o'),(2.0,S_(),'s')])),
'uproot':(2.4,keys([(0,S_(),'s'),(.50,S_(z=-.13,y=-.03,rx=9,n=58,h=-26,nz=0,hz=0,j=0,kx=20,tr=-5,b=-3,FL=(.05,-.16,0),FR=(-.05,-.06,0)),'s'),(.95,S_(z=-.15,y=-.02,rx=10,n=60,h=-24,nz=6,hz=5,hy=8,kx=16,tr=-6,b=-4,FL=(.05,-.16,0),FR=(-.05,-.06,0)),'s'),(1.08,S_(z=-.15,y=.0,rx=9,n=57,h=-24,nz=-6,hz=-5,hy=-8,kx=16,tr=-6,b=-4,FL=(.05,-.16,0),FR=(-.05,-.06,0)),'s'),(1.38,S_(y=.06,z=.03,rx=-13,n=-26,h=20,nz=0,hz=0,j=12,kx=-12,aL=(50,20,0,20,0),aR=(44,20,0,20,0),tr=8,b=9,FL=(.05,-.12,.10),FR=(-.05,-.02,.03),pFL=24),'i'),(1.70,S_(y=.05,z=.02,rx=-10,n=-30,h=18,nz=0,hz=0,j=14,kx=-12,aL=(50,20,0,20,0),aR=(44,20,0,20,0),tr=4,b=4,FL=(.05,-.12,.05),FR=(-.05,-.02,0),pFL=14),'o'),(2.4,S_(),'s')])),
'grab':(1.8,keys([(0,S_(),'s'),(.50,S_(y=.08,z=-.03,rx=-5,n=-20,h=14,nz=-24,kx=-20,ky=0,aL=(-34,46,0,34,30),aR=(-34,46,0,34,30),tr=5,b=5),'o'),(.64,S_(y=.09,z=-.035,rx=-6,n=-22,h=14,nz=-26,kx=-22,ky=0,aL=(-38,50,0,36,30),aR=(-38,50,0,36,30),tr=6,b=5),'l'),(.78,S_(y=-.13,z=-.08,rx=7,n=4,h=0,nz=-34,hz=-14,j=8,kx=-6,ky=0,aL=(74,2,-22,14,-20),aR=(66,2,-22,10,-20),tr=-5,b=-4,FL=(.02,-.16,0),FR=(-.02,-.12,0)),'i'),(1.10,S_(y=-.12,z=-.08,rx=6,n=4,h=0,nz=-32,hz=-12,j=6,kx=2,ky=4,aL=(66,0,-30,52,20),aR=(60,0,-30,50,20),tr=-3,b=-2,FL=(.02,-.16,0),FR=(-.02,-.12,0)),'o'),(1.8,S_(),'s')])),
'scream':(2.8,keys([(0,S_(),'s'),(.45,S_(z=-.07,rx=4,n=34,h=-8,kx=44,ky=0,aL=(-10,0,0,0,0),aR=(-10,0,0,0,0),b=-7,tr=-3),'s'),(.80,S_(z=.0,rx=-6,n=22,nz=-40,h=0,j=14,kx=-34,ky=0,aL=(40,62,0,12,30),aR=(34,64,0,12,30),b=13,tr=7),'o'),(1.9,S_(z=.0,rx=-6,n=22,nz=-42,h=0,j=17,kx=-38,ky=4,aL=(44,66,0,14,34),aR=(38,68,0,14,34),b=14,tr=8),'l'),(2.8,S_(),'s')])),
'stun':(2.6,lambda t:S_(z=-.15+.010*si(t,1.3),x=.018*si(t,2.6),rx=7,ry=4*si(t,2.6),n=48+4*si(t,1.3,1),h=-10,hz=10*si(t,2.6,.6),nz=9*si(t,2.6),j=6+3*si(t,1.3),kx=36,ky=10*si(t,2.6,.4),aL=(-4+5*si(t,1.3),0,0,0,0),aR=(-4+5*si(t,1.3,1),0,0,0,0),tr=-5,tl=3*si(t,2.6,.5),b=-8+2*si(t,1.3),FL=(.06,-.10,0),FR=(-.06,.02,0),RL=(.05,.05,0),RR=(-.05,-.03,0))),
# he doesn't fall: he looks up, folds his legs, lies down where he once lay, and the light goes out of him
'death':(6.4,keys([(0,S_(),'s'),(.5,S_(z=-.05,y=.05,rx=-4,n=-24,h=2,j=18,kx=-26,aL=(30,40,0,16,20),aR=(26,42,0,16,20),b=8,tr=5),'o'),(1.3,S_(z=-.03,y=.03,rx=-2,n=-18,h=6,j=6,kx=-14,aL=(20,14,0,10,0),aR=(16,14,0,10,0),b=3,tr=2),'s'),(2.2,S_(z=-.20,y=-.02,rx=9,n=20,h=-4,j=2,kx=20,b=-2,tr=-4,FL=(.03,-.05,0),FR=(-.03,.0,0)),'s'),(3.3,{**LIE,'n':30,'nz':8,'h':-6,'hz':4,'hy':0,'j':1,'kx':26},'s'),(4.7,dict(LIE),'s'),(6.4,{**LIE,'z':-.55,'n':67,'kx':42,'aL':(-14,0,0,-6,0),'aR':(-14,0,0,-14,0),'b':-8},'s')])),
}
# the same move the other way round (only what it adds to the standing pose is mirrored, so it still starts and ends in it)
def mir(p):
    o=dict(p)
    for k in('x','ry','rz','sy','sz','nz','hy','hz','tz','tl','ky','kz'):
        if k in p:o[k]=2*ST.get(k,0)-p[k]
    for a,b in(('FL','FR'),('RL','RR')):
        d=lambda k:np.array(p.get(k,(0,0,0)),float)-np.array(ST.get(k,(0,0,0)));da,db=d(a),d(b);f=np.array([-1,1,1]);o[a]=tuple(np.array(ST[a])+db*f);o[b]=tuple(np.array(ST[b])+da*f)
    return o
CL['hook2']=(1.7,lambda t,f=CL['hook'][1]:mir(f(t)))
# throwing what he carries: head and shoulders go back, then everything snaps forward and down (it leaves him at .86)
CL['toss']=(1.6,keys([(0,S_(),'s'),(.52,S_(y=.10,z=.02,rx=-14,n=-30,h=16,nz=0,hz=0,j=8,kx=-8,aL=(40,20,0,16,10),aR=(34,22,0,16,10),tr=8,b=7,FL=(.03,-.06,.04),FR=(-.03,.02,0),pFL=12),'o'),(.68,S_(y=.11,z=.02,rx=-16,n=-33,h=17,nz=0,hz=0,j=9,kx=-10,aL=(42,22,0,16,10),aR=(36,24,0,16,10),tr=9,b=8,FL=(.03,-.06,.05),FR=(-.03,.02,0),pFL=14),'l'),(.86,S_(y=-.12,z=-.08,rx=9,n=30,h=-14,nz=0,hz=0,j=5,kx=22,aL=(60,8,0,6,0),aR=(56,8,0,6,0),tr=-7,b=-8,FL=(.03,-.18,0),FR=(-.03,-.10,0)),'i'),(1.08,S_(y=-.11,z=-.08,rx=8,n=36,h=-14,nz=0,hz=0,j=4,kx=24,aL=(30,4,0,6,0),aR=(28,4,0,6,0),tr=-4,b=-4,FL=(.03,-.18,0),FR=(-.03,-.10,0)),'o'),(1.6,S_(),'s')]))
# ---------- everything into the game's space (y up, facing +z), feet on the ground
oy=.12;gx=0.
AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
def G(M):
    O=np.eye(4);O[:3,:3]=AX@M[:3,:3];q=M[:3,3];O[:3,3]=np.array([q[0]-gx,q[2]-H0,-(q[1]-oy)])*SC;return O
def quat(M):
    m=M;t=np.trace(m)
    if t>0:s=math.sqrt(t+1)*2;q=[(m[2,1]-m[1,2])/s,(m[0,2]-m[2,0])/s,(m[1,0]-m[0,1])/s,s/4]
    else:
        i=int(np.argmax(np.diag(m)));j,k=(i+1)%3,(i+2)%3;s=math.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2;q=[0]*4;q[i]=s/4;q[j]=(m[j,i]+m[i,j])/s;q[k]=(m[k,i]+m[i,k])/s;q[3]=(m[k,j]-m[j,k])/s
    q=np.array(q);return q/np.linalg.norm(q)
AP=np.c_[(AP[:,0]-gx)*SC,(AP[:,2]-H0)*SC,-(AP[:,1]-oy)*SC]
# bones in parent-first order, one root
perm=order;at={o:i for i,o in enumerate(perm)};g0=[G(RW[o]) for o in perm];pr=[at[par[o]] if par[o]>=0 else -1 for o in perm];assert pr.count(-1)==1
loc=lambda X:[X[i] if pr[i]<0 else np.linalg.inv(X[pr[i]])@X[i] for i in range(nb)]
bones=[{'n':names[o],'p':pr[i],'lp':l[:3,3].tolist(),'lq':quat(l[:3,:3]).tolist(),'ls':[1,1,1]} for i,(o,l) in enumerate(zip(perm,loc(g0)))]
clips=[]
def clip(nm,dur,fn):
    nf=round(dur*30)+1;Q=np.zeros((nf,nb,4));H_=np.zeros((nf,3));lo=[]
    for f in range(nf):
        X=fn(min(dur,f/30));L=loc([G(X[o]) for o in perm])
        for b in range(nb):
            q=quat(L[b][:3,:3])
            if f and q@Q[f-1,b]<0:q=-q
            Q[f,b]=q
        H_[f]=L[perm.index(root)][:3,3]
        sk=np.array([G(X[i])@np.linalg.inv(G(RW[i])) for i in range(nb)]);v=np.einsum('nb,bij,nj->ni',AW[::5],sk,np.c_[AP,np.ones(len(AP))][::5]);lo.append(v[:len(P)//5,1].min())
    clips.append(({'n':nm,'d':dur,'nf':nf,'yaw':0},np.round(Q*32767).astype('<i2'),H_.astype('<f4')));print(f'{nm:7} {dur:.2f}s {nf} frames, lowest point {min(lo):.2f} to {max(lo):.2f}')
assert perm[0]==root
for k,(d_,f_) in CL.items():clip(k,d_,lambda t,f_=f_:pose(f_(t)))
# ---------- write
o4=np.argsort(-AW[:,perm],axis=1)[:,:4];w4=np.take_along_axis(AW[:,perm],o4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1);o4=np.where(wi>0,o4,0)
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':HGT,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n0,n1],'bolt':[n1,n2]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')

