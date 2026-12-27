"""Build the Slag Hound Alpha for the game (build-time only, needs bpy 5.3.1 + numpy).
usage: python hound_build.py <repo root> <out.json>
Reads art/models/slag-hound-{walk,run}.glb (Meshy's four-legged rig) and -150k.glb (texture for the cracks).
Thins the body, colours it, gives it a real lower jaw (Meshy's jaw bones bend the whole snout), adds the chain, tag, eyes and throat,
poses every attack with the paws planted, and writes the same layout as warden3d.json. Then pack it with kite_pack.html?m=slaghound3d."""
import bpy,sys,json,math,struct,base64
import numpy as np
from mathutils.kdtree import KDTree
ROOT,OUT=sys.argv[1],sys.argv[2];MOD=ROOT+'/art/models/slag-hound-';TRIS=10000;HGT=3.2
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
# ---------- cracks and edges, read from the detailed model
s,_,hi=load(MOD+'150k.glb');me=hi.data;im=[i for i in bpy.data.images if i.size[0]>0][0];w,h=im.size;px=np.empty(w*h*4,'f4');im.pixels.foreach_get(px);px=px.reshape(h,w,4)
n=len(me.vertices);HP=np.empty(n*3);me.vertices.foreach_get('co',HP);HP=(np.c_[HP.reshape(-1,3),np.ones(n)]@np.array(hi.matrix_world).T)[:,:3];HN=np.empty(n*3);me.vertices.foreach_get('normal',HN);HN=HN.reshape(-1,3)
lv=np.empty(len(me.loops),int);me.loops.foreach_get('vertex_index',lv);uv=np.empty(len(me.loops)*2);me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
rgb=px[np.clip((uv[:,1]*h).astype(int),0,h-1),np.clip((uv[:,0]*w).astype(int),0,w-1),:3];crack=np.zeros(n);np.maximum.at(crack,lv,np.clip((rgb[:,0]-rgb[:,2])*4,0,1))
ed=np.empty(len(me.edges)*2,int);me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2);cen=np.zeros((n,3));cnt=np.zeros(n)
for a,b in ((0,1),(1,0)):np.add.at(cen,ed[:,a],HP[ed[:,b]]);np.add.at(cnt,ed[:,a],1)
conv=np.einsum('ij,ij->i',HP-cen/np.maximum(cnt,1)[:,None],HN)# > 0 on ridges and tips
for _ in range(3):
    t=np.zeros(n);np.add.at(t,ed[:,0],conv[ed[:,1]]);np.add.at(t,ed[:,1],conv[ed[:,0]]);conv=(conv+t/np.maximum(cnt,1))/2
conv/=np.percentile(conv,97)
print('dense',n,'crack points',int((crack>.45).sum()))
# the strongest crack lines only, thinned
F_=np.array([p.vertices[:3] for p in me.polygons]);k=crack>.42;f=F_[k[F_].sum(1)>=2]
u_=np.unique(f);mp=np.zeros(n,int)-1;mp[u_]=np.arange(len(u_));m2=bpy.data.meshes.new('c');m2.from_pydata(HP[u_].tolist(),[],mp[f].tolist());ob=bpy.data.objects.new('c',m2);s.collection.objects.link(ob)
bpy.context.view_layer.objects.active=ob;ob.select_set(True);w_=ob.modifiers.new('w','WELD');w_.merge_threshold=1e-5;bpy.ops.object.modifier_apply(modifier='w')
import bmesh
bm=bmesh.new();bm.from_mesh(ob.data);seen=set();kill=[]
for v0 in bm.verts:# drop specks
    if v0 in seen:continue
    st=[v0];isl=[];seen.add(v0)
    while st:
        v=st.pop();isl.append(v)
        for e in v.link_edges:
            o=e.other_vert(v)
            if o not in seen:seen.add(o);st.append(o)
    if len(isl)<14:kill+=isl
bmesh.ops.delete(bm,geom=kill,context='VERTS');bm.to_mesh(ob.data);tot=len(ob.data.polygons);dm=ob.modifiers.new('d','DECIMATE');dm.ratio=min(1,1600/max(tot,1));dm.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d')
ob.data.calc_loop_triangles();CR=np.array([v.co[:] for v in ob.data.vertices]);CF=np.array([t.vertices[:] for t in ob.data.loop_triangles]);hk=KDTree(n);[hk.insert(p,i) for i,p in enumerate(HP)];hk.balance();CN=np.array([HN[hk.find(p)[1]] for p in CR])
print('crack strips',tot,'->',len(CF),'triangles')
# ---------- body: thin, weights, colours
s,arm,ms=load(MOD+'walk.glb');s.frame_set(0);arm.data.pose_position='REST';bpy.context.view_layer.update()
names=[b.name for b in arm.data.bones];par=[names.index(b.parent.name) if b.parent else -1 for b in arm.data.bones];RW=[W4(arm.matrix_world@b.matrix_local) for b in arm.data.bones]
bpy.context.view_layer.objects.active=ms;ms.select_set(True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=1e-5);bpy.ops.object.mode_set(mode='OBJECT')
ms.data.calc_loop_triangles();d=ms.modifiers.new('d','DECIMATE');d.ratio=TRIS/len(ms.data.loop_triangles);d.use_collapse_triangulate=True;bpy.ops.object.modifier_move_to_index(modifier='d',index=0);bpy.ops.object.modifier_apply(modifier='d')
me=ms.data;MW=np.array(ms.matrix_world);P=np.array([(MW@np.array([*v.co,1]))[:3] for v in me.vertices]);me.calc_loop_triangles();T=np.array([t.vertices[:] for t in me.loop_triangles]);n=len(P)
GN=[names.index(g.name) for g in ms.vertex_groups]
B=lambda k:names.index(k)
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent) if parent else -1);RW.append(M);return len(names)-1
HINGE=np.array([-.062,-.70,.115]);maw=bone('maw','head',HINGE)
W=np.zeros((n,len(names)+2));
for i,v in enumerate(me.vertices):
    for g in v.groups:W[i,GN[g.group]]+=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-9)
for k in names:# Meshy's snout and eyelid bones all follow the skull
    if k.startswith('jaw') or k.startswith('head_'):W[:,B('head')]+=W[:,B(k)];W[:,B(k)]=0
line=.115+(P[:,1]+.757)*.62;low=sm(.004,-.010,P[:,2]-line)*sm(-.70,-.765,P[:,1]);m=low*W[:,B('head')];W[:,maw]+=m;W[:,B('head')]-=m
kd=KDTree(len(HP));[kd.insert(p,i) for i,p in enumerate(HP)];kd.balance()
C=np.zeros((n,3));H0=P[:,2].min();
for i,p in enumerate(P):
    nb=kd.find_range(p,.020) or [kd.find(p)];ids=[x[1] for x in nb];c=np.sort(crack[ids])[-max(1,len(ids)//7):].mean();e=float(np.clip(np.mean(conv[ids]),0,1));up=float(np.clip(np.mean(HN[ids][:,2]),0,1));hgt=(p[2]-H0)/1.18
    st=np.array([36,44,64])*(.70+.55*hgt)+np.array([50,64,92])*(.60*e+.30*up);C[i]=st*(1+.38*W[i,B('head')]+.38*W[i,maw])
teeth=(low>0)|((P[:,1]<-.75)&(P[:,2]>line)&(P[:,2]<line+.045));
print('body',len(T),'triangles',n,'points; jaw points',int((low>.5).sum()))
# ---------- hard parts (kept as clean shapes): eyes, throat, chain, tag
HOT=[255,150,40]
XP,XT,XC,XW,XG=[],[],[],[],[]
def part(v,f,c,wt):
    XG.append(tuple(c)==tuple(HOT) or c[0]>200)# glowing parts go last, as their own index range
    o=n+sum(map(len,XP));XP.append(np.array(v,float));XT.append(np.array(f)+o);XC.append(np.tile(np.array(c,float),(len(v),1)) if np.ndim(c)==1 else np.array(c,float));q=np.zeros(W.shape[1])
    for k,x in wt.items():q[k]=x
    XW.append(np.tile(q,(len(v),1)))
def ball(c,r,M=np.eye(3),a=8,b=5):
    v=[];f=[]
    for j in range(b+1):
        for i in range(a):t=math.pi*j/b;u=2*math.pi*i/a;v.append(np.array(c)+M@(np.array([math.sin(t)*math.cos(u),math.sin(t)*math.sin(u),math.cos(t)])*r))
    for j in range(b):
        for i in range(a):p,q=j*a+i,j*a+(i+1)%a;f+=[[p,p+a,q],[q,p+a,q+a]]
    return v,f
def link(c,M,ra=.034,rb=.022,t=.0085,a=10,b=5):
    v=[];f=[]
    for i in range(a):
        u=2*math.pi*i/a;ce=np.array([ra*math.cos(u),rb*math.sin(u),0]);o=np.array([math.cos(u),math.sin(u),0])
        for j in range(b):w_=2*math.pi*j/b;v.append(np.array(c)+M@(ce+t*(math.cos(w_)*o+np.array([0,0,math.sin(w_)]))))
    for i in range(a):
        for j in range(b):p,q,r_,s_=i*b+j,((i+1)%a)*b+j,((i+1)%a)*b+(j+1)%b,i*b+(j+1)%b;f+=[[p,q,r_],[p,r_,s_]]
    return v,f
def box(c,M,sz):
    v=[np.array(c)+M@(np.array([x,y,z])*np.array(sz)/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)];return v,[[0,1,3],[0,3,2],[4,6,7],[4,7,5],[0,4,5],[0,5,1],[2,3,7],[2,7,6],[0,2,6],[0,6,4],[1,5,7],[1,7,3]]
HEAD=B('head');IRON=[92,94,104]
# eyes: on the skin under the brow, one each side
pk=KDTree(n);[pk.insert(p,i) for i,p in enumerate(P)];pk.balance();cx=float(np.median(P[(P[:,1]<-.8),0]))
for sx in(-1,1):
    q=np.array([cx+sx*.075,-.775,.195]);k=pk.find(q)[1];e=np.array(P[k])*.35+q*.65;part(*ball(e,np.array([.020,.040,.019]),R(rx=22,rz=sx*18)),HOT,{HEAD:1})
part(*ball([cx,-.785,.082],np.array([.030,.062,.016]),R(rx=30)),[255,110,24],{HEAD:.5,maw:.5})
# chain: links round the neck behind the cheek spikes, each riding on the skin next to it
cc=np.array([cx,-.50,.10]);ax=np.array([0,-.86,-.50]);ax/=np.linalg.norm(ax);u1=np.array([1.,0,0]);u2=np.cross(ax,u1);rel=P-cc;near=np.abs(rel@ax)<.045;an=np.arctan2(rel@u2,rel@u1);rr=np.linalg.norm(rel-np.outer(rel@ax,ax),axis=1)
rd=[]
for i in range(48):
    a=-math.pi+2*math.pi*i/48;dl=np.abs((an-a+math.pi)%(2*math.pi)-math.pi);q=rr[near&(dl<.22)];rd.append(np.clip(np.percentile(q,72) if len(q) else .22,.15,.29))
rd=np.array(rd);
for _ in range(4):rd=(np.roll(rd,1)+rd*2+np.roll(rd,-1))/4
ring=lambda a:cc+(np.interp((a+math.pi)/(2*math.pi)*48,np.arange(49),np.r_[rd,rd[0]])+.012)*(math.cos(a)*u1+math.sin(a)*u2)
pts=[ring(-math.pi+2*math.pi*i/400) for i in range(401)];ln=np.r_[0,np.cumsum([np.linalg.norm(pts[i+1]-pts[i]) for i in range(400)])];N=int(round(ln[-1]/.050))
for i in range(N):
    a=-math.pi+2*math.pi*np.interp(ln[-1]*i/N,ln,np.arange(401))/400;p=ring(a);t=ring(a+.02)-ring(a-.02);t/=np.linalg.norm(t);o=p-cc;o-=t*(o@t);o/=np.linalg.norm(o);b=np.cross(t,o);M=np.c_[t,b,o] if i%2 else np.c_[t,o,-b]
    q=W[pk.find(p)[1]];j=np.argsort(-q)[:3];part(*link(p,M),IRON,{int(x):q[x]/q[j].sum() for x in j if q[x]>0})
bot=min((ring(-math.pi+2*math.pi*i/200) for i in range(200)),key=lambda p:p[2]);bot=bot+np.array([0,-.02,.002]);tb=B('chest')
ta=bone('tagA',names[tb],bot);tg=bone('tagB','tagA',bot+np.array([0,0,-.055]))
part(*link(bot+[0,0,-.026],R(ry=90),ra=.036,rb=.024),IRON,{ta:1});part(*link(bot+[0,0,-.070],R(ry=90)@R(rx=90),ra=.030,rb=.022),IRON,{tg:1})
tc=bot+np.array([0,0,-.165]);part(*box(tc,np.eye(3),[.120,.024,.150]),[70,66,70],{tg:1});part(*box(tc,np.eye(3),[.102,.030,.132]),[44,42,48],{tg:1})
for g_ in range(2):# the miner's tally: two fives, scratched and glowing, on both faces
    for sy in(-1,1):
        zc=tc[2]+(.031 if g_==0 else -.031)
        for k in range(4):part(*box([tc[0]-.036+k*.024,tc[1]+sy*.016,zc],np.eye(3),[.010,.006,.044]),HOT,{tg:1})
        part(*box([tc[0],tc[1]+sy*.018,zc],R(ry=62),[.010,.006,.095]),HOT,{tg:1})
nb=len(names);AP=np.r_[P,np.concatenate(XP)];AC=np.r_[C,np.concatenate(XC)];AW=np.r_[W[:,:nb],np.concatenate(XW)[:,:nb]];AT=np.r_[T,np.concatenate([t for t,g_ in zip(XT,XG) if not g_])];NI_=len(AT);AT=np.r_[AT,np.concatenate([t for t,g_ in zip(XT,XG) if g_])];NG_=len(AT)
# ---------- cracks: thin strips cut from the detailed model, lying on the hide and moving with the nearest body points
cp=CR;q=[pk.find_n(p,3) for p in cp];cw=np.zeros((len(cp),nb))
for i,z in enumerate(q):
    for _,j,d in z:cw[i]+=W[j,:nb]/(d+.004)
cw/=cw.sum(1,keepdims=True);AT=np.r_[AT,CF+len(AP)];AP=np.r_[AP,cp+CN*.0035];AC=np.r_[AC,np.tile([240.,104,22],(len(cp),1))];AW=np.r_[AW,cw]
# ---------- poses
RL=[RW[i] if par[i]<0 else np.linalg.inv(RW[par[i]])@RW[i] for i in range(nb)];FL=['front','rear'];LEG={}
for sd in 'LR':
    LEG['F'+sd]=[B('frontUpr.'+sd),B('frontLwr.'+sd),B(f'frontLeg.{sd}_04'),B('frontHorselink.'+sd),B('frontToe.'+sd)]
    LEG['R'+sd]=[B(f'rearLeg.{sd}_01'),B('rearLwr.'+sd),B('rearHorselink.'+sd),B('rearFoot.'+sd),B('rearToe.'+sd)]
root=B('root');SPL=[B(k) for k in('spine1','spine2','spine_04','chest')];TAIL=[B(k) for k in('tail_01','tail2','tail4','tail_04')]
order=[];
while len(order)<nb:order+=[i for i in range(nb) if i not in order and (par[i]<0 or par[i] in order)]
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sp')/4,g('sy')/4,g('sz')/4)
    D[B('neck1')]=R(g('n'),0,g('nz'));D[HEAD]=R(g('h'),g('hy'),g('hz'));D[maw]=R(g('j'))
    for k,i in enumerate(TAIL):D[i]=R(g('t'),0,g('tz')*(1+.25*k))
    fk={k:g('k'+k,(0,0,0)) for k in LEG}
    def fw(X,only=None):
        for i in (only or order):
            L=RL[i].copy();Ri=RW[i][:3,:3];L[:3,:3]=L[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+(np.array([g('x'),g('y'),g('z')+g('air')]) if i==root else 0);X[i]=M
            else:X[i]=X[par[i]]@L
        return X
    X=fw({});ik=g('ik',1);lift=np.array([0,0,g('air')])
    for k,c in LEG.items():
        tgt=RW[c[3]][:3,3]+np.array(g(k,(0,0,0)))+lift;ang=np.zeros(4);base=[D[i] for i in c]
        def setl(a):
            D[c[0]]=axrot(np.array([0,1.,0]),a[3])@axrot(np.array([1.,0,0]),a[0]);D[c[1]]=axrot(np.array([1.,0,0]),a[1]);D[c[2]]=axrot(np.array([1.,0,0]),a[2]);fw(X,c)
        for _ in range(26):
            setl(ang);e=tgt-X[c[3]][:3,3]
            if np.linalg.norm(e)<1e-4:break
            J=np.zeros((3,4))
            for q in range(4):
                a=ang.copy();a[q]+=1e-3;setl(a);J[:,q]=(X[c[3]][:3,3]-(tgt-e))/1e-3
            st=J.T@np.linalg.solve(J@J.T+2e-4*np.eye(3),e);ang=np.clip(ang+np.clip(st,-.25,.25),-1.5,1.5)
        ang=ang*ik+np.array([*map(rad,fk[k]),0])*(1-ik);setl(ang)
        # the paw keeps its own angle to the ground, not the leg's
        i=c[3];want=R(g('p'+k))@RW[i][:3,:3];have=X[i][:3,:3];dl=want@have.T;an_=math.acos(np.clip((np.trace(dl)-1)/2,-1,1))
        if an_>1e-5 and ik>0:
            v=np.array([dl[2,1]-dl[1,2],dl[0,2]-dl[2,0],dl[1,0]-dl[0,1]]);nv=axrot(v,an_*ik)@have;Q=nv;Ri=RW[i][:3,:3];D[i]=Ri@(np.linalg.inv(X[par[i]][:3,:3]@RL[i][:3,:3])@Q)@Ri.T;fw(X,c[3:])
    return X
ST=dict(z=-.075,rx=2,n=9,h=-7,t=-3,j=2,FL=(.012,-.03,0),FR=(-.012,.03,0),RL=(.015,.02,0),RR=(-.015,-.03,0))
def mix(a,b,u):
    o={}
    for k in set(a)|set(b):
        d0=(0,0,0) if len(k)>1 and k[-2:] in LEG and k[0]!='p' else (1 if k=='ik' else 0);x,y=a.get(k,d0),b.get(k,d0);o[k]=tuple(np.array(x)*(1-u)+np.array(y)*u) if isinstance(d0,tuple) else x*(1-u)+y*u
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
CL={
'idle':(2.4,lambda t:S_(z=-.075+.007*si(t,2.4),n=9+2*si(t,2.4,-.6),h=-7-1.5*si(t,2.4,-1),hz=3*si(t,2.4,1),t=-3+2*si(t,2.4,-1),tz=5*si(t,2.4),j=4+3*si(t,2.4,-.5))),
'bite':(1.4,keys([(0,S_(),'s'),(.30,S_(y=.13,z=-.13,rx=-3,n=14,h=-16,j=14,t=4,hy=6),'o'),(.40,S_(y=-.20,z=-.07,rx=3,n=-15,h=-6,j=52,t=-10,hy=-4,FR=(-.012,-.22,0)),'i'),(.45,S_(y=-.26,z=-.08,rx=5,n=-10,h=8,j=0,t=-11,hy=-6,FR=(-.012,-.25,0)),'i'),(.70,S_(y=.03,z=-.11,rx=0,n=11,h=-14,j=16,hz=14,hy=10,t=3,FR=(-.012,-.10,0)),'s'),(.80,S_(y=-.22,z=-.07,rx=3,n=-15,h=-6,j=52,hz=-6,hy=-6,t=-10,FR=(-.012,-.20,0),FL=(.012,-.22,0)),'i'),(.85,S_(y=-.28,z=-.08,rx=6,n=-9,h=9,j=0,hz=-9,hy=-9,t=-9,FR=(-.012,-.14,0),FL=(.012,-.27,0)),'i'),(1.05,S_(y=-.20,z=-.08,rx=6,n=0,h=6,j=2,hy=-4,FR=(-.012,-.12,0),FL=(.012,-.25,0)),'o'),(1.4,S_(),'s')])),
'pounce':(1.6,keys([(0,S_(),'s'),(.50,S_(y=.12,z=-.215,rx=-3,n=13,h=-15,j=8,t=9),'o'),(.60,S_(y=.13,z=-.225,rx=-4,n=14,h=-16,j=10,t=11),'l'),(.72,dict(y=-.12,z=.02,air=.16,rx=-20,n=2,h=8,j=26,t=-6,FL=(.02,-.34,.16),FR=(-.02,-.38,.19),RL=(.01,.20,-.10),RR=(-.01,.22,-.10),pFL=-30,pFR=-30,pRL=45,pRR=45),'o'),(.90,dict(y=-.10,z=0,air=.30,rx=-3,n=-4,h=2,j=44,t=-10,FL=(.03,-.42,.17),FR=(-.03,-.45,.15),RL=(.01,.26,.06),RR=(-.01,.28,.06),pFL=-20,pFR=-20,pRL=60,pRR=60),'s'),(1.03,S_(y=-.10,z=-.06,air=.02,rx=13,n=-8,h=-4,j=30,t=14,FL=(.05,-.16,0),FR=(-.05,-.18,0),RL=(.02,.06,.12),RR=(-.02,.08,.12),pRL=30,pRR=30),'i'),(1.12,S_(y=-.10,z=-.19,rx=5,n=6,h=2,j=4,t=8,FL=(.05,-.16,0),FR=(-.05,-.18,0),RL=(.03,-.03,0),RR=(-.03,-.05,0)),'o'),(1.6,S_(),'s')])),
'tail':(1.3,keys([(0,S_(),'s'),(.40,S_(z=-.12,rz=-20,sz=-18,nz=-4,hz=-4,tz=-22,t=-2,n=12,h=-10),'o'),(.55,S_(z=-.10,rz=20,sz=14,nz=-4,tz=10,t=-1,n=8,h=-8,j=20),'i'),(.68,S_(z=-.10,rz=27,sz=18,nz=-2,hz=0,tz=34,t=1,n=8,h=-8,j=16),'o'),(1.3,S_(),'s')])),
'howl':(2.4,keys([(0,S_(),'s'),(.45,S_(y=.05,z=-.17,rx=2,n=20,h=4,j=0,t=5),'s'),(.80,S_(y=.03,z=-.03,rx=-8,sp=-10,n=-30,h=-22,j=40,t=-7),'o'),(1.70,S_(y=.03,z=-.025,rx=-9,sp=-11,n=-32,h=-24,j=46,t=-8),'l'),(2.4,S_(),'s')])),
'stun':(1.6,lambda t:S_(z=-.17+.012*si(t,.8),x=.02*si(t,1.6),rx=7,ry=5*si(t,1.6),n=20+4*si(t,.8,1),h=8,hz=16*si(t,1.6,.6),hy=9*si(t,1.6),j=14+4*si(t,.8),t=9,tz=7*si(t,1.6,-1),FL=(.07,-.07,0),FR=(-.07,.03,0),RL=(.05,.05,0),RR=(-.05,-.03,0))),
'death':(2.6,keys([(0,S_(),'s'),(.30,S_(y=.08,z=-.06,rx=-9,n=-16,h=-20,j=40,hy=12,t=-8),'o'),(.75,S_(y=-.03,z=-.21,rx=9,ry=6,n=16,h=6,j=20,hz=12,t=6,FL=(.09,-.06,0),FR=(-.05,.06,0)),'s'),(1.05,S_(y=-.03,z=-.23,rx=9,ry=10,n=10,h=-6,j=26,hz=-10,t=6,FL=(.09,-.06,0),FR=(-.05,.06,0)),'s'),(1.55,dict(x=-.10,y=0,z=-.34,ry=-78,rx=2,n=14,h=4,j=20,t=6,ik=0,kFL=(24,-18,10),kFR=(10,-30,14),kRL=(-14,22,-10),kRR=(4,14,-12)),'i'),(1.70,dict(x=-.10,y=0,z=-.33,ry=-84,rx=2,n=8,h=0,j=24,t=0,tz=8,ik=0,kFL=(30,-20,10),kFR=(14,-34,14),kRL=(-18,26,-10),kRR=(2,18,-12)),'o'),(2.6,dict(x=-.10,y=0,z=-.35,ry=-86,rx=2,n=16,h=10,j=8,t=0,tz=11,ik=0,kFL=(16,-26,12),kFR=(6,-38,16),kRL=(-8,24,-10),kRR=(6,16,-12)),'s')])),
}
# ---------- everything into the game's space (y up, facing +z), feet on the ground, HGT tall
SC=HGT/(P[:,2].max()-P[:,2].min());gx=(P[:,0].max()+P[:,0].min())/2*0+cx;oy=float((P[:,1].min()+P[:,1].max())/2)-.06;AX=np.array([[1,0,0],[0,0,1],[0,-1,0]],float)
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
clips=[];noT=AW[:,ta]+AW[:,tg]<.01
def clip(nm,dur,fn):
    nf=round(dur*30)+1;Q=np.zeros((nf,nb,4));H_=np.zeros((nf,3));lo=[]
    for f in range(nf):
        X=fn(min(dur,f/30));L=loc([G(X[o]) for o in perm])
        for b in range(nb):
            q=quat(L[b][:3,:3])
            if f and q@Q[f-1,b]<0:q=-q
            Q[f,b]=q
        H_[f]=L[perm.index(root)][:3,3]
        sk=np.array([G(X[i])@np.linalg.inv(G(RW[i])) for i in range(nb)]);v=np.einsum('nb,bij,nj->ni',AW[::5],sk,np.c_[AP,np.ones(len(AP))][::5]);lo.append(v[noT[::5],1].min())
    clips.append(({'n':nm,'d':dur,'nf':nf,'yaw':0},np.round(Q*32767).astype('<i2'),H_.astype('<f4')));print(f'{nm:7} {dur:.2f}s {nf} frames, lowest point {min(lo):.2f} to {max(lo):.2f}')
def meshy(f,nm):
    s,arm,_=load(MOD+f+'.glb');a=arm.animation_data.action;f0,f1=a.frame_range;fps=s.render.fps/s.render.fps_base;dur=(f1-f0)/fps
    def fn(t):
        q=f0+t*fps;s.frame_set(int(q),subframe=q-int(q));X={}
        for i in order:
            if names[i] in arm.pose.bones:X[i]=W4(arm.matrix_world@arm.pose.bones[names[i]].matrix)
            else:X[i]=X[par[i]]@RL[i]
        return X
    clip(nm,dur,fn)
assert perm[0]==root
meshy('walk','walk');meshy('run','run')
for k,(d_,f_) in CL.items():clip(k,d_,lambda t,f_=f_:pose(f_(t)))
# ---------- write
o4=np.argsort(-AW[:,perm],axis=1)[:,:4];w4=np.take_along_axis(AW[:,perm],o4,1);w4/=w4.sum(1,keepdims=True);wi=np.round(w4*255).astype(int);wi[:,0]+=255-wi.sum(1);o4=np.where(wi>0,o4,0)
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':HGT,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[len(T),NI_],'bolt':[NI_,NG_],'crack':[NG_,len(AT)]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones',N,'chain links; tag on',names[tb])
