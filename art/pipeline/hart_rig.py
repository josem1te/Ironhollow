# Puts the plain stag's skeleton (hart_stag.py -> Meshy four-legged rig) on the real Hart.
# python hart_rig.py <stag clip.glb> <hart.glb> <out.glb>   (run with bpy)
# Body points copy the nearest stag point. Tree, knight and cloak ride the chest, antlers and skull the head, never a leg.
import bpy,sys,numpy as np
from mathutils.kdtree import KDTree
clip,hart,out=sys.argv[1:4]
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath=clip)
arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0];st=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.find_armature()][0]
arm.data.pose_position='REST';bpy.context.view_layer.update()
bpy.ops.object.select_all(action='DESELECT');bpy.ops.import_scene.gltf(filepath=hart);h=[o for o in bpy.context.selected_objects if o.type=='MESH'][0]
NB=[g.name for g in st.vertex_groups];S=np.array([tuple(st.matrix_world@v.co) for v in st.data.vertices]);W=np.zeros((len(S),len(NB)))
for v in st.data.vertices:
    for g in v.groups:W[v.index,g.group]=g.weight
leg=np.array([any(k in n for k in('Leg','Upr','Lwr','Horse','Foot','Toe','clav')) for n in NB]);IX={n:i for i,n in enumerate(NB)}
def tree(m):
    ix=np.nonzero(m)[0];t=KDTree(len(ix))
    for i in ix:t.insert(S[i],int(i))
    t.balance();return t
ALL=tree(np.ones(len(S),bool));TOR=tree((W*leg).sum(1)<.15)
P=np.array([tuple(h.matrix_world@v.co) for v in h.data.vertices]);R=np.zeros((len(P),len(NB)))
def rigid(**k):
    r=np.zeros(len(NB))
    for n,w in k.items():r[IX[n]]=w
    return r
TREE=rigid(chest=.5,spine_05=.5);HEAD=rigid(head=1);kind=np.zeros(len(P),int)
for i,(x,y,z) in enumerate(P):
    ax=abs(x)
    if y<-.36 and z>.36 and ax<.27 and not(z>.45 and y>-.38):kind[i]=1;R[i]=HEAD
    elif (z>.18 and y>-.25) or (z>.25 and ax>.2):kind[i]=2;R[i]=TREE
    else:
        _,j,d=ALL.find((x,y,z));lim=9 if z<-.6 else .05 if z<-.45 and ax<.15 else .035 if z<-.33 else .07  # below -.6 there is only leg
        if d<lim and not(z>-.36 and y<.1 and ax>.2):R[i]=W[j]
        else:
            kind[i]=3;_,j,_=TOR.find((x,y,max(z,-.2)));r=W[j]*~leg;R[i]=r/r.sum()
# soften the seams between areas, never across onto the rigid tree and skull
_,U=np.unique(np.round(P,5),axis=0,return_inverse=True);U=U.ravel();first=np.unique(U,return_index=True)[1];R=R[first[U]];kind=kind[first[U]]  # split seam points move as one
E=U[np.array([e.vertices[:] for e in h.data.edges])];dg=np.bincount(E.ravel(),minlength=len(P))[:,None]+1e-9;soft=(kind==0)|(kind==3)
for _ in range(4):
    A=np.zeros_like(R);np.add.at(A,E[:,0],R[first[E[:,1]]]);np.add.at(A,E[:,1],R[first[E[:,0]]]);A=A/dg;R[soft]=(R*.5+A[U]*.5)[soft]
h.vertex_groups.clear();G=[h.vertex_groups.new(name=n) for n in NB]
for i,r in enumerate(R):
    k=np.argsort(-r)[:4];s=r[k].sum()
    for j in k:
        if r[j]/s>.01:G[j].add([i],float(r[j]/s),'REPLACE')
m=h.matrix_world.copy();h.parent=arm;h.matrix_world=m;md=h.modifiers.new('a','ARMATURE');md.object=arm
bpy.data.objects.remove(st);arm.data.pose_position='POSE'
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and o is not h:bpy.data.objects.remove(o)
bpy.ops.export_scene.gltf(filepath=out,export_format='GLB',export_image_format='JPEG',export_jpeg_quality=90)
print('KINDS',np.bincount(kind).tolist())
