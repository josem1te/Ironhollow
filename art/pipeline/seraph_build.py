"""Build the Crimson Seraph for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python seraph_build.py <repo root> <out.json>
Reads art/models/seraph-rigged.glb (Meshy's two-legged rig) and -150k.glb (colours). Made here: six wings, feather by feather, on six bones each, and every
pose. The crimson stain is NOT in the colours: the game's shader paints it from the wings' resting shape, so phase 2 can spread it. Then pack with kite_pack.html?m=seraph3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/seraph-';TRIS=11000;K6=2.6/1.903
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
# ---------- body: thin it, drop the uneven helm feathers
s,arm,ms=load(MOD+'rigged.glb');arm.animation_data_clear();arm.data.pose_position='REST';bpy.context.view_layer.update()
KEEP=[b for b in arm.data.bones if not any(k in b.name for k in('head_end','headfront'))]
names=[b.name for b in KEEP];par=[names.index(b.parent.name) if b.parent else -1 for b in KEEP];RW=[W4(arm.matrix_world@b.matrix_local) for b in KEEP]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
import bmesh
MW=np.array(ms.matrix_world);bm=bmesh.new();bm.from_mesh(ms.data);kill=[]
for f in bm.faces:
    c=(MW@np.array([*f.calc_center_median(),1]))[:3]
    if c[2]>2.27 and abs(c[0])>.128 or c[2]<.64 or c[2]<1.02 and abs(c[0])<.21 and abs(c[1])<.13:kill.append(f)
print('helm feather and leg faces cut',len(kill));bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(ms.data);bm.free()
ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=min(1,TRIS/len(ms.data.loop_triangles));d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3]
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent));RW.append(M);return len(names)-1
CH='Spine';c_=B(CH);W0=np.zeros((n,len(names)));GN={g.index:(B(g.name) if g.name in names else B('Head')) for g in ms.vertex_groups}
for i,v in enumerate(me.vertices):
    for g in v.groups:W0[i,GN[g.group]]+=g.weight
W0/=np.maximum(W0.sum(1,keepdims=True),1e-9)
RG=np.zeros((n,3));CV=np.zeros(n);UP=np.zeros(n)
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.012)] or [kd.find(p)[1]];RG[i]=np.median(HC[ids],0);CV[i]=np.clip(np.mean(conv[ids]),-1,1);UP[i]=np.clip(HN[ids].mean(0)[2],0,1)
mix3=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
# blackened iron with worn gold edges, from the model's own colours
warm=(RG[:,0]-RG[:,2])/np.maximum(RG.max(1),.02);L=RG.mean(1);
C=np.zeros((n,3))
for i in range(n):
    e=CV[i];g_=float(sm(.16,.28,warm[i])*sm(np.percentile(L,60),np.percentile(L,88),L[i]))
    c=np.array([86,82,100])*(.50+.80*UP[i])*(1+.30*np.clip(e,-.8,1))*(.95+.10*rng.rand())*(1.25 if P[i][2]>2.1 else 1)*(.45+.55*float(sm(.7,1.3,P[i][2])));x_,y_,z_=P[i];g_*=1 if z_>2.1 or y_<-.12 and abs(x_)<.17 and z_>1.5 else 0;C[i]=mix3(c,np.array([212,164,80]),g_)
HS=.30# a slightly bigger head, so the helm reads on a phone
def headup(q):q=np.array(q,float);k=1+HS*float(sm(1.98,2.18,q[2]));return np.array([q[0]*k,-.04+(q[1]+.04)*k,2.06+(q[2]-2.06)*k if q[2]>2.06 else q[2]])
P=np.array([headup(q) if abs(q[0])<.30 and q[2]>1.98 else q for q in P])
# ---------- the wings. Each lies flat behind her in the resting shape: humerus, forearm, hand, and three fans of long feathers on the hand
# root (out,up,back), humerus angle and length, forearm angle and length (0 = straight up, 90 = straight out), first and last primary's angle and length, inner feathers' last angle and length
WG=[dict(r=(.08,1.98,.34),a1=40,l1=.40,a2=14,l2=.42,p0=6,p1=52,L0=.84,L1=.74,s1=98,S1=.42),
    dict(r=(.10,1.88,.25),a1=74,l1=.44,a2=54,l2=.46,p0=52,p1=104,L0=.92,L1=.78,s1=150,S1=.46),
    dict(r=(.09,1.72,.16),a1=128,l1=.36,a2=120,l2=.38,p0=118,p1=158,L0=1.12,L1=1.00,s1=186,S1=.62)]
XP,XT,XC,XW,XK=[],[],[],[],[]
def dr(a):return np.array([math.sin(rad(a)),0,math.cos(rad(a))])
WB={}
for i,g in enumerate(WG):
    for sd,sx in(('L',1),('R',-1)):
        f=lambda p:np.array([p[0]*sx,p[1],p[2]]);r=np.array([g['r'][0],g['r'][2],g['r'][1]]);e=r+dr(g['a1'])*g['l1'];w_=e+dr(g['a2'])*g['l2'];k=f'w{sd}{i}'
        a=bone(k+'h','Spine',f(r));b=bone(k+'f',k+'h',f(e));h=bone(k+'w',k+'f',f(w_));F=[bone(k+f'p{j}',k+'w',f(w_)) for j in range(3)];WB[sd,i]=dict(h=a,f=b,w=h,p=F,r=r,e=e,t=w_)
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.02,-.05,-.10]));HLC=np.array([0,-.05,2.98]);HLR=.34;HL=[bone('haloA','Head',HLC),bone('haloB','Head',HLC)]
# the ribbons that take the place of legs: eight chains round the waist
NC=8;ZC=[1.36,.86,.32,-.30];LEN=ZC[0]-ZC[-1]
def ring(a,t,f=1.):rx=(.20+.16*t**.8+.60*t**2.2)*f;ry=(.16+.13*t**.8+.52*t**2.2)*f;return np.array([math.sin(a)*rx,-math.cos(a)*ry-.02+.10*t*t,ZC[0]-LEN*t])
TJ=[(ZC[0]-z)/LEN for z in ZC];CPT=[[ring(2*math.pi*k/NC,t) for t in TJ] for k in range(NC)];CBN=[]
for k in range(NC):
    q=[]
    for j in range(3):q.append(bone(f'rb{k}{"abc"[j]}',f'rb{k}{"abc"[j-1]}' if j else 'Hips',CPT[k][j]))
    CBN.append(q)
nb=len(names);one_=np.eye(nb);W=np.zeros((n,nb));W[:,:W0.shape[1]]=W0
def part(kind,v,f,c,wt):
    o=n+sum(map(len,XP));XP.append(np.array(v,float));XT.append(np.array(f)+o);XC.append(np.array(c,float));XK.append(kind);XW.append(np.array(wt))
def feather(sx,o,ang,ln,wd,y,cols,wt,bend=0,rows=9,kind='wing'):# a flat blade with a bright spine and a dark trailing edge, slightly cupped
    d=dr(ang);sd_=dr(ang+90);v=[];c=[];f=[];w=[]
    for r in range(rows):
        t=r/(rows-1);hw=wd*(.62+.55*t-.10*t*t)*(1-max(0,(t-.70)/.30)**2.1);bd=bend*t*t;m=o+d*ln*t+sd_*bd
        for q in(-1,-.25,.45,1):
            p=m+sd_*hw*q;p=np.array([p[0]*sx,y,p[2]]);v.append(p);sh={-1:1.06,-.25:1.0,.45:.90,1:EDGE}[q];c.append(np.array(mix3(cols[0],cols[1],t))*sh);w.append(wt(t))
    for r in range(rows-1):
        for q in range(3):
            a=r*4+q;t_=[[a,a+1,a+4],[a+1,a+5,a+4]];f+=t_+[z[::-1] for z in t_]
    part(kind,v,f,c,w)
EDGE=.62;LY=.044# layers sit exactly one cube apart, so the wing is a clean slab and not a fleck of gaps
BONE=([232,222,198],[206,192,168]);INN=([210,200,178],[186,172,150])
for i,g in enumerate(WG):
    for sd,sx in(('L',1),('R',-1)):
        q=WB[sd,i];y=g['r'][2];one=lambda *a:(lambda z:z)(sum((np.eye(nb)[k]*x for k,x in a),np.zeros(nb)));rg=np.random.RandomState(20+i)
        # long feathers of the hand, last one first so each lies over the next
        NP=5
        for j in range(NP):
            u=j/(NP-1);a=g['p0']+(g['p1']-g['p0'])*u;ln=(g['L0']+(g['L1']-g['L0'])*u)*(1-.05*(j%2))*(1+.05*rg.randn());fb=u*2;k0=min(1,int(fb));fr=fb-k0;wt=one((q['p'][k0],1-fr),(q['p'][k0+1],fr));o=q['t']+dr(g['a2'])*(-.06*u)
            feather(sx,o,a,ln,.105,y+LY*(j%2),BONE,lambda t,wt=wt:wt,bend=.05*(1 if i<2 else -1))
        # inner feathers along the forearm and humerus
        NS=4
        for j in range(NS):
            u=(j+.7)/(NS-.3);a=g['p1']+(g['s1']-g['p1'])*u;ln=g['L1']+(g['S1']-g['L1'])*u;ln*=1+.05*rg.randn();s_=u*(g['l1']+g['l2'])*.96
            if s_<g['l2']:o=q['t']+(q['e']-q['t'])*(s_/g['l2']);wt=one((q['f'],1)) if s_>.1 else one((q['f'],.6),(q['p'][2],.4))
            else:z=(s_-g['l2'])/g['l1'];o=q['e']+(q['r']-q['e'])*z;wt=one((q['f'],max(0,.5-z)),(q['h'],1-max(0,.5-z)))
            feather(sx,o,a,ln,.115,y+LY*(1-j%2),INN,lambda t,wt=wt:wt)
        # two layers of short feathers over the bones, front and back
        for lay,(fr_,n_,dy) in enumerate(((.50,6,1),(.25,7,2))):
            for j in range(n_):
                u=j/(n_-1);s_=u*(g['l1']+g['l2'])*.97;a=g['p0']+8+(g['s1']-g['p0']-14)*u**.9;ln=(g['L0']*(1-u)+g['S1']*1.15*u)*fr_*(1+.07*rg.randn())
                if s_<g['l2']:o=q['t']+(q['e']-q['t'])*(s_/g['l2']);wt=one((q['f'],1)) if s_>.09 else one((q['f'],.45),(q['p'][1],.55))
                else:z=(s_-g['l2'])/g['l1'];o=q['e']+(q['r']-q['e'])*z;wt=one((q['f'],max(0,.5-z)),(q['h'],1-max(0,.5-z)))
                for sg in(-1,1):feather(sx,o,a,ln,.105 if lay==0 else .085,y+LY*(.5+sg*(dy+.5)),([246,238,216],[222,210,186]) if lay else ([228,218,194],[196,183,160]),lambda t,wt=wt:wt,rows=6)
        # the arm itself: a pale ridge along the leading edge
        pts=[q['r'],q['r']*.5+q['e']*.5,q['e'],q['e']*.5+q['t']*.5,q['t'],q['t']+dr(g['p0'])*.16];rs=[.060,.062,.058,.052,.046,.012];ws=[one((q['h'],1)),one((q['h'],1)),one((q['h'],.5),(q['f'],.5)),one((q['f'],1)),one((q['f'],.5),(q['p'][0],.5)),one((q['p'][0],1))];v=[];c=[];f=[];w=[]
        for a,(p,r_) in enumerate(zip(pts,rs)):
            t=pts[min(5,a+1)]-pts[max(0,a-1)];t=t/np.linalg.norm(t);b=np.cross(t,[0,1,0])
            for m in range(6):x=2*math.pi*m/6;z=p+r_*(math.cos(x)*b+math.sin(x)*np.array([0,1.25,0]));v.append([z[0]*sx,y+.02+(z[1]-p[1])*1.5,z[2]]);c.append([176,142,86]);w.append(ws[a])
        for a in range(5):
            for m in range(6):p,r_=a*6+m,a*6+(m+1)%6;t_=[[p,r_,p+6],[r_,r_+6,p+6]];f+=t_+[z[::-1] for z in t_]
        part('wing',v,f,c,w)
# helm feathers: a matching pair, swept back
hd_=np.eye(nb)[B('Head')]
for sx in(1,-1):
    for j,(a,ln) in enumerate(((20,.36),(42,.32),(66,.25))):feather(sx,np.array([.155,0,2.44-.04*j]),a,ln*1.12,.070,.0+LY*j*.5,([246,238,216],[214,202,178]),lambda t:hd_,rows=6)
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
def chainw(a,t):
    w=np.zeros(nb);u=(a/(2*math.pi)*NC)%NC;k0=int(u);f=u-k0;f=f*f*(3-2*f)
    m1=float(sm(TJ[1]-.10,TJ[1]+.10,t));m2=float(sm(TJ[2]-.10,TJ[2]+.10,t));h=1-float(sm(.0,.07,t))
    for k,q in((k0%NC,1-f),((k0+1)%NC,f)):w[CBN[k][0]]+=q*(1-m1);w[CBN[k][1]]+=q*(m1-m2);w[CBN[k][2]]+=q*m2
    w*=1-h;w[B('Hips')]+=h;return w
# each ribbon is one long strip that narrows, twists a little and ends in a point; ash, charcoal and dried crimson, with a thin gold hem
RIB=([200,195,197],[70,64,78],[62,27,36],[70,64,78],[186,181,183],[70,64,78],[62,27,36],[70,64,78])
def ribbon(a0,wid,L,f,col,ph,rows=20,hem=True):
    v=[];c=[];ws=[];fc=[]
    for r_ in range(rows):
        u=r_/(rows-1);t=u*L;nar=(1-.45*u)*(1-max(0,(u-.86)/.14)**1.6*.92);a=a0+.16*math.sin(t*5+ph)*t
        for q in(-1,-.6,.6,1):
            m=ring(a+wid*.5*q*nar,t,f*(1+.05*math.sin(t*6+ph)*t));v.append(m);ws.append(chainw((a)%(2*math.pi),t));g_=hem and abs(q)==1 and u>.12;c.append(np.array([168,132,74] if 0 else col)*(.55+.45*float(sm(0,.25,t))))
    for r_ in range(rows-1):
        for q in range(3):a=r_*4+q;t_=[[a,a+1,a+4],[a+1,a+5,a+4]];fc+=t_+[z[::-1] for z in t_]
    part('cloth',v,fc,c,ws)
rg=np.random.RandomState(5)
for k in range(8):ribbon(2*math.pi*(k+.5)/8,.95,.62+.10*rg.rand(),.74,[44,40,50],k,rows=10,hem=False)
for k in range(8):ribbon(2*math.pi*k/8,(.62 if k in(0,4) else .74 if k%2 else .50),(1.0,.90,.96,.86,1.0,.88,.94,.92)[k],1.0-.10*(k%2),RIB[k],k*1.7)
# the sword of her post: a long plain blade, gold at the hilt, a line of light down the middle
O_=RW[SWD][:3,3];sp=lambda p:O_+np.array(p,float);BL=1.50
solid('sword',tube([sp([0,0,.17]),sp([0,0,-.10])],[.028,.030]),[70,60,66],SWD);solid('sword',tube([sp([0,0,.15]),sp([0,0,.20]),sp([0,0,.25])],[.03,.055,.02]),[206,160,80],SWD)
solid('sword',tube([sp([-.21,0,-.16]),sp([-.08,0,-.11]),sp([.08,0,-.11]),sp([.21,0,-.16])],[.024,.036,.036,.024]),[206,160,80],SWD)
v=[];c=[]
for t in(0,.5,.88,1.):
    z=-.12-BL*t;w_=.112*(1-.22*t) if t<1 else .004
    for x,y,k in((-w_,0,[236,232,224]),(0,-.022 if t<1 else 0,[188,186,194]),(w_,0,[236,232,224]),(0,.022 if t<1 else 0,[188,186,194])):v.append(sp([x,y,z]));c.append(k)
f=[]
for j in range(3):
    for q in range(4):a,b=j*4+q,j*4+(q+1)%4;f+=[[a,a+4,b],[b,a+4,b+4]]
solid('sword',(v,f),np.array(c,float),SWD)
for y in(-.026,.026):solid('lit',tube([sp([0,y,-.16]),sp([0,y,-.12-BL*.86])],[.014,.006],4),[255,226,150],SWD)
# the halo: a ring above the helm in two halves, so it can crack; two pale eyes behind the visor
for k,(a0,a1) in enumerate(((-.42,.52),(.56,1.54))):
    A=np.linspace(a0*math.pi,a1*math.pi,16);solid('lit',tube([HLC+[math.cos(x)*HLR,math.sin(x)*HLR,0] for x in A],[.020]+[.032]*14+[.020],5),[255,206,96],HL[k])
for sx in(1,-1):v,f=tube([headup([sx*.020,-.222,2.322])+[0,-.02,0],headup([sx*.078,-.190,2.342])+[0,-.02,0]],[.030,.024],5);solid('lit',(v,f),[255,246,214],B('Head'))
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.r_[T,np.concatenate(K_(['wing','cloth']))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))];n3=len(AT)
print('points',len(AP),'body, wings, cloth',n1,'sword',n2-n1,'light',n3-n2,'bones',nb)
# ---------- poses: she floats, so the body hangs from the hips; the arms reach for targets
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)]
root=B('Hips');order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
SPL=[B('Spine02'),B('Spine01'),B('Spine')];SIDE=(('L','Left',1),('R','Right',-1))
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={i:[j for j in order if j==i or i in anc(j)] for i in [B(a+b) for a in('Left','Right') for b in('Arm','Hand')]}
VEC={'Sp':(-.15,-.25,-1),'Sb':(-1,0,0),'AL':(0,0,0),'AR':(0,0,0),'HL':(0,0,0),'HR':(0,0,0),'w0':(0,0,0,0,0),'w1':(0,0,0,0,0),'w2':(0,0,0,0,0)}
NB=B('neck')
# a wing pair's pose: (raise, sweep back, closing 0..1, bend at the wrist, twist); positive bend lets the outer wing trail behind the stroke
FOLD=((81,-38),(84,-48),(66,-35))# closed: the forearm drops beside her, the hand turns back in line with it
CLO=dict(w0=(-66,-4,1,0,-12),w1=(-24,-10,1,0,-14),w2=(22,-14,1,0,-6));SPEAR=dict(w0=(-88,34,1,0,14),w1=(-48,32,1,0,22),w2=(-4,28,1,0,40))
def wings(D,p):
    for (sd,i),q in WB.items():
        up,sw,cl,bd,tw=p.get(f'w{i}',(0,)*5);tw+=(-14,-22,-40)[i]-(p.get('rx',0)+p.get('sx',0))*.85*(1-cl);sx=1 if sd=='L' else -1;g=WG[i]# their faces lean up, toward the game's high camera
        D[q['h']]=R(0,0,sw*sx)@R(tw,0,0)@R(0,-up*sx,0)
        D[q['f']]=R(0,-(bd*.5-FOLD[i][0]*cl)*sx,sw*.18*sx);D[q['w']]=R(0,-(bd*.5-FOLD[i][1]*cl)*sx,0)
        fan=(g['p1']-g['p0'])*.72*cl
        for j,k in enumerate(q['p']):D[k]=R(0,(fan*(1-j/2)+0)*sx,0)
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sx')/3,g('sy')/3,g('sz')/3)
    D[NB]=R(g('n')*.4,g('hy')*.4,g('nz')*.4);D[B('Head')]=R(g('n')*.6,g('hy')*.6,g('nz')*.6);wings(D,p)
    for a,sd,sx in SIDE:D[B(sd+'Hand')]=R(*g('H'+a,(0,0,0)));
    X={}
    def fw(only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+[g('x'),g('y'),g('z')+.14];X[i]=M
            else:X[i]=X[par[i]]@L
    fw()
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
    Cr=X[c_][:3,:3]@RW[c_][:3,:3].T;z=-np.array(g('Sp',VEC['Sp']),float);z/=np.linalg.norm(z);x=-np.array(g('Sb',VEC['Sb']),float);x-=z*(x@z);x/=np.linalg.norm(x);M=np.eye(4);M[:3,:3]=Cr@np.c_[x,np.cross(z,x),z];M[:3,3]=X[SWD][:3,3];X[SWD]=M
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
# z = how high she floats, w0 w1 w2 = the wing pairs from the top (raise, sweep back, closed, trail, twist), A = hand offset (out, back, up), Sp / Sb = where the blade and its edge point
def wg(u0=0,u1=None,u2=None,sw=0,bd=0):return dict(w0=(u0,sw,0,bd,0),w1=(u0*.9 if u1 is None else u1,sw,0,bd,0),w2=(u0*.7 if u2 is None else u2,sw,0,bd,0))
ST=dict(z=.10,rx=3,sx=-3,n=2,AL=(-.10,-.22,.06),AR=(-.04,-.24,.06),HL=(-20,0,0),Sp=(-.42,-.50,-.80),Sb=(-1,0,0),**wg(6))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def beat(t,d,a,o=0,sw=0):# the three pairs beat a little out of step
    r={}
    for i,(k,lag) in enumerate(((1.,0),(.9,.55),(.7,1.1))):x=si(t,d,-lag);y=si(t,d,-lag-.9);r[f'w{i}']=(a*k*x+o,sw+a*.35*max(0,-y),.10*max(0,y),a*.55*k*y,0)
    return r
HI=dict(AR=(-.42,-.10,1.18),Sp=(-.10,.35,1),Sb=(-1,0,0))# the sword raised over her head
CL={
'idle':(4.0,lambda t:S_(z=.10+.05*si(t,4),sx=-3+1.2*si(t,4,-.6),n=2+3*si(t,4,-1),nz=4*si(t,4,1.2),AL=(-.10,-.22,.06+.04*si(t,4,-.8)),AR=(-.04,-.24,.06+.02*si(t,4,-1)),**beat(t,4,6,2))),
'move':(1.8,lambda t:S_(z=.14+.05*si(t,1.8,-.4),rx=14,sx=3,n=-8,AL=(-.06,.04,.02),AR=(-.08,.02,.0),Sp=(-.2,.25,-1),**beat(t,1.8,13,4,14))),
# a cut from high on her sword side, down across the front; the wings beat with it
'swipe':(1.3,keys([(0,S_(),'s'),(.42,S_(z=.20,rz=-22,sz=-20,rx=-4,n=0,nz=22,AR=(-.12,.10,1.00),AL=(-.18,-.45,.25),Sp=(-.60,.45,.75),Sb=(.4,-.6,.6),**wg(26,20,14,-6)),'o'),(.54,S_(z=.06,rz=8,sz=14,rx=12,sx=6,y=-.12,n=-6,nz=-10,AR=(-.50,-.66,.22),AL=(.06,.10,.12),Sp=(-.05,-1,-.35),Sb=(.7,-.2,.7),**wg(-20,-16,-10,16,-12)),'i'),(.72,S_(z=.06,rz=24,sz=26,rx=11,sx=6,y=-.12,n=-4,nz=-24,AR=(-.92,-.40,.0),AL=(.08,.16,.16),Sp=(.80,-.45,-.45),Sb=(.4,.5,.7),**wg(-24,-18,-12,20,-6)),'o'),(1.3,S_(),'s')])),
'swipe2':(1.3,keys([(0,S_(),'s'),(.42,S_(z=.18,rz=26,sz=24,rx=-2,n=0,nz=-22,AR=(-.95,-.34,.35),AL=(.04,.12,.10),Sp=(.95,.10,.15),Sb=(.1,.8,.5),**wg(20,16,10,-4)),'o'),(.54,S_(z=.08,rz=-8,sz=-12,rx=10,sx=6,y=-.12,n=-6,nz=10,AR=(-.46,-.68,.34),AL=(-.05,-.10,.15),Sp=(-.02,-1,.02),Sb=(-1,0,.1),**wg(-14,-16,-10,16,-12)),'i'),(.72,S_(z=.08,rz=-24,sz=-26,rx=9,sx=5,y=-.12,n=-4,nz=22,AR=(.02,-.20,.42),AL=(-.20,-.30,.15),Sp=(-.95,-.25,.12),Sb=(-.3,.9,.1),**wg(-16,-20,-12,20,-6)),'o'),(1.3,S_(),'s')])),
# wings drawn back, then one long thrust with everything folded behind the blade
'dash':(1.4,keys([(0,S_(),'s'),(.46,S_(z=.24,rx=-8,sx=-8,y=.12,n=0,sz=-14,nz=12,AR=(-.18,.16,.42),AL=(-.30,-.55,.42),Sp=(.05,-1,.05),Sb=(0,-.05,1),**wg(30,26,20,-8)),'o'),(.62,S_(z=.12,rx=40,sx=10,y=-.18,n=-42,sz=10,AR=(-.38,-.52,.66),AL=(-.05,.20,.10),Sp=(0,-.80,.62),Sb=(0,.6,.8),**SPEAR),'i'),(.98,S_(z=.12,rx=42,sx=10,y=-.18,n=-44,sz=10,AR=(-.38,-.52,.68),AL=(-.05,.22,.10),Sp=(0,-.78,.64),Sb=(0,.6,.8),**SPEAR),'l'),(1.4,S_(),'s')])),
# she closes all six round herself, then throws them open
'nova':(1.7,keys([(0,S_(),'s'),(.60,S_(z=.0,rx=8,sx=14,n=12,AL=(-.50,-.36,.30),AR=(-.40,-.34,.10),Sp=(.0,-.10,-1),**CLO),'s'),(.80,S_(z=-.02,rx=9,sx=15,n=14,AL=(-.52,-.36,.30),AR=(-.42,-.34,.10),Sp=(.0,-.10,-1),**CLO),'l'),(.92,S_(z=.34,rx=-7,sx=-14,n=-8,AL=(.06,-.05,.50),AR=(.04,-.05,.40),Sp=(-.8,-.1,-.5),**wg(14,10,16,-10)),'o'),(1.25,S_(z=.32,rx=-6,sx=-13,n=-7,AL=(.06,-.03,.52),AR=(.04,-.03,.42),Sp=(-.8,-.1,-.5),**wg(20,14,18,-6)),'l'),(1.7,S_(),'s')])),
# the falling swords: hers goes up, and comes down as a signal
'swords':(1.9,keys([(0,S_(),'s'),(.60,S_(z=.30,rx=-6,sx=-10,n=-12,AL=(-.10,-.20,.10),**{**HI,'Sp':(-.05,.0,1)},**wg(24,20,10,-4)),'o'),(.88,S_(z=.33,rx=-7,sx=-11,n=-13,AL=(-.10,-.20,.12),**{**HI,'Sp':(-.05,.0,1)},**wg(28,24,12,-4)),'l'),(1.0,S_(z=.06,rx=9,sx=8,n=-2,AL=(-.02,.05,.05),AR=(-.30,-.58,.18),Sp=(.0,-.65,-.8),Sb=(-1,0,0),**wg(-22,-16,-8,12,-10)),'i'),(1.35,S_(z=.06,rx=9,sx=8,n=-2,AL=(-.02,.05,.05),AR=(-.30,-.58,.16),Sp=(.0,-.65,-.8),Sb=(-1,0,0),**wg(-18,-12,-6,10)),'l'),(1.9,S_(),'s')])),
# the point driven into the floor with both hands
'ring':(1.9,keys([(0,S_(),'s'),(.60,S_(z=.40,rx=-5,sx=-8,n=-4,AR=(-.52,-.44,.86),AL=(-.52,-.44,.94),Sp=(0,-.12,-1),**wg(28,24,18)),'o'),(.78,S_(z=.42,rx=-6,sx=-9,n=-4,AR=(-.52,-.44,.90),AL=(-.52,-.44,.98),Sp=(0,-.12,-1),**wg(30,26,20)),'l'),(.90,S_(z=-.04,rx=8,sx=10,n=8,AR=(-.52,-.46,.12),AL=(-.52,-.46,.22),Sp=(0,-.05,-1),**wg(-26,-20,-8,14,-14)),'i'),(1.35,S_(z=-.04,rx=8,sx=10,n=8,AR=(-.52,-.46,.12),AL=(-.52,-.46,.22),Sp=(0,-.05,-1),**wg(-20,-15,-6,12)),'l'),(1.9,S_(),'s')])),
# judgment: the free hand opens to heaven, then closes and falls
'judg':(2.1,keys([(0,S_(),'s'),(.70,S_(z=.26,rx=-6,sx=-12,n=-18,nz=-6,AL=(-.22,-.18,1.20),HL=(-30,0,0),AR=(.0,-.02,.05),Sp=(-.5,-.1,-1),**wg(22,16,8,-6)),'o'),(.95,S_(z=.28,rx=-7,sx=-13,n=-19,nz=-6,AL=(-.22,-.18,1.22),HL=(-30,0,0),AR=(.0,-.02,.06),Sp=(-.5,-.1,-1),**wg(25,19,10,-6)),'l'),(1.08,S_(z=.08,rx=7,sx=6,n=2,sz=-10,AL=(-.36,-.66,.40),HL=(20,0,0),AR=(.02,.08,.06),Sp=(-.5,.2,-1),**wg(-14,-10,-6,10,-8)),'i'),(1.5,S_(z=.08,rx=7,sx=6,n=2,sz=-10,AL=(-.36,-.66,.36),HL=(20,0,0),AR=(.02,.08,.06),Sp=(-.5,.2,-1),**wg(-10,-7,-4,8)),'l'),(2.1,S_(),'s')])),
# she calls the avatar: the blade upright before her face, wings open and still
'pray':(3.2,keys([(0,S_(),'s'),(.55,S_(z=.22,rx=0,sx=4,n=14,AR=(-.54,-.38,.42),AL=(-.54,-.38,.32),HL=(0,0,0),Sp=(0,-.10,1),Sb=(-1,0,0),**wg(10,8,8,-8)),'s'),(2.6,S_(z=.26,rx=0,sx=4,n=14,AR=(-.54,-.38,.44),AL=(-.54,-.38,.34),HL=(0,0,0),Sp=(0,-.10,1),Sb=(-1,0,0),**wg(15,12,12,-8)),'s'),(3.2,S_(),'s')])),
# take-off: down, wings up, one great stroke
'rise':(1.0,keys([(0,S_(),'s'),(.45,S_(z=-.10,rx=12,sx=12,n=8,AL=(-.05,.05,.0),AR=(-.05,.05,.0),**wg(40,38,30,-6)),'o'),(.72,S_(z=.30,rx=-4,sx=-10,n=-4,AL=(.0,.05,-.05),AR=(.0,.05,-.05),**wg(-44,-34,-20,10,-22)),'i'),(1.0,S_(z=.30,rx=2,**wg(8)),'s')])),
'hover':(1.0,lambda t:S_(z=.30-.10*si(t,1,-.4),rx=8,n=10,AL=(-.10,-.30,.25),AR=(-.10,-.20,.15),Sp=(-.5,-.4,-.8),**beat(t,1,27,4))),
'aim':(1.0,lambda t:S_(z=.30-.05*si(t,1),rx=22,sx=6,n=0,AR=(-.40,-.30,.90),AL=(-.10,.10,.30),Sp=(.0,-.80,-.60),Sb=(-1,0,0),**beat(t,1,8,30,-4))),
'dive':(1.0,lambda t:S_(z=.50,rx=118,sx=0,n=-34,AL=(-.05,.14,.0),AR=(-.44,-.24,1.16),Sp=(0,-.05,1),Sb=(-1,0,0),**SPEAR)),
# the landing throws all six wide
'land':(1.4,keys([(0,S_(z=.50,rx=60,n=-20,AR=(-.44,-.40,.90),Sp=(0,-.5,.8),**SPEAR),'l'),(.10,S_(z=-.16,rx=20,sx=16,n=4,AR=(-.40,-.55,.0),AL=(.05,.10,.30),Sp=(0,-.3,-1),**wg(16,6,18,-14)),'o'),(.75,S_(z=-.12,rx=17,sx=14,n=6,AR=(-.40,-.55,.02),AL=(.04,.08,.24),Sp=(0,-.3,-1),**wg(8,2,12,-8)),'s'),(1.4,S_(),'s')])),
'stun':(2.2,lambda t:S_(z=-.10+.02*si(t,2.2),x=.03*si(t,2.2),rx=14,sx=18,n=22+5*si(t,2.2,1),nz=12*si(t,2.2,.6),AL=(-.12,-.18,-.12),AR=(-.12,-.18,-.10),HL=(0,0,0),Sp=(-.3,-.3,-1),w0=(-46+3*si(t,2.2),6,.35,0,0),w1=(-40+3*si(t,2.2,.5),4,.3,0,0),w2=(-14,0,.2,0,0))),
# her entrance: she comes down closed like a tomb carving, and opens
'descend':(3.0,keys([(0,S_(z=.12,n=22,AR=(-.54,-.40,.10),AL=(-.54,-.40,.20),HL=(0,0,0),Sp=(0,-.05,-1),**CLO),'l'),(1.7,S_(z=.10,n=22,AR=(-.54,-.40,.10),AL=(-.54,-.40,.20),HL=(0,0,0),Sp=(0,-.05,-1),**CLO),'l'),(2.15,S_(z=.24,rx=-5,sx=-10,n=-6,AR=(.0,-.10,.10),AL=(.04,-.12,.30),Sp=(-.5,-.2,-1),**wg(20,14,14,-8)),'o'),(3.0,S_(),'s')])),
# relieved at last: she sets the point down, bows over the hilt, and the wings close round her
'death':(5.0,keys([(0,S_(),'s'),(.35,S_(z=.24,rx=-10,sx=-20,n=-16,AL=(.05,-.02,.40),AR=(.0,-.05,.20),Sp=(-.7,.0,-.7),**wg(24,18,12,-8)),'o'),(1.5,S_(z=-.24,rx=6,sx=8,n=10,AR=(-.54,-.46,.34),AL=(-.54,-.46,.44),HL=(0,0,0),Sp=(0,-.04,-1),**wg(-18,-14,-8,6)),'s'),(3.0,S_(z=-.50,rx=12,sx=20,n=34,AR=(-.54,-.44,.42),AL=(-.54,-.44,.52),HL=(0,0,0),Sp=(0,-.02,-1),**CLO),'s'),(5.0,S_(z=-.52,rx=13,sx=21,n=38,AR=(-.54,-.44,.42),AL=(-.54,-.44,.52),HL=(0,0,0),Sp=(0,-.02,-1),**CLO),'l')])),
}
WIND={'move':1.6,'dash':1.2,'dive':0}
LOOP=('idle','move','hover','aim','dive','stun')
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
                        v=(cur[j]-old[j])*.950;fl=.8*math.sin(tau*2.1+k*1.3+j)*(j/3);p=cur[j]+v+np.array([fl,wind*(j/3)*3.0+fl*.6,-1.5])*dt*dt*4
                        rest=pts[j]-pts[j-1];up=Rm@rest*.45+rest*.55;p+=(new[j-1]+up-p)*(.30 if j==1 else .20);L=np.linalg.norm(rest)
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
clips=[]
for nm,(dur,fn) in CL.items():
    loop=nm in LOOP;nf=round(dur*30)+1;Xs=[pose(fn(min(dur,f/30))) for f in range(nf)]
    if loop:Xs=Xs[:-1]
    Xs=robe_sim(Xs,loop,WIND.get(nm,0),nm not in('dive','hover','aim','descend'))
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':2.6,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
