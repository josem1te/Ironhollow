import bpy,bmesh,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='col_hi.glb')
o=[x for x in bpy.context.scene.objects if x.type=='MESH'][0];bpy.context.view_layer.objects.active=o;o.select_set(True)
bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6);uv=bm.loops.layers.uv.active
def slice_(co,no,inside,want,name):
    no=Vector(no).normalized();co=Vector(co);F=[f for f in bm.faces if inside(f.calc_center_median())]
    g=list({v for f in F for v in f.verts})+list({e for f in F for e in f.edges})+F
    bmesh.ops.bisect_plane(bm,geom=g,plane_co=co,plane_no=no,dist=1e-6)
    ab=lambda f:(f.calc_center_median()-co).dot(no)>0
    seeds={f for f in bm.faces if ab(f) and inside(f.calc_center_median())};done=set();kill=[]
    while seeds:
        s=seeds.pop();comp={s};st=[s]
        while st:
            for e in st.pop().edges:
                for h in e.link_faces:
                    if h not in comp and ab(h):comp.add(h);st.append(h)
        seeds-=comp
        c=[f.calc_center_median() for f in comp];box=[(min(p[i] for p in c),max(p[i] for p in c)) for i in range(3)]
        w=want(len(comp),box);print(name,len(comp),[tuple(round(a,2) for a in b) for b in box],'CUT' if w else 'keep')
        if w:kill+=comp
    B={e for f in kill for e in f.edges if any(h not in set(kill) for h in e.link_faces)} if len(kill)<20000 else set()
    ks=set(kill);B=[e for e in {e for f in kill for e in f.edges} if any(h not in ks for h in e.link_faces)]
    bmesh.ops.delete(bm,geom=kill,context='FACES');B=[e for e in B if e.is_valid]
    r=bmesh.ops.holes_fill(bm,edges=B,sides=0)['faces']
    for f in r:
        q=[k[uv].uv.copy() for l in f.loops for k in l.vert.link_loops if k.face not in r]
        if q:
            u=q[len(q)//3]
            for l in f.loops:l[uv].uv=u
    print(name,'caps',len(r));bmesh.ops.triangulate(bm,faces=r)
for s in (1,-1):
    slice_((s*.507,0,.485),(s*.684,0,.729),lambda p,s=s:p.x*s>.45 and p.z>.25,lambda n,b,s=s:max(abs(b[0][0]),abs(b[0][1]))>.6 and b[2][1]>.7 and b[2][0]>.3,'horn')
    slice_((s*.4,-.15,-.838),(0,-.12,1),lambda p,s=s:.2<p.x*s<.62 and p.y<-.02 and -.9<p.z<-.7,lambda n,b:n<1500 and b[2][1]<-.68 and b[2][0]<-.8,'boot')
bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
print('open edges',sum(1 for e in bm.edges if len(e.link_faces)==1));bm.to_mesh(o.data);bm.free();o.data.update()
def out(n):bpy.ops.export_scene.gltf(filepath=n,export_format='GLB',export_image_format='JPEG',export_jpeg_quality=90)
out('cut_hi.glb');o.data.calc_loop_triangles();m=o.modifiers.new('d','DECIMATE');m.ratio=20000/len(o.data.loop_triangles);m.use_collapse_triangulate=True;bpy.ops.object.modifier_apply(modifier='d');print('lo tris',len(o.data.polygons));out('cut_lo.glb')
