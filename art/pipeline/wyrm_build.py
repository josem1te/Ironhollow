"""Build the Storm Wyrm for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python wyrm_build.py <repo root> <out.json>
Reads art/models/wyrm-rigged.glb (Meshy's four-legged rig) and -150k.glb (colours). Made here: the wings (arched struts, torn skin, the names),
the lightning, the bigger head, and every pose. The names and lightning are one index range (bolt) whose vertex colours are not colours:
r = the mark's own number, g = what it is (0 always lit, .5 a name lit from the start, 1 a name that wakes in phase 2, .75 lightning that wakes in phase 2), b = place along it.
Then pack with kite_pack.html?m=wyrm3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/wyrm-';TRIS=11000;HGT=3.3;CUBE=.060# CUBE must match Y3L.vx.size in the game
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
# ---------- body: thin, weights, colours
s,arm,ms=load(MOD+'rigged.glb');arm.animation_data_clear();arm.data.pose_position='REST';bpy.context.view_layer.update()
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
C=np.zeros((n,3));rng=np.random.RandomState(7);warm=np.zeros(n)
for i,p in enumerate(P):
    ids=[x[1] for x in kd.find_range(p,.012)] or [kd.find(p)[1]];q=np.median(HC[ids],0);e=float(np.clip(np.mean(conv[ids]),-1,1));up=float(np.clip(HN[ids].mean(0)[2],0,1));warm[i]=q[0]-q[2]
    b_=float(sm(-.01,.05,q[0]-q[2])*sm(.22,.40,q.mean()))
    iron=np.array([46,51,70])*(.50+.62*up)*(1+.55*np.clip(e,-.7,1))*(.94+.12*rng.rand());C[i]=iron*(1-b_)+np.array([196,184,158])*(.72+.3*up)*b_
print('body',len(T),'triangles',n,'points, bone-coloured',int((C[:,0]>120).sum()),'one cube',round(U,4))
# a slightly bigger head (it reads on a phone), grown about the back of the skull
HV=J('neck2');HS=.22;hw=W0[:,B('neck2')]+W0[:,B('head')];P=HV+(P-HV)*(1+HS*np.clip(hw,0,1))[:,None]
pk=KDTree(n);[pk.insert(p,i) for i,p in enumerate(P)];pk.balance()
# ---------- the wings. At rest each lies flat and open, level with his back, exactly one cube thick; the bones raise and fold them
ZW=(math.floor((.150-H0)*SC/CUBE)+.5)*CUBE/SC+H0;WS=.90
A_=lambda a:np.array([math.cos(rad(a)),math.sin(rad(a))])# 0 = straight out, 90 = straight back
RT=np.array([.075,-.33]);EL=RT+np.array([.24,.17])*WS;WR=EL+np.array([.30,-.34])*WS
FG=[dict(a=2,L=1.12,b=.13),dict(a=33,L=1.06,b=.11),dict(a=63,L=.96,b=.09),dict(a=92,L=.82,b=.07)]
def fin(g,u):d=A_(g['a']);q=np.array([d[1],-d[0]]);return WR+WS*g['L']*(d*u+q*g['b']*np.sin(np.pi*np.minimum(u,1)**.85)+0)
STR=lambda u:EL+WS*(A_(100)*.60*u+np.array([.05,0])*math.sin(math.pi*u))# where the skin hangs from the elbow
BOD=lambda u:RT+np.array([.035*math.sin(math.pi*u),.46*u])# where it meets his side
WB={}
for sd,sx in(('L',1),('R',-1)):
    f=lambda q:np.array([q[0]*sx,q[1],ZW]);k=f'w{sd}0';bone(k+'r','chest',f(RT));a=bone(k+'h',k+'r',f(RT));b=bone(k+'f',k+'h',f(EL));w_=bone(k+'w',k+'f',f(WR));st=bone(k+'s',k+'f',f(EL))
    F=[]
    for j,g in enumerate(FG):F.append((bone(k+f'{"abcd"[j]}0',k+'w',f(WR)),bone(k+f'{"abcd"[j]}1',k+f'{"abcd"[j]}0',f(fin(g,.48)))))
    WB[sd]=dict(r=B(k+'r'),h=a,f=b,w=w_,s=st,F=F)
nb=len(names);one=np.eye(nb);W=np.zeros((n,nb));W[:,:W0.shape[1]]=W0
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
def fw_(q,j,u):k=float(sm(.34,.62,u));a,b=q['F'][j];return one[a]*(1-k)+one[b]*k
PAN=[]# (left edge, right edge, their weights, how deep the arch between the tips is)
for j in range(3):PAN.append((lambda u,j=j:fin(FG[j],u),lambda u,j=j:fin(FG[j+1],u),lambda q,u,j=j:fw_(q,j,u),lambda q,u,j=j:fw_(q,j+1,u),.21))
PAN.append((lambda u:fin(FG[3],u),STR,lambda q,u:fw_(q,3,u) if u>.05 else one[q['w']],lambda q,u:one[q['s']],.24))
PAN.append((STR,BOD,lambda q,u:one[q['s']],lambda q,u:one[q['r']],.20))
HOLES=[(0,.62,.40,.10,.16),(1,.40,.52,.13,.10),(2,.60,.58,.10,.15),(3,.45,.62,.12,.13)]# panel, v, u, half length, half width
BLUE=(0,0,0)
for sd,sx in(('L',1),('R',-1)):
    q=WB[sd];p3=lambda z,dz=0:np.array([z[0]*sx,z[1],ZW+dz]);rg=np.random.RandomState(31 if sx>0 else 47);mk=0
    for pi,(ea,eb,wa,wb,sag) in enumerate(PAN):
        nu,nv=34,18;NT=[(rg.uniform(.1,.9),rg.uniform(.03,.07),rg.uniform(.06,.19)) for _ in range(5 if pi<4 else 3)]
        def edge(v):e=.985-sag*math.sin(math.pi*v)**.75;return e-max([d*max(0,1-abs(v-c)/w_) for c,w_,d in NT])
        def at(u,v):return ea(u)*(1-v)+eb(u)*v
        V=[];CC=[];WW=[];ix={};F=[]
        for a in range(nu):
            for b in range(nv):
                u=a/(nu-1);v=b/(nv-1);z=at(u,v);V.append(p3(z));WW.append(wa(q,u)*(1-v)+wb(q,u)*v)
                rib=min(v,1-v)*np.linalg.norm(eb(u)-ea(u));fold=.5+.5*math.sin(v*17+pi+3*u);t_=float(sm(.03,.0,edge(v)-u-.02));CC.append(np.array([31,34,50])*(.80+.34*fold*(1-u*.4)+.35*float(sm(.10,.0,rib)))*(1-.35*t_))
        for a in range(nu-1):
            for b in range(nv-1):
                u=(a+.5)/(nu-1);v=(b+.5)/(nv-1)
                if u>edge(v) or any(hp==pi and ((u-hu)/hl)**2+((v-hv)/hw_)**2<1 for hp,hv,hu,hl,hw_ in HOLES if (sx>0 or hp%2)):continue
                a0=a*nv+b;t_=[[a0,a0+1,a0+nv],[a0+1,a0+nv+1,a0+nv]];F+=t_+[z[::-1] for z in t_]
        part('wing',V,F,CC,WW)
        # the names: short broken marks in lines that run from rib to rib, like a ledger, on both faces of the skin
        if pi<4:
            for row in range(8):
                u=.25+.082*row;wd=np.linalg.norm(eb(u)-ea(u))/U;x=2.1+.8*rg.rand()
                while x<wd-3.6:
                    l=min(rg.choice([2,3,3,4,5]),wd-1.9-x);v0,v1=x/wd,(x+l)/wd;x+=l+rg.choice([1.5,1.5,2.2]);vm=(v0+v1)/2
                    if u>min(edge(v0),edge(vm),edge(v1))-.035 or any(hp==pi and abs(u-hu)<hl+.03 and abs(vm-hv)<hw_+(v1-v0)/2+.03 for hp,hv,hu,hl,hw_ in HOLES if (sx>0 or hp%2)):continue
                    lit=128 if rg.rand()<.30 else 255;id_=rg.randint(1,255);a,b=at(u,v0),at(u,v1);dn=at(u+.02,vm)-at(u,vm);dn/=np.linalg.norm(dn);segs=[(a,b)]
                    if rg.rand()<.34:c_=b if rg.rand()<.5 else a;segs.append((c_,c_+dn*2.0*U))
                    wt=wa(q,u)*(1-vm)+wb(q,u)*vm
                    for a,b in segs:
                        d=(b-a)/np.linalg.norm(b-a);e=np.array([-d[1],d[0]])*.58*U
                        for dz in(-.80*U,.80*U):part('lit',[p3(a-e,dz),p3(b-e,dz),p3(b+e,dz),p3(a+e,dz)],[[0,1,2],[0,2,3]],[[id_,lit,0],[id_,lit,255],[id_,lit,255],[id_,lit,0]],wt)
                    mk+=1
    print('names on the',sd,'wing',mk)
    # the struts: heavy at the wrist, drawn out to a point, bowed like the ribs of a vault
    IR=np.array([74,80,104.])
    for j,g in enumerate(FG):
        us=np.linspace(0,1.06,15);v,f=tube([p3(fin(g,u)) for u in us],[(.030-.021*u)*(1.15 if j==0 else 1) for u in us],6);part('wing',v,f,np.repeat([IR*(1.05-.25*u) if u<.93 else np.array([178,168,144.]) for u in us],6,0),np.repeat([fw_(q,j,u) for u in us],6,0))
    ar=[(RT-[.05,0],q['h'],.050),(RT*.5+EL*.5,q['h'],.052),(EL,None,.044),(EL*.5+WR*.5,q['f'],.038),(WR,None,.040)];wt=[one[q['h']],one[q['h']],.5*one[q['h']]+.5*one[q['f']],one[q['f']],.5*one[q['f']]+.5*one[q['w']]]
    v,f=tube([p3(a) for a,_,_ in ar],[r for *_,r in ar],7);part('wing',v,f,np.repeat([IR*.80,IR*.95,IR*1.05,IR*.95,IR*1.05],7,0),np.repeat(wt,7,0))
    for (o,d_,ln,k) in((WR,(-.35,-1),.20,'w'),(WR,(.45,-1),.13,'w'),(EL,(-.1,1),.10,'f')):# claws at the wrist, a spur at the elbow
        d_=np.array(d_)/np.linalg.norm(d_);v,f=tube([p3(o),p3(o+d_*ln*.5,.02),p3(o+d_*ln,-.01)],[.030,.022,.004],6);part('wing',v,f,[190,178,152],one[q[k]])
    # lightning along the leading edge: a broken line that wakes in phase 2
    def zig(pts,wts,w0,g_,sd_,lift):
        rz=np.random.RandomState(sd_)
        for i in range(len(pts)-1):
            a,b=np.array(pts[i]),np.array(pts[i+1]);d=b-a;l=np.linalg.norm(d);d/=l;sid=np.cross(d,[0,0,1.]);sid/=max(np.linalg.norm(sid),1e-6)
            for face in lift:
                o=np.array(face);e=sid*w0 if abs(o[2])>1e-6 else np.array([0,0,w0]);part('lit',[a+o-e,b+o-e,b+o+e,a+o+e],[[0,1,2],[0,2,3]],[[17*(i%15),g_,0],[17*(i%15),g_,255],[17*(i%15),g_,255],[17*(i%15),g_,0]],[wts[i],wts[i+1],wts[i+1],wts[i]])
    us=np.linspace(.02,.98,19);jz=np.random.RandomState(3+sx)
    pts=[p3(fin(FG[0],u)+(jz.rand(2)-.5)*[.0,.045]) for u in us];zig(pts,[fw_(q,0,u) for u in us],.45*U,191,5,[(0,0,(1.9)*U),(0,0,-1.9*U)])
# ---------- lightning down his spine, eyes
def topz(y,x=0):
    ids=[i for i in range(n) if abs(P[i,1]-y)<.025 and abs(P[i,0]-x)<.035 and C[i,0]<110];return max(P[ids,2]) if ids else None
def surf(y,x):
    z=topz(y,x);i=pk.find([x,y,z if z else .1])[1];return np.array([x,y,(z or P[i,2])+.8*U]),W[i]
for sx in(-1,1):
    ys=np.linspace(-.44,.95,34);rz=np.random.RandomState(9+sx);L_=[]
    for i,y in enumerate(ys):
        ids=np.where(np.abs(P[:,1]-y)<.03)[0];xc=float(np.median(P[ids,0])) if len(ids) else 0;top=ids[np.argmax(P[ids,2])] if len(ids) else 0;xc=float(P[top,0]);z_,w_=surf(y,xc+sx*(.040+.034*rz.rand()));L_.append((z_,w_))
    zig([a for a,_ in L_],[b for _,b in L_],.42*U,0,8+sx,[(0,0,.0001)])
hd=P[hw>.6];HB=(hd.min(0),hd.max(0));print('head box',np.round(HB,3).tolist())
cx=-.03
for sx in(-1,1):
    k=pk.find([cx+sx*.13,-.895,.335])[1];e=P[k];nn=np.array([sx*.8,-.45,.35]);nn/=np.linalg.norm(nn);v,f=tube([e+nn*.004+np.array([-sx*.004,.034,.006]),e+nn*.012,e+nn*.004+np.array([sx*-.02,-.034,-.010])],[.006,.017,.005],6);part('lit',v,f,[0,64,128],one[B('neck2')])
AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W,np.concatenate(XW)]
K_=lambda k:[t for t,q in zip(XT,XK) if q==k];AT=np.r_[T,np.concatenate(K_('wing'))];n1=len(AT);AT=np.r_[AT,np.concatenate(K_('lit'))];n2=len(AT);assert len(AP)<65536
print('points',len(AP),'triangles',n1,'light',n2-n1,'bones',nb)
# ---------- poses
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)];LEG={}
for sd in 'LR':
    LEG['F'+sd]=[B('frontUpr.'+sd),B('frontLwr.'+sd),B('frontHorselink.'+sd),B('frontFoot.'+sd),B('frontToe.'+sd)]
    LEG['R'+sd]=[B(f'rearLeg.{sd}_01'),B('rearLwr.'+sd),B('rearHorselink.'+sd),B(f'rearLeg.{sd}_04'),B('rearFoot.'+sd),B('rearToe.'+sd)]
root=B('root');SPL=[B(k) for k in('hips','spine2','spine_03','chest')];TAIL=[B(k) for k in('tail1','tail_02','tail2','tail3','tail4','tail_06','tail_07')];NK=[B('neck_01'),B('neck_02'),B('neck1')];HEAD=B('neck2')
order=[]
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
def anc(j):
    o=[]
    while par[j]>=0:j=par[j];o.append(j)
    return o
SUB={k:[j for j in order if j==c[0] or c[0] in anc(j)] for k,c in LEG.items()}
# Meshy's tail bends to one side and curls up at the tip: straighten it first
TZ=(8,14,10,-6,-22,-22,0);TX=(-4,-2,-4,-4,-16,-34,-10)
# a wing: up (raise), sw (sweep back), cl (closing 0..1), bd (how far the fingers trail behind the stroke), tw (nose of the wing up or down)
FA=[a['a'] for a in FG]
def wings(D,p):
    for sd,q in WB.items():
        sx=1 if sd=='L' else -1;up,sw,cl,bd,tw=p.get('w'+sd,p.get('w',(0,0,0,0,0)));Z=lambda a:R(0,0,a*sx)
        dh=sw+44*cl;df=sw-62*cl;D[q['h']]=R(tw)@R(0,-up*sx,0)@Z(dh);el=np.array([.3*sx,-.34,0]);el/=np.linalg.norm(el);D[q['s']]=Z(sw*.6-8*cl-df);D[q['f']]=Z(df-dh)@axrot(np.cross(el,[0,0,1.]),rad(bd*.35))
        for j,(a,b) in enumerate(q['F']):
            t=sw+(94+(j-1.5)*5-FA[j])*cl**.9;d=np.array([A_(FA[j])[0]*sx,A_(FA[j])[1],0]);k=np.cross(d,[0,0,1.]);D[a]=Z(t-df)@axrot(k,rad(bd*(.5-.05*j)));D[b]=axrot(k,rad(bd*.8))
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sp')/4,g('sy')/4,g('sz')/4)
    for i in NK:D[i]=R(g('n')/3,0,g('nz')/3)
    D[HEAD]=R(g('h'),g('hy'),g('hz')+4)
    for k,i in enumerate(TAIL):D[i]=R(TX[k]+g('t')/7,0,TZ[k]+g('tz')*(.10+.05*k))
    wings(D,p)
    def fw(X,only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+(np.array([g('x'),g('y'),g('z')+g('air')]) if i==root else 0);X[i]=M
            else:X[i]=X[par[i]]@L
        return X
    X=fw({});ik=g('ik',1);lift=np.array([0,0,g('air')])
    for k,c in LEG.items():
        tgt=RW[c[3]][:3,3]+np.array(g(k,(0,0,0)))+lift;ang=np.zeros(4)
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
HALF=(40,6,.62,6,0);SHUT=(26,4,1,0,0);OPEN=(34,-6,0,-4,-8)
ST=dict(z=-.012,n=-16,h=8,w=HALF,FL=(.01,-.03,0),FR=(-.01,.04,0),RL=(.015,.03,0),RR=(-.015,-.05,0))
FLY=dict(air=.62,rx=-14,sp=-4,n=4,h=16,t=16,ik=0,kFL=(38,-62,20),kFR=(30,-54,16),kRL=(46,-20,16),kRR=(38,-12,12))
def mix(a,b,u):
    o={}
    for k in set(a)|set(b):
        d0=(0,0,0) if len(k)>1 and k[-2:] in LEG and k[0]!='p' else HALF if k[0]=='w' else (1 if k=='ik' else 0);x,y=a.get(k,d0),b.get(k,d0);o[k]=tuple(np.array(x)*(1-u)+np.array(y)*u) if isinstance(d0,tuple) else x*(1-u)+y*u
    return o
E_={'s':lambda u:u*u*(3-2*u),'i':lambda u:u*u,'o':lambda u:1-(1-u)**2,'l':lambda u:u}
def keys(K):
    def f(t):
        for (a,p,_),(b,q,e) in zip(K,K[1:]):
            if t<=b:return mix(p,q,E_[e]((t-a)/(b-a)))
        return K[-1][1]
    return f
S_=lambda **k:{**ST,**k}
si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def beat(t,d,a0,a1):# down fast, up slowly, the tips always a little late
    u=(t/d)%1;w_=u/.42*.5 if u<.42 else .5+(u-.42)/.58*.5;c=math.cos(2*math.pi*w_);l=math.sin(2*math.pi*w_);return (a0+a1)/2+(a0-a1)/2*c,l
def hover(t):
    a,l=beat(t,1.2,58,-26);return {**FLY,'air':.62-.05*math.cos(2*math.pi*t/1.2+.5),'w':(a,-2+6*max(0,-l),.16*max(0,-l),-30*l,-6),'t':16+5*l,'n':4-3*l,'tz':6*si(t,2.4)}
CL={
'idle':(3.0,lambda t:S_(z=-.012+.005*si(t,3),n=-16+2*si(t,3,-.6),h=8-1.5*si(t,3,-1),hz=3*si(t,3,1),tz=8*si(t,3),w=(40+2.5*si(t,3,-.4),6,.62-.02*si(t,3,-.4),6,0))),
'shut':(3.0,lambda t:S_(z=-.012+.005*si(t,3),n=-16+2*si(t,3,-.6),h=8-1.5*si(t,3,-1),tz=8*si(t,3),w=(26+1.5*si(t,3,-.4),4,1,0,0))),
'spread':(3.0,keys([(0,S_(w=SHUT),'s'),(.35,S_(z=-.05,n=2,h=2,w=SHUT),'s'),(1.0,S_(z=.0,rx=-5,n=-20,h=14,w=(46,-14,0,-16,-14),t=-8),'o'),(1.3,S_(z=.0,rx=-4,n=-18,h=14,w=OPEN,t=-6),'s'),(2.2,S_(z=.0,rx=-4,n=-19,h=14,w=(37,-7,0,-1,-8),t=-6),'s'),(3.0,S_(w=SHUT),'s')])),
'hover':(2.4,hover),
}
# ---------- everything into the game's space (y up, facing +z), feet on the ground
oy=-.12;gx=0.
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':HGT,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'bolt':[n1,n2]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
