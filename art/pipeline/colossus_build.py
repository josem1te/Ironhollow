"""Build the Magma Colossus for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python colossus_build.py <repo root> <out.json> [preview.npz]
Reads art/models/colossus-{walk,run}.glb (Meshy's two-legged rig) and -150k.glb (colours). Meshy's model is one solid piece that bends like rubber,
so this makes the barrel, hood and pipes one stiff body, gives the shoulder plates, mask, apron, fingers, furnace door and hammer bones of their own,
cuts the old window out and hangs a clean one on a hinge, poses every attack with the feet planted, and simulates the apron and hammer into each clip.
Then pack with kite_pack.html?m=colossus3d. Shares its method with demon_build.py."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/colossus-';TRIS=11500;HGT=3.0;S0=3.0/1.9;Z0=.95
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
def W4(M):# world matrix without scale, in the sculpt's own units (feet at -.95, horns at +.95, facing -y)
    A=np.array(M,float);O=np.eye(4);U,_,V=np.linalg.svd(A[:3,:3]);O[:3,:3]=U@V;O[:3,3]=A[:3,3]/S0-[0,0,Z0];return O
rng=np.random.RandomState(7)
# ---------- colours from the detailed model
s,_,hi=load(MOD+'150k.glb');me=hi.data;im=[i for i in bpy.data.images if i.size[0]>0][0];w,h=im.size;px=np.empty(w*h*4,'f4');im.pixels.foreach_get(px);px=px.reshape(h,w,4)
n=len(me.vertices);HP=np.array([(hi.matrix_world@v.co)[:] for v in me.vertices]);HN=np.empty(n*3);me.vertices.foreach_get('normal',HN);HN=HN.reshape(-1,3)
HN=np.array([(hi.matrix_world.to_3x3()@v.normal).normalized()[:] for v in me.vertices])
lv=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
lum=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1),:3].mean(1);HL=np.zeros(n);c=np.zeros(n);np.add.at(HL,lv,lum);np.add.at(c,lv,1);HL/=np.maximum(c,1)
ed=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);cen=np.zeros((n,3));cnt=np.zeros(n)
for a,b in ((0,1),(1,0)):np.add.at(cen,ed[:,a],HP[ed[:,b]]);np.add.at(cnt,ed[:,a],1)
conv=np.einsum('ij,ij->i',HP-cen/np.maximum(cnt,1)[:,None],HN)
for _ in range(3):
    t=np.zeros(n);np.add.at(t,ed[:,0],conv[ed[:,1]]);np.add.at(t,ed[:,1],conv[ed[:,0]]);conv=(conv+t/np.maximum(cnt,1))/2
conv/=np.percentile(conv,97);kd=KDTree(n);[kd.insert(p,i) for i,p in enumerate(HP)];kd.balance()
# ---------- body: thin, sort into parts
s,arm,ms=load(MOD+'walk.glb');s.frame_set(0);arm.data.pose_position='REST';bpy.context.view_layer.update()
names=[b.name for b in arm.data.bones];par=[names.index(b.parent.name) if b.parent else -1 for b in arm.data.bones];RW=[W4(arm.matrix_world@b.matrix_local) for b in arm.data.bones]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
# the window opening: a pointed arch
ARC=lambda z:np.where(z<-.05,.165,np.sqrt(np.maximum(.1807**2-np.maximum(z+.05,0)**2,0))-.0157)
inarch=lambda x,z,m=0:(np.abs(x)<ARC(np.asarray(z)+m)-m)&(np.asarray(z)>-.315+m)&(np.asarray(z)<.13-m)
import bmesh
MW=np.array(ms.matrix_world);bm=bmesh.new();bm.from_mesh(ms.data);kill=[]
for f in bm.faces:
    c=(MW@np.array([*f.calc_center_median(),1]))[:3]/S0-[0,0,Z0]
    if c[1]<-.305 and c[1]>-.42 and inarch(c[0],c[2],.004):kill.append(f)
print('old window faces cut',len(kill));bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(ms.data);bm.free()
ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=TRIS/len(ms.data.loop_triangles);d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices])/S0-[0,0,Z0];me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3]
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent));RW.append(M);return len(names)-1
CH='Spine01';c_=B(CH);W0=np.zeros((n,24));GN=[B(g.name) for g in ms.vertex_groups]
for i,v in enumerate(me.vertices):
    for g in v.groups:W0[i,GN[g.group]]+=g.weight
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
LU=np.zeros(n);CV=np.zeros(n);UP=np.zeros(n);NR=np.zeros((n,3))
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.013)] or [kd.find(p)[1]];LU[i]=np.median(HL[ids]);CV[i]=np.clip(np.mean(conv[ids]),0,1);NR[i]=HN[ids].mean(0);UP[i]=np.clip(NR[i,2],0,1)
X_,Y_,Z_=P.T;ax_=np.abs(X_);sg_=np.sign(X_)
aw=sum(W0[:,B(a+b)] for a in('Left','Right') for b in('Arm','ForeArm','Hand'))
BX=np.interp(Z_,[-.42,-.3,-.2,-.1,0,.1,.2],[.40,.385,.405,.42,.402,.36,.34])
arms=(ax_>BX-.03)&(Z_<.22)&(aw>.35)&~((ax_<BX+.035)&(NR[:,0]*sg_>.25)&(Z_<.12)&(Y_>-.2))
arms|=(ax_>.47)&(Z_<.12)&(Z_>-.62)|(ax_>.56)&(Z_<=-.62)
arms&=~((Z_<-.66)&(ax_<.545))
pipe=(Z_>.40)&(Y_>.05)&(ax_>.13)&((Z_>.62)|(ax_<.32))&~((ax_>.32)&(Z_<.74))
pad=~arms&~pipe&(ax_>.285)&(Z_>.12)
mask=(ax_<.099)&(Z_>.238)&(Z_<.585)&(Y_<-.215)&~((Z_>.52)&(Y_<-.36)&(ax_>.05))&~((Z_>.56)&(Y_<-.33))
apF=(ax_<.285)&(Z_<-.425)&(Y_<np.where(ax_>.19,-.112,-.095));apB=(ax_<.295)&(Z_<-.41)&(Y_>.213)&((Z_<-.46)|(Y_>.23))
legs=(Z_<-.41)&~arms&~apF&~apB
E_d=np.unique(np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1),axis=0)
cl=np.full(n,'body',object);cl[legs]='leg';cl[pipe]='pipe';cl[pad]='pad';cl[mask]='mask';cl[apF]='apF';cl[apB]='apB';cl[arms]='arm'
for _ in range(2):# loose flecks join their neighbours
    for k in('arm','pad','mask','apF','apB'):
        m=(cl==k).astype(float);a=np.zeros(n);q=np.zeros(n);np.add.at(a,E_d[:,0],m[E_d[:,1]]);np.add.at(a,E_d[:,1],m[E_d[:,0]]);np.add.at(q,E_d[:,0],1);np.add.at(q,E_d[:,1],1);f=a/np.maximum(q,1)
        cl[(f>.78)&(cl!=k)]=k
print({k:int((cl==k).sum()) for k in sorted(set(cl))},'triangles',len(T))
P0=P.copy()
# ---------- reshaped for the game's camera, which looks down at about 46 degrees: the mask comes forward and grows, the furnace gets deeper
MC=np.array([0,-.30,.39])
for i in range(n):
    if cl[i]=='mask':P[i]=MC+(P[i]-MC)*[1.12,1.1,1.10]+[0,-.045,0]
TK=.36# the furnace front leans back, so the window faces up toward the camera
def belly(y,z,w=1):return (np.interp(z,[-.47,-.36,.13,.24,.62,.80],[0,-.36*TK,.13*TK,.07,.07,0]))*w
fr_=sm(.12,-.20,P0[:,1])*np.isin(cl,['body','mask']);P[:,1]+=belly(P0[:,1],P0[:,2])*fr_
cav=inarch(P0[:,0],P0[:,2],-.012)&(P0[:,1]>-.30)&(P0[:,1]<-.24);P[cav,1]+=.24
incav=inarch(P0[:,0],P0[:,2],-.012)&(P0[:,1]>-.345)&(P0[:,1]<-.24)
# ---------- new bones
MK=bone('mask',CH,np.array([0,-.29,.37]))
hands={}
for sd,sx in (('Left',1),('Right',-1)):
    hands[sd]=[bone(sd+'HandF',sd+'Hand',np.array([sx*.735,-.10,-.565])),bone(sd+'HandG',sd+'HandF',np.array([sx*.75,-.11,-.690])),bone(sd+'HandT',sd+'Hand',np.array([sx*.60,-.09,-.500]))]
HJ=np.array([-.176,-.372,.0]);DOOR=bone('door',CH,HJ)
CHN=[('F',(.12,-.19)),('F',(-.12,-.19)),('B',(.13,.27)),('B',(-.13,.27))];ZC=[-.41,-.55,-.76];CBN=[]
for i,(_,(x,y)) in enumerate(CHN):a=bone(f'C{i}a','Hips',np.array([x,y,ZC[0]]));b=bone(f'C{i}b',f'C{i}a',np.array([x,y*.97,ZC[1]]));CBN.append([a,b])
HMP=[np.array([-.300,-.315,-.375]),np.array([-.300,-.315,-.60])];HAM=bone('hammer','Hips',HMP[0])
nb=len(names);W=np.zeros((n,nb))
# ---------- weights
for i in range(n):
    x,y,z=P0[i];sd='Left' if x>0 else 'Right';k=cl[i];X=abs(x);hip=float(sm(-.30,-.41,z))
    if k in('body','pipe'):W[i,c_]=1-hip;W[i,B('Hips')]=hip
    elif k=='mask':W[i,MK]=1
    elif k=='pad':u=float(sm(.27,.34,X));v=.30*float(sm(.36,.60,X))*u;W[i,c_]=1-u;W[i,B(sd+'Shoulder')]=u-v;W[i,B(sd+'Arm')]=v
    elif k=='arm':
        u=float(sm(.02,-.09,z));v=float(sm(-.385,-.435,z));W[i,B(sd+'Arm')]=1-u;W[i,B(sd+'ForeArm')]=u*(1-v);W[i,B(sd+'Hand')]=u*v
        if v>.9:
            F,G_,Th=hands[sd]
            if X<.615 and z<-.485 and z>-.70:m=float(sm(-.485,-.53,z));W[i]*=1-m;W[i,Th]=m
            else:m=float(sm(-.535,-.595,z));g=float(sm(-.665,-.715,z));W[i]*=1-m;W[i,F]=m*(1-g);W[i,G_]=m*g
    elif k in('apF','apB'):
        r=float(sm(-.415,-.47,z));q=float(sm(-.52,-.60,z));s2=float(sm(-.13,.13,x));o=0 if k=='apF' else 2;W[i,B('Hips')]=1-r
        for c,f in((o,s2),(o+1,1-s2)):W[i,CBN[c][0]]+=r*f*(1-q);W[i,CBN[c][1]]+=r*f*q
    else:
        L=[B(sd+q) for q in('UpLeg','Leg','Foot','ToeBase')];a=float(sm(-.41,-.52,z))*float(sm(.02,.12,X));b=float(sm(-.555,-.625,z));c=float(sm(-.765,-.825,z));t=float(sm(-.09,-.13,y))*c
        W[i,B('Hips')]=1-a;W[i,L[0]]=a*(1-b);W[i,L[1]]=a*b*(1-c);W[i,L[2]]=a*b*(c-t if c>t else 0);W[i,L[3]]=a*b*min(c,t)
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
fix=np.isin(cl,['leg','pad'])
for _ in range(3):
    a=np.zeros_like(W);k=np.zeros(n);np.add.at(a,E_d[:,0],W[E_d[:,1]]);np.add.at(a,E_d[:,1],W[E_d[:,0]]);np.add.at(k,E_d[:,0],1);np.add.at(k,E_d[:,1],1);W=np.where(fix[:,None],W*.5+.5*a/np.maximum(k,1)[:,None],W)
# ---------- colours: blackened iron, pale ash on top, a black apron, heat round the furnace
C=np.zeros((n,3));mix3=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
for i in range(n):
    x,y,z=P0[i];nz=rng.rand();e,u=CV[i],UP[i];k=cl[i];lo=float(sm(-.95,-.3,z))
    ash=float(sm(.22,.42,LU[i]))*float(sm(.30,.55,z))
    c=np.array([33,30,36])*(.72+.34*lo)*(.94+.12*nz)+np.array([58,54,62])*(.45*e*e+.14*u)
    if k=='arm':c=(np.array([29,24,27])*(.94+.12*nz)+np.array([34,30,32])*u if z>-.02 else mix3([42,42,52],[142,140,154],min(1,float(sm(.25,.8,u))+.75*float(sm(-.075,-.04,z))+.35*float(sm(-.36,-.385,z))))*(.97+.06*nz) if z>-.42 else np.array([44,38,42])*(.96+.08*nz)+np.array([34,30,34])*u)
    if k in('apF','apB'):c=np.array([24,18,19])*(.88+.24*nz)+np.array([30,24,22])*e
    if k=='pipe':c=mix3(np.array([58,52,58])*(.96+.08*nz)+np.array([40,36,42])*u,[176,122,74],.75*float(sm(.80,.93,z)))
    if k in('body','pad','pipe'):c=mix3(c,np.array([150,146,150])*(.92+.14*nz),ash*float(sm(.25,.85,u))*(.30+.60*e))
    if k=='mask':so=min(math.hypot(x-q*.051,(z-.440)*1.25) for q in(-1,1));c=np.array([150,128,102])*(.94+.08*nz)*(.72+.28*float(sm(.0,.14,e)))*(.12+.88*float(sm(.026,.044,so)));c=c*(.22 if .318<z<.365 and abs(x)<.045 and y<-.33 else 1)
    if k=='body' and abs(x)<.135 and .235<z<.61 and -.365<y<0:c=np.array([12,9,11])# the dark niche behind the mask
    if k=='body' and y<-.2 and not incav[i]:
        h=1-float(sm(.0,.10,abs(x)-float(ARC(z)))) if -.40<z<.16 else 0;c=mix3(c,[150,78,34],.55*max(0,h))
    if incav[i]:c=mix3([190,92,30],[255,190,96],float(sm(.05,-.3,z)))
    C[i]=c
# ---------- hard parts: ribs, sternum, the hand, eyes, hip cloth
XP,XT,XC,XW,XK=[],[],[],[],[]
def part(kind,v,f,c,wt):
    o=n+sum(map(len,XP));XP.append(np.array(v,float));XT.append(np.array(f)+o);XC.append(np.tile(np.array(c,float),(len(v),1)) if np.ndim(c)==1 else np.array(c,float));XK.append(kind)
    if isinstance(wt,dict):
        q=np.zeros(nb)
        for k,x in wt.items():q[k]=x
        XW.append(np.tile(q,(len(v),1)))
    else:XW.append(np.array(wt))
def ball(c,r,M=np.eye(3),a=8,b=5):
    v=[];f=[]
    for j in range(b+1):
        for i in range(a):t=math.pi*j/b;u=2*math.pi*i/a;v.append(np.array(c)+M@(np.array([math.sin(t)*math.cos(u),math.sin(t)*math.sin(u),math.cos(t)])*r))
    for j in range(b):
        for i in range(a):p,q=j*a+i,j*a+(i+1)%a;f+=[[p,p+a,q],[q,p+a,q+a]]
    return v,f
def tube(pts,rs,a=5,flat=1.):# closed tube along points
    pts=np.array(pts,float);v=[];f=[];N=len(pts);t0=None
    for i in range(N):
        t=pts[min(N-1,i+1)]-pts[max(0,i-1)];t/=np.linalg.norm(t);o=np.array([0,0,1.])-t*t[2];o=o/np.linalg.norm(o) if np.linalg.norm(o)>.2 else np.array([0,-1.,0]);b=np.cross(t,o)
        for j in range(a):w_=2*math.pi*(j+.5)/a;v.append(pts[i]+rs[i]*(math.cos(w_)*b*flat+math.sin(w_)*o))
    for i in range(N-1):
        for j in range(a):p,q=i*a+j,i*a+(j+1)%a;f+=[[p,q,p+a],[q,q+a,p+a]]
    for e,k in((0,1),(N-1,-1)):
        v.append(pts[e]);c=len(v)-1
        for j in range(a):p,q=e*a+j,e*a+(j+1)%a;f.append([c,q,p] if k>0 else [c,p,q])
    return v,f
IRON=[30,26,28];EDGE=[104,92,90]
g={DOOR:1};yD=-.372
zz=[-.315,-.2,-.05,-.01,.03,.065,.095,.118,.130];rim=[[-float(ARC(np.array(z))),yD,z] for z in zz[:-1]]+[[0,yD,.137]]+[[float(ARC(np.array(z))),yD,z] for z in zz[:-1][::-1]]
v,f=tube(rim,[.021]*len(rim),5);part('door',v,f,EDGE,g);v,f=tube([[-.180,yD,-.312],[.180,yD,-.312]],[.024,.024],5);part('door',v,f,EDGE,g)
for x in(-.056,.056):v,f=tube([[x,yD+.004,-.31],[x,yD+.004,-.03],[x*.75,yD+.004,.05],[0,yD+.004,.115]],[.0145,.0145,.013,.012],4);part('door',v,f,IRON,g)
for z in(-.15,):v,f=tube([[-.165,yD-.008,z],[.165,yD-.008,z]],[.016,.016],4);part('door',v,f,IRON,g)
for z in(-.03,-.245):v,f=tube([[-.205,yD-.012,z],[-.13,yD-.020,z],[-.07,yD-.018,z]],[.020,.019,.010],4);part('door',v,f,EDGE,g)# strap hinges
# the hammer he used when he was a man: a plain wooden handle, a plain head, on a leather loop
g={HAM:1};x,y,z=HMP[0];v,f=tube([[x,y-.012,z+.01],[x,y-.016,z-.055]],[.013,.013],4);part('ham',v,f,[84,58,40],g)
v,f=tube([[x,y-.018,z-.035],[x,y-.018,z-.215]],[.0125,.0145],5);part('ham',v,f,[158,112,70],g);v,f=tube([[x-.052,y-.018,z-.060],[x+.052,y-.018,z-.060]],[.027,.027],4);part('ham',v,f,[176,172,180],g)
# fire: a bright sheet deep in the furnace that keeps the pointed arch readable, the eyes, and the pipe throats
g={c_:1};zs=[-.312,-.24,-.16,-.08,-.03,.02,.06,.10,.127];v=[];c=[];f=[]
for z in zs:
    w_=float(ARC(np.array(z)))*.985;t=float(sm(.13,-.31,z))
    for x in(-w_,0,w_):v.append([x,-.282,z]);c.append(mix3([255,132,34],[255,238,190],min(1,t*(1.15 if x==0 else .55)+(.12 if x==0 else 0))))
for j in range(len(zs)-1):
    for i in range(2):a=j*3+i;f+=[[a,a+1,a+3],[a+1,a+4,a+3]]
part('fire',v,f,c,g)
HF=P[cl=='mask']
for sx in(1,-1):
    q=HF[(np.abs(HF[:,0]-sx*.050)<.03)&(np.abs(HF[:,2]-.442)<.03)];ey=float(np.percentile(q[:,1],35)) if len(q) else -.40;part('fire',*ball([sx*.052,ey-.034,.440],np.array([.029,.028,.019]),R(0,sx*18,0),a=8,b=4),[255,226,160],{MK:1})
print('eyes at',round(ey,3))
PM=[]
for sx in(1,-1):
    q=P[(cl=='pipe')&(P[:,0]*sx>.25)&(P[:,2]>.84)];m=q.mean(0);PM.append(m);part('fire',*ball(m+[0,0,.0],np.array([.045,.045,.03]),a=7,b=4),[255,168,70],g)
print('pipe mouths',np.round(PM,2).tolist())
# seams: jagged splits in the iron that glow as he heats up (the voxel look lights the cubes they cross)
nk=KDTree(n);[nk.insert(p,i) for i,p in enumerate(P)];nk.balance();NP=np.array(NR)/np.maximum(np.linalg.norm(NR,axis=1),1e-6)[:,None]
def seam(pts,ks,w=.007):
    Q=[];S_v=[]
    for a,b in zip(pts,pts[1:]):
        a,b=np.array(a,float),np.array(b,float);k=max(1,int(np.linalg.norm(b-a)/.05));Q+=[a+(b-a)*j/k for j in range(k)]
    for q in Q+[np.array(pts[-1],float)]:
        c=[x for x in nk.find_n(q,30) if cl[x[1]] in ks][:4]
        if not c:continue
        ww=np.array([1/(x[2]+.01)**2 for x in c]);ww/=ww.sum();ids=[x[1] for x in c];N_=(NP[ids]*ww[:,None]).sum(0);N_/=max(np.linalg.norm(N_),1e-6);S_v.append((q-N_*((q-P[ids[0]])@N_)+N_*.006,N_,W[ids[0]]))
    v=[];wt=[];f=[]
    for j,(q,N_,wq) in enumerate(S_v):
        t=S_v[min(j+1,len(S_v)-1)][0]-S_v[max(j-1,0)][0];d_=np.cross(N_,t);d_/=max(np.linalg.norm(d_),1e-6);v+=[q-d_*w,q+d_*w];wt+=[wq,wq]
        if j:a=2*j-2;f+=[[a,a+1,a+2],[a+1,a+3,a+2]]
    if f:part('crack',v,f,[255,150,60],np.array(wt))
for x in(1,-1):
    seam([[x*.21,-.36,.02],[x*.27,-.30,.07],[x*.31,-.24,.0],[x*.37,-.14,.03],[x*.40,-.04,-.05]],('body',));seam([[x*.21,-.42,-.20],[x*.27,-.36,-.16],[x*.31,-.29,-.23],[x*.36,-.20,-.19],[x*.40,-.08,-.27]],('body',));seam([[x*.31,-.24,.0],[x*.33,-.25,-.10],[x*.31,-.29,-.23]],('body',))
    seam([[x*.50,-.10,.16],[x*.55,-.08,.10],[x*.52,-.09,.04],[x*.58,-.05,.0]],('arm',));seam([[x*.38,-.16,.30],[x*.44,-.14,.38],[x*.50,-.10,.36],[x*.56,-.05,.42]],('pad',))
    seam([[x*.06,.35,.18],[x*.14,.36,.08],[x*.22,.33,.12],[x*.30,.27,.02]],('body',));seam([[x*.10,.38,-.10],[x*.20,.36,-.17],[x*.29,.29,-.11]],('body',))
# the window and the fire behind it lean back with the front of the furnace
for v,k in zip(XP,XK):
    if k=='door' or (k=='fire' and len(v)==27):v[:,1]+=v[:,2]*TK
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=T;n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['door','ham']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['fire']))];n3=len(AT);AT=np.r_[AT,np.concatenate(K_(['crack']))]
print('body',n1,'door+hammer',n2-n1,'fire',len(AT)-n2)
# ---------- poses
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)]
root=B('Hips');order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
SPL=[B('Spine02'),B('Spine01')];SIDE=(('L','Left',1),('R','Right',-1))
def kids(i):return [j for j in order if j==i or (par[j]>=0 and j!=i and any(k==i for k in anc(j)))]
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={i:kids(i) for i in [B(a+b) for a in('Left','Right') for b in('Arm','Hand','UpLeg','Foot')]}
DEF={'A':(0,0,0),'H':(0,0,0),'F':(0,0,0)}
last={}
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sx')/2,g('sy')/2,g('sz')/2)
    D[MK]=R(g('n'),g('hy'),g('nz'))
    for a,sd,sx in SIDE:
        c=g('c'+a);F,G_,Th=hands[sd];D[F]=R(0,sx*c*.55);D[G_]=R(0,sx*c*.75);D[Th]=R(0,-sx*c*.55);D[B(sd+'Hand')]=R(*g('H'+a,(0,0,0)))
    X={}
    def fw(only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+[g('x'),g('y'),g('z')+g('air')];X[i]=M
            else:X[i]=X[par[i]]@L
    fw()
    for a,sd,sx in SIDE:
        # arm: hand target in the chest's frame, as an offset from where it hangs
        u_,f_,h_=B(sd+'Arm'),B(sd+'ForeArm'),B(sd+'Hand');Cm=X[c_]@np.linalg.inv(RW[c_]);tg=np.array(g('A'+a,(0,0,0)))*[sx,1,1];tgt=(Cm@np.r_[RW[h_][:3,3]+tg,1])[:3];sub=[u_,f_,h_]
        def sa(q):D[u_]=R(math.degrees(q[0]),math.degrees(q[1])*sx,math.degrees(q[2])*sx);D[f_]=axrot(np.array([1.,sx*-.25,0]),q[3]);fw(sub)
        up=max(0,tg[2]);fwd=max(0,-tg[1]);q=np.array([-1.3*min(1.8,up*1.1+fwd*.9),-.35*min(1,up),0,-.35-.5*min(1,fwd+up)]);q0=q.copy()
        for _ in range(40):
            sa(q);e=tgt-X[h_][:3,3]
            if np.linalg.norm(e)<1e-3:break
            J_=np.zeros((3,4));b0=X[h_][:3,3].copy()
            for k in range(4):q1=q.copy();q1[k]+=1e-3;sa(q1);J_[:,k]=(X[h_][:3,3]-b0)/1e-3
            iJ=J_.T@np.linalg.inv(J_@J_.T+3e-3*np.eye(3));st=iJ@e+(np.eye(4)-iJ@J_)@((q0-q)*.08);q=q+np.clip(st,-.3,.3);q[3]=np.clip(q[3],-2.4,.05);q[2]=np.clip(q[2],-1.3,1.3)
        sa(q);fw(SUB[u_])
        # hands never go through the floor: the wrist stops above it and the hand folds forward until its claws clear it
        fl=-.93+min(0,0);tip=hands[sd][1];TP=[RW[h_][:3,3]+[sx*.02,-.10,-.49],RW[h_][:3,3]+[-sx*.13,-.09,-.30]]
        w0=X[h_][:3,3];lim=-.78
        if w0[2]<lim:# lift the wrist by re-solving a little higher
            tgt2=w0.copy();tgt2[2]=lim
            for _ in range(25):
                e=tgt2-X[h_][:3,3]
                if np.linalg.norm(e)<2e-3:break
                J_=np.zeros((3,4));b0=X[h_][:3,3].copy()
                for k in range(4):q1=q.copy();q1[k]+=1e-3;sa(q1);J_[:,k]=(X[h_][:3,3]-b0)/1e-3
                q=q+np.clip(J_.T@np.linalg.solve(J_@J_.T+3e-3*np.eye(3),e),-.3,.3);q[3]=np.clip(q[3],-2.4,.05);sa(q)
            fw(SUB[u_])
        base=X[h_][:3,:3].copy();D0=D[h_].copy();Ri=RW[h_][:3,:3]
        for an in range(0,121,4):
            M=axrot(np.array([1.,0,0]),-rad(an))@base;D[h_]=Ri@(np.linalg.inv(X[f_][:3,:3]@RL[h_][:3,:3])@M)@Ri.T;Q_=M@Ri.T
            if min((Q_@(t-RW[h_][:3,3])+X[h_][:3,3])[2] for t in TP)>fl:break
        fw(SUB[u_])
        # leg: planted foot
        a0,b0_,f0=B(sd+'UpLeg'),B(sd+'Leg'),B(sd+'Foot');ft=np.array(g('F'+a,(0,0,0)))*[sx,1,1];tgt=RW[f0][:3,3]+ft+[0,0,g('air')];q=np.array([-.15,0,.25]);sub=[a0,b0_,f0]
        def sl(q):D[a0]=axrot(np.array([0,1.,0]),q[1])@axrot(np.array([1.,0,0]),q[0]);D[b0_]=axrot(np.array([1.,0,0]),q[2]);fw(sub)
        for _ in range(30):
            sl(q);e=tgt-X[f0][:3,3]
            if np.linalg.norm(e)<1e-3:break
            J_=np.zeros((3,3));b0=X[f0][:3,3].copy()
            for k in range(3):q1=q.copy();q1[k]+=1e-3;sl(q1);J_[:,k]=(X[f0][:3,3]-b0)/1e-3
            q=q+np.clip(J_.T@np.linalg.solve(J_@J_.T+2e-3*np.eye(3),e),-.3,.3);q[2]=np.clip(q[2],0.02,2.3)
        sl(q);want=R(g('p'+a))@RW[f0][:3,:3];Ri=RW[f0][:3,:3];D[f0]=Ri@(np.linalg.inv(X[b0_][:3,:3]@RL[f0][:3,:3])@want)@Ri.T;fw(SUB[a0])
    return X
def mix(a,b,u):
    o={}
    for k in set(a)|set(b):
        d0=DEF.get(k[0],0) if len(k)==2 and k[1] in 'LR' and k[0] in 'AHF' else 0;x,y=a.get(k,d0),b.get(k,d0);o[k]=tuple(np.array(x)*(1-u)+np.array(y)*u) if isinstance(d0,tuple) else x*(1-u)+y*u
    return o
E_={'s':lambda u:u*u*(3-2*u),'i':lambda u:u*u,'o':lambda u:1-(1-u)**2,'l':lambda u:u}
def keys(K):
    def f(t):
        for (a,p,_),(b,q,e) in zip(K,K[1:]):
            if t<=b:return mix(p,q,E_[e]((t-a)/(b-a)))
        return K[-1][1]
    return f
# A = hand offset (out, back, up), H = wrist, c = finger curl (minus opens), F = foot offset (out, back, up), n = mask
ST=dict(z=-.045,rx=1,sx=-5,n=-14,AL=(.07,-.13,.05),AR=(.07,-.10,.04),HL=(-10,0,0),HR=(-10,0,0),cL=16,cR=16,FL=(.03,-.07,0),FR=(.03,.05,0))
S_=lambda **k:{**ST,**k}
si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
UPB=dict(HL=(-30,0,0),HR=(-30,0,0),cL=46,cR=46)
CL={
'idle':(3.4,lambda t:S_(z=-.045+.010*si(t,3.4),sx=-5+1.6*si(t,3.4,-.5),sz=1.5*si(t,3.4,1),n=-14+4*si(t,3.4,-1),nz=5*si(t,3.4,1),AL=(.07+.012*si(t,3.4),-.13,.05+.02*si(t,3.4,-.8)),AR=(.07+.012*si(t,3.4),-.10,.04+.02*si(t,3.4,-1.1)),cL=16+8*si(t,3.4,.6),cR=16+8*si(t,3.4,1.4))),
# both anvils overhead, then into the floor
'slam':(2.2,keys([(0,S_(),'s'),(.60,S_(rx=-3,sx=-9,z=-.01,n=-4,AL=(.10,-.16,1.02),AR=(.10,-.16,1.02),**UPB),'o'),(.95,S_(rx=-5,sx=-12,z=.0,n=-2,AL=(.08,-.08,1.08),AR=(.08,-.08,1.08),**UPB),'s'),(1.07,S_(rx=13,sx=11,z=-.17,y=-.05,n=-18,AL=(-.12,-.58,-.02),AR=(-.12,-.58,-.02),cL=62,cR=62,FL=(.08,-.14,0),FR=(.06,.10,0)),'i'),(1.45,S_(rx=14,sx=12,z=-.18,y=-.05,n=-14,AL=(-.10,-.55,-.05),AR=(-.10,-.55,-.05),cL=62,cR=62,FL=(.08,-.14,0),FR=(.06,.10,0)),'o'),(2.2,S_(),'s')])),
'swipe':(1.3,keys([(0,S_(),'s'),(.42,S_(rz=-14,sz=-20,sx=-1,z=-.05,nz=22,AR=(.26,.22,.34),HR=(-10,0,0),cR=54,AL=(.04,-.24,.10)),'o'),(.54,S_(rz=14,sz=18,rx=5,sx=4,y=-.05,z=-.10,nz=-14,AR=(-.12,-.62,.16),cR=60,AL=(.14,.14,.08),FL=(.04,-.16,0)),'i'),(.70,S_(rz=22,sz=28,rx=5,sx=4,y=-.05,z=-.10,nz=-22,AR=(-.52,-.50,.10),cR=58,AL=(.16,.18,.10),FL=(.04,-.16,0)),'o'),(1.3,S_(),'s')])),
# head down, a foot scraping, before the charge
'paw':(1.2,keys([(0,S_(),'s'),(.45,S_(rx=11,sx=7,z=-.11,y=.05,n=-22,AL=(.16,.20,.12),AR=(.16,.20,.12),cL=54,cR=54,FL=(.05,-.16,0),FR=(.04,.12,0)),'o'),(.72,S_(rx=12,sx=8,z=-.12,y=.06,n=-22,AL=(.17,.24,.14),AR=(.17,.24,.14),cL=56,cR=56,FL=(.05,-.14,0),FR=(.04,.03,.05)),'s'),(.95,S_(rx=13,sx=9,z=-.13,y=.07,n=-22,AL=(.18,.26,.15),AR=(.18,.26,.15),cL=58,cR=58,FL=(.05,-.14,0),FR=(.04,.17,0)),'i'),(1.2,S_(rx=14,sx=9,z=-.12,y=.0,n=-22,AL=(.16,.16,.12),AR=(.16,.16,.12),cL=58,cR=58,FL=(.05,-.14,0),FR=(.04,.17,0)),'s')])),
# one fist driven into the ground: the fire comes up somewhere else
'geyser':(1.8,keys([(0,S_(),'s'),(.50,S_(rz=-8,sz=-12,sx=-6,z=-.02,n=-4,AR=(.14,-.06,1.04),HR=(-30,0,0),cR=60,AL=(.10,-.10,.10)),'o'),(.80,S_(rz=-9,sz=-14,sx=-8,z=-.01,n=-4,AR=(.13,-.02,1.08),HR=(-30,0,0),cR=62,AL=(.10,-.08,.10)),'s'),(.92,S_(rz=8,sz=10,rx=12,sx=11,z=-.17,y=-.04,n=-18,AR=(-.16,-.52,-.04),cR=62,AL=(.18,.12,.10),FL=(.06,-.16,0)),'i'),(1.30,S_(rz=8,sz=10,rx=13,sx=12,z=-.18,y=-.04,n=-14,AR=(-.16,-.50,-.07),cR=62,AL=(.18,.12,.10),FL=(.06,-.16,0)),'o'),(1.8,S_(),'s')])),
'leap':(1.8,keys([(0,S_(),'s'),(.50,S_(rx=9,sx=8,z=-.20,y=.03,n=-18,AL=(.14,.22,.10),AR=(.14,.22,.10),cL=50,cR=50,FL=(.07,-.08,0),FR=(.07,.04,0)),'o'),(.68,dict(rx=0,sx=-5,air=.24,n=-10,AL=(.12,-.16,.98),AR=(.12,-.16,.98),FL=(.02,.03,.06),FR=(.02,.10,.03),pL=30,pR=36,**UPB),'o'),(.88,dict(rx=3,sx=-8,air=.38,n=-10,AL=(.10,-.10,1.05),AR=(.10,-.10,1.05),FL=(.04,-.06,.13),FR=(.04,.06,.10),pL=14,pR=24,**UPB),'s'),(1.02,S_(rx=13,sx=11,z=-.20,y=-.04,n=-18,AL=(-.06,-.52,-.04),AR=(-.06,-.52,-.04),cL=62,cR=62,FL=(.10,-.14,0),FR=(.08,.08,0)),'i'),(1.28,S_(rx=14,sx=12,z=-.22,y=-.04,n=-14,AL=(-.04,-.50,-.06),AR=(-.04,-.50,-.06),cL=62,cR=62,FL=(.10,-.14,0),FR=(.08,.08,0)),'o'),(1.8,S_(),'s')])),
# he bows, and the pipes on his back fire over his head
'roar':(2.0,keys([(0,S_(),'s'),(.45,S_(rx=-3,sx=-10,z=-.01,n=6,AL=(.20,.06,.18),AR=(.20,.06,.18),cL=-10,cR=-10),'s'),(.80,S_(rx=10,sx=13,z=-.12,n=-24,AL=(.24,-.02,.20),AR=(.24,-.02,.20),cL=50,cR=50,FL=(.07,-.12,0),FR=(.06,.09,0)),'o'),(1.35,S_(rx=10,sx=14,z=-.125,n=-24,AL=(.25,-.01,.21),AR=(.25,-.01,.21),cL=52,cR=52,FL=(.07,-.12,0),FR=(.06,.09,0)),'l'),(2.0,S_(),'s')])),
# arms thrown wide, the furnace blows: ring, slag, the roar of his second phase
'blast':(2.2,keys([(0,S_(),'s'),(.55,S_(rx=8,sx=10,z=-.13,n=-14,AL=(-.10,-.44,.18),AR=(-.10,-.44,.18),cL=56,cR=56),'s'),(.85,S_(rx=-5,sx=-13,z=-.04,n=2,AL=(.32,.16,.44),AR=(.32,.16,.44),HL=(-20,0,0),HR=(-20,0,0),cL=-14,cR=-14,FL=(.07,-.10,0),FR=(.06,.09,0)),'o'),(1.55,S_(rx=-6,sx=-15,z=-.035,n=4,AL=(.34,.18,.48),AR=(.34,.18,.48),HL=(-20,0,0),HR=(-20,0,0),cL=-16,cR=-16,FL=(.07,-.10,0),FR=(.06,.09,0)),'l'),(2.2,S_(),'s')])),
'grab':(2.0,keys([(0,S_(),'s'),(.42,S_(rx=0,sx=-4,sz=-14,z=-.05,n=-4,AR=(.32,-.02,.40),AL=(.20,.02,.20),HR=(-40,0,0),cR=-22,cL=-14),'o'),(.55,S_(rx=8,sx=5,sz=12,z=-.11,y=-.05,n=-16,AR=(-.14,-.66,.26),AL=(.08,-.10,.12),HR=(-50,0,0),cR=30,FL=(.04,-.20,0)),'i'),(.95,S_(rx=0,sx=-2,sz=8,z=-.04,n=-8,AR=(-.26,-.62,.44),AL=(.12,-.06,.14),HR=(-60,0,0),cR=36,FL=(.04,-.14,0)),'s'),(1.45,S_(rx=-1,sx=-4,sz=9,z=-.04,n=-12,AR=(-.27,-.60,.42),AL=(.12,-.04,.16),HR=(-60,0,0),cR=38,FL=(.04,-.14,0)),'l'),(1.58,S_(rx=9,sx=9,sz=18,z=-.13,n=-12,AR=(-.20,-.60,.02),AL=(.14,.10,.12),HR=(-10,0,0),cR=-16,FL=(.04,-.18,0)),'i'),(2.0,S_(),'s')])),
'stun':(2.0,lambda t:S_(z=-.15+.012*si(t,1.),x=.02*si(t,2.),rx=9,ry=4*si(t,2.),sx=8,n=-14+5*si(t,1.,1),nz=12*si(t,2.,.6),AL=(.0,-.18,-.10),AR=(-.02,-.22,-.08),cL=10,cR=10,FL=(.07,-.12,0),FR=(.07,.08,0))),
# his hand goes to the window, his knees go, and the fire sinks
'death':(3.8,keys([(0,S_(),'s'),(.35,S_(rx=-6,sx=-13,z=-.02,n=6,AL=(.28,.08,.30),AR=(.24,.04,.34),cL=-20,cR=-20),'o'),(1.1,S_(rx=6,sx=8,z=-.12,n=-16,AL=(-.30,-.52,.16),AR=(-.10,-.32,.02),cL=20,cR=24,FL=(.06,-.09,0),FR=(.06,.07,0)),'s'),(1.6,S_(rx=8,sx=8,z=-.30,y=.03,n=-10,AL=(-.30,-.50,.14),AR=(.0,-.24,-.02),cL=22,cR=10,FL=(.08,-.06,0),FR=(.09,.16,.01),pR=36),'i'),(2.4,S_(rx=9,sx=10,z=-.335,y=.02,n=-14,AL=(-.20,-.44,.02),AR=(.02,-.20,.0),cL=18,cR=8,FL=(.09,-.06,0),FR=(.09,.17,.01),pR=40),'s'),(3.2,S_(rx=11,sx=14,z=-.34,y=.01,n=-20,AL=(-.02,-.26,.0),AR=(.03,-.20,.0),cL=10,cR=8,FL=(.09,-.06,0),FR=(.09,.17,.01),pR=40),'s'),(3.8,S_(rx=11,sx=15,z=-.34,y=.01,n=-22,AL=(-.02,-.26,.0),AR=(.03,-.20,.0),cL=8,cR=8,FL=(.09,-.06,0),FR=(.09,.17,.01),pR=40),'l')])),
}
def mirror(f):# the same pose with left and right swapped: every second claw swipe in a combo
    def g(t):
        d=dict(f(t));o=dict(d)
        for a,b in(('AL','AR'),('cL','cR'),('FL','FR'),('pL','pR'),('HL','HR')):
            for x,y in((a,b),(b,a)):
                if y in d:o[x]=d[y]
                else:o.pop(x,None)
        for k in('HL','HR'):
            if k in o:o[k]=(o[k][0],-o[k][1],-o[k][2])
        for k in('rz','sz','nz','ry','x'):
            if k in d:o[k]=-d[k]
        return o
    return g
CL['swipe2']=(CL['swipe'][0],mirror(CL['swipe'][1]))
# ---------- apron and hammer: hanging chains, pushed off the legs and the floor, simulated into every clip
SEG=[(a,b,r) for a_,b_,r in[('UpLeg','Leg',.105),('Leg','Foot',.080)] for a,b in[('Left'+a_,'Left'+b_),('Right'+a_,'Right'+b_)]]
def robe_sim(Xs,loop,wind):
    st=None;out=None;passes=3 if loop else 1;dt=1/30/4
    for ps in range(passes):
        out=[]
        for fi,X in enumerate(Xs):
            Xp=Xs[fi-1] if fi else (Xs[-1] if loop else X)
            tgts=[];anc_=[]
            Mw=X[c_]@np.linalg.inv(RW[c_]);Mp=Xp[c_]@np.linalg.inv(RW[c_]);Hh_=X[root]@np.linalg.inv(RW[root]);Hq=Xp[root]@np.linalg.inv(RW[root])
            ch=[(k,CBN[k],[RW[CBN[k][0]][:3,3],RW[CBN[k][1]][:3,3],np.array([CHN[k][1][0],CHN[k][1][1]*.95,ZC[2]])],Hh_,Hq,.30) for k in range(4)]+[(4,[HAM],HMP,Hh_,Hq,.3)]
            if st is None:st={k:[[(M@np.r_[p,1])[:3] for p in pts],[(M@np.r_[p,1])[:3] for p in pts]] for k,_,pts,M,_,_ in ch}
            for sub in range(4):
                u=(sub+1)/4;caps=[]
                for a,b,r in SEG:
                    f=lambda q:Xp[B(q)][:3,3]*(1-u)+X[B(q)][:3,3]*u
                    caps.append((f(a),f(b),r))
                for k,_,pts,M,Mq,kk in ch:
                    cur,old=st[k];A=(Mq@np.r_[pts[0],1])[:3]*(1-u)+(M@np.r_[pts[0],1])[:3]*u;Rm=M[:3,:3];ref=A
                    new=[A]
                    for j in range(1,len(pts)):
                        v=(cur[j]-old[j])*.955;p=cur[j]+v+np.array([0,wind*(j/3)*2.2,-5.2])*dt*dt*4
                        # drift back to the shape it was sculpted in (half upright, half with the body)
                        rest=pts[j]-pts[j-1];up=Rm@rest*.45+rest*.55;p+=(new[j-1]+up-p)*(.10 if j==1 else .06)
                        L=np.linalg.norm(rest);d_=p-new[j-1];p=new[j-1]+d_/max(np.linalg.norm(d_),1e-6)*L
                        sg=1 if pts[j][1]>0 else -1
                        for a,b,r in caps:
                            ab=b-a;t=np.clip((p-a)@ab/(ab@ab),0,1);q=a+t*ab;dv=p-q;dv[2]*=.3
                            dv[1]=sg*max(sg*dv[1],.02)
                            l=np.linalg.norm(dv);rr=r+.035
                            if l<rr:p=p+dv/l*(rr-l)
                        p[2]=max(p[2],-.93)
                        d_=p-new[j-1];p=new[j-1]+d_/max(np.linalg.norm(d_),1e-6)*L;new.append(p)
                    st[k]=[new,cur]
            for k,bn,pts,M,_,_ in ch:
                new=st[k][0]
                for j in range(len(pts)-1):
                    Rr=M[:3,:3];w0=Rr@(pts[j+1]-pts[j]);Q=between(w0,new[j+1]-new[j])@Rr;O=np.eye(4);O[:3,:3]=Q;O[:3,3]=new[j];X[bn[j]]=O
            out.append(X)
    return out
# ---------- into the game's space (y up, facing +z), feet on the ground, HGT tall
H0=float(P[:,2].min());SC=HGT/1.9;oy=0.;AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
gp=lambda q:np.array([q[0],q[2]-H0,-(q[1]-oy)])*SC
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
clips=[];SHOW={}
def clip(nm,dur,fn,wind=0,loop=False):
    nf=round(dur*30)+1;Xs=[fn(min(dur,f/30)) for f in range(nf)]
    if loop:Xs=Xs[:-1]
    Xs=robe_sim(Xs,loop,wind)
    if loop:Xs.append(Xs[0])
    Q=np.zeros((nf,nb,4));H_=np.zeros((nf,3));lo=[];SHOW[nm]=Xs
    for f,X in enumerate(Xs):
        L=loc([G(X[o]) for o in perm])
        for b in range(nb):
            q=quat(L[b][:3,:3])
            if f and q@Q[f-1,b]<0:q=-q
            Q[f,b]=q
        H_[f]=L[0][:3,3]
        sk=np.array([G(X[i])@np.linalg.inv(G(RW[i])) for i in range(nb)]);v=np.einsum('nb,bij,nj->ni',AW[::5],sk,np.c_[AP,np.ones(len(AP))][::5]);lo.append(v[:,1].min())
    clips.append(({'n':nm,'d':dur,'nf':nf,'yaw':0},np.round(Q*32767).astype('<i2'),H_.astype('<f4')));print(f'{nm:7} {dur:.2f}s {nf} frames, lowest point {min(lo):.2f} to {max(lo):.2f}')
def meshy(f,nm,ka,wind):
    s,arm,_=load(MOD+f+'.glb');a=arm.animation_data.action;f0,f1=a.frame_range;fps=s.render.fps/s.render.fps_base;dur=(f1-f0)/fps
    def fn(t):
        q=f0+t*fps;s.frame_set(int(q),subframe=q-int(q));X={}
        for i in order:
            if names[i] in arm.pose.bones:
                M=W4(arm.matrix_world@arm.pose.bones[names[i]].matrix)
                if names[i]=='Spine01':M=X[par[i]]@RL[i];M[:3,:3]=M[:3,:3]@R(4) if 0 else R(-1)@M[:3,:3]
                elif any(k in names[i] for k in('Arm','Shoulder')):# smaller arm swings, held clear of the window
                    pb=arm.pose.bones[names[i]];Mp=W4(arm.matrix_world@pb.parent.matrix);v,an=aa((np.linalg.inv(Mp)@M)[:3,:3]@(RL[i][:3,:3]).T);M=X[par[i]]@RL[i];M[:3,:3]=X[par[i]][:3,:3]@axrot(v,an*(ka if 'Shoulder' not in names[i] else .3))@RL[i][:3,:3]
                    if names[i] in('LeftArm','RightArm'):M[:3,:3]=(X[c_]@np.linalg.inv(RW[c_]))[:3,:3]@R(0,-AO if names[i][0]=='L' else AO,0)@(X[c_]@np.linalg.inv(RW[c_]))[:3,:3].T@M[:3,:3]
                elif 'Hand' in names[i]:M=X[par[i]]@RL[i]
                X[i]=M
            else:X[i]=X[par[i]]@RL[i]
            if i==MK:X[i][:3,:3]=X[i][:3,:3]@R(-8)
        return X
    clip(nm,dur,fn,wind,True)
AO=12;meshy('walk','walk',.75,1.0);AO=16;meshy('run','run',.5,3.0)
for k,(d_,f_) in CL.items():clip(k,d_,lambda t,f_=f_:pose(f_(t)),0,k in('idle','stun'))
# ---------- write
o4=np.argsort(-AW[:,perm],axis=1)[:,:4];w4=np.take_along_axis(AW[:,perm],o4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1);o4=np.where(wi>0,o4,0)
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':HGT,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3],'crack':[n3,len(AT)]},'fx':{'pipe':[gp(p).tolist() for p in PM],'door':gp(np.array([0,-.34-.20*TK,-.20])).tolist(),'tilt':TK}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
if len(sys.argv)>3:# posed points for a quick look outside the game
    np.savez(sys.argv[3],AP=AP0,AT=AT,AC=AC,cl=np.r_[cl.astype(str),['x']*(len(AP)-n)],AW=AW,RW=np.array(RW),rng=[n1,n1,n2],**{'X_'+k:np.array([[X[i] for i in range(nb)] for X in v[::3]]) for k,v in SHOW.items()})
