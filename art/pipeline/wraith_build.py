"""Build the Pale Wraith for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python wraith_build.py <repo root> <out.json> [preview.npz]
Reads art/models/wraith-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). She floats, so the legs and the short skirt are cut away and a long
ragged robe is made here: torn panels in three layers, hung on eight chains and simulated into every clip. Also made here: the deeper hood, the bigger mask and
claws, the tomb lid in two halves, the scythe, the tears, the ribs and the light behind them, and every pose. Then pack with kite_pack.html?m=wraith3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/wraith-';TRIS=11000;K6=2.6/1.903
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
lum=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1),:3].mean(1);HL=np.zeros(n);c=np.zeros(n);np.add.at(HL,lv,lum);np.add.at(c,lv,1);HL/=np.maximum(c,1)
ed=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);cen=np.zeros((n,3));cnt=np.zeros(n)
HP=HP*K6+[0,0,.952*K6]
for a,b in ((0,1),(1,0)):np.add.at(cen,ed[:,a],HP[ed[:,b]]);np.add.at(cnt,ed[:,a],1)
conv=np.einsum('ij,ij->i',HP-cen/np.maximum(cnt,1)[:,None],HN)
for _ in range(3):
    t=np.zeros(n);np.add.at(t,ed[:,0],conv[ed[:,1]]);np.add.at(t,ed[:,1],conv[ed[:,0]]);conv=(conv+t/np.maximum(cnt,1))/2
conv/=np.percentile(conv,97);kd=KDTree(n);[kd.insert(p,i) for i,p in enumerate(HP)];kd.balance()
# ---------- body: thin, cut away skirt and legs, sort into parts
s,arm,ms=load(MOD+'rigged.glb');arm.animation_data_clear();arm.data.pose_position='REST';bpy.context.view_layer.update()
KEEP=[b for b in arm.data.bones if not any(k in b.name for k in('Leg','Foot','Toe','head_end','headfront'))]
names=[b.name for b in KEEP];par=[names.index(b.parent.name) if b.parent else -1 for b in KEEP];RW=[W4(arm.matrix_world@b.matrix_local) for b in KEEP]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
MW=np.array(ms.matrix_world);bm=bmesh.new();bm.from_mesh(ms.data);kill=[]
for f in bm.faces:
    c=(MW@np.array([*f.calc_center_median(),1]))[:3]
    if c[2]<1.41 and abs(c[0])<.43 and not(c[1]<-.20 and c[2]>1.30):kill.append(f)
print('skirt and leg faces cut',len(kill));bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(ms.data);bm.free()
ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=min(1,TRIS/len(ms.data.loop_triangles));d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3]
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent));RW.append(M);return len(names)-1
CH='Spine';c_=B(CH);W0=np.zeros((n,len(names)));GN={g.index:(B(g.name) if g.name in names else B('Head') if 'head' in g.name else B('Hips')) for g in ms.vertex_groups}
for i,v in enumerate(me.vertices):
    for g in v.groups:W0[i,GN[g.group]]+=g.weight
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
LU=np.zeros(n);CV=np.zeros(n);UP=np.zeros(n);NR=np.zeros((n,3))
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.011)] or [kd.find(p)[1]];LU[i]=np.median(HL[ids]);CV[i]=np.clip(np.mean(conv[ids]),-1,1);NR[i]=HN[ids].mean(0);UP[i]=np.clip(NR[i,2],0,1)
X_,Y_,Z_=P.T;ax_=np.abs(X_);P0=P.copy()
HW=np.interp(Z_,[2.15,2.2,2.3,2.4,2.47,2.51],[.03,.085,.105,.112,.095,.03])
mask=(Z_>2.155)&(Z_<2.505)&(ax_<HW)&(Y_<-.135)
RIM=np.interp(Z_,[1.98,2.12,2.2,2.3,2.4,2.5,2.535],[.12,.195,.16,.122,.112,.05,.0])
inner=~mask&(Z_>2.0)&(ax_<RIM)&(Y_>-.185)&(Y_<.02)&(Z_<2.535)
hood=~mask&~inner&(Z_>2.12)
claw=(ax_>.72)&(Z_<1.335)
flap=(ax_>.075)&(ax_<.235)&(Z_<1.80)&(Y_<-.155)&(Z_>1.28)
E_d=np.unique(np.sort(np.r_[T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]],1),axis=0)
print('points',n,'mask',mask.sum(),'inner',inner.sum(),'claw',claw.sum(),'flap',flap.sum())
# ---------- reshaped: a bigger head so the mask reads on a phone, a deeper hood, bigger claws
HS=.46
def headup(p,q):# q = where the point was sculpted
    s_=float(sm(1.97,2.2,q[2]));k=1+HS*s_;r=np.array(p,float);r[0]*=k;r[1]=-.04+(r[1]+.04)*k if s_>0 else r[1];r[2]=2.06+(r[2]-2.06)*k if q[2]>2.06 else r[2];return r
for i in range(n):
    if Z_[i]>1.97:P[i]=headup(P0[i],P0[i])
fw_=sm(-.02,-.17,P0[:,1])*sm(2.02,2.16,Z_)*(hood|inner)*(~inner);P[:,1]-=fw_*np.interp(Z_,[2.0,2.2,2.42,2.54],[.05,.12,.085,.03]);P[:,2]+=fw_*np.interp(Z_,[2.4,2.55],[0,.035])
P[mask,1]-=.012;P[inner,1]+=.03
WR={'L':J('LeftHand'),'R':J('RightHand')}
for i in np.where(claw)[0]:
    c=WR['L' if P0[i,0]>0 else 'R'];u=1+.38*float(sm(1.335,1.26,Z_[i]));P[i]=c+(P0[i]-c)*u
# ---------- new bones
FN={}
for sd,sx in(('Left',1),('Right',-1)):h=J(sd+'Hand');FN[sd]=[bone(sd+'HandF',sd+'Hand',h+[sx*.055,-.03,-.13]),bone(sd+'HandG',sd+'HandF',h+[sx*.10,-.045,-.25])]
FL={'L':bone('flapL','Spine',np.array([.17,-.17,1.82])),'R':bone('flapR','Spine',np.array([-.17,-.17,1.82]))}
LID=[bone('lidL','Spine01',np.array([.0,.44,2.1])),bone('lidR','Spine01',np.array([.0,.44,2.1]))];SCY=bone('scythe','RightHand',J('RightHand')+np.array([-.02,-.06,-.11]))
NC=8;ZC=[1.46,.90,.22,-.52];LEN=ZC[0]-ZC[-1]
def ring(a,t,f=1.):# the robe's shape: angle (0 = front), t 0..1 down its length
    rx=(.185+.30*t**.85+.34*t**3)*f;ry=(.150+.24*t**.85+.36*t**3)*f;return np.array([math.sin(a)*rx,-math.cos(a)*ry+.015+.16*t*t,ZC[0]-LEN*t])
TJ=[(ZC[0]-z)/LEN for z in ZC];CPT=[[ring(2*math.pi*k/NC,t) for t in TJ] for k in range(NC)];CBN=[]
for k in range(NC):
    q=[]
    for j in range(3):q.append(bone(f'rb{k}{"abc"[j]}',f'rb{k}{"abc"[j-1]}' if j else 'Hips',CPT[k][j]))
    CBN.append(q)
nb=len(names);W=np.zeros((n,nb));W[:,:W0.shape[1]]=W0
# ---------- weights: Meshy's, with the hood and capelet kept off the arms (tested in five poses)
def seg(p,a,b):
    d=b-a;t=float(np.clip((p-a)@d/(d@d),0,1));return np.linalg.norm(p-(a+d*t)),t
for i in range(n):
    p=P0[i];sd='Left' if p[0]>0 else 'Right';a,f,h=B(sd+'Arm'),B(sd+'ForeArm'),B(sd+'Hand')
    d1,_=seg(p,J(sd+'Arm'),J(sd+'ForeArm'));d2,t2=seg(p,J(sd+'ForeArm'),J(sd+'Hand'));cl_=float(sm(.079,.174,min(d1,d2)))*(1-float(sm(.05,.4,t2)))*.85
    m=W[i,[a,f,h]].sum()*cl_;W[i,[a,f,h]]*=1-cl_;W[i,B(sd+'Shoulder')]+=m*.5;W[i,c_]+=m*.5
    if mask[i] or inner[i] and p[2]>2.2:W[i]=0;W[i,B('Head')]=1
    if claw[i]:
        th=abs(p[0])<.845 and p[2]<1.32 and abs(p[0])>.76;m=float(sm(1.28,1.20,p[2]));g=0 if th else float(sm(1.17,1.10,p[2]));W[i]=0;W[i,h]=1-m;W[i,FN[sd][0]]=m*(1-g);W[i,FN[sd][1]]=m*g
    if flap[i]:u=float(sm(1.80,1.66,p[2]))*float(sm(.24,.20,abs(p[0])));W[i]*=1-u;W[i,FL['L' if p[0]>0 else 'R']]+=u
    if p[2]<1.62 and abs(p[0])<.36 and not flap[i]:u=float(sm(1.62,1.48,p[2]));W[i]*=1-u;W[i,B('Hips')]+=u
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
# ---------- colours: her own cloth, warmed to bone; dark inside the hood; iron stays iron
C=np.zeros((n,3));mix3=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t;L9=np.percentile(LU,93)
EYE=(.047,2.372)
for i in range(n):
    x,y,z=P0[i];l=min(1.15,LU[i]/L9);e=CV[i];nz=rng.rand();iron=l<.22 and y<-.12 and 1.75<z<2.14
    c=np.array([196,186,164])*(.16+.84*l**1.15)*(.90+.12*nz)*(1+.22*np.clip(e,-.8,1))
    if Z_[i]<1.75 and not claw[i] and ax_[i]>.40:c=np.array([150,146,140])*(.35+.65*l)*(.92+.12*nz)*(1+.25*e)
    if claw[i]:c=np.array([206,200,180])*(.55+.45*l)*(1+.3*e)
    if hood[i]:c=np.array([104,99,96])*(.50+.55*l)*(.94+.08*nz)*(1+.30*np.clip(e,-.8,1))
    if hood[i] and z<2.1 or Z_[i]<1.98 and ax_[i]>.3 and not claw[i]:c*=.55+.45*float(sm(1.72,2.0,z)) if ax_[i]<.8 and Z_[i]>1.55 else 1
    if iron:c=np.array([40,36,42])*(.8+.6*UP[i])
    if hood[i]:c=c*(.30+.70*float(sm(.0,.075,ax_[i]-RIM[i])) if y<-.06 else 1)
    if inner[i]:c=np.array([15,14,18]) if z>2.13 else c*.45
    if mask[i]:
        c=np.array([250,240,214])*(.70+.30*l)*(1+.20*np.clip(e,-1,1));X=abs(x)
        so=math.hypot((X-EYE[0])/.041,(z-EYE[1])/.038);nose=math.hypot(x/.013,(z-2.328)/.022);mo=math.hypot(x/.040,(z-(2.238-.25*X))/.027)
        c=c*(.06+.94*float(sm(.85,1.12,min(so,nose,mo))))
    if x and Z_[i]<1.86 and Z_[i]>1.52 and ax_[i]<.088 and y>-.215:c=c*.55
    C[i]=c
# ---------- hard parts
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

IRON=[46,42,50];NB=B('Neck') if 'Neck' in names else B('neck')
def strap(rows,kind,cols,wts,th=.012):# a sheet of points rows[r][c] with a back side, for cloth, blades and stone
    R_,K_n=len(rows),len(rows[0]);v=np.array(rows,float);du=np.gradient(v,axis=0);dv=np.gradient(v,axis=1);N=np.cross(dv.reshape(-1,3),du.reshape(-1,3));N/=np.maximum(np.linalg.norm(N,axis=1),1e-9)[:,None];v=v.reshape(-1,3);f=[];o=R_*K_n
    for r in range(R_-1):
        for c in range(K_n-1):
            if HOLE is not None and HOLE(r,c):continue
            a,b=r*K_n+c,r*K_n+c+1;d,e=a+K_n,b+K_n;f+=[[a,b,d],[b,e,d],[a+o,d+o,b+o],[b+o,d+o,e+o]]
    V_=np.r_[v+N*th,v-N*th];part(kind,V_,f,np.r_[cols,cols],np.r_[wts,wts]);return N
HOLE=None
# the robe: torn panels in three layers, uneven lengths, split hems, holes; dirtier toward the hem, then the mist's teal
def chainw(a,t):
    w=np.zeros(nb);u=(a/(2*math.pi)*NC)%NC;k0=int(u);f=u-k0;f=f*f*(3-2*f)
    m1=float(sm(TJ[1]-.10,TJ[1]+.10,t));m2=float(sm(TJ[2]-.10,TJ[2]+.10,t));h=1-float(sm(.0,.07,t))
    for k,q in((k0%NC,1-f),((k0+1)%NC,f)):w[CBN[k][0]]+=q*(1-m1);w[CBN[k][1]]+=q*(m1-m2);w[CBN[k][2]]+=q*m2
    w*=1-h;w[B('Hips')]+=h;return w
def panel(a0,wid,L,f,dark,cols=5,rows=19):
    global HOLE
    ends=[L*(1-.24*rng.rand()**.7) for _ in range(cols)];ends[rng.randint(cols)]=L;ends[rng.randint(cols)]*=.72;b_=.84+.26*rng.rand();st=[b_*(.95+.1*rng.rand()) for _ in range(cols)];g=[];c=[];w=[]
    ph=rng.rand()*6
    for r in range(rows):
        t0=r/(rows-1);row=[]
        for k in range(cols):
            t=t0*ends[k];nar=1-.20*t0**2.2;a=a0+wid*(k/(cols-1)-.5)*nar+(.030*rng.randn() if 0<r else 0)*t0+.05*math.sin(t*7+ph)*t;p=ring(a,t,f*(1+.035*math.sin(k*2.6+ph)*min(1,t*3)));row.append(p);w.append(chainw(a%(2*math.pi),t))
            d=float(sm(.25,.92,t));q=mix3([186,176,154],[136,128,114],d);q=mix3(q,[120,186,178],.7*float(sm(.80,1.0,t)));c.append(q*st[k]*dark*(.96+.07*rng.rand())*(1-.35*float(sm(.07,.0,t))))
        g.append(row)
    hl={(r,k) for r in range(6,rows-1) for k in range(cols-1) if rng.rand()<.01+.07*r/rows};HOLE=lambda r,k:(r,k) in hl
    strap(g,'robe',np.array(c),np.array(w));HOLE=None
for k in range(7):panel(2*math.pi*(k+.5)/7,1.02,1.0*.72,.80,.52,cols=5,rows=11)
for k in range(10):panel(2*math.pi*(k+.3*rng.rand())/10,.60,.78+.22*rng.rand(),.92,.74)
for k in range(11):panel(2*math.pi*(k+.35*rng.rand())/11+.2,.50,.42+.42*rng.rand(),1.08,1.0,rows=15)
# the lid of her own tomb: a pointed slab in two halves, split by a crack
LX=.50;LZ0,LZ1,LS=1.42,3.16,2.42
arc=lambda z:LX if z<LS else LX*max(0,1-((z-LS)/(LZ1-LS))**1.75)
CRK=[(1.30,.03),(1.7,-.05),(1.95,.06),(2.2,-.03),(2.5,.05),(2.72,.17),(2.95,.10),(3.2,.06)];crk=lambda z:float(np.interp(z,[a for a,_ in CRK],[b for _,b in CRK]))
SEAL=(.27,2.36)
for s_,ln in((1,0),(-1,1)):
    zs=np.linspace(LZ0,LZ1-.012,40);nx=13;v=[];c=[];f=[]
    for side in(0,1):
        for z in zs:
            a=crk(z)+.006*s_;b=arc(z)*s_+(.012*rng.randn() if rng.rand()<.3 else 0)
            if (b-a)*s_<.004:a=b-.004*s_
            for j in range(nx):
                x=a+(b-a)*j/(nx-1);ed_=min(arc(z)-abs(x),z-LZ0,(LZ1-z)*.7);rim=ed_<.095;sl=math.hypot(x-SEAL[0],z-SEAL[1]);y=.44+(-.045 if rim else -.02 if side==0 else 0) if side==0 else .52
                if sl<.095 and side==0:y=.375
                v.append([x,y,z]);n_=.86+.26*rng.rand();ck=abs(x-crk(z))<.03;gro=abs(ed_-.105)<.016 or (abs(abs(x)-.0)<.0)
                q=np.array([176,174,172] if rim else [104,104,110])*n_*(.62+.38*float(sm(1.42,2.1,z)));q=q*(.30 if ck or gro else 1)
                if sl<.095 and side==0:q=np.array([150,112,54])*n_*(.55 if .040<sl<.056 or sl<.014 else 1)
                c.append(q if side==0 else q*.6)
    N_=len(zs)*nx
    for r in range(len(zs)-1):
        for j in range(nx-1):
            a=r*nx+j;t_=[[a,a+1,a+nx],[a+1,a+nx+1,a+nx]];f+=(t_ if s_>0 else [x[::-1] for x in t_]);f+=[[N_+q for q in (x[::-1] if s_>0 else x)] for x in t_]
        for j in(0,nx-1):a=r*nx+j;t_=[[a,a+nx,a+N_],[a+nx,a+N_+nx,a+N_]];f+=t_+[x[::-1] for x in t_]
    for r in(0,len(zs)-1):
        for j in range(nx-1):a=r*nx+j;t_=[[a,a+1,a+N_],[a+1,a+N_+1,a+N_]];f+=t_+[x[::-1] for x in t_]
    part('lid',v,f,np.array(c),{LID[ln]:1})
# the scythe she was buried with: iron blade, black haft; the edge is its own unlit strip
g={SCY:1};O_=RW[SCY][:3,3];sp=lambda p:O_+np.array(p,float);BN,TP=-1.02,1.50
v,f=tube([sp([.03,0,BN]),sp([.0,0,-.4]),sp([-.015,0,.2]),sp([.0,0,.8]),sp([.035,0,TP])],[.042,.046,.048,.046,.042],6);part('scy',v,f,[150,118,96],g)
for z in(-.30,-.02,.62,1.18):v,f=tube([sp([-.01,0,z-.035]),sp([-.01,0,z+.035])],[.052,.052],6);part('scy',v,f,[150,146,156],g)
v,f=tube([sp([.03,0,BN]),sp([.035,0,BN-.16])],[.030,.004],5);part('scy',v,f,[112,108,116],g)
M_=13;top=[];bot=[]
for i in range(M_):
    t=i/(M_-1);top.append([.06-1.02*math.sin(t*1.42),TP+.02+.15*math.sin(t*2.6)-.56*t**2.1]);w_=.270*(1-t)**.70*(.62+.38*min(1,t*5)) ;d_=np.array([-math.sin(t*1.25+.05)*.35,-1.]);d_/=np.linalg.norm(d_);bot.append((np.array(top[-1])+d_*w_*(1 if i<M_-1 else 0)).tolist())
v=[];c=[]
for i in range(M_):
    a,b=np.array(top[i]),np.array(bot[i]);m_=a*.45+b*.55
    for q,y,k in((a,0,[128,128,142]),(m_,-.026,[196,200,210]),(m_,.026,[196,200,210]),(b,0,[230,240,240])):v.append(sp([q[0],y,q[1]]));c.append(k)
f=[]
for i in range(M_-1):
    a,b=i*4,i*4+4
    for p,q in((0,1),(1,3),(3,2),(2,0)):f+=[[a+p,b+p,a+q],[a+q,b+p,b+q]]
f+=[[0,1,2],[1,3,2]];part('scy',v,f,np.array(c,float),g)
e=[sp([b[0],0,b[1]-.004]) for b in bot[:-1]];v,f=tube(e,[.021]*len(e),4);part('lit',v,f,[96,226,212],g)
# ribs, and the light behind them that wakes in phase 2
g={c_:1}
for z,w_,dp in((1.875,.125,.05),(1.81,.150,.065),(1.745,.160,.075),(1.68,.150,.08),(1.62,.120,.07)):
    for sx in(1,-1):
        v,f=tube([[sx*.012,-.232,z+.012],[sx*w_*.45,-.236,z+.004],[sx*w_*.85,-.215,z-.020],[sx*w_,-.150,z-.045]],[.0135,.0145,.0135,.010],5);part('rib',v,f,[206,198,174],g)
v,f=tube([[0,-.236,1.92],[0,-.238,1.75],[0,-.225,1.60]],[.018,.017,.010],5);part('rib',v,f,[206,198,174],g)
zs=np.linspace(1.56,1.90,7);v=[];f=[]
for z in zs:
    w_=.155*math.sin(math.pi*np.clip((z-1.50)/.46,0,1))**.6
    for x in(-w_,0,w_):v.append([x,-.196+.25*abs(x)**1.6,z])
for j in range(6):
    for i in range(2):a=j*3+i;f+=[[a,a+1,a+3],[a+1,a+4,a+3]]
part('crack',v,f,[120,255,236],g)
# tears and a cold spark in each eye, on the mask
MK=np.where(mask)[0];km=KDTree(len(MK));[km.insert(np.array([P0[i][0],0,P0[i][2]]),i) for i in MK];km.balance();g={B('Head'):1}
def onmask(x,z,l=.010):
    q=[c for _,c,_ in km.find_n([x,0,z],4)];y=float(np.min(P0[q,1]));return headup([x,y-l,z],[x,y,z])+[0,-.012,0]
for sx in(1,-1):
    pts=[(.047,2.348),(.050,2.318),(.053,2.288),(.052,2.258),(.047,2.226),(.040,2.196)];v=[];f=[];c=[]
    for j,(x,z) in enumerate(pts):
        w_=[.012,.015,.015,.014,.012,.007][j]
        for q in(-w_,w_):v.append(onmask(sx*x+q,z));c.append(mix3([190,255,246],[78,214,200],j/5))
        if j:a=2*j-2;t_=[[a,a+1,a+2],[a+1,a+3,a+2]];f+=t_+[x_[::-1] for x_ in t_]
    part('lit',v,f,np.array(c),g)
    p=headup([sx*EYE[0],-.172,EYE[1]-.002],[0,0,EYE[1]])+[0,-.012,0];part('lit',*ball(p,np.array([.019,.012,.019]),a=6,b=4),[170,255,244],g)
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['robe','lid']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['scy','rib']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))];n3=len(AT);AT=np.r_[AT,np.concatenate(K_(['crack']))]
print('body+robe+lid',n1,'scythe+ribs',n2-n1,'light',n3-n2,'glow',len(AT)-n3)
# ---------- poses: no feet, so the body hangs from the hips; the arms reach for targets, the scythe is aimed by its haft (p) and its blade (b)
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)]
root=B('Hips');order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
SPL=[B('Spine02'),B('Spine01'),B('Spine')];SIDE=(('L','Left',1),('R','Right',-1))
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={i:[j for j in order if j==i or i in anc(j)] for i in [B(a+b) for a in('Left','Right') for b in('Arm','Hand')]}
VEC={'AL':(0,0,0),'AR':(0,0,0),'HL':(0,0,0),'HR':(0,0,0),'Sp':(0,0,1),'Sb':(-1,0,0)}
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sx')/3,g('sy')/3,g('sz')/3)
    n_=g('n')-(11 if abs(g('rx'))<60 else 0);D[NB]=R(n_*.4,g('hy')*.4,g('nz')*.4);D[B('Head')]=R(n_*.6,g('hy')*.6,g('nz')*.6)
    for i,s_ in zip(LID,(1,-1)):D[i]=R(g('lx'),g('ly'),g('lz'))
    for a,sd,sx in SIDE:
        c=g('c'+a);D[FN[sd][0]]=R(0,sx*c*.5);D[FN[sd][1]]=R(0,sx*c*.8);D[B(sd+'Hand')]=R(*g('H'+a,(0,0,0)))
    X={}
    def fw(only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+[g('x'),g('y'),g('z')+.24*float(sm(-.7,.1,g('z')))];X[i]=M
            else:X[i]=X[par[i]]@L
    fw()
    for i in LID:X[i][:3,3]+=X[c_][:3,:3]@RW[c_][:3,:3].T@np.array([0,g('lb'),g('lu')]);
    lid={i:X[i].copy() for i in LID}
    for a,sd,sx in SIDE:
        u_,f_,h_=B(sd+'Arm'),B(sd+'ForeArm'),B(sd+'Hand');Cm=X[c_]@np.linalg.inv(RW[c_]);tg=np.array(g('A'+a,(0,0,0)))*[sx,1,1];tgt=(Cm@np.r_[RW[h_][:3,3]+tg,1])[:3];sub=[u_,f_,h_]
        def sa(q):D[u_]=R(math.degrees(q[0]),math.degrees(q[1])*sx,math.degrees(q[2])*sx);D[f_]=axrot(np.array([1.,sx*-.25,0]),q[3]);fw(sub)
        up=max(0,tg[2]);fwd=max(0,-tg[1]);q=np.array([-1.1*min(1.8,up*.8+fwd*.7),-.35*min(1,up),0,-.35-.4*min(1,fwd+up)]);q0=q.copy()
        for _ in range(40):
            sa(q);e=tgt-X[h_][:3,3]
            if np.linalg.norm(e)<1e-3:break
            J_=np.zeros((3,4));b0=X[h_][:3,3].copy()
            for k in range(4):q1=q.copy();q1[k]+=1e-3;sa(q1);J_[:,k]=(X[h_][:3,3]-b0)/1e-3
            iJ=J_.T@np.linalg.inv(J_@J_.T+3e-3*np.eye(3));st=iJ@e+(np.eye(4)-iJ@J_)@((q0-q)*.08);q=q+np.clip(st,-.3,.3);q[3]=np.clip(q[3],-2.4,.05);q[2]=np.clip(q[2],-1.6,1.6)
        sa(q);fw(SUB[u_])
    # the scythe, aimed in the chest's frame
    Cr=X[c_][:3,:3]@RW[c_][:3,:3].T;z=np.array(g('Sp',VEC['Sp']),float);z/=np.linalg.norm(z);x=-np.array(g('Sb',VEC['Sb']),float);x-=z*(x@z);x/=np.linalg.norm(x);M=np.eye(4);M[:3,:3]=Cr@np.c_[x,np.cross(z,x),z];M[:3,3]=X[SCY][:3,3];X[SCY]=M
    if 'SO' in p:X[SCY][:3,3]=X[SCY][:3,3]*(1-g('SO')[0])+np.array(g('SO')[1:])*g('SO')[0]
    return X
def mix(a,b,u):
    o={}
    for k in set(a)|set(b):
        d0=VEC.get(k,(0,0,0,0) if k=='SO' else 0);x,y=a.get(k,d0),b.get(k,d0)
        if k=='SO':x=(x[0],*(y[1:] if x[0]==0 else x[1:]))
        o[k]=tuple(np.array(x)*(1-u)+np.array(y)*u) if isinstance(d0,tuple) else x*(1-u)+y*u
    return o
E_={'s':lambda u:u*u*(3-2*u),'i':lambda u:u*u,'o':lambda u:1-(1-u)**2,'l':lambda u:u}
def keys(K):
    def f(t):
        for (a,p,_),(b,q,e) in zip(K,K[1:]):
            if t<=b:return mix(p,q,E_[e]((t-a)/(b-a)))
        return K[-1][1]
    return f
# A = hand offset (out, back, up), H = wrist, c = finger curl, n = head, Sp / Sb = where the haft and the blade point, z = how high she floats, lu / lb = the lid up / back
ST=dict(z=.30,rx=2,sx=-4,n=-13,AL=(-.26,-.30,-.02),AR=(-.20,-.26,.06),HL=(-20,0,0),cL=12,cR=62,Sp=(-.10,-.06,1),Sb=(-1,-.25,0))
S_=lambda **k:{**ST,**k}
si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
UPP=(-.18,.10,1)
CL={
'idle':(4.0,0,lambda t:S_(z=.30+.045*si(t,4),sx=-4+1.5*si(t,4,-.6),sz=2.2*si(t,4,1),n=-13+3*si(t,4,-1),nz=6*si(t,4,1.2),AL=(-.26+.03*si(t,4,.4),-.30,-.02+.05*si(t,4,-.8)),AR=(-.20,-.26,.06+.03*si(t,4,-1)),cL=12+16*si(t,4,.6),lu=.03*si(t,4,-1.3),lz=1.6*si(t,4,-.7))),
# she drifts, leaning into it, cloth trailing
'move':(2.4,1.7,lambda t:S_(z=.32+.035*si(t,2.4),rx=11,sx=4+1.5*si(t,2.4),sz=3*si(t,2.4,.5),n=-24,nz=5*si(t,2.4,1),AL=(-.20,-.10,-.06+.04*si(t,2.4)),AR=(-.16,-.10,.02),cL=20,Sp=(-.14,.30,1),Sb=(-1,.2,0),lb=.05,lu=.02*si(t,2.4,-1),lx=4)),
# the scythe drawn far back, then swept flat across the front
'swipe':(1.3,0,keys([(0,S_(),'s'),(.42,S_(z=.36,rz=-26,sz=-24,rx=-2,n=-10,nz=26,AR=(.02,.28,.42),AL=(-.40,-.50,.22),Sp=(-.72,.62,.42),Sb=(.35,.80,-.35),cL=-8,lz=-3),'o'),(.54,S_(z=.24,rz=10,sz=16,rx=11,sx=6,y=-.10,n=-22,nz=-12,AR=(-.52,-.66,.10),AL=(.05,.05,.05),Sp=(-.10,-1,-.02),Sb=(1,-.25,-.05),cL=-10,lb=.08),'i'),(.72,S_(z=.24,rz=26,sz=30,rx=10,sx=5,y=-.10,n=-20,nz=-26,AR=(-.86,-.52,.12),AL=(.10,.14,.10),Sp=(.92,-.42,.02),Sb=(.42,.90,-.05),cL=-10,lb=.08),'o'),(1.3,S_(),'s')])),
# and back the other way
'swipe2':(1.3,0,keys([(0,S_(),'s'),(.42,S_(z=.36,rz=28,sz=26,rx=-2,n=-10,nz=-24,AR=(-.86,-.36,.34),AL=(.02,.10,.10),Sp=(.85,.05,.50),Sb=(-.30,.70,.45),cL=0,lz=3),'o'),(.54,S_(z=.24,rz=-8,sz=-12,rx=11,sx=6,y=-.10,n=-22,nz=12,AR=(-.45,-.70,.10),AL=(-.10,-.30,.10),Sp=(-.02,-1,-.02),Sb=(-1,-.2,-.05),lb=.08),'i'),(.72,S_(z=.24,rz=-26,sz=-28,rx=10,sx=5,y=-.10,n=-20,nz=24,AR=(.05,-.20,.18),AL=(-.30,-.40,.12),Sp=(-.92,-.30,.05),Sb=(-.35,.92,-.05),lb=.08),'o'),(1.3,S_(),'s')])),
# gathers herself, then a long low rush with the blade behind her
'dash':(1.4,1.2,keys([(0,S_(),'s'),(.46,S_(z=.40,rx=-10,sx=-10,y=.10,n=-4,AL=(-.36,-.34,.30),AR=(-.10,.10,.30),Sp=(-.30,.60,.75),Sb=(-.4,.7,-.4),cL=40,lb=-.04),'o'),(.62,S_(z=.26,rx=38,sx=12,y=-.16,n=-46,AL=(-.30,-.62,.40),AR=(-.02,.26,.0),Sp=(-.45,.80,.25),Sb=(-.8,-.45,.0),cL=-16,lb=.10,lx=-34),'i'),(.98,S_(z=.26,rx=40,sx=12,y=-.16,n=-48,AL=(-.30,-.64,.42),AR=(-.02,.28,.0),Sp=(-.50,.80,.20),Sb=(-.8,-.5,.0),cL=-16,lb=.12,lx=-36),'l'),(1.4,S_(),'s')])),
# she calls, and hands come up out of the ground
'hands':(2.1,0,keys([(0,S_(),'s'),(.50,S_(z=.22,rx=12,sx=10,n=-18,AL=(-.40,-.38,-.10),AR=(-.30,-.30,.0),cL=50,Sp=(-.15,-.1,1)),'s'),(1.0,S_(z=.50,rx=-7,sx=-14,n=-6,AL=(-.08,-.18,1.10),AR=(-.05,-.16,.98),HL=(-30,0,0),cL=-16,Sp=(-.35,.05,1),Sb=(-1,-.1,0),lu=.10),'o'),(1.5,S_(z=.52,rx=-8,sx=-15,n=-5,AL=(-.06,-.16,1.14),AR=(-.03,-.14,1.00),HL=(-30,0,0),cL=-20,Sp=(-.38,.05,1),Sb=(-1,-.1,0),lu=.12),'l'),(2.1,S_(),'s')])),
# one open hand held out, the souls leave it
'souls':(2.0,0,keys([(0,S_(),'s'),(.55,S_(z=.34,rx=-3,sx=-6,sz=12,n=-12,nz=-8,AL=(-.60,-.24,.36),AR=(.0,-.02,.10),cL=58,Sp=(-.24,.1,1)),'o'),(.85,S_(z=.34,rx=5,sx=3,sz=-12,rz=-6,n=-18,nz=8,AL=(-.42,-.80,.48),AR=(.02,.10,.08),HL=(-50,0,0),cL=-20,Sp=(-.26,.2,1)),'i'),(1.4,S_(z=.36,rx=5,sx=3,sz=-14,rz=-6,n=-18,nz=9,AL=(-.42,-.80,.52),AR=(.02,.10,.08),HL=(-55,0,0),cL=-22,Sp=(-.26,.2,1)),'l'),(2.0,S_(),'s')])),
# the butt of the scythe struck on the floor
'ring':(1.9,0,keys([(0,S_(),'s'),(.55,S_(z=.52,rx=-4,sx=-8,n=-8,AR=(-.34,-.34,.70),AL=(-.10,-.14,.50),cL=-14,Sp=(-.04,.0,1),Sb=(-1,-.2,0),lu=.08),'o'),(.78,S_(z=.53,rx=-5,sx=-9,n=-7,AR=(-.34,-.32,.74),AL=(-.08,-.12,.55),cL=-16,Sp=(-.04,.0,1),Sb=(-1,-.2,0),lu=.09),'l'),(.90,S_(z=.12,rx=9,sx=8,n=-24,AR=(-.34,-.42,.06),AL=(-.02,-.05,.10),cL=-18,Sp=(-.03,-.02,1),Sb=(-1,-.2,0),lu=-.04),'i'),(1.35,S_(z=.13,rx=9,sx=8,n=-22,AR=(-.34,-.42,.05),AL=(.0,-.04,.12),cL=-18,Sp=(-.03,-.02,1),Sb=(-1,-.2,0)),'o'),(1.9,S_(),'s')])),
# arms thrown wide like a saint in a window: shades, crossings, the tearing of the shroud
'wide':(2.3,0,keys([(0,S_(),'s'),(.60,S_(z=.24,rx=10,sx=14,n=-4,AL=(-.62,-.24,.22),AR=(-.44,-.26,.16),cL=50,Sp=(-.1,-.2,1)),'s'),(.95,S_(z=.52,rx=-7,sx=-16,n=6,AL=(.10,-.04,.56),AR=(.08,-.04,.50),HL=(-20,0,0),cL=-20,Sp=(-.40,.0,1),Sb=(-1,-.2,0),lu=.10,lb=.06),'o'),(1.65,S_(z=.55,rx=-8,sx=-17,n=8,AL=(.12,-.02,.62),AR=(.10,-.02,.54),HL=(-20,0,0),cL=-22,Sp=(-.44,.0,1),Sb=(-1,-.2,0),lu=.13,lb=.07),'l'),(2.3,S_(),'s')])),
# the grave takes her back, and does not keep her
'sink':(1.2,0,keys([(0,S_(),'s'),(.30,S_(z=.46,sx=-9,n=-2,AL=(-.10,-.20,.90),AR=(-.10,-.20,.80),cL=-14,Sp=(-.2,0,1)),'o'),(1.05,S_(z=-3.35,sx=2,n=-12,AL=(-.14,-.20,1.12),AR=(-.14,-.20,1.0),cL=30,Sp=(-.08,0,1)),'i'),(1.2,S_(z=-3.6,sx=2,n=-12,AL=(-.14,-.20,1.12),AR=(-.14,-.20,1.0),cL=30,Sp=(-.08,0,1)),'l')])),
'emerge':(1.5,0,keys([(0,S_(z=-3.4,sx=6,n=-20,AL=(-.10,-.24,1.12),AR=(-.12,-.24,1.0),cL=-20,Sp=(-.05,0,1)),'l'),(.34,S_(z=.72,rx=-6,sx=-14,n=4,AL=(-.02,-.14,1.10),AR=(-.02,-.14,1.0),cL=-22,Sp=(-.30,0,1),lu=-.10),'o'),(.75,S_(z=.60,rx=-5,sx=-12,n=2,AL=(.02,-.12,.86),AR=(.0,-.12,.80),cL=-20,Sp=(-.34,0,1),lu=.05),'s'),(1.5,S_(),'s')])),
# folded in on herself: she comes apart here and gathers somewhere else
'blink':(1.4,0,keys([(0,S_(),'s'),(.45,S_(z=.40,rx=8,sx=14,n=6,sz=10,AL=(-.72,-.22,.34),AR=(-.56,-.24,.20),cL=40,Sp=(.0,-.05,1)),'o'),(.85,S_(z=.44,rx=8,sx=14,n=6,sz=-10,AL=(-.72,-.22,.36),AR=(-.56,-.24,.22),cL=40,Sp=(.0,-.05,1)),'s'),(1.4,S_(),'s')])),
'stun':(2.2,0,lambda t:S_(z=.10+.02*si(t,2.2),x=.03*si(t,2.2),rx=14,sx=16,n=6+5*si(t,2.2,1),nz=14*si(t,2.2,.6),AL=(-.34,-.26,-.26),AR=(-.26,-.42,.02),cL=20,Sp=(-.10,-.30,1),lx=6*si(t,2.2),lz=5*si(t,2.2,1),lu=-.16)),
# at last she lies down, on the lid of her own grave, with her hands crossed
'death':(5.0,0,keys([(0,S_(),'s'),(.40,S_(z=.44,rx=-6,sx=-18,n=8,AL=(.06,-.02,.52),AR=(.02,-.04,.40),cL=-20,Sp=(-.4,0,1)),'o'),(1.5,S_(z=.18,rx=4,sx=14,n=10,AL=(-.70,-.26,.24),AR=(-.50,-.26,.10),cL=20,Sp=(-.1,0,1),lb=-.05),'s'),(3.2,S_(z=-.74,rx=-84,sx=0,n=2,AL=(-.80,-.13,.10),AR=(-.04,.42,-.02),cL=26,Sp=(-.05,.03,1),Sb=(-1,.05,0),lb=-.14,lu=-.15),'s'),(3.7,S_(z=-.80,rx=-88,sx=0,n=4,AL=(-.80,-.13,.10),AR=(-.04,.42,-.02),cL=26,Sp=(-.05,.03,1),Sb=(-1,.05,0),lb=-.14,lu=-.15),'s'),(5.0,S_(z=-.80,rx=-88,sx=0,n=4,AL=(-.80,-.13,.10),AR=(-.04,.42,-.02),cL=26,Sp=(-.05,.03,1),Sb=(-1,.05,0),lb=-.14,lu=-.15),'l')])),
}
# ---------- the robe: eight hanging chains, light and slow like cloth under water, simulated into every clip
def robe_sim(Xs,loop,wind,floor):
    st=None;passes=3 if loop else 1;dt=1/30/4
    for ps in range(passes):
        out=[]
        for fi,X in enumerate(Xs):
            Xp=Xs[fi-1] if fi else (Xs[-1] if loop else X);M=X[root]@np.linalg.inv(RW[root]);Mq=Xp[root]@np.linalg.inv(RW[root]);tau=fi/30
            if st is None:st=[[[(M@np.r_[p,1])[:3] for p in pts]]*2 for pts in CPT]
            for sub in range(4):
                u=(sub+1)/4;new_=[]
                for k,pts in enumerate(CPT):
                    cur,old=st[k];Rm=M[:3,:3];new=[(Mq@np.r_[pts[0],1])[:3]*(1-u)+(M@np.r_[pts[0],1])[:3]*u]
                    for j in range(1,4):
                        v=(cur[j]-old[j])*.950;fl=.5*math.sin(tau*2.1+k*1.3+j)*(j/3);p=cur[j]+v+np.array([fl,wind*(j/3)*3.0+fl*.6,-1.5])*dt*dt*4
                        rest=pts[j]-pts[j-1];up=Rm@rest*.45+rest*.55;p+=(new[j-1]+up-p)*(.16 if j==1 else .10);L=np.linalg.norm(rest)
                        if floor:p[2]=max(p[2],.05)
                        d_=p-new[j-1];new.append(new[j-1]+d_/max(np.linalg.norm(d_),1e-6)*L)
                    new_.append([new,cur])
                # neighbours keep some distance, so the skirt never folds shut
                st=new_
            for k,pts in enumerate(CPT):
                new=st[k][0]
                for j in range(3):Rr=M[:3,:3];w0=Rr@(pts[j+1]-pts[j]);Q=between(w0,new[j+1]-new[j])@Rr;O=np.eye(4);O[:3,:3]=Q;O[:3,3]=new[j];X[CBN[k][j]]=O
            out.append(X)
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
# the game's player only turns bones, it doesn't slide them: the lid's small drifts are therefore written out as their own track
clips=[];SHOW={};LT={}
for nm,(dur,wind,fn) in CL.items():
    loop=nm in('idle','move','stun');nf=round(dur*30)+1;Ps=[fn(min(dur,f/30)) for f in range(nf)];Xs=[pose(p) for p in Ps];LT[nm]=[[round(p.get('lu',0),3),round(p.get('lb',0),3)] for p in Ps[::3]]
    if loop:Xs=Xs[:-1]
    Xs=robe_sim(Xs,loop,wind,nm not in('sink','emerge'))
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
o4=np.argsort(-AW[:,perm],axis=1)[:,:4];w4=np.take_along_axis(AW[:,perm],o4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1);o4=np.where(wi>0,o4,0)
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':2.6,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3],'crack':[n3,len(AT)]},'fx':{'lid':LT,'heart':[0,1.76,.20]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
if len(sys.argv)>3:np.savez(sys.argv[3],AP=AP0,AT=AT,AC=AC,cl=np.array(['x']*len(AP)),AW=AW,RW=np.array(RW),rng=[n1,n2,n3],**{'X_'+k:np.array([[X[i] for i in range(nb)] for X in v[::3]]) for k,v in SHOW.items()})
