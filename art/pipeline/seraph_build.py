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
    if c[2]>2.27 and abs(c[0])>.128+.0*c[2]:kill.append(f)
print('helm feather faces cut',len(kill));bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(ms.data);bm.free()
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
warm=(RG[:,0]-RG[:,2])/np.maximum(RG.max(1),.02);L=RG.mean(1);print('luma',np.percentile(L,[5,50,90,98]).round(3),'warm',np.percentile(warm,[5,50,90,98]).round(3))
C=np.zeros((n,3))
for i in range(n):
    e=CV[i];g_=float(sm(.20,.38,warm[i])*sm(np.percentile(L,60),np.percentile(L,88),L[i]))
    c=np.array([72,68,82])*(.70+.60*UP[i])*(1+.45*np.clip(e,-.8,1))*(.92+.16*rng.rand());C[i]=mix3(c,np.array([196,148,68])*(1+.2*e),g_)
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
nb=len(names);W=np.zeros((n,nb));W[:,:W0.shape[1]]=W0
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
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)];AT=np.r_[T,np.concatenate(XT)];n1=len(AT)
print('points',len(AP),'body',len(T),'wings',n1-len(T),'bones',nb)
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
VEC={'AL':(0,0,0),'AR':(0,0,0),'HL':(0,0,0),'HR':(0,0,0),'w0':(0,0,0,0,0),'w1':(0,0,0,0,0),'w2':(0,0,0,0,0)}
NB=B('neck')
# a wing pair's pose: (raise, sweep back, closing 0..1, bend at the wrist, twist); positive bend lets the outer wing trail behind the stroke
FOLD=((81,-38),(84,-48),(66,-35))# closed: the forearm drops beside her, the hand turns back in line with it
CLO=dict(w0=(-66,-4,1,0,-12),w1=(-24,-10,1,0,-14),w2=(22,-14,1,0,-6));SPEAR=dict(w0=(-88,34,1,0,14),w1=(-48,32,1,0,22),w2=(-4,28,1,0,40))
def wings(D,p):
    for (sd,i),q in WB.items():
        up,sw,cl,bd,tw=p.get(f'w{i}',(0,)*5);tw+=(-14,-22,-40)[i];sx=1 if sd=='L' else -1;g=WG[i]# their faces lean up, toward the game's high camera
        D[q['h']]=R(0,0,sw*sx)@R(tw,0,0)@R(0,-up*sx,0)
        D[q['f']]=R(0,-(bd*.5-FOLD[i][0]*cl)*sx,sw*.18*sx);D[q['w']]=R(0,-(bd*.5-FOLD[i][1]*cl)*sx,0)
        fan=(g['p1']-g['p0'])*.72*cl
        for j,k in enumerate(q['p']):D[k]=R(0,(fan*(1-j/2)+0)*sx,0)
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sx')/3,g('sy')/3,g('sz')/3)
    D[NB]=R(g('n')*.4,g('hy')*.4,g('nz')*.4);D[B('Head')]=R(g('n')*.6,g('hy')*.6,g('nz')*.6);wings(D,p)
    for a,sd,sx in SIDE:D[B(sd+'Hand')]=R(*g('H'+a,(0,0,0)));D[B(sd+'UpLeg')]=R(g('l'+a),0,0);D[B(sd+'Leg')]=R(g('k'+a),0,0);D[B(sd+'Foot')]=R(g('ft',38),0,0)
    X={}
    def fw(only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+[g('x'),g('y'),g('z')];X[i]=M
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
# z = how high she floats, w0 w1 w2 = the wing pairs from the top
ST=dict(z=.32,rx=3,sx=-3,n=8,lL=6,lR=-4,kL=10,kR=16,AL=(-.16,-.10,-.02),AR=(-.14,-.12,-.02),HL=(0,0,0))
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def beat(t,d,a,o=0):# the three pairs beat a little out of step
    r={}
    for i,(k,lag) in enumerate(((1.,0),(.9,.55),(.7,1.1))):
        x=si(t,d,-lag);y=si(t,d,-lag-.9);r[f'w{i}']=(a*k*x+o,a*.35*max(0,-y),.10*max(0,y),a*.55*k*y,0)
    return r
CL={
'idle':(4.0,lambda t:S_(z=.32+.045*si(t,4),n=8+3*si(t,4,-1),nz=4*si(t,4,1.2),**beat(t,4,6))),
'flap':(1.0,lambda t:S_(z=.75-.09*si(t,1,-.4),rx=6,**beat(t,1,27,2))),
'fold':(3.0,keys([(0,S_(),'s'),(.9,S_(z=.26,n=16,**CLO),'s'),(2.0,S_(z=.26,n=16,**CLO),'l'),(3.0,S_(),'s')])),
'dive':(2.4,keys([(0,S_(z=.6),'s'),(.8,S_(z=1.0,rx=-14,w0=(14,0,0,0,0),w1=(20,0,0,0,0),w2=(24,0,0,0,0)),'o'),(1.1,S_(z=1.1,rx=128,n=-30,lL=0,lR=0,kL=4,kR=4,AL=(-.2,-.3,.5),AR=(-.2,-.3,.5),**SPEAR),'i'),(1.7,S_(z=1.1,rx=128,n=-30,lL=0,lR=0,kL=4,kR=4,AL=(-.2,-.3,.5),AR=(-.2,-.3,.5),**SPEAR),'l'),(2.4,S_(z=.6),'o')])),
}
LOOP=('idle','flap')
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
    if loop:Xs[-1]=Xs[0]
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':2.6,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
