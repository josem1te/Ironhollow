"""Build Ser Caspian for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python caspian_build.py <repo root> <out.json>
Reads art/models/caspian-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: warm silver, mask cracks, hair, lily, rapier, torn cloth and
every pose, with planted feet. Then pack with kite_pack.html?m=caspian3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/caspian-';TRIS=9500;K6=1.9/1.904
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
# hip plates ride mostly on the hips, or the lunge would fold them
HX=.30# his arms hang outside this: v2.09 fix, they used to be tied to the hips too
for i,(x,y,z) in enumerate(P):
    if .74<z<1.10 and .13+max(0,(.80-z))<abs(x)<HX:W0[i]*=.45;W0[i,B('Hips')]+=.55
RG=np.zeros((n,3));CV=np.zeros(n);UP=np.zeros(n);FR=np.zeros(n);TL=np.zeros(n)
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.010)] or [kd.find(p)[1]];RG[i]=np.median(HC[ids],0);CV[i]=np.clip(np.mean(conv[ids]),-1,1);m=HN[ids].mean(0);UP[i]=np.clip(m[2],-1,1);FR[i]=-m[1];TL[i]=np.clip(m@np.array([-.25,-.45,.86]),-1,1)
mix3=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
L=RG.mean(1);warm=RG[:,0]-RG[:,2];HZ=1.625
PLATE=[250,244,232];SHADE=[98,100,116];SUIT=[34,32,44];HAIR=[138,152,166];MASK=[255,250,240];SKIN=[196,172,162]
CR=[[(.015,1.86),(.035,1.81),(.010,1.775),(.050,1.745)],[(.035,1.81),(.075,1.80)],[(-.045,1.80),(-.012,1.785),(-.040,1.745)]]# the mask's cracks, seen from the front (x, height)
def crack(x,z):
    o=9
    for q in CR:
        for a,b in zip(q,q[1:]):
            a,b=np.array(a),np.array(b);p=np.array([x,z]);t=np.clip((p-a)@(b-a)/((b-a)@(b-a)),0,1);o=min(o,np.linalg.norm(p-a-t*(b-a)))
    return o
def seg(p,a,b):d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return t,np.linalg.norm(p-a-t*d)
def joint(p):# where the dark under-suit shows between the plates, drawn bold on purpose: collar, waist, elbows, inner legs, knees, ankles
    x,y,z=p;a=abs(x);sd='Left' if x>0 else 'Right'
    if 1.545<z<1.625 and a<.075 and y<.03:return 1
    if 1.075<z<1.225 and a<.115:return 1
    if .70<z<1.06 and a<.070+.03*float(sm(.80,.98,z)):return 1
    t,d=seg(p,J(sd+'Arm'),J(sd+'ForeArm'))
    if .50<t<.98 and d<.075 and a>.21:return 1
    if z<.72:
        k=J(sd+'Leg')
        if .475<z<.520 or z<.165:return 1
        if a<abs(k[0])-.045:return 1
    return 0
C=np.zeros((n,3));kind=[]
hd=W0[:,B('Head')]+W0[:,B('neck')]>.5
for i,(x,y,z) in enumerate(P):
    e=np.clip(CV[i],-1,1);u=UP[i]
    if hd[i] and z>HZ:
        if y>-.030-.0*z and not(z>1.80 and y<-.012 and abs(x)<.07) or abs(x)>.094:k,c='hair',np.array(HAIR)*(.80+.30*max(0,u)+.16*math.sin(x*150+y*40))
        elif warm[i]>.045 and L[i]<.75 and z<1.735:k,c='skin',np.array(SKIN,float)
        else:
            k,c='mask',np.array(MASK)*(.94+.10*max(0,u))
            if crack(x,z)<.0135:c=np.array([70,64,72.])
    elif L[i]<.24 or joint(P[i]):k,c='suit',np.array(SUIT)*(.85+.45*max(0,u)+.25*e)
    else:k,c='plate',mix3(SHADE,PLATE,float(np.clip(.10+.95*max(0,TL[i])+.60*np.clip(e,-.9,.5),0,1)))
    kind.append(k);C[i]=c*(.97+.06*rng.rand())
from collections import Counter
print(Counter(kind))
HS=.26# a bigger head, so the mask reads on a phone
def headup(q):q=np.array(q,float);k=1+HS*float(sm(1.60,1.70,q[2]));return np.array([q[0]*k,.01+(q[1]-.01)*k,1.64+(q[2]-1.64)*k if q[2]>1.64 else q[2]])
TB=26;NK=np.array([0,.035,1.63]);hu0=headup
def headup(q):q=hu0(q);u=float(sm(1.60,1.68,q[2]));return NK+R(-TB*u)@(q-NK)
P=np.array([headup(q) if hd[i] else q for i,q in enumerate(P)])
# ---------- added parts
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.045,-.02,-.075]))
# torn cloth: seven chains round the back of the waist, and two dark ribbons from the shoulders
NA=7;ANG=[rad(a) for a in np.linspace(-84,84,NA)];ZC=[1.06,.78,.48,.17]# angle 0 = straight behind him
def ring(a,z):t=(ZC[0]-z)/(ZC[0]-ZC[-1]);return np.array([math.sin(a)*(.165+.30*t),.03+math.cos(a)*(.125+.24*t)+.16*t*t,z])
CPT=[[ring(a,z) for z in ZC] for a in ANG]+[[np.array([sx*.13,.125,1.50]),np.array([sx*.17,.20,1.27]),np.array([sx*.21,.27,1.03]),np.array([sx*.25,.34,.80])] for sx in(1,-1)];NC=len(CPT);PA=['Hips']*NA+[CH]*2;CBN=[]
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
def strip(u0,wd,ln,off,col,ph,rows=16):# u0 = place round the waist in chains, ln = length in chain links
    v=[];c=[];ws=[];fc=[]
    for r_ in range(rows):
        q_=r_/(rows-1);t=q_*ln;nar=(1-.25*q_)*(1-max(0,(q_-.62)/.38)**1.5*.95)
        for s_ in(-1,-.4,.4,1):
            u=np.clip(u0+wd*.5*s_*nar+.10*math.sin(t*2.2+ph)*q_,0,NA-1.001);k=int(u);f=u-k;p=along(k,t)*(1-f)+along(k+1,t)*f;o=p-np.array([0,.03,p[2]]);o/=max(np.linalg.norm(o),1e-6);v.append(p+o*(off+.012*math.sin(t*4+ph)));ws.append(cw(k,k+1,f,t));c.append(np.array(col)*(.62+.40*float(sm(0,.8,t)))*(.88 if s_ in(-1,1) else 1))
    for r_ in range(rows-1):
        for q in range(3):a=r_*4+q;t_=[[a,a+1,a+4],[a+1,a+5,a+4]];fc+=t_+[z[::-1] for z in t_]
    part('cloth',v,fc,c,ws)
PALE=[206,190,162];DIM=[128,114,100];DARK=[40,37,47]
for u,w_,l_,ph in((.35,.8,2.5,0),(1.25,1.0,2.95,1),(2.2,1.0,2.6,2),(3.1,1.0,3.0,3),(4.0,1.0,2.7,4),(4.9,1.0,2.95,5),(5.7,.8,2.4,6)):strip(u,w_*1.15,l_*.93,-.022,DARK,ph)
for u,w_,l_,ph in((.35,.6,2.3,2),(1.45,.75,2.9,5),(2.55,.7,2.4,1),(3.5,.7,2.95,4),(4.6,.7,2.5,2),(5.6,.6,2.8,5)):strip(u,w_,l_,.020,PALE if ph!=1 and ph!=4 else DIM,ph)
for k,sx in((NA,1),(NA+1,-1)):
    v=[];c=[];ws=[];fc=[]
    for r_ in range(12):
        q_=r_/11;t=q_*2.98;h=.050*(1-.35*q_)*(1-max(0,(q_-.7)/.3)**1.6*.95);p=along(k,t)
        for s_ in(-1,0,1):v.append(p+[h*s_,0,.02*math.sin(t*5)*s_]);ws.append(cw(k,k,0,t));c.append(DARK)
    for r_ in range(11):
        for q in range(2):a=r_*3+q;t_=[[a,a+1,a+3],[a+1,a+4,a+3]];fc+=t_+[z[::-1] for z in t_]
    part('cloth',v,fc,c,ws)
def solid(kind,vf,col,k):v,f=vf;part(kind,v,f,np.tile(np.array(col,float),(len(v),1)),[one_[k]]*len(v))
H_=B('Head')
# swept hair: longer locks over the brow and back, ragged at the nape
for a,b,c,r in(((-.04,-.06,1.885),(-.10,-.075,1.86),(-.135,-.07,1.79),.026),((-.02,-.02,1.90),(-.09,-.01,1.905),(-.15,.02,1.86),.028),((.03,.02,1.905),(.0,.07,1.92),(-.05,.13,1.90),.028),((.05,.05,1.88),(.08,.10,1.86),(.09,.15,1.80),.026),((-.05,.09,1.84),(-.09,.13,1.80),(-.13,.15,1.72),.028),((.0,.11,1.80),(.0,.14,1.74),(-.02,.17,1.66),.028),((-.09,-.02,1.80),(-.112,-.025,1.74),(-.118,-.03,1.68),.018)):
    q=[headup(p) for p in(a,b,c)];solid('body',tube(q,[r*1.2,r,r*.35],5),np.array(HAIR)*(1.12 if a[2]>1.88 else .9),H_)
# the lily on his left shoulder: six petals round a pale light
LC=np.array([.150,-.135,1.485]);ln_=np.array([.35,-.86,.36]);ln_/=np.linalg.norm(ln_);ax=np.cross(ln_,[0,0,1.]);ax/=np.linalg.norm(ax);ay=np.cross(ax,ln_)
for j in range(6):
    a=2*math.pi*j/6+.3;d_=ax*math.cos(a)+ay*math.sin(a);solid('body',tube([LC,LC+d_*.055+ln_*.030,LC+d_*.115+ln_*.012],[.016,.026,.006],5,1.3),[255,252,240] if j%2 else [226,236,226],c_)
solid('lit',tube([LC+ln_*.02,LC+ln_*.055],[.020,.012],5),[120,236,220],c_)
# the rapier: slim blade with a line of light, swept hilt
O_=RW[SWD][:3,3];sp=lambda p:O_+np.array(p,float);BL=1.22
solid('sword',tube([sp([0,0,.13]),sp([0,0,-.05])],[.016,.018]),[58,52,60],SWD);solid('sword',tube([sp([0,0,.12]),sp([0,0,.155]),sp([0,0,.19])],[.016,.032,.010]),[214,206,196],SWD)
solid('sword',tube([sp([-.15,0,-.02]),sp([-.05,0,-.055]),sp([.05,0,-.055]),sp([.13,0,-.10])],[.014,.020,.020,.012]),[226,220,210],SWD)
for y in(-.05,.05):solid('sword',tube([sp([0,0,.12]),sp([.055,y,.06]),sp([.06,y,-.01]),sp([0,y*.6,-.07])],[.009,.012,.012,.012],5),[214,206,196],SWD)
solid('sword',tube([sp([0,0,-.045]),sp([0,0,-.075]),sp([0,0,-.09])],[.030,.058,.02],7),[232,226,216],SWD)
v=[];c=[]
for t in(0,.6,.93,1.):
    z=-.08-BL*t;w_=.026*(1-.35*t) if t<1 else .003
    for x,y,k in((-w_,0,[244,246,248]),(0,-w_*.55,[176,190,200]),(w_,0,[244,246,248]),(0,w_*.55,[176,190,200])):v.append(sp([x,y,z]));c.append(k)
f=[]
for j in range(3):
    for q in range(4):a,b=j*4+q,j*4+(q+1)%4;f+=[[a,a+4,b],[b,a+4,b+4]]
part('sword',v,f,c,[one_[SWD]]*len(v))
solid('lit',tube([sp([0,0,-.10]),sp([0,0,-.08-BL*.80])],[.0215,.017],4),[176,246,240],SWD)
# eyes: cyan slits in the mask
for sx in(1,-1):solid('lit',tube([headup([sx*.022-.004,-.128,1.752]),headup([sx*.064-.004,-.104,1.768])],[.021,.016],5),[60,240,224],H_)
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['body','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))];n3=len(AT)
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
# en garde: sword side forward (rz turns him), feet one behind the other, the free hand held back
ST=dict(z=-.055,rz=30,rx=2,sx=2,n=4,nz=-22,hy=0,AR=(-.17,-.36,-.20),AL=(.27,.17,-.30),FR=(.05,-.20,0),FL=(-.02,.17,0),wR=8,wL=48,Sp=(-.10,-.80,-.52),Sb=(-1,0,0))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def adv(t,d):# his advance: narrow quick steps, sword kept low and still
    f=lambda ph:(lambda u:(-.20+.80*u if u<.5 else .20-.40*(lambda s:s*s*(3-2*s))((u-.5)*2),0 if u<.5 else .10*math.sin((u-.5)*2*math.pi)))((t/d+ph)%1)
    a,b=f(0),f(.5);return a,b
def walk(t,d=.8):
    (ya,za),(yb,zb)=adv(t,d);return S_(z=-.045-.012*math.cos(4*math.pi*t/d),rz=14+4*si(t,d),nz=-12-4*si(t,d),rx=6,sx=3,n=-2,FR=(.05,ya,za),FL=(-.05,yb,zb),wR=6,wL=16,pR=26*za/.1,pL=26*zb/.1,AR=(-.20,-.30-.02*si(t,d),-.24),AL=(.26,.13+.05*si(t,d),-.34),Sp=(-.14,-.74,-.60))
LUN=dict(z=-.27,y=-.20,rz=44,rx=8,sx=4,n=-4,nz=-38,FR=(.06,-.62,0),FL=(-.02,.36,.01),pL=14,wR=4,wL=58)
CL={
'idle':(3.2,lambda t:S_(z=-.055+.008*si(t,3.2),sx=2+1.2*si(t,3.2,-.6),n=4+2*si(t,3.2,-1),AR=(-.17,-.36,-.20+.012*si(t,3.2,-.7)),AL=(.27,.17,-.30+.015*si(t,3.2,-.9)),Sp=(-.10+.03*si(t,3.2,.8),-.80,-.52+.05*si(t,3.2,.3)))),
'walk':(.8,walk),
# a straight thrust: elbow drawn back past his ear, then the whole line driven out
'thrust':(1.1,keys([(0,S_(),'s'),(.36,S_(z=-.10,y=.07,rz=62,sz=10,rx=-3,sx=-4,nz=-62,n=2,AR=(-.10,.13,.10),AL=(.20,-.30,-.02),Sp=(-.04,-1,.05)),'o'),(.46,S_(**{**LUN,'z':-.20,'y':-.14,'FR':(.06,-.48,0),'FL':(-.02,.28,0),'AR':(-.10,-.62,.05),'AL':(.18,.36,-.16),'Sp':(0,-1,-.12)}),'i'),(.66,S_(**{**LUN,'z':-.21,'y':-.15,'FR':(.06,-.48,0),'FL':(-.02,.28,0),'AR':(-.10,-.64,.04),'AL':(.18,.37,-.16),'Sp':(0,-1,-.14)}),'o'),(1.1,S_(),'s')])),
# the second cut of a pair: the blade whipped flat across the front
'cut':(1.1,keys([(0,S_(),'s'),(.36,S_(z=-.08,rz=-14,sz=-22,rx=-2,sx=-2,nz=32,AR=(-.48,.06,.10),AL=(.22,-.30,-.10),Sp=(-.75,.55,.45),Sb=(-.4,-.7,.3)),'o'),(.45,S_(z=-.15,y=-.10,rz=30,sz=12,rx=7,sx=4,nz=-34,AR=(-.16,-.58,-.02),AL=(.24,.24,-.20),FR=(.05,-.36,0),Sp=(-.10,-1,-.18),Sb=(1,0,.1)),'i'),(.60,S_(z=-.15,y=-.10,rz=52,sz=24,rx=7,sx=4,nz=-60,AR=(.20,-.42,-.06),AL=(.14,.34,-.20),FR=(.05,-.36,0),Sp=(.92,-.40,-.10),Sb=(.4,.9,.1)),'o'),(1.1,S_(),'s')])),
# the long lunge: he sinks, and goes in flat behind the point
'lunge':(1.3,keys([(0,S_(),'s'),(.44,S_(z=-.20,y=.12,rz=58,rx=4,sx=4,nz=-56,n=-2,AR=(-.14,.06,-.04),AL=(.18,-.26,.02),FR=(.05,-.12,0),FL=(.0,.22,0),Sp=(-.02,-1,-.05)),'o'),(.55,S_(**LUN,AR=(-.08,-.66,.05),AL=(.14,.42,-.08),Sp=(0,-1,-.10)),'i'),(.90,S_(**LUN,AR=(-.08,-.66,.04),AL=(.14,.42,-.08),Sp=(0,-1,-.12)),'l'),(1.3,S_(),'s')])),
# guard: blade upright across him, daring the strike
'guard':(1.6,keys([(0,S_(),'s'),(.30,S_(z=-.10,y=.03,rz=40,sx=-2,nz=-36,n=2,AR=(-.05,-.38,-.10),AL=(.24,.20,-.16),Sp=(.28,-.22,1),Sb=(-1,-.3,0)),'o'),(1.6,S_(z=-.11,y=.03,rz=41,sx=-2,nz=-37,n=3,AR=(-.05,-.38,-.09),AL=(.24,.20,-.15),Sp=(.30,-.20,1),Sb=(-1,-.3,0)),'s')])),
# the borrowed cross-cut and anything heavy: point raised to the sky, brought straight down
'heavy':(1.5,keys([(0,S_(),'s'),(.55,S_(z=-.01,rz=22,sx=-10,n=-8,nz=-18,AR=(-.18,-.10,.42),AL=(.30,.10,-.10),FR=(.05,-.12,0),Sp=(.02,.12,1),Sb=(-1,0,0)),'o'),(.80,S_(z=.0,rz=22,sx=-12,n=-9,nz=-18,AR=(-.18,-.09,.44),AL=(.31,.10,-.08),FR=(.05,-.12,0),Sp=(.02,.18,1),Sb=(-1,0,0)),'l'),(.92,S_(z=-.22,y=-.14,rz=36,rx=10,sx=8,n=2,nz=-34,AR=(-.10,-.56,-.22),AL=(.20,.34,-.10),FR=(.05,-.46,0),FL=(-.02,.26,0),Sp=(0,-.80,-.62)),'i'),(1.12,S_(z=-.23,y=-.14,rz=36,rx=10,sx=9,n=2,nz=-34,AR=(-.10,-.55,-.24),AL=(.20,.34,-.10),FR=(.05,-.46,0),FL=(-.02,.26,0),Sp=(0,-.76,-.66)),'o'),(1.5,S_(),'s')])),
# he salutes before the fight: hilt to the mask, blade straight up, then a sweep down into guard
'salute':(2.6,keys([(0,S_(z=-.01,rz=8,nz=-6,n=10,AR=(-.24,-.12,-.42),AL=(.27,.02,-.42),FR=(.02,-.02,0),FL=(-.02,.03,0),wL=20,Sp=(-.45,-.75,-.70)),'l'),(.75,S_(z=.0,rz=8,sx=-3,nz=-6,n=4,AR=(-.05,-.30,.06),AL=(.27,.04,-.42),FR=(.02,-.02,0),FL=(-.02,.03,0),wL=20,Sp=(.0,-.06,1)),'s'),(1.55,S_(z=.0,rz=8,sx=-3,nz=-6,n=9,AR=(-.05,-.30,.07),AL=(.27,.04,-.42),FR=(.02,-.02,0),FL=(-.02,.03,0),wL=20,Sp=(.0,-.06,1)),'l'),(1.90,S_(z=-.02,rz=16,nz=-12,AR=(-.46,-.22,-.16),AL=(.27,.10,-.36),FR=(.03,-.10,.03),FL=(-.02,.08,0),wL=34,Sp=(-.75,-.60,-.40)),'o'),(2.6,S_(),'s')])),
'stun':(2.0,lambda t:S_(z=-.16+.01*si(t,1),x=.02*si(t,2),rz=16,rx=10,sx=16,n=20+5*si(t,1,1),nz=-6+10*si(t,2,.6),AR=(-.26,-.18,-.44),AL=(.04,-.24,-.26),FR=(.0,-.16,0),FL=(.04,.14,0),Sp=(-.60,-.70,-.42))),
# he goes down on one knee, sets the point in the ground, and his head bows over the hilt
'death':(3.4,keys([(0,S_(),'s'),(.28,S_(z=-.04,y=.10,rz=10,rx=-7,sx=-14,n=-14,nz=0,AR=(-.42,-.10,.05),AL=(.40,-.06,.0),FR=(.05,-.10,0),FL=(-.02,.26,0),Sp=(-.6,-.3,.3)),'o'),(1.05,S_(z=-.30,y=.0,rz=18,rx=8,sx=14,n=14,nz=-10,AR=(-.12,-.38,.08),AL=(.16,-.24,-.34),FR=(.03,-.26,0),FL=(.0,.24,.05),pL=40,wL=14,Sp=(-.02,-.20,-1)),'s'),(1.50,S_(z=-.475,y=.0,rz=18,rx=6,sx=12,n=16,nz=-10,AR=(-.10,-.40,.0),AL=(.02,-.40,-.06),FR=(.03,-.28,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.10,-.62,-.60)),'i'),(2.6,S_(z=-.49,y=.0,rz=18,rx=10,sx=20,n=34,nz=-8,AR=(-.10,-.40,.02),AL=(.02,-.40,-.05),FR=(.03,-.28,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.10,-.64,-.56)),'s'),(3.4,S_(z=-.49,y=.0,rz=18,rx=11,sx=21,n=38,nz=-8,AR=(-.10,-.40,.02),AL=(.02,-.40,-.05),FR=(.03,-.28,0),FL=(.0,.34,.08),pL=62,wL=8,Sp=(-.10,-.64,-.56)),'l')])),
}
WIND={'idle':.9,'guard':.9,'walk':3.0,'lunge':1.4,'thrust':.8}
LOOP=('idle','walk','stun')
SEG=[(a+b,a+c,r) for a in('Left','Right') for b,c,r in(('UpLeg','Leg',.095),('Leg','Foot',.075))]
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
                        rest=pts[j]-pts[j-1];up=Rm@rest*.4+rest*.6;p+=(new[j-1]+up-p)*(.16 if j==1 else .10)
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
