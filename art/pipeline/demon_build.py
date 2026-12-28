"""Build the Demon King for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python demon_build.py <repo root> <out.json> [preview dir]
Reads art/models/demon-king-{walk,run}.glb (Meshy's two-legged rig) and -150k.glb (colours). Meshy's model is one solid piece, so this
gives the robe, mantle, jaw and fingers bones of their own, hollows the chest, rebuilds the ribs as bars that swing open, adds the pale hand,
eyes and hip cloth, poses every attack with the feet planted, and simulates the robe into each clip. Then pack with kite_pack.html?m=demonking3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/demon-king-';TRIS=11500;HGT=3.4;S0=3.0/1.9032;Z0=.9515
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
# ---------- body: thin, sort into fur, robe, head, arms, body
s,arm,ms=load(MOD+'walk.glb');s.frame_set(0);arm.data.pose_position='REST';bpy.context.view_layer.update()
names=[b.name for b in arm.data.bones];par=[names.index(b.parent.name) if b.parent else -1 for b in arm.data.bones];RW=[W4(arm.matrix_world@b.matrix_local) for b in arm.data.bones]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=TRIS/len(ms.data.loop_triangles);d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;MW=np.array(ms.matrix_world);P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices])/S0-[0,0,Z0];me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3]
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent));RW.append(M);return len(names)-1
CH='Spine01';W=np.zeros((n,90))
GN=[B(g.name) for g in ms.vertex_groups]
for i,v in enumerate(me.vertices):
    for g in v.groups:W[i,GN[g.group]]+=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
LU=np.zeros(n);CV=np.zeros(n);UP=np.zeros(n)
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.013)] or [kd.find(p)[1]];LU[i]=np.median(HL[ids]);CV[i]=np.clip(np.mean(conv[ids]),0,1);UP[i]=np.clip(np.mean(HN[ids][:,2]),0,1)
def seg(p,a,b):
    d=b-a;t=np.clip((p-a)@d/(d@d),0,1);return np.linalg.norm(p-a-t[:,None]*d,axis=1)
X_,Y_,Z_=P.T;ax_=np.abs(X_)
hw=W[:,B('Head')]+W[:,B('headfront')]+W[:,B('neck')]+W[:,B('head_end')]
fur=LU>.27
limb=lambda ks:np.min([seg(P,J(a),J(b)) for a,b in zip(ks,ks[1:])],0)
dA=np.minimum(limb(['LeftArm','LeftForeArm','LeftHand']),limb(['RightArm','RightForeArm','RightHand']))
dL=np.minimum(limb(['LeftUpLeg','LeftLeg','LeftFoot']),limb(['RightUpLeg','RightLeg','RightFoot']))
head=(hw>.45)&~fur&(ax_<.17)&(Z_>.22)
hand=(Z_<J('LeftHand')[2]+.03)&(ax_>.48)&(Y_<.12)
trim=fur&(Z_<.24)&(Y_>.06)&(ax_>.28)&~hand
mantle=fur&~trim&~hand&~head&(Z_>.0)
leg=(dL<.125)&(Z_<-.12)|(Z_<-.62)
arms=~fur&~head&((dA<.125)&(Z_<.30)&(ax_>.40)&(Y_<.16)|hand)
robe=~head&~mantle&~arms&(trim|((Y_>.165)&(Z_<.33)&(Z_>-.72))|((Y_<-.165)&(ax_>.185)&(Z_<.26)&(Z_>-.60)&~((dL<.112)&(Z_<-.12)))|((ax_>.30)&(Z_<.12)&(Z_>-.70)&~leg&(ax_<.52)))
# loose flecks take their neighbours' side
E_d=np.unique(np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1),axis=0)
for _ in range(3):
    a=np.zeros(n);k=np.zeros(n);np.add.at(a,E_d[:,0],robe[E_d[:,1]]);np.add.at(a,E_d[:,1],robe[E_d[:,0]]);np.add.at(k,E_d[:,0],1);np.add.at(k,E_d[:,1],1);f=a/np.maximum(k,1);robe=np.where(f>.72,True,np.where(f<.28,False,robe))&~head&~mantle&~arms
cl=np.full(n,'body',object);cl[mantle]='mantle';cl[robe]='robe';cl[arms]='arm';cl[head]='head'
print({k:int((cl==k).sum()) for k in set(cl)},'triangles',len(T))
# ---------- reshaped for the game's camera, which looks down at about 46 degrees: bigger head, longer horns, lower hump
P0=P.copy();HC=np.array([0,-.20,.45]);HS=1.24
def headup(p):
    p=np.array(p,float);q=HC+(p-HC)*HS;z=HC[2]+(.655-HC[2])*HS;h=max(0,q[2]-z);q[2]+=h*.42;q[0]*=1+h*1.3;q[1]-=h*.15;return q
for i in range(n):
    if head[i]:P[i]=headup(P[i])
    else:
        y,z=P[i,1],P[i,2];k=float(sm(-.05,.12,z));P[i,1]=y*(1-.20*k*float(sm(0,.15,y)));P[i,2]=z if z<.45 else .45+(z-.45)*(1-.42*float(sm(-.16,.02,y)))
# ---------- new bones
maw=bone('maw','Head',headup([0,-.255,.485]))
hands={}
for sd,sx in (('Left',1),('Right',-1)):
    hands[sd]=[bone(sd+'HandF',sd+'Hand',np.array([sx*.755,-.09,-.575])),bone(sd+'HandG',sd+'HandF',np.array([sx*.775,-.09,-.700])),bone(sd+'HandT',sd+'Hand',np.array([sx*.625,-.10,-.500]))]
RIBH={sx:bone('rib'+('L' if sx>0 else 'R'),CH,np.array([sx*.195,-.175,.15])) for sx in(1,-1)}
HB=bone('palm',CH,np.array([-.06,-.06,.14]))
COL=[(-.42,.17),(-.24,.27),(0,.27),(.24,.27),(.42,.17),(.29,-.225),(-.29,-.225)];ZC=[.27,.03,-.21,-.45];CBN=[]
for i,(x,y) in enumerate(COL):
    k=[];p=CH
    for j,nm in enumerate(('a','b','b2')):k.append(bone(f'C{i}{nm}',p,np.array([x,y,ZC[j]])));p=f'C{i}{nm}'
    CBN.append(k)
LOIN=[bone('C7a','Hips',np.array([0,-.115,-.06])),bone('C7b','C7a',np.array([0,-.125,-.24]))]
nb=len(names);W=W[:,:nb]
# ---------- weights
c_=B(CH)
for i in range(n):
    x,y,z=P0[i];sd='Left' if x>0 else 'Right';k=cl[i]
    if k=='head':
        W[i]=0;W[i,B('Head')]=1
        if z<.485-(.0 if y>-.30 else (y+.30)*.12) and z>.33 and abs(x)<.082 and y<-.235:u=float(sm(.485,.462,z));W[i]*=1-u;W[i,maw]=u
    elif k=='mantle':
        u=.42*float(sm(.24,.46,abs(x)));W[i]=0;W[i,c_]=1-u;W[i,B(sd+'Arm')]=u
    elif k=='robe':
        W[i]=0;dd=np.array([math.hypot((x-a)*1.0,(y-b)*1.6) for a,b in COL]);o=np.argsort(dd)[:2];ww=1/(dd[o]+.02)**2;ww/=ww.sum();t=(ZC[0]-z)/.24+.0
        for q,u in zip(o,ww):
            b=np.zeros(4);f=np.clip(t+.5,0,3);j=int(min(2,f));r=float(sm(0,1,f-j));b[j]+=1-r;b[j+1]+=r
            W[i,c_]+=u*b[0]
            for m in range(3):W[i,CBN[q][m]]+=u*b[m+1]
    elif k=='arm':
        # own arm only, straight from the joints
        W[i]=0;u=float(sm(.05,-.03,(z-J(sd+'ForeArm')[2])*1.0+.01));v=float(sm(.05,-.05,z-J(sd+'Hand')[2]));W[i,B(sd+'Arm')]=1-u;W[i,B(sd+'ForeArm')]=u*(1-v);W[i,B(sd+'Hand')]=u*v
        if z<-.44 and v>.9:
            F,G,Th=hands[sd];X=abs(x)
            if z>-.73 and X<.64-max(0,-.475-z)*.30:m=float(sm(-.46,-.52,z));W[i]*=1-m;W[i,Th]=m
            else:
                m=float(sm(-.545,-.605,z));g=1. if LU[i]>.16 else float(sm(-.675,-.725,z));W[i]*=1-m;W[i,F]=m*(1-g);W[i,G]=m*g
    else:
        if z>-.05:
            for q in names:
                if ('Arm' in q or 'Hand' in q) and abs(x)<.36:W[i,c_]+=W[i,B(q)];W[i,B(q)]=0
        for q in ('LeftShoulder','RightShoulder','Head','headfront','neck'):W[i,c_]+=W[i,B(q)];W[i,B(q)]=0
        if z<.05:
            for q in names[:24]:
                if 'Arm' in q or 'Hand' in q:W[i,B('Hips')]+=W[i,B(q)];W[i,B(q)]=0
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
# soften the seams between parts
fix=np.isin(cl,['body','mantle'])|((cl=='arm')&(Z_>.12))
for _ in range(5):
    a=np.zeros_like(W);k=np.zeros(n);np.add.at(a,E_d[:,0],W[E_d[:,1]]);np.add.at(a,E_d[:,1],W[E_d[:,0]]);np.add.at(k,E_d[:,0],1);np.add.at(k,E_d[:,1],1);W=np.where(fix[:,None],W*.5+.5*a/np.maximum(k,1)[:,None],W)
# ---------- hollow chest
cav=(cl=='body')&(ax_<.215)&(Z_>-.14)&(Z_<.335)&(Y_<.05);r2=(P[:,0]/.215)**2+((P[:,2]-.105)/.235)**2;dep=np.clip(1-r2,0,1)**.45;P[cav,1]=np.maximum(P[cav,1],-.165+.20*dep[cav]);cavd=np.where(cav,dep,0)
# ---------- colours
C=np.zeros((n,3));LP=np.linalg.norm
for i,p in enumerate(P):
    x,y,z=P0[i];nz=rng.rand();e,u=CV[i],UP[i];k=cl[i];hg=(z+.95)/1.9
    if k in('mantle',) or (k=='robe' and fur[i]):
        t=.62+.26*u+.24*nz+.10*e;c=np.array([150,146,152])*t*(.50 if k=='robe' else .34+.66*float(sm(.10,-.17,y)))
    elif k=='robe':c=np.array([30,26,34])*(.75+.35*nz)+np.array([34,30,42])*e
    elif k=='head' and z>.655:c=np.array([34,32,38])*(.8+.3*nz)+np.array([150,138,170])*float(sm(.80,.95,z))# iron crown, paler to the tips
    elif k=='head' and LU[i]>.125:c=np.array([118,108,110])*(.85+.2*nz)+np.array([50,46,50])*e# face
    elif k=='head':c=np.array([26,22,30])*(.9+.3*nz)# hair
    elif LU[i]>.16 and (k=='arm' or z<-.80):c=np.array([176,166,164])*(.85+.25*nz)# claws and nails
    else:c=np.array([58,51,54])*(.72+.45*hg)+np.array([62,56,62])*(.55*e+.35*u)
    if k=='arm' and LU[i]<=.16:c=c*(1+.75*float(sm(.05,-.60,z)))
    if cavd[i]>0:c=c*(1-min(1,cavd[i]*2.2))+np.array([52,26,104])*min(1,cavd[i]*2.2)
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
BONE=[62,56,64]
for sx in(1,-1):
    g={RIBH[sx]:1}
    v,f=tube([[sx*.016,-.262,.318],[sx*.018,-.272,.25],[sx*.017,-.272,.10],[sx*.015,-.262,-.03],[sx*.006,-.252,-.085]],[.016,.018,.017,.015,.006],4,1.);part('rib',v,f,BONE,g)
    for k,z in enumerate((.275,.185,.095,.005)):
        dz=[0,.006,.010,.002,-.014];xs=[.020,.070,.125,.172,.205];ys=[-.268,-.262,-.243,-.210,-.150];dn=-.012*k
        v,f=tube([[sx*xs[q],ys[q],z+dz[q]+dn*(q/4)**1.5] for q in range(5)],[.0125,.0135,.0145,.0145,.013],4);part('rib',v,f,np.array(BONE)*(1-.06*k),g)
    v,f=tube([[sx*.030,-.262,-.055],[sx*.075,-.256,-.092],[sx*.125,-.236,-.118],[sx*.165,-.200,-.116],[sx*.200,-.150,-.090]],[.012,.015,.017,.016,.012],4);part('rib',v,f,np.array(BONE)*.8,g)
PALE=[188,164,156]
for k,z in enumerate((.238,.200,.165,.133)):# four fingers out through the left-hand gap, over the split breastbone, tips hooked behind the far edge
    o=[0,.012,.008,-.012][k];v,f=tube([[-.085+o*.3,-.17,z-.008],[-.070,-.252,z],[-.048,-.306,z+.003],[-.004,-.316,z+.002],[.036+o,-.308,z-.003],[.054+o,-.272,z-.007]],[.012,.0135,.0135,.0125,.0115,.008],6);part('hand',v,f,PALE,{HB:1})
v,f=tube([[-.088,-.175,.115],[-.080,-.200,.098],[-.060,-.262,.088],[-.030,-.305,.092],[-.010,-.314,.100]],[.014,.0145,.0145,.013,.009],6);part('hand',v,f,PALE,{HB:1})
part('hand',*ball([-.095,-.150,.180],np.array([.026,.034,.062])),np.array(PALE)*.86,{HB:1});v,f=tube([[-.095,-.13,.15],[-.085,-.05,.10],[-.07,.02,.06]],[.024,.022,.022],6);part('hand',v,f,np.array(PALE)*.6,{HB:1})
a_=np.linspace(0,2*math.pi,9)[:-1];v,f=tube([[-.026,-.3125,.198],[-.012,-.3155,.199]],[.0185,.0185],8);part('hand',v,f,[222,178,84],{HB:1});part('hand',*ball([-.019,-.333,.201],np.array([.009,.007,.010]),a=6,b=4),[232,196,110],{HB:1})
# eyes: on the face, in the sockets
fk=KDTree(n);[fk.insert(p,i) for i,p in enumerate(P)];fk.balance()
HF=P[(cl=='head')&(ax_<.06)];eyez=float(headup([0,-.35,.575])[2])
for sx in(1,-1):
    q=HF[(np.abs(HF[:,0]-sx*.042)<.026)&(np.abs(HF[:,2]-eyez)<.03)];ey=float(q[:,1].min()) if len(q) else -.40;part('eye',*ball([sx*.043,ey-.014,eyez],np.array([.026,.026,.019]),a=8,b=4),[226,212,255],{B('Head'):1})
print('eyes at',round(ey,3))
# hip cloth: a torn strip in front and a sash round the hips
def cloth(xw,z0,z1,y0,y1,nx,nz,seed,wt):
    q=np.random.RandomState(seed);lo=[z1+q.uniform(-.05,.10) for _ in range(nx+1)];v=[];w_=[];c=[];f=[]
    for sdn in(0,1):
        for j in range(nz+1):
            for i in range(nx+1):
                u=i/nx*2-1;t=j/nz;z=z0+(lo[i]-z0)*t;x=u*xw*(1-.18*t);y=y0+(y1-y0)*t+.035*u*u+(.006*math.sin(i*2.6))+sdn*.012;v.append([x,y,z]);w_.append(wt(z));c.append(np.array([30,25,36])*(.8+.4*q.rand())+(np.array([60,54,66]) if j==nz else 0))
    o=(nx+1)*(nz+1);g=lambda s,j,i:s*o+j*(nx+1)+i
    for j in range(nz):
        for i in range(nx):
            a,b,c1,d1=g(0,j,i),g(0,j,i+1),g(0,j+1,i),g(0,j+1,i+1);f+=[[a,c1,b],[b,c1,d1]];a,b,c1,d1=[k+o for k in(a,b,c1,d1)];f+=[[a,b,c1],[b,d1,c1]]
        for i,s_ in((0,1),(nx,-1)):a,b=g(0,j,i),g(0,j+1,i);f+=[[a,a+o,b],[b,a+o,b+o]] if s_>0 else [[a,b,a+o],[b,b+o,a+o]]
    for i in range(nx):a,b=g(0,nz,i),g(0,nz,i+1);f+=[[a,a+o,b],[b,a+o,b+o]]
    part('cloth',v,f,c,np.array(w_))
def lw(z):
    q=np.zeros(nb);u=float(sm(-.02,-.12,z));v_=float(sm(-.18,-.30,z));q[B('Hips')]=1-u;q[LOIN[0]]=u*(1-v_);q[LOIN[1]]=u*v_;return q
cloth(.135,-.105,-.43,-.150,-.150,7,6,3,lw)
v=[];HPv=P[(cl=='body')&(np.abs(P[:,2]+.085)<.03)&(ax_<.30)]
ring=[]
for i in range(20):
    a=2*math.pi*i/20;u=np.array([math.sin(a),-math.cos(a)]);r=np.percentile((HPv[:,:2]@u),97);ring.append([u[0]*(r+.012),u[1]*(r+.012),-.080-.012*math.cos(a)+.006*(i%2)])
v,f=tube(ring+ring[:1],[.026]*21,4);part('cloth',v,f,[96,88,92],{B('Hips'):1})
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
# the long part of the robe is its own range: it burns away in phase 2
jag=lambda p:-.06+.07*math.sin(p[0]*21+p[1]*9)+.045*math.sin(p[0]*47+1)+(.05 if p[1]<0 else 0)
tc=P[T].mean(1);rt=np.array([(cl[t]=='robe').sum()>=2 for t in T]);low=np.array([r and p[2]<jag(p) for r,p in zip(rt,tc)])
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T[~low],np.concatenate(K_(['cloth']))];n1=len(AT);AT=np.r_[AT,T[low]];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['rib','hand']))];n3=len(AT);AT=np.r_[AT,np.concatenate(K_(['eye']))]
print('body',n1,'robe',n2-n1,'ribs+hand',n3-n2,'eyes',len(AT)-n3)
# horn tips for the crown fire
Hh=P[(cl=='head')&(P0[:,2]>.70)];tips=[]
for p in Hh[np.argsort(-Hh[:,2])]:
    if all(math.hypot(p[0]-q[0],p[1]-q[1])>.055 for q in tips):tips.append(p)
    if len(tips)==7:break
print('horn tips',np.round(tips,2).tolist())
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
    D[B('neck')]=R(g('n')/2,0,g('nz')/2);D[B('Head')]=R(g('n')/2,g('hy'),g('nz')/2);D[maw]=R(g('j'))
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
        fl=-.93+min(0,0);tip=hands[sd][1];TP=[RW[h_][:3,3]+[sx*.03,.0,-.50],RW[h_][:3,3]+[-sx*.10,.0,-.40]]
        w0=X[h_][:3,3];lim=-.80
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
# A = hand offset (out, back, up), H = wrist, c = finger curl (minus opens), F = foot offset (out, back, up)
ST=dict(z=-.07,rx=3,sx=-6,n=12,AL=(.02,-.13,.06),AR=(.02,-.10,.05),HL=(-14,0,0),HR=(-14,0,0),cL=-4,cR=-4,FL=(.05,-.10,0),FR=(.05,.07,0))
S_=lambda **k:{**ST,**k}
si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
CL={
'idle':(3.0,lambda t:S_(z=-.07+.007*si(t,3),sx=-6+2*si(t,3,-.5),n=12-2*si(t,3,-1),nz=4*si(t,3,1),j=3+3*si(t,3,-.4),AL=(.02+.01*si(t,3),-.13,.06+.02*si(t,3,-.8)),AR=(.02+.01*si(t,3),-.10,.05+.02*si(t,3,-1.1)),cL=-4+7*si(t,3,.6),cR=-4+7*si(t,3,1.4))),
'swipe':(1.2,keys([(0,S_(),'s'),(.42,S_(rz=-20,sz=-24,sx=-2,n=8,nz=26,z=-.10,j=4,AR=(.18,.16,.62),HR=(-30,0,0),cR=-22,AL=(.06,-.24,.16)),'o'),(.54,S_(rz=16,sz=22,sx=2,rx=8,y=-.10,z=-.15,n=8,nz=-20,j=12,AR=(-.30,-.62,.26),HR=(-20,0,20),cR=4,AL=(.12,.18,.12),FL=(.05,-.24,0)),'i'),(.66,S_(rz=26,sz=30,sx=2,rx=8,y=-.11,z=-.16,n=8,nz=-28,j=8,AR=(-.62,-.38,.02),HR=(-10,0,30),cR=16,AL=(.14,.22,.14),FL=(.05,-.24,0)),'o'),(1.2,S_(),'s')])),
'rend':(2.2,keys([(0,S_(),'s'),(.55,S_(rx=0,sx=-14,z=-.02,n=6,j=14,AL=(.16,-.10,.98),AR=(.16,-.10,.98),HL=(-40,0,0),HR=(-40,0,0),cL=-26,cR=-26),'o'),(.95,S_(rx=-2,sx=-18,z=-.01,n=8,j=16,AL=(.18,-.04,1.04),AR=(.18,-.04,1.04),HL=(-46,0,0),HR=(-46,0,0),cL=-28,cR=-28),'s'),(1.07,S_(rx=11,sx=4,y=-.14,z=-.33,n=8,j=14,AL=(-.10,-.52,.02),AR=(-.10,-.52,.02),HL=(-6,0,0),HR=(-6,0,0),cL=8,cR=8,FL=(.08,-.26,0)),'i'),(1.45,S_(rx=12,sx=4,y=-.14,z=-.36,n=8,j=6,AL=(-.06,-.46,-.02),AR=(-.06,-.46,-.02),cL=14,cR=14,FL=(.08,-.26,0)),'o'),(2.2,S_(),'s')])),
'leap':(1.7,keys([(0,S_(),'s'),(.50,S_(rx=10,sx=2,z=-.36,y=.05,n=8,j=2,AL=(.10,.22,.16),AR=(.10,.22,.16),FL=(.10,-.08,0),FR=(.10,.06,0)),'o'),(.68,dict(rx=4,sx=-10,air=.26,y=-.06,n=2,j=16,AL=(.14,-.16,.96),AR=(.14,-.16,.96),HL=(-40,0,0),HR=(-40,0,0),cL=-26,cR=-26,FL=(.04,.02,.10),FR=(.04,.16,.06),pL=36,pR=42),'o'),(.88,dict(rx=6,sx=-14,air=.40,y=-.08,n=2,j=18,AL=(.16,-.10,1.0),AR=(.16,-.10,1.0),HL=(-46,0,0),HR=(-46,0,0),cL=-28,cR=-28,FL=(.06,-.08,.26),FR=(.06,.10,.20),pL=20,pR=36),'s'),(1.02,S_(rx=11,sx=4,y=-.10,z=-.38,n=8,j=14,AL=(-.02,-.46,-.02),AR=(-.02,-.46,-.02),cL=2,cR=2,FL=(.12,-.20,0),FR=(.10,.10,0)),'i'),(1.24,S_(rx=12,sx=4,y=-.10,z=-.40,n=8,j=4,AL=(.0,-.42,-.02),AR=(.0,-.42,-.02),cL=10,cR=10,FL=(.12,-.20,0),FR=(.10,.10,0)),'o'),(1.7,S_(),'s')])),
'dash':(1.1,keys([(0,S_(),'s'),(.38,S_(rx=10,sx=2,z=-.24,y=.08,n=8,j=4,AL=(.12,.26,.14),AR=(.12,.26,.20),cL=-16,cR=-16),'o'),(.50,S_(rx=15,sx=1,z=-.20,y=-.20,n=6,j=16,AL=(-.02,-.66,.42),AR=(-.02,-.70,.46),HL=(-50,0,0),HR=(-50,0,0),cL=-18,cR=-18,FL=(.05,-.36,0),FR=(.05,.16,0),pR=20),'i'),(.70,S_(rx=15,sx=2,z=-.21,y=-.22,n=6,j=10,AL=(-.10,-.62,.34),AR=(-.10,-.64,.36),HL=(-40,0,0),HR=(-40,0,0),cL=14,cR=14,FL=(.05,-.36,0),FR=(.05,.16,0),pR=20),'o'),(1.1,S_(),'s')])),
'grab':(2.0,keys([(0,S_(),'s'),(.42,S_(rx=4,sx=-2,sz=-14,z=-.10,n=-4,j=10,AR=(.34,-.10,.52),AL=(.26,.04,.30),HR=(-40,0,0),cR=-28,cL=-24),'o'),(.55,S_(rx=10,sx=2,sz=10,z=-.17,y=-.14,n=8,j=20,AR=(-.24,-.70,.30),AL=(.06,-.10,.18),HR=(-60,0,0),cR=26,FL=(.05,-.28,0)),'i'),(.95,S_(rx=0,sx=-6,sz=6,z=-.05,n=2,j=18,AR=(-.34,-.52,.86),AL=(.10,-.06,.20),HR=(-70,0,0),cR=30,FL=(.05,-.20,0)),'s'),(1.45,S_(rx=-2,sx=-8,sz=8,z=-.05,n=4,j=34,AR=(-.34,-.52,.90),AL=(.10,-.04,.22),HR=(-70,0,0),cR=32,FL=(.05,-.20,0)),'l'),(1.58,S_(rx=10,sx=3,sz=18,z=-.20,n=8,j=10,AR=(-.30,-.60,.02),AL=(.12,.10,.18),HR=(-20,0,0),cR=-22,FL=(.05,-.24,0)),'i'),(2.0,S_(),'s')])),
'howl':(2.4,keys([(0,S_(),'s'),(.50,S_(rx=12,sx=10,z=-.22,n=0,j=-6,AL=(-.20,-.34,.24),AR=(-.20,-.34,.24),cL=16,cR=16),'s'),(.82,S_(rx=-5,sx=-20,z=-.05,n=36,j=22,AL=(.34,.10,.36),AR=(.34,.10,.36),HL=(-20,0,0),HR=(-20,0,0),cL=-28,cR=-28),'o'),(1.75,S_(rx=-6,sx=-23,z=-.045,n=40,j=26,AL=(.36,.12,.40),AR=(.36,.12,.40),HL=(-20,0,0),HR=(-20,0,0),cL=-30,cR=-30),'l'),(2.4,S_(),'s')])),
'brand':(1.8,keys([(0,S_(),'s'),(.55,S_(rx=4,sx=0,sz=-16,z=-.08,n=-6,nz=10,j=8,AL=(.06,-.26,1.0),HL=(-60,0,0),cL=-26,AR=(.10,.06,.10)),'o'),(.85,S_(rx=3,sx=-2,sz=-18,z=-.08,n=-6,nz=10,j=10,AL=(.06,-.24,1.03),HL=(-64,0,0),cL=-28,AR=(.10,.06,.10)),'l'),(1.0,S_(rx=6,sx=0,sz=14,z=-.12,n=8,j=18,AL=(-.22,-.70,.50),HL=(-60,0,0),cL=28,AR=(.10,.12,.10),FR=(.05,.10,0)),'i'),(1.35,S_(rx=6,sx=0,sz=15,z=-.12,n=8,j=10,AL=(-.22,-.68,.46),HL=(-60,0,0),cL=32,AR=(.10,.12,.10),FR=(.05,.10,0)),'o'),(1.8,S_(),'s')])),
'stun':(1.8,lambda t:S_(z=-.26+.012*si(t,.9),x=.02*si(t,1.8),rx=9,ry=5*si(t,1.8),sx=4,n=0+5*si(t,.9,1),nz=12*si(t,1.8,.6),j=8+4*si(t,.9),AL=(.0,-.20,-.10),AR=(-.02,-.24,-.08),cL=8,cR=8,FL=(.10,-.16,0),FR=(.10,.10,0))),
'death':(3.4,keys([(0,S_(),'s'),(.35,S_(rx=-8,sx=-22,z=-.05,n=26,j=24,AL=(.30,.06,.30),AR=(.26,.02,.36),cL=-28,cR=-28),'o'),(1.0,S_(rx=10,sx=16,z=-.22,n=-6,j=10,AL=(-.30,-.42,.40),AR=(-.30,-.42,.36),cL=10,cR=10,FL=(.08,-.12,0),FR=(.08,.10,0)),'s'),(1.45,S_(rx=10,sx=10,z=-.46,y=.04,n=2,j=6,AL=(-.26,-.36,.34),AR=(-.10,-.30,-.02),cL=10,cR=4,FL=(.10,-.10,0),FR=(.12,.26,.02),pR=48),'i'),(2.1,S_(rx=11,sx=12,z=-.49,y=.03,n=0,j=4,AL=(-.10,-.22,.12),AR=(-.02,-.26,.04),cL=6,cR=4,FL=(.12,-.10,0),FR=(.12,.27,.02),pR=50),'s'),(2.9,S_(rx=12,sx=15,z=-.50,y=.02,n=-6,j=0,AL=(.02,-.16,.12),AR=(.0,-.20,.10),cL=2,cR=2,FL=(.12,-.10,0),FR=(.12,.27,.02),pR=50),'s'),(3.4,S_(rx=12,sx=16,z=-.50,y=.02,n=-8,j=0,AL=(.02,-.16,.12),AR=(.0,-.20,.10),cL=0,cR=0,FL=(.12,-.10,0),FR=(.12,.27,.02),pR=50),'l')])),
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
# ---------- robe: hanging chains, pushed off the legs and the floor, simulated into every clip
SEG=[(a,b,r) for a_,b_,r in[('UpLeg','Leg',.115),('Leg','Foot',.075)] for a,b in[('Left'+a_,'Left'+b_),('Right'+a_,'Right'+b_)]]+[('Hips',CH,.15)]
def robe_sim(Xs,loop,wind):
    st=None;out=None;passes=3 if loop else 1;dt=1/30/4
    for ps in range(passes):
        out=[]
        for fi,X in enumerate(Xs):
            Xp=Xs[fi-1] if fi else (Xs[-1] if loop else X)
            tgts=[];anc_=[]
            Mw=X[c_]@np.linalg.inv(RW[c_]);Mp=Xp[c_]@np.linalg.inv(RW[c_]);Hh_=X[root]@np.linalg.inv(RW[root]);Hq=Xp[root]@np.linalg.inv(RW[root])
            ch=[(k,CBN[k],[np.array([*COL[k],z]) for z in ZC],Mw,Mp,.30) for k in range(7)]+[(7,LOIN,[RW[LOIN[0]][:3,3],RW[LOIN[1]][:3,3],np.array([0,-.13,-.42])],Hh_,Hq,.35)]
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
                        rest=pts[j]-pts[j-1];up=Rm@rest*.45+rest*.55;p+=(new[j-1]+up-p)*(.055 if j==1 else .035)
                        L=np.linalg.norm(rest);d_=p-new[j-1];p=new[j-1]+d_/max(np.linalg.norm(d_),1e-6)*L
                        sg=1 if pts[j][1]>0 else -1
                        for a,b,r in caps:
                            ab=b-a;t=np.clip((p-a)@ab/(ab@ab),0,1);q=a+t*ab;dv=p-q;dv[2]*=.3
                            if k<7:dv[1]=sg*max(sg*dv[1],.02)
                            else:dv[1]=min(dv[1],-.02)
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
H0=float(P[:,2].min());SC=HGT/1.9032;oy=-.03;AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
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
                if any(k in names[i] for k in('Arm','Shoulder')):# smaller arm swings
                    pb=arm.pose.bones[names[i]];Mp=W4(arm.matrix_world@pb.parent.matrix);v,an=aa((np.linalg.inv(Mp)@M)[:3,:3]@(RL[i][:3,:3]).T);M=X[par[i]]@RL[i];M[:3,:3]=X[par[i]][:3,:3]@axrot(v,an*ka)@RL[i][:3,:3]
                elif 'Hand' in names[i]:M=X[par[i]]@RL[i]
                X[i]=M
            else:X[i]=X[par[i]]@RL[i]
            if names[i]=='Head':X[i]=X[i].copy();X[i][:3,:3]=R(16)@X[i][:3,:3]
            if names[i]=='maw':X[i]=X[par[i]]@RL[i]
        return X
    clip(nm,dur,fn,wind,True)
meshy('walk','walk',.8,1.0);meshy('run','run',.62,4.0)
for k,(d_,f_) in CL.items():clip(k,d_,lambda t,f_=f_:pose(f_(t)),0,k in('idle','stun'))
# ---------- write
o4=np.argsort(-AW[:,perm],axis=1)[:,:4];w4=np.take_along_axis(AW[:,perm],o4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1);o4=np.where(wi>0,o4,0)
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':HGT,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'coffin':[n1,n2],'sword':[n2,n3],'bolt':[n3,len(AT)]},'fx':{'horn':[gp(p).tolist() for p in tips],'chest':gp(np.array([0,-.10,.02])).tolist()}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
if len(sys.argv)>3:# posed points for a quick look outside the game
    np.savez(sys.argv[3],AP=AP0,AT=AT,AC=AC,cl=np.r_[cl.astype(str),['x']*(len(AP)-n)],AW=AW,RW=np.array(RW),rng=[n1,n2,n3],**{'X_'+k:np.array([[X[i] for i in range(nb)] for X in v[::3]]) for k,v in SHOW.items()})
