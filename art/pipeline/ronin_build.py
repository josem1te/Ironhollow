"""Build the ronin for the game (build-time only, needs bpy 5.3.1 + numpy). No Meshy model: his whole body is tubes and plates made here, hung on the joints of
art/models/squire-rigged.glb (only the skeleton is read). usage: python ronin_build.py <repo root> <out.json>, then pack with kite_pack.html?m=ronin3d
Own bones: blade (rides the right hand, or sits in the scabbard: pose key sh), saya (scabbard, left hip), crk (the light in the cracked mask) and fan0..5 (the black blades
behind him). The game scales crk and fan* to nothing until phase two."""
import bpy,sys,json,math,struct,base64
import numpy as np
ROOT,OUT=sys.argv[1],sys.argv[2];V2='_v2' in OUT # v2 follows art/reference/ronin-gatekeeper-concept.webp (wide low hat, gold sash, torn skirts)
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
def W4(M):# world matrix without scale, metres: feet at 0, top of the hood at 2.6, facing -y
    A=np.array(M,float);O=np.eye(4);U,_,V=np.linalg.svd(A[:3,:3]);O[:3,:3]=U@V;O[:3,3]=A[:3,3];return O
rng=np.random.RandomState(11)
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=ROOT+'/art/models/squire-rigged.glb')
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
KEEP=[b for b in arm.data.bones if not any(k in b.name for k in('head_end','headfront'))]
names=[b.name for b in KEEP];par=[names.index(b.parent.name) if b.parent else -1 for b in KEEP];RW=[W4(arm.matrix_world@b.matrix_local) for b in KEEP]
B=lambda k:names.index(k);J=lambda k:RW[B(k)][:3,3]
def bone(name,parent,pos):
    M=np.eye(4);M[:3,3]=pos;names.append(name);par.append(B(parent));RW.append(M);return len(names)-1
CH='Spine';c_=B(CH);n=0
mix3=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t
IR0,IR1=[18,20,28],[104,110,126];CLO=[40,28,46];CLL=[66,46,70];STW=[136,122,98];STD=[78,68,56];PALE=[226,222,212];LIT=[246,222,160];LIH=[255,246,214];GLD=[204,164,82];GLH=[236,206,128];GLS=[142,106,48]
XP,XT,XC,XW,XK=[],[],[],[],[]
SWD=bone('blade','RightHand',J('RightHand')+np.array([-.045,-.015,-.070]))
MO=np.array([.205,-.150,1.01]);SD=np.array([.20,.86,-.46]);SD/=np.linalg.norm(SD);SAY=bone('saya','Hips',MO)# scabbard: its mouth, and the way it points
CRK=bone('crk','Head',np.array([0,-.10,1.74]));FANP=np.array([0,1.10 if V2 else .10,1.36]);# v2 builds the folded blades a metre behind him and hangs them back in place below: built in place they run through the hat, and the blocks there vanish with them
FAN=[bone(f'fan{i}',CH,FANP) for i in range(6)]
# the cloak: five chains from the shoulders, and two cord ends at his belt
CPT=[]
for g in(128,154,180,206,232):
    a=math.radians(g);CPT.append([np.array([rx*math.sin(a),.05-ry*math.cos(a),z]) for rx,ry,z in((.25,.13,1.44),(.34,.22,1.10),(.40,.28,.76),(.46,.34,.36))])
NA=5;NF=0;CPT.append([np.array(q,float) for q in((-.10,-.17,1.00),(-.11,-.20,.86),(-.12,-.21,.72),(-.12,-.21,.58))]);PA=[CH]*NA+['Hips']
if V2:# the two flying ends of his sash, and the tassel under the hilt
    CPT+=[[np.array(q,float) for q in Q] for Q in(((-.19,.13,1.05),(-.38,.24,1.06),(-.56,.34,1.02),(-.74,.42,1.00)),((-.18,.14,1.00),(-.34,.25,.93),(-.50,.35,.84),(-.66,.44,.78)),((.22,-.30,1.02),(.22,-.31,.95),(.22,-.315,.88),(.22,-.315,.72)))];PA+=['Hips','Hips','saya']
NC=len(CPT);CBN=[]
for k in range(NC):
    q=[]
    for j in range(3):q.append(bone(f'rb{k}{"abc"[j]}',f'rb{k}{"abc"[j-1]}' if j else PA[k],CPT[k][j]))
    CBN.append(q)
nb=len(names);one_=np.eye(nb)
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

H_=B('Head');HIP=B('Hips');S0,S1,S2=B('Spine02'),B('Spine01'),B('Spine')
TLD=np.array([-.28,-.46,.84])
def skin(kind,pts,rs,cols,ks,a=8,flat=1.,shade=.5):# ks: a bone, or (bone, bone, share of the second) at each point
    v,f=tube(pts,rs,a,flat);c=[];w=[];pts=np.array(pts,float)
    for i in range(len(pts)+2):
        for j in range(a if i<len(pts) else 1):
            q=i if i<len(pts) else (0 if i==len(pts) else len(pts)-1);k=ks[q];w.append(one_[k] if isinstance(k,int) else one_[k[0]]*(1-k[2])+one_[k[1]]*k[2])
            d=np.array(v[len(w)-1])-pts[q];d=d/max(np.linalg.norm(d),1e-6);c0=np.array(cols[q] if np.ndim(cols)>1 else cols,float);c.append(c0*(1-shade*.5+shade*float(d@TLD)))
    part(kind,v,f,c,w)
def slab(cen,u,v_,th,hw,hh,cols,wt,kind='body',rows=4,bow=0.):# a lamellar plate: rows of overlapping scales. u across, v_ down, th = thickness vector
    u=np.array(u,float);v_=np.array(v_,float);th=np.array(th,float);cen=np.array(cen,float);v=[];c=[];f=[]
    for r in range(rows):
        t0=-hh+2*hh*r/rows;t1=t0+2*hh/rows
        for t,o,cc in((t0,.45,cols[1]),(t1,1.,cols[0])):
            for s in(-1,-.34,.34,1):
                for q in(0,1):p=cen+u*hw*s+v_*t+th*((o if q else -.6)-bow*s*s);v.append(p);c.append(np.array(cc,float)*(1.0 if q else .5))
        b=r*16
        for q in range(3):
            i=b+q*2;j=i+2;f+=[[i+1,j+1,i+9],[j+1,j+9,i+9],[i,i+8,j],[j,i+8,j+8],[i,j,i+1],[j,j+1,i+1],[i+8,i+9,j+8],[j+8,i+9,j+9]]
        f+=[[b,b+1,b+8],[b+1,b+9,b+8],[b+6,b+14,b+7],[b+7,b+14,b+15]]
    f=f+[q[::-1] for q in f];part(kind,v,f,c,[wt(p) if callable(wt) else wt for p in v])
def ell(kind,cen,rx,ry,rz,colf,k,nu=14,nv=9,tilt=None,cut=None):
    v=[];c=[];f=[];cen=np.array(cen,float);T_=np.eye(3) if tilt is None else tilt
    for i in range(nv+1):
        a=math.pi*i/nv
        for j in range(nu):b=2*math.pi*j/nu;p=np.array([rx*math.sin(a)*math.sin(b),-ry*math.sin(a)*math.cos(b),rz*math.cos(a)]);v.append(cen+T_@p);c.append(colf(p,p/np.array([rx,ry,rz])))
    for i in range(nv):
        for j in range(nu):p,q=i*nu+j,i*nu+(j+1)%nu;f+=[[p,p+nu,q],[q,p+nu,q+nu]]
    part(kind,v,f,c,[one_[k]]*len(v))
# ---------- legs: wide torn trousers to under the knee, wrapped shins, split sandals
for sx,sd in((1,'Left'),(-1,'Right')):
    u,k,ft,to=(J(sd+b) for b in('UpLeg','Leg','Foot','ToeBase'));U_,K_,F_=B(sd+'UpLeg'),B(sd+'Leg'),B(sd+'Foot');lp=lambda a,b,t:a+(b-a)*t;o=np.array([sx*.03,.02,0])
    skin('body',[lp(u,k,-.06),lp(u,k,.25)+o*.5,lp(u,k,.62)+o,lp(u,k,.97)+o*1.2,lp(k,ft,.26)+o*1.5,lp(k,ft,.44)+o*1.6],[.125,.140,.150,.160,.175,.165],[CLO,CLL,CLO,CLL,CLO,CLO],[(HIP,U_,.6),U_,U_,(U_,K_,.5),K_,K_],9,1.,.9)
    skin('body',[lp(k,ft,.30),lp(k,ft,.5),lp(k,ft,.62),lp(k,ft,.78),lp(k,ft,.98)],[.075,.078,.066,.072,.060],[[84,82,88],[116,112,112],[70,68,76],[116,112,112],[70,68,76]],[K_]*5,7)
    skin('body',[ft+[0,.06,-.085],ft+[0,0,-.075],to+[0,0,.0],to+[0,-.09,-.005]],[.060,.070,.066,.045],[30,30,40],[F_]*4,6)
# ---------- hips, sash and the hanging panels of his armour
skin('body',[(0,.03,.84),(0,.03,.94),(0,.03,1.04)],[.150,.165,.160],CLO,[HIP]*3,10,1.18)
skin('body',[(0,.03,.985),(0,.03,1.075)],[.172,.168],[[58,42,62],[74,54,76]],[HIP]*2,10,1.18)
def pw(sd):
    U_=B(sd+'UpLeg');return lambda p:one_[HIP]*(1-.6*float(np.clip((1.0-p[2])/.3,0,1)))+one_[U_]*.6*float(np.clip((1.0-p[2])/.3,0,1))
for g,sd in((-34,'Right'),(34,'Left'),(-92,'Right'),(92,'Left'),(-146,'Right'),(146,'Left')):
    a=math.radians(g);o=np.array([math.sin(a),-math.cos(a),0]);slab(np.array([0,.03,.80 if V2 else .855])+o*np.array([.262,.232,0] if V2 else [.235,.205,0]),[math.cos(a),math.sin(a),0],[o[0]*.30,o[1]*.30,-1] if V2 else [o[0]*.22,o[1]*.22,-1],o*.030,.118 if V2 else .098,.180 if V2 else .135,(IR1,IR0),pw(sd),rows=4 if V2 else 3,bow=.25)
if V2:# torn cloth hanging under the plates, all the way round, in spikes of different lengths
    for i in range(34):
        a=2*math.pi*(i+.5)/34;o=np.array([math.sin(a),-math.cos(a),0]);t_=np.array([math.cos(a),math.sin(a),0]);ln=.36+.13*math.sin(i*2.7)+.05*math.sin(i*7.1);v=[];c=[];ws=[];fc=[];cl=[CLO,CLL][i%2]
        for r_ in range(5):
            q=r_/4;rx,ry=.17+.17*q,.155+.17*q;ce=np.array([0,.03,.90-(ln+.06)*q])+o*np.array([rx,ry,0])
            for s_ in(-1,1):
                P_=ce+t_*s_*(.040+.008*q)*(1-max(0,(q-.5)/.5)**1.4*.9);v.append(P_);c.append(np.array(cl,float)*(1.05-.35*q));h=float(np.clip((.95-P_[2])/.35,0,1))*.8;l=float(sm(-.12,.12,P_[0]));ws.append(one_[HIP]*(1-h)+one_[B('LeftUpLeg')]*h*l+one_[B('RightUpLeg')]*h*(1-l))
        for r_ in range(4):b=r_*2;t3=[[b,b+1,b+2],[b+1,b+3,b+2]];fc+=t3+[z_[::-1] for z_ in t3]
        part('cloth',v,fc,c,ws)
# ---------- chest: six rows of blackened scales, laced with dark cloth
z=1.03;pts=[];rs=[];cs=[];ks=[]
for i in range(7):
    w=[.168,.178,.190,.200,.206,.200,.170][i];k=(S0,S1,float(np.clip((z-1.06)/.12,0,1))) if z<1.2 else (S1,S2,float(np.clip((z-1.22)/.14,0,1)))
    for dz,dr,cc in((0,.014,IR1),(.052,-.008,IR0)):pts.append((0,.035-.012*i/6,z+dz));rs.append((w+dr)*.80);cs.append(cc);ks.append(k)
    z+=.064
skin('body',pts,rs,cs,ks,12,1.36,.8)
skin('body',[(0,.03,1.44),(0,.01,1.53),(0,.0,1.60)],[.085,.070,.062],[28,24,36],[S2,B('neck'),H_],8)
for sx in(-1,1):skin('body',[(sx*.15,-.085,1.455),(sx*.13,-.02,1.495),(sx*.13,.09,1.47)],[.040,.046,.040],[62,44,66],[S2]*3,6)
# ---------- arms, hands, and the big square shoulder boards
for sx,sd in((1,'Left'),(-1,'Right')):
    a,e,h=J(sd+'Arm'),J(sd+'ForeArm'),J(sd+'Hand');A_,E_2,HA=B(sd+'Arm'),B(sd+'ForeArm'),B(sd+'Hand');SH=B(sd+'Shoulder');lp=lambda a,b,t:a+(b-a)*t
    skin('body',[a+[-sx*.06,0,.02],lp(a,e,.2),lp(a,e,.7),lp(a,e,1.0),lp(e,h,.25)],[.088,.090,.094,.092,.078],[CLO,CLL,CLO,CLL,CLO],[(SH,A_,.5),A_,A_,(A_,E_2,.5),E_2],8)
    skin('body',[lp(e,h,.22),lp(e,h,.50),lp(e,h,.53),lp(e,h,.82)],[.072,.078,.064,.070],[IR1,IR1,IR0,IR1],[E_2]*4,7,1.,.8)
    d=(h-e)/np.linalg.norm(h-e);skin('body',[h-d*.03,h+d*.05,h+d*.115],[.058,.066,.050],[44,40,50],[HA]*3,6)
    ax=(e-a)/np.linalg.norm(e-a);out=np.array([sx*.80,-.10,.60]);out-=ax*(out@ax);out/=np.linalg.norm(out);ac=np.cross(ax,out)
    slab(a+ax*.085+out*.125,ac,ax*.94+out*.10,out*.030,.172 if V2 else .158,.195 if V2 else .165,(IR1,IR0),one_[A_]*.75+one_[SH]*.25,rows=5 if V2 else 4,bow=.35)
# ---------- head: a cowl, the pale mask with no face on it, and the torn straw hat, tipped back so the mask looks up at you
HC=np.array([0,.0,1.735])
ell('body',HC+([0,.010,-.045] if V2 else [0,.035,0]),.150,.135 if V2 else .150,.160 if V2 else .195,lambda p,q:np.array([34,26,40],float)*(.8+.4*float(q@TLD)),H_,12,8)
ell('body',HC+[0,-.040,-.015],.142,.158,.196,lambda p,q:mix3([150,146,142],PALE,float(np.clip(.55+.7*float(q@np.array([-.35,-.55,.75])),0,1))) if p[1]<.02 else np.array([34,26,40],float),H_,16,12)
TH=R(-34,6,0) if V2 else R(-37,7,0);HZ=HC+([0,.105,.075] if V2 else [0,.095,.060])
v=[];c=[];f=[];NU=36;RR=[.03,.14,.25,.35,.44,.53] if V2 else [.03,.11,.19,.27,.35,.43];LB=len(RR)*NU
gap=lambda i,j:i==4 and(j%11==3 or j in(4,17,25))# a whole cone, pushed back off the mask; only its edge is torn
for lay in(0,1):
    for i,r in enumerate(RR):
        for j in range(NU):
            b=2*math.pi*(j+NU/2)/NU;rr=r+(.018*math.sin(j*2.9) if i==5 else 0);v.append(HZ+TH@np.array([rr*math.sin(b),rr*math.cos(b),.255-.64*r-(.034 if lay else 0) if not V2 else .190-.36*r+.05*max(0,1-r/.14)-(.055 if lay else 0)]));c.append(mix3(STD,STW,float(np.clip((.62 if not V2 else .62+(.26 if j%3==0 else -.20))+.28*math.sin(j*2.2)*(.4+r)+(.22 if i%2 else -.18)-.3*math.sin(b),0,1)))*(1 if not lay else .40)*(.74 if i==5 else 1))
for i in range(len(RR)-1):
    for j in range(NU):
        if gap(i,j):continue
        k=(j+1)%NU;p,q=i*NU+j,i*NU+k;f+=[[p,q,p+NU],[q,q+NU,p+NU],[p+LB,p+NU+LB,q+LB],[q+LB,p+NU+LB,q+NU+LB]]
        for (a,b_),open_ in(((p,p+NU),gap(i,(j-1)%NU)),((q+NU,q),gap(i,k)),((p+NU,q+NU),i==len(RR)-2 or gap(i+1,j))):
            if open_:f+=[[a,b_,a+LB],[b_,b_+LB,a+LB],[a,a+LB,b_],[b_,a+LB,b_+LB]]
part('body',v,f,c,[one_[H_]]*len(v))
skin('body',[HZ+TH@np.array([0,0,z_]) for z_ in((.195,.255) if V2 else (.215,.285))],[.050,.024],STW,[H_]*2,6)
for s in(-1,1):skin('body',[HZ+TH@np.array([s*.17,-.03 if V2 else .02,-.02 if V2 else .11]),HC+[s*.145,-.06,-.06],HC+[s*.05,-.11,-.205]],[.017]*3,[52,38,56],[H_]*3,4)
# ---------- the cloak, in torn strips
for u,w_,l_,cl,ph in((.25,.8,2.25,CLO,0),(1.0,1.0,2.75,CLL,1.2),(1.9,1.1,2.95,CLO,2.3),(2.8,1.0,2.6,CLL,3.9),(3.65,.8,2.9,CLO,5),(1.45,.7,2.1,CLL,.7),(2.45,.7,2.3,CLO,4.4)):strip(u,w_,l_,.012*(1 if ph<3 else 2),cl,ph,0,NA-1,15,.5)
skin('body',[(-.21,-.06,1.475),(-.10,.09 if V2 else .14,1.39 if V2 else 1.49),(.10,.09 if V2 else .14,1.39 if V2 else 1.49),(.21,-.06,1.475)],[.052,.045 if V2 else .062,.045 if V2 else .062,.052],CLL,[S2]*4,7)
# ---------- the sword: hilt, round guard, a long blade with a slight curve. Local -z runs up it, x is its width
GOLD=[214,184,116]
def sword(K):
    O_=RW[K][:3,3];sp=lambda x,y,z:O_+np.array([x,y,z],float)
    solid('sword',tube([sp(0,0,.24),sp(0,0,-.07)],[.030,.032]),[40,30,46],K)
    for z in(.18,.09,0):solid('sword',tube([sp(0,0,z),sp(0,0,z-.03)],[.036,.036]),[92,84,92],K)
    solid('sword',tube([sp(0,0,-.075),sp(0,0,-.105)],[.078,.078],8),[70,74,90],K)
    N=9;zs=[-.10-1.06*i/(N-1) for i in range(N)];cv=lambda z:.085*((-z-.10)/1.06)**2;w=[.040]*(N-2)+[.034,.004];v,f=tube([sp(cv(z),0,z) for z in zs],[.016]*(N-1)+[.003],6,2.5);c=[]
    for p in v:x=p[0]-O_[0]-cv(p[2]-O_[2]);c.append(mix3([120,126,142],[232,234,240],float(np.clip(.5-x/.05,0,1))))
    part('sword',v,f,c,[one_[K]]*len(v))
sword(SWD)
# the scabbard, and his one colour: pale gold at its mouth and on the cord
sp=lambda t,up=0:MO+SD*t+np.array([0,0,1.])*up
skin('body',[sp(.03),sp(.35),sp(.70,.012),sp(1.0,.035),sp(1.10,.048)],[.050,.050,.048,.045,.030],[[30,31,42],[24,25,34],[30,31,42],[24,25,34],[86,90,106]],[SAY]*5,7,1.,.9)
skin('lit',[sp(-.005),sp(.040)],[.060,.060],[GLD,GLH] if V2 else [LIT,LIH],[SAY]*2,7,1.,0)
skin('lit',[sp(.215),sp(.250)],[.058,.058],[GLD,GLD] if V2 else [LIT,LIT],[SAY]*2,7,1.,0)
if V2:
    def band(z0,rise,r,cl):# once round the waist, lower at his right hip
        n_=17;P_=[(.282*math.sin(2*math.pi*i/(n_-1)),.03-.262*math.cos(2*math.pi*i/(n_-1)),z0+rise*math.sin(2*math.pi*i/(n_-1))) for i in range(n_)];skin('lit',P_,[r]*n_,[cl if i%4 else mix3(GLS,cl,.5) for i in range(n_)],[HIP]*n_,8,.6,.22)
    band(1.075,.024,.060,GLH);band(.985,.046,.052,GLD)
    skin('lit',[(.02,-.275,1.06),(.05,-.305,1.00),(.05,-.29,.93)],[.040,.056,.036],[GLH,GLH,GLD],[HIP]*3,6,1.,.3)
    for k,fo in((6,1),(7,-1)):
        for d_,w_,cl in((0,.054,GLD),(.044*fo,.032,GLH),(-.048*fo,.026,GLS)):
            ts=np.linspace(0,2.95-abs(d_)*9,10);rs_=[w_*q for q in(.7,.8,.9,1,1.05,1.1,1.2,1.25,1.0,.25)];v,f=tube([along(k,t)+np.array([0,0,d_*t/3+.022*math.sin(t*3+k)]) for t in ts],rs_,5);c=[mix3(GLS,cl,float(np.clip(.55+.45*math.sin(ts[min(9,i//5)]*4+k+(i%5)),0,1))) for i in range(len(v))];part('lit',v,f,c,[cw(k,k,0,ts[i]) for i in range(10) for _ in range(5)]+[cw(k,k,0,0),cw(k,k,0,ts[-1])])
    ts=[0,.5,1.,1.5,1.8,1.9,2.2,2.6,2.95];v,f=tube([along(8,t) for t in ts],[.014,.014,.014,.020,.034,.026,.044,.054,.050],7);part('lit',v,f,[mix3(GLS,GLH,.25+.5*((i%7)%2)+.2*(i//7==4)) for i in range(len(v))],[cw(8,8,0,ts[i]) for i in range(9) for _ in range(7)]+[cw(8,8,0,0),cw(8,8,0,2.95)])
    skin('lit',[sp(1.03,.039),sp(1.11,.050)],[.050,.036],[GLD,GLS],[SAY]*2,7,1.,.4);O_=RW[SWD][:3,3];skin('lit',[O_+[0,0,.225],O_+[0,0,.262]],[.040,.036],[GLD,GLH],[SWD]*2,7,1.,.3)
    for s in(-1,1):skin('lit',[(s*.105,-.150,1.50),(s*.055,-.198,1.42),(s*.006,-.222,1.33)],[.012]*3,GLS,[S2]*3,4,1.,0)
ts=np.linspace(0,2.95,9);v,f=tube([along(5,t) for t in ts],[.020,.018,.018,.018,.018,.018,.030,.034,.012],5);part('lit',v,f,[GLD if V2 else LIT]*len(v),[cw(5,5,0,ts[i]) for i in range(9) for _ in range(5)]+[cw(5,5,0,0),cw(5,5,0,2.95)])
if not V2:skin('lit',[(-.155,-.120,1.03),(-.10,-.172,1.03),(0,-.190,1.03),(.10,-.172,1.03),(.155,-.120,1.03)],[.016]*5,LIT,[HIP]*5,4,1.,0)
# ---------- phase two. The mask splits and light stands in the crack; six black blades open behind him
fz=lambda x,z:np.array([x,-.040-.158*math.sqrt(max(0,1-(x/.142)**2-((z+.015)/.196)**2))-.012,1.735+z])
cq=[(.035,.165),(.010,.11),(.040,.055),(-.005,0),(.028,-.055),(-.012,-.11),(.008,-.165)]
skin('lit',[fz(*q) for q in cq],[.010,.020,.022,.026,.022,.018,.008],LIH,[CRK]*7,4,1.,0)
for a,b in(((.040,.055),(.095,.085)),((-.005,0),(-.075,.030)),((.028,-.055),(.085,-.075))):skin('lit',[fz(*a),fz(*b)],[.016,.007],LIT,[CRK]*2,4,1.,0)
for i,g in enumerate((-78,-47,-16,16,47,78)):
    a=math.radians(g);d=np.array([math.sin(a),0,math.cos(a)]);s=np.array([math.cos(a),0,-math.sin(a)])*(1 if g>0 else -1);o=FANP+[0,.16+.02*(i%2),0];L_=[1.10,1.32,1.55,1.55,1.32,1.10][i]
    pts=[o+d*(.24+(L_-.24)*t)+s*.10*t*t for t in(0,.06,.07,.3,.6,.85,1)];v,f=tube(pts,[.012,.012,.014,.014,.012,.010,.002],5,1.3);c=[mix3([24,24,34],[176,180,194],float(np.clip((np.array(p)-o)@s*-14+.3,0,1))) for p in v];part('body',v,f,c,[one_[FAN[i]]]*len(v))
    skin('lit',[o+d*.225,o+d*.255],[.050,.050],LIT,[FAN[i]]*2,6,1.,0)
AP=np.concatenate(XP);AC=np.concatenate(XC);AW=np.concatenate(XW)
K_=lambda k:[t for t,q in zip(XT,XK) if q in k];AT=np.concatenate(K_(['body','cloth']));n1=len(AT);AT=np.r_[AT,np.concatenate(K_(['sword']))];n2=len(AT);AT=np.r_[AT,np.concatenate(K_(['lit']))];n3=len(AT)
print('points',len(AP),'body and cloth',n1,'sword',n2-n1,'light',n3-n2,'bones',nb)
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
VEC={'Sp':(-.2,-.7,-.6),'Sb':(-1,0,0),'AL':(.34,-.34,.06),'AR':(-.2,-.3,-.2),'FL':(0,0,0),'FR':(0,0,0),'Tp':(.1,0,1),'Tb':(.45,-.9,0)}
def pose(p):
    g=lambda k,d=0:p.get(k,d);D={i:np.eye(3) for i in range(nb)};D[root]=R(g('rx'),g('ry'),g('rz'))
    for i in SPL:D[i]=R(g('sx')/3,g('sy')/3,g('sz')/3)
    D[NB]=R(g('n')*.4,g('hy')*.4,g('nz')*.4);D[B('Head')]=R(g('n')*.6,g('hy')*.6,g('nz')*.6);X={}
    def fw(only=None):
        for i in (only or order):
            Lm=RL[i].copy();Ri=RW[i][:3,:3];Lm[:3,:3]=Lm[:3,:3]@Ri.T@D[i]@Ri
            if par[i]<0:M=RW[i].copy();M[:3,:3]=D[i]@Ri;M[:3,3]=M[:3,3]+[g('x'),g('y'),g('z')];X[i]=M
            else:X[i]=X[par[i]]@Lm
    fw();Sy=X[SAY][:3,:3];z_s=-(Sy@SD);x_s=Sy@np.array([.3,-.25,-1.]);x_s-=z_s*(x_s@z_s);x_s/=np.linalg.norm(x_s);F_s=np.c_[x_s,np.cross(z_s,x_s),z_s];O_s=X[SAY][:3,3]+z_s*(.085+g('sl'))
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
        if a=='R':tgt=tgt*(1-g('gr'))+(O_s+z_s*.06)*g('gr')
        else:tgt=tgt*(1-g('lh'))+(X[SAY][:3,3]-z_s*.07+np.array([.02,0,.01]))*g('lh')
        if a=='L' and g('tw')>0:q_=np.array(g('Sp',VEC['Sp']),float);tgt=tgt*(1-g('tw'))+(X[B('RightHand')][:3,3]+q_/np.linalg.norm(q_)*g('td',.42))*g('tw')
        def sa(q):D[u_]=R(math.degrees(q[0]),math.degrees(q[1])*sx,math.degrees(q[2])*sx);D[f_]=axrot(np.array([1.,sx*-.25,0]),q[3]);fw(sub)
        r=tgt-X[u_][:3,3];Ch=X[c_][:3,:3]@RW[c_][:3,:3].T;r=Ch.T@r;fwd=max(0,-r[1]);up=max(0,r[2]+.1);q0=np.array([-2.6*fwd-1.2*up,-.3*min(1,up*2),0,-.5-.9*max(0,1-np.linalg.norm(r)/.50)])
        solve(sub,h_,tgt,sa,q0.copy(),q0,np.array([-3.2,-1.6,-1.6,-2.5]),np.array([1.2,1.6,1.6,.0]));fw(SUB[u_])
        # wrist: the hand follows the forearm, half turned toward the blade for the sword hand
        a0,b0_,f0=B(sd+'UpLeg'),B(sd+'Leg'),B(sd+'Foot');tgt=RW[f0][:3,3]+np.array(g('F'+a,(0,0,0)));sub=[a0,b0_,f0];yw=g('w'+a)
        def sl(q):D[a0]=R(0,0,yw*.8-0*g('rz'))@axrot(np.array([0,1.,0]),q[1])@axrot(np.array([1.,0,0]),q[0]);D[b0_]=axrot(np.array([1.,0,0]),q[2]);fw(sub)
        q0=np.array([-.25,0,.35]);solve(sub,f0,tgt,sl,q0.copy(),q0,np.array([-2.2,-1.2,.02]),np.array([1.4,1.2,2.5]),30)
        want=R(0,0,yw)@R(g('p'+a))@RW[f0][:3,:3];Ri=RW[f0][:3,:3];D[f0]=Ri@(np.linalg.inv(X[b0_][:3,:3]@RL[f0][:3,:3])@want)@Ri.T;fw(SUB[a0])
    z=-np.array(g('Sp',VEC['Sp']),float);z/=np.linalg.norm(z);x=-np.array(g('Sb',VEC['Sb']),float);x-=z*(x@z);x/=np.linalg.norm(x)
    for hn,fn in(('RightHand','RightForeArm'),('LeftHand','LeftForeArm')):# fists: the right one closes round the haft, the left one grips the shield's strap
        h_=B(hn);fa=X[h_][:3,3]-X[B(fn)][:3,3];fa/=np.linalg.norm(fa);r0=RW[h_][:3,3]-J(fn);r0/=np.linalg.norm(r0);Q=between(r0,fa)
        if hn[0]=='R':
            tw=between(Q@np.array([0,0,-1.]),-z);v_,an=aa(tw);Q=(axrot(v_,min(an,1.1)*.8) if an>1e-4 else np.eye(3))@Q
        X[h_][:3,:3]=Q@RW[h_][:3,:3]
    M=np.eye(4);M[:3,:3]=np.c_[x,np.cross(z,x),z];M[:3,3]=(X[B('RightHand')]@np.linalg.inv(RW[B('RightHand')])@np.r_[RW[SWD][:3,3],1])[:3];q_=g('sh');F_h=M[:3,:3]
    if q_>0:v_,an=aa(F_s@F_h.T);M[:3,:3]=(axrot(v_,an*q_) if an>1e-4 else np.eye(3))@F_h;M[:3,3]=M[:3,3]*(1-q_)+O_s*q_
    X[SWD]=M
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

# standing: weight low, the left hand always at the scabbard's mouth, the right hanging open near the hilt
ST=dict(z=-.035,rz=-16,rx=2,sx=5,n=-10,nz=10,hy=0,AR=(-.33,-.16,-.44),AL=(.3,-.1,-.4),FR=(.0,-.13,0),FL=(.0,.13,0),wR=-4,wL=26,Sp=(-.3,-.6,-.7),Sb=(-.9,-.3,0),tw=0,td=.20,sh=1,gr=0,lh=1,sl=0)
S_=lambda **k:{**ST,**k};si=lambda t,d,ph=0:math.sin(2*math.pi*(t/d)+ph)
def walk(t,d=1.2):# a slow, level walk: only the legs and the cloak move
    def f(ph,k,h):
        u=(t/d+ph)%1;w=(u-.5)*2
        return (-.20*k+.40*k*2*u,0) if u<.5 else (.20*k-.40*k*w*w*(3-2*w),h*k*math.sin(w*math.pi))
    (ya,za),(yb,zb)=f(0,1.,.06),f(.5,1.,.06);return S_(z=-.045-.010*math.cos(4*math.pi*t/d),rz=-9+5*si(t,d),nz=6-4*si(t,d),rx=5,n=-12,FR=(.0,ya,za),FL=(.0,yb,zb),wR=-4,wL=6,pR=14*za/.06,pL=14*zb/.06,AR=(-.32,-.12-.05*si(t,d),-.44))
RF=dict(FR=(.0,-.34,0),FL=(.02,.30,.02),wR=0,wL=34,pL=12)
LOW=dict(z=-.17,y=-.03,rz=-34,rx=12,sx=14,sz=-12,n=-26,nz=34,gr=1,**RF)# the crouch before the draw
OUT_=dict(z=-.15,y=-.10,rz=26,rx=8,sx=8,sz=20,n=-22,nz=-34,sh=0,gr=0,sl=0,AR=(-.46,-.22,-.06),lh=1,**RF)
REST=[(1.25,dict(z=-.10,y=-.06,rz=10,sz=8,n=-16,nz=-10,sh=0,gr=0,AR=(-.40,-.20,-.30),Sp=(-.62,-.62,-.48),Sb=(-.5,.3,-.6),**RF),'s'),(1.42,dict(z=-.10,y=-.06,rz=6,sz=6,n=-14,nz=-4,sh=0,gr=0,AR=(-.42,-.12,-.36),Sp=(-.72,-.30,-.64),Sb=(-.5,.3,-.6),**RF),'o'),(1.72,dict(z=-.07,rz=-12,sx=10,n=4,nz=4,sh=1,gr=1,sl=.85,FR=(.0,-.22,0),FL=(.01,.20,0),wL=30),'s'),(2.05,dict(z=-.05,rz=-15,sx=9,n=6,nz=8,sh=1,gr=1,sl=0,FR=(.0,-.16,0),FL=(.0,.15,0)),'i'),(2.2,ST,'s')]
rest=lambda d=0:[(t+d,S_(**p) if p is not ST else S_(),e) for t,p,e in REST]
CL={
'idle':(3.2,lambda t:S_(z=-.035+.007*si(t,1.6),sx=5+1.2*si(t,1.6,-.6),n=-10+1.5*si(t,1.6,-1.2),nz=10+2*si(t,3.2),AR=(-.33,-.16,-.44+.006*si(t,1.6,-.7)))),
'walk':(1.2,walk),
# the draw: sinks, goes still, then it is already over. Cut from his left to his right, a flick, and slowly home again
'draw':(2.2,keys([(0,S_(),'s'),(.34,S_(**LOW),'o'),(.60,S_(**{**LOW,'z':-.19}),'l'),(.66,S_(**{**LOW,'z':-.18,'y':-.10,'rz':-16,'sl':.80}),'i'),(.70,S_(**{**LOW,'z':-.16,'y':-.14,'rz':4,'sz':4,'n':-24,'nz':0,'sh':0,'gr':0,'AR':(-.08,-.46,-.10),'Sp':(.30,-.95,.02),'Sb':(-1,0,0)}),'l'),(.78,S_(**{**OUT_,'Sp':(-.80,-.58,.10),'Sb':(-.5,.8,0)}),'l'),(.98,S_(**{**OUT_,'rz':32,'Sp':(-.95,.10,.22),'Sb':(0,1,0)}),'o')]+rest())),
# the return: starts where the draw stopped, comes back the other way
'ret':(2.2,keys([(0,S_(**{**OUT_,'Sp':(-.80,-.40,.10),'Sb':(-.5,.8,0)}),'l'),(.60,S_(**{**OUT_,'z':-.12,'rz':42,'sz':26,'nz':-52,'AR':(-.42,-.02,.10),'Sp':(-.70,.66,.40),'Sb':(.6,.6,0)}),'o'),(.72,S_(**{**OUT_,'z':-.17,'y':-.16,'rz':2,'sz':2,'nz':-4,'AR':(-.10,-.46,-.10),'Sp':(-.20,-.97,-.05),'Sb':(1,0,0)}),'i'),(.80,S_(**{**OUT_,'z':-.17,'y':-.16,'rz':-28,'sz':-22,'nz':36,'AR':(.16,-.38,-.16),'Sp':(.88,-.42,-.08),'Sb':(.4,.9,0)}),'l'),(1.0,S_(**{**OUT_,'z':-.15,'y':-.12,'rz':-34,'sz':-26,'nz':44,'AR':(.16,-.32,-.20),'Sp':(.97,-.05,-.10),'Sb':(.1,1,0)}),'o')]+rest())),
# the step through: lower still, then one long stride with the blade already out behind him
'step':(2.2,keys([(0,S_(),'s'),(.40,S_(**{**LOW,'z':-.24,'rx':20,'sx':18,'n':-34}),'o'),(.60,S_(**{**LOW,'z':-.26,'rx':22,'sx':18,'n':-36}),'l'),(.74,S_(**{**OUT_,'z':-.24,'y':-.20,'rx':20,'sx':12,'n':-32,'rz':20,'AR':(-.44,-.10,-.02),'FR':(.0,-.46,0),'FL':(.02,.46,.04),'pL':30,'Sp':(-.80,.50,.10),'Sb':(0,1,0)}),'i'),(1.0,S_(**{**OUT_,'z':-.20,'y':-.14,'rx':12,'rz':24,'AR':(-.44,-.02,-.06),'Sp':(-.70,.70,.05),'Sb':(0,1,0)}),'o')]+rest())),
# phase two: both hands, straight up, and down
'fan':(2.2,keys([(0,S_(),'s'),(.26,S_(z=-.02,rz=-6,sx=-4,n=-10,nz=4,sh=0,gr=0,lh=0,tw=1,AR=(-.10,-.24,.34),FR=(.0,-.14,0),FL=(.02,.18,0),wL=24,Sp=(-.05,.10,1),Sb=(0,1,0)),'o'),(.60,S_(z=.0,rz=-4,sx=-12,n=-18,nz=2,sh=0,gr=0,lh=0,tw=1,AR=(-.08,-.18,.46),FR=(.0,-.14,0),FL=(.02,.18,0),wL=24,Sp=(0,.45,.9),Sb=(0,1,0)),'s'),(.74,S_(z=-.20,y=-.12,rz=0,rx=14,sx=20,n=-32,nz=0,sh=0,gr=0,lh=0,tw=1,AR=(-.06,-.40,-.34),**RF,Sp=(0,-.88,-.34),Sb=(0,0,1)),'i'),(1.0,S_(z=-.20,y=-.12,rz=0,rx=14,sx=20,n=-32,nz=0,sh=0,gr=0,lh=0,tw=1,AR=(-.06,-.40,-.34),**RF,Sp=(0,-.90,-.30),Sb=(0,0,1)),'l')]+rest())),
# before the fight: head bowed, the hat is all you see. He looks up, and his thumb pushes the sword an inch out of the scabbard
'salute':(3.0,keys([(0,S_(rz=-8,sx=12,n=34,nz=0),'l'),(1.0,S_(rz=-8,sx=12,n=34,nz=0),'l'),(1.7,S_(rz=-12,sx=4,n=-14,nz=8),'s'),(2.0,S_(rz=-12,sx=4,n=-14,nz=8,sl=.10),'o'),(2.55,S_(rz=-12,sx=4,n=-14,nz=8,sl=.10),'l'),(3.0,S_(),'s')])),
'stun':(1.6,lambda t:S_(z=-.15+.012*si(t,.8),x=.03*si(t,1.6),rz=6,ry=6*si(t,1.6),rx=10,sx=20,n=4+8*si(t,.8,1),nz=10*si(t,1.6,.6),sh=0,lh=0,AR=(-.40,-.10,-.38),AL=(.34,-.10,-.38),FR=(.0,-.22,0),FL=(.02,.20,0),Sp=(-.62,-.30,-.72),Sb=(-.5,.5,0))),
# he goes down on one knee, then both; lays the sword in front of him; the hat comes down over the mask
'death':(4.2,keys([(0,S_(sh=0),'s'),(.30,S_(z=-.05,y=.08,rz=6,rx=-10,sx=-12,n=-22,nz=0,sh=0,lh=0,AR=(-.48,-.10,-.10),AL=(.44,-.06,-.14),Sp=(-.8,-.2,.3)),'o'),(1.1,S_(z=-.38,y=.0,rz=0,rx=8,sx=20,n=10,nz=0,sh=0,lh=0,AR=(-.18,-.36,-.26),AL=(.34,-.16,-.42),FR=(.0,-.20,0),FL=(.0,.26,.06),pL=52,Sp=(-.05,-.35,-.94)),'s'),(2.0,S_(z=-.47,y=.0,rz=0,rx=6,sx=14,n=-12,nz=0,sh=0,lh=0,AR=(-.12,-.40,-.30),AL=(.10,-.38,-.34),FR=(.0,.28,.08),FL=(.0,.28,.08),pR=62,pL=62,Sp=(.9,-.30,-.05),Sb=(0,0,-1)),'s'),(2.9,S_(z=-.48,y=.0,rz=0,rx=14,sx=26,n=6,nz=0,sh=0,lh=0,AR=(-.14,-.36,-.46),AL=(.14,-.36,-.46),FR=(.0,.28,.08),FL=(.0,.28,.08),pR=62,pL=62,Sp=(.95,-.25,.02),Sb=(0,0,-1)),'s'),(4.2,S_(z=-.48,y=.0,rz=0,rx=14,sx=28,n=34,nz=0,sh=0,lh=0,AR=(-.14,-.34,-.47),AL=(.14,-.34,-.47),FR=(.0,.28,.08),FL=(.0,.28,.08),pR=62,pL=62,Sp=(.95,-.25,.02),Sb=(0,0,-1)),'s')])),
# the change: bent double in the silence, then wrung out backward until the spine should have gone
'turn':(3.0,keys([(0,S_(),'s'),(.45,S_(z=-.22,rz=8,rx=18,sx=44,n=26,nz=0,gr=0,lh=0,AR=(-.16,-.30,-.30),AL=(.16,-.30,-.30),**RF),'o'),(1.05,S_(z=-.24,rz=-22,rx=18,sx=46,sz=-26,sy=14,n=28,nz=-30,gr=0,lh=0,AR=(-.14,-.32,-.26),AL=(.14,-.30,-.28),**RF),'s'),(1.45,S_(z=-.06,y=.04,rz=28,rx=-14,sx=-40,sz=40,sy=-16,n=-38,nz=34,hy=24,gr=0,lh=0,AR=(-.56,.14,.06),AL=(.54,.18,.10),FR=(.0,-.16,0),FL=(.02,.20,0),wL=30),'o'),(2.10,S_(z=-.03,y=.03,rz=16,rx=-10,sx=-34,sz=26,sy=-10,n=-32,nz=26,hy=-20,gr=0,lh=0,AR=(-.58,.08,.16),AL=(.56,.10,.18),FR=(.0,-.16,0),FL=(.02,.20,0),wL=30),'s'),(2.55,S_(z=-.13,rz=-20,rx=12,sx=20,n=-20,nz=20,gr=1,lh=1,**RF),'s'),(3.0,S_(),'s')])),
}
WIND={'idle':1.6,'walk':2.6,'draw':1.4,'ret':1.4,'step':2.6,'fan':1.4,'salute':1.4,'stun':1.0,'turn':3.4,'death':.6}
LOOP=('idle','walk','stun')
SEG=[(a+b,a+c,r) for a in('Left','Right') for b,c,r in(('UpLeg','Leg',.155),('Leg','Foot',.13))]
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
                        rest=pts[j]-pts[j-1];up=Rm@rest*.4+rest*.6;p+=(new[j-1]+up-p)*((.16 if j==1 else .10) if k<NA else .26)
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
gT=[m.copy() for m in g0]
if V2:
    for o in FAN:gT[at[o]][:3,3]=gp(FANP-[0,1.,0])
bones=[{'n':names[o],'p':pr[i],'lp':l[:3,3].tolist(),'lq':quat(l[:3,:3]).tolist(),'ls':[1,1,1]} for i,(o,l) in enumerate(zip(perm,loc(gT)))]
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
H={'nv':len(AP),'ni':int(AT.size),'big':False,'h':1.98,'rootM':np.eye(4).T.ravel().tolist(),'bones':bones,'inv':[np.linalg.inv(m).T.ravel().tolist() for m in g0],'hip':0,'clips':[c[0] for c in clips],'parts':{'sword':[n1,n2],'bolt':[n2,n3]}}
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [AP.astype('<f4'),np.c_[np.clip(AC,0,255),np.full(len(AC),255)].astype('u1'),o4.astype('u1'),wi.astype('u1'),AT.ravel().astype('<u2')]+[x for c in clips for x in c[1:]]:u+=b'\0'*(-len(u)%4)+a.tobytes()
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(OUT,'w'));print('written',len(AP),'points',len(AT),'triangles',nb,'bones')
