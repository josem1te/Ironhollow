"""Thin a live 3D boss's mesh with Blender (bpy), build-time only. Skeleton and clips are copied byte for byte.
usage: python thin_mesh.py in.json out.json ratio"""
import sys,json,base64,struct
import numpy as np,bpy
from mathutils.kdtree import KDTree
src,dst,ratio=sys.argv[1],sys.argv[2],float(sys.argv[3])
b=base64.b64decode(json.load(open(src))['b64']);al=lambda x:(x+3)&~3
hl=struct.unpack_from('<I',b)[0];H=json.loads(b[4:4+hl]);o=al(4+hl)
if H.get('parts'):sys.exit('this model has index-range parts; thin them separately')
def take(t,n):
    global o
    o=al(o);a=np.frombuffer(b,t,n,o);o+=a.nbytes;return a
nv,ni=H['nv'],H['ni']
pos=take('<f4',nv*3).reshape(-1,3);col=take('u1',nv*4).reshape(-1,4);si=take('u1',nv*4).reshape(-1,4);sw=take('u1',nv*4).reshape(-1,4)
idx=take('<u4' if H['big'] else '<u2',ni).astype(int);rest=b[al(o):]
key=np.round(pos*2e4).astype(int);_,first,inv=np.unique(key,axis=0,return_index=True,return_inverse=True);inv=inv.ravel()
order=np.argsort(first);rank=np.empty_like(order);rank[order]=np.arange(len(order));first=first[order];weld=rank[inv]
tri=weld[idx].reshape(-1,3);tri=tri[(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2])]
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new('m');me.from_pydata(pos[first].tolist(),[],tri.tolist());me.update();ob=bpy.data.objects.new('m',me);bpy.context.collection.objects.link(ob)
g=[ob.vertex_groups.new(name=str(i)) for i in range(len(H['bones']))]
for v,f in enumerate(first):
    for k in range(4):
        if sw[f,k]:g[si[f,k]].add([v],sw[f,k]/255,'ADD')
m=ob.modifiers.new('d','DECIMATE');m.ratio=ratio;m.use_collapse_triangulate=True
ev=ob.evaluated_get(bpy.context.evaluated_depsgraph_get());out=ev.to_mesh();out.calc_loop_triangles()
P=np.array([v.co[:] for v in out.vertices],'<f4');T=np.array([t.vertices[:] for t in out.loop_triangles])
kd=KDTree(nv)
for i,p in enumerate(pos):kd.insert(p,i)
kd.balance();n=len(P);C=np.empty((n,4),'u1');I=np.zeros((n,4),'u1');W=np.zeros((n,4),'u1')
for i,v in enumerate(out.vertices):
    j=kd.find(v.co)[1];C[i]=col[j];w=sorted(((x.weight,x.group) for x in v.groups),reverse=True)[:4];s=sum(x[0] for x in w)
    if s<=0:I[i]=si[j];W[i]=sw[j];continue
    q=[round(x[0]/s*255) for x in w];q[0]+=255-sum(q)
    for k,(x,(_,gi)) in enumerate(zip(q,w)):I[i,k]=gi;W[i,k]=x
H.update(nv=n,ni=T.size,big=n>65535)
u=bytearray();hj=json.dumps(H,separators=(',',':')).encode();u+=struct.pack('<I',len(hj))+hj
for a in [P,C,I,W,T.ravel().astype('<u4' if H['big'] else '<u2')]:u+=b'\0'*(al(len(u))-len(u))+a.tobytes()
u+=b'\0'*(al(len(u))-len(u))+rest
json.dump({'v':1,'b64':base64.b64encode(u).decode()},open(dst,'w'))
print(f'{src.split("/")[-1]}: triangles {ni//3} -> {len(T)}, points {nv} -> {n}, animation bytes kept {len(rest)}')
